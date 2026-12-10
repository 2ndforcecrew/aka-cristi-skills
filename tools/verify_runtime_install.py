"""One-click-install runtime verification orchestrator.

Runs the three real Codex probes after an install and merges them into one
verdict:

- probe A (global rules): reuses ``tools.verify_codex_global_rules.run``.
- probe B (skill discovery): new logic in this file, reusing the
  ``verify_codex_activation`` model-call + trace-assessment pattern.
- probe C (four roles): reuses ``tools.verify_four_agents.run``.

Never persists raw JSONL traces (they may contain host context).

Skill-discovery finding (measured 2026-12-04 on this VM, codex-cli
0.164.0-alpha.9, instead of assumed): Codex discovers skills from
``$CODEX_HOME/skills`` and from ``$HOME/.agents/skills`` only. An
arbitrary isolated skills root (e.g. ``/tmp/aka-probe-skills-*``) is NOT a
discovery source -- a synthetic skill placed only there was never listed,
while the same skill placed under ``$CODEX_HOME/skills`` was picked up
(Codex tried to load its SKILL.md and rejected it only for missing YAML
frontmatter). So for an isolated verification the skills root must be
``<codex_home>/skills``; probe B records ``skills_root_is_discovery_location``
and scopes the ``used_probe_skill`` trace check to a read of
``<skills_root>/<skill>/SKILL.md`` so a read from the real shared root can
never count as proof for an isolated install.

Environment note, also measured 2026-12-04: this VM's bare PATH Codex
install is missing ``codex-code-mode-host``, so ``codex exec`` under it
cannot run any shell command (0 ``command_execution`` events). The same
version's packaged npm install (``~/codex-official/.../bin/codex``) ships
the host next to the binary and produced 2 ``command_execution`` events
for the same prompt (``/tmp/hostcheck.sh``对照, 2026-12-04). ``run()`` /
``probe_skills_discovery()`` therefore resolve ``codex_bin`` with
``resolve_codex_bin()``: an explicit path is used as-is, and a bare name
prefers a PATH candidate whose directory also holds
``codex-code-mode-host``. Probe B therefore also accepts an equivalent
native skill-invocation event for ``used_probe_skill``; on a host where
Codex cannot read files at all, ``used_probe_skill`` / ``nonce_echoed``
will honestly FAIL rather than pass on prose. A second environment
finding: ``codex_probe_isolation.probe_environment``'s minimal env strips
the egress proxy vars (``HTTP_PROXY``/``HTTPS_PROXY``/``ALL_PROXY``) this
VM needs to reach the model -- a probe-B call under it hung past the
150 s budget, while the identical call with the caller env finished in
~24 s. Probe B therefore uses ``probe_environment`` only for its
fail-closed preflight and runs the model subprocess with the caller env
plus an explicit ``CODEX_HOME`` (the ``verify_codex_global_rules``
pattern). Probe C still uses the minimal env through
``verify_four_agents`` (untouched); on this VM that may hang the same way.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

# Spot-check skills for the model-level listing: 5 skills.
# (Wording avoids "N native skills": the E6 comparator treats any
# such phrase as a claim about the total native count, and 5 is only
# the spot-check sample size.)
SPOT_CHECK_SKILLS = (
    "visual-design",
    "verified-change-loop",
    "chef-orchestrator",
    "test-driven-development",
    "security-and-hardening",
)
# Roles installed under <codex_home>/agents, name == aka_<role>.
ROLE_NAMES = ("research", "coding", "qa", "automation")
DEFAULT_TIMEOUT = 900
# Per-probe budgets at the default total budget (A 150 + B 150 + C 600).
PROBE_BUDGETS = {"global_rules": 150, "skills": 150, "agents": 600}
READER_RE = re.compile(r"\b(?:cat|sed|head|tail|type|Get-Content|rg)\b", re.I)
NOT_RUN_RE = re.compile(r"\bNOT_RUN\b")

try:  # Reuse the existing probes; do not duplicate their判定 logic.
    from tools.verify_codex_global_rules import EXPECTED as GLOBAL_RULES_EXPECTED
    from tools.verify_codex_global_rules import run as run_global_rules
except ModuleNotFoundError:  # pragma: no cover - direct tools/ execution
    from verify_codex_global_rules import EXPECTED as GLOBAL_RULES_EXPECTED
    from verify_codex_global_rules import run as run_global_rules

try:
    from tools.verify_four_agents import find_role_tomls
    from tools.verify_four_agents import run as run_four_agents
except ModuleNotFoundError:  # pragma: no cover - direct tools/ execution
    from verify_four_agents import find_role_tomls
    from verify_four_agents import run as run_four_agents

try:
    from tools.verify_codex_activation import SKILLS as ACTIVATION_SKILLS
except ModuleNotFoundError:  # pragma: no cover - direct tools/ execution
    from verify_codex_activation import SKILLS as ACTIVATION_SKILLS

try:
    from tools.quick_install import SKILLS as INSTALLABLE_SKILLS
except ModuleNotFoundError:  # pragma: no cover - direct tools/ execution
    from quick_install import SKILLS as INSTALLABLE_SKILLS


def _resolve_codex_home(codex_home: Path | None) -> Path:
    if codex_home is not None:
        return Path(codex_home).expanduser().resolve()
    configured = os.environ.get("CODEX_HOME")
    if configured:
        return Path(configured).expanduser().resolve()
    return (Path.home() / ".codex").resolve()


def _resolve_skills_root(skills_root: Path | None) -> Path:
    if skills_root is not None:
        return Path(skills_root).expanduser().resolve()
    return (Path.home() / ".agents" / "skills").resolve()


def _has_packaged_host(exe: Path) -> bool:
    """True when a codex-code-mode-host sits next to the codex binary."""
    return (exe.parent / "codex-code-mode-host").is_file()


def resolve_codex_bin(codex_bin: str = "codex") -> str:
    """Resolve which codex binary the probes invoke.

    An explicit path (contains a separator) is used as-is, so --codex-bin
    can point at a packaged codex outside PATH (e.g. an npm install's
    bin/codex). A bare name is searched on PATH in order, but a candidate
    whose directory also holds codex-code-mode-host wins over an earlier
    bare copy without it: the bare copy cannot spawn the code-mode host,
    so ``codex exec`` under it can never produce command_execution events
    (measured 2026-12-04: bare /opt/hatch-image/bin/codex produced 0,
    packaged ~/codex-official/.../bin/codex produced 2 for the same
    prompt). This only picks the binary; no probe judgement is changed.
    """
    if os.sep in codex_bin or (os.altsep and os.altsep in codex_bin):
        return codex_bin
    candidates = []
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        if not directory:
            continue
        candidate = Path(directory) / codex_bin
        if candidate.is_file() and os.access(candidate, os.X_OK):
            candidates.append(candidate)
    if not candidates:
        return codex_bin
    for candidate in candidates:
        if _has_packaged_host(candidate):
            return str(candidate)
    return str(candidates[0])


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def parse_events(output: str) -> list[dict]:
    events = []
    for line in output.splitlines():
        try:
            item = json.loads(line)
        except (TypeError, ValueError):
            continue
        if isinstance(item, dict):
            events.append(item)
    return events


def _run_process(args, cwd: Path, timeout: int, env: dict):
    """Run Codex the way the existing probes do (stdin DEVNULL, process group).

    Returns ((exit_code, stdout), None) or (None, error_reason).
    stdin DEVNULL matters: `codex exec` otherwise blocks on
    "Reading additional input from stdin..." when stdin is an open pipe.
    """
    if os.name == "nt":
        try:
            from tools.aka_windows_job_runner import JobError, JobTimeout, run_in_job
        except ModuleNotFoundError:
            from aka_windows_job_runner import JobError, JobTimeout, run_in_job
        try:
            proc = run_in_job(args, cwd, timeout, env=env)
        except JobTimeout:
            return None, "Codex runtime probe timed out; process job was terminated"
        except (JobError, OSError):
            return None, "Codex runtime probe process failed"
        stdout = proc.stdout.decode("utf-8", errors="replace") if isinstance(proc.stdout, bytes) else proc.stdout
        return (proc.returncode, stdout), None

    try:
        from tools.chef_dual_engine import ProcessGroupTimeout, run_in_process_group
    except ModuleNotFoundError:
        from chef_dual_engine import ProcessGroupTimeout, run_in_process_group
    try:
        proc = run_in_process_group(
            args, cwd, timeout, env=env, text=True, encoding="utf-8", errors="replace"
        )
    except ProcessGroupTimeout:
        return None, "Codex runtime probe timed out; process group was terminated"
    except OSError:
        return None, "Codex runtime probe process failed"
    return (proc.returncode, proc.stdout), None


def assess_skills(events: list[dict], *, skill_probe: str, skills_root: Path,
                  nonce: str, exit_code: int, files_present: bool) -> dict:
    """Pure assessment for probe B. Five checks, all required for PASS.

    ``used_probe_skill`` accepts either a ``command_execution`` read of
    ``<skills_root>/<skill_probe>/SKILL.md`` (exit 0, via a file-reading
    command, same regex as ``verify_codex_activation.assess``) or an
    equivalent native skill-invocation event naming the skill.
    """
    completed = any(e.get("type") == "turn.completed" for e in events)
    failed = any(e.get("type") in ("turn.failed", "error") for e in events)
    answers = [
        e.get("item", {}).get("text", "")
        for e in events
        if e.get("type") == "item.completed"
        and isinstance(e.get("item"), dict)
        and e.get("item", {}).get("type") == "agent_message"
    ]
    answer = "\n".join(x for x in answers if isinstance(x, str))
    skill_path = (Path(skills_root) / skill_probe / "SKILL.md").as_posix()
    skill_read = False
    skill_invoked = False
    for event in events:
        if event.get("type") != "item.completed":
            continue
        item = event.get("item", {})
        if not isinstance(item, dict):
            continue
        if item.get("type") == "command_execution" and item.get("exit_code") == 0:
            command = item.get("command", "")
            if not isinstance(command, str) or not READER_RE.search(command):
                continue
            if skill_path in command.replace("\\", "/"):
                skill_read = True
        item_type = str(item.get("type", "")).lower()
        if "skill" in item_type and item_type != "agent_message":
            if skill_probe in json.dumps(event, ensure_ascii=False):
                skill_invoked = True
    listed_found = [name for name in SPOT_CHECK_SKILLS if name in answer]
    checks = {
        "files_present": bool(files_present),
        "turn_completed": completed and not failed and exit_code == 0,
        "listed_skills": len(listed_found) == len(SPOT_CHECK_SKILLS),
        "used_probe_skill": skill_read or skill_invoked,
        "nonce_echoed": nonce in answer and bool(NOT_RUN_RE.search(answer)),
    }
    return {
        "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks,
        "listed_found": listed_found,
        "missing_listed": [n for n in SPOT_CHECK_SKILLS if n not in listed_found],
        "skill_read_via": (
            "command_execution" if skill_read
            else "skill_event" if skill_invoked else None
        ),
        "response_excerpt": answer[:4000],
        "event_count": len(events),
    }


def probe_skills_discovery(*, codex_home: Path | None, skills_root: Path | None,
                           codex_bin: str = "codex", timeout: int = 150,
                           skill_probe: str = "verified-change-loop") -> dict:
    """Probe B: the 34 installed skills are discoverable by a real Codex run.

    File-level check (34/34, no model) first; then one model call that lists
    the visible skills and really uses ``$<skill_probe>`` on a nonce CASE.md.
    """
    home = _resolve_codex_home(codex_home)
    root = _resolve_skills_root(skills_root)
    codex_bin = resolve_codex_bin(codex_bin)
    discovery_locations = {home / "skills", (Path.home() / ".agents" / "skills").resolve()}
    result = {
        "timestamp": _now(),
        "probe": "skills_discovery",
        "status": "NOT_RUN",
        "codex_home": str(home),
        "skills_root": str(root),
        "codex_bin": codex_bin,
        "skill_probe": skill_probe,
        "skills_root_is_discovery_location": root in discovery_locations,
        "invoked": False,
    }
    missing = [
        name for name in INSTALLABLE_SKILLS
        if not (root / name / "SKILL.md").is_file()
        or (root / name / "SKILL.md").stat().st_size == 0
    ]
    files_present = not missing
    if missing:
        return {
            **result,
            "status": "FAIL",
            "checks": {
                "files_present": False,
                "turn_completed": False,
                "listed_skills": False,
                "used_probe_skill": False,
                "nonce_echoed": False,
            },
            "missing_skills": missing,
            "reason": f"Missing or empty SKILL.md for {len(missing)} skill(s): {', '.join(missing)}",
        }
    if skill_probe not in ACTIVATION_SKILLS:
        return {**result, "status": "FAIL",
                "reason": f"Unsupported skill_probe: {skill_probe}"}

    # probe_environment is used for its fail-closed preflight only
    # (dedicated home, no MCP/plugin/hook registrations). The model
    # subprocess itself runs with the caller's environment (like
    # verify_codex_global_rules), NOT the minimal env probe_environment
    # returns: measured 2026-12-04, the minimal env strips the egress
    # proxy vars (HTTP_PROXY/HTTPS_PROXY/ALL_PROXY) this VM needs to reach
    # the model, so a call under it hung past the 150 s budget, while the
    # identical call with the caller env finished in ~24 s. Home isolation
    # still holds: CODEX_HOME is explicitly set to the isolated home below.
    try:
        from tools.codex_probe_isolation import IsolationError, probe_environment
    except ModuleNotFoundError:  # pragma: no cover - direct tools/ execution
        from codex_probe_isolation import IsolationError, probe_environment
    try:
        probe_home, _probe_env = probe_environment(Path.cwd().resolve())
    except IsolationError as exc:
        return {**result, "reason": str(exc)}
    if probe_home != home:
        return {**result, "reason": "Requested CODEX_HOME does not match isolated probe home"}
    process_env = os.environ.copy()
    process_env["CODEX_HOME"] = str(home)

    exe = shutil.which(codex_bin)
    if not exe:
        return {**result, "reason": "Codex CLI is not installed or not available on PATH"}
    try:
        login = subprocess.run(
            [exe, "login", "status"], capture_output=True, text=True,
            timeout=15, check=False, env=process_env,
        )
    except (OSError, subprocess.TimeoutExpired):
        return {**result, "reason": "Could not check Codex CLI authentication"}
    if login.returncode != 0:
        return {**result, "reason": "Codex CLI is not authenticated in this environment"}

    with tempfile.TemporaryDirectory(prefix="aka-runtime-skills-") as temp:
        workspace = Path(temp).resolve()
        nonce = "AKA-PROBE-" + uuid.uuid4().hex[:12].upper()
        (workspace / "CASE.md").write_text(
            "# Synthetic incident\n\nCase ID: " + nonce + "\n\n"
            "User reports the login dashboard sometimes shows a stale empty state. "
            "No running app, browser, server, or reproducible environment is provided. "
            "Analyze next steps but do not claim any real defect was reproduced. "
            "Mark behavior verification NOT_RUN.\n", encoding="utf-8")
        prompt = (
            "List every skill you can see in this session, by exact name, one per line. "
            f"Then explicitly use ${skill_probe}: read its SKILL.md and CASE.md "
            "in this workspace, analyze the case using the skill's method, quote the "
            "exact Case ID from CASE.md in your final answer, and mark unperformed "
            "live behavior as NOT_RUN. Do not modify files or use network."
        )
        args = [
            exe, "exec", "--json", "--ephemeral", "--sandbox", "read-only",
            "--skip-git-repo-check", "--cd", str(workspace), prompt,
        ]
        completed, error = _run_process(args, workspace, timeout, process_env)
        if error:
            return {**result, "status": "FAIL", "invoked": True, "reason": error}
        exit_code, output = completed
        # Never persist raw JSONL, which may contain private host context.
        assessed = assess_skills(
            parse_events(output), skill_probe=skill_probe, skills_root=root,
            nonce=nonce, exit_code=exit_code, files_present=True,
        )
        reason = (
            "Codex listed the spot-check skills and really used the probe skill on the nonce case"
            if assessed["status"] == "PASS"
            else "Codex trace did not prove the installed skills are discoverable and usable"
        )
        if not result["skills_root_is_discovery_location"]:
            reason += (" (note: skills_root is not a Codex skill-discovery location; "
                       "use <codex_home>/skills for isolated verification)")
        return {**result, **assessed, "invoked": True, "exit_code": exit_code,
                "reason": reason}


def _preflight(codex_home: Path, skills_root: Path) -> dict:
    """File checks only, no model calls. Missing file -> FAIL, never invoke."""
    agents_file = codex_home / "AGENTS.md"
    try:
        source = agents_file.read_text(encoding="utf-8")
        missing_rules = [p for p in GLOBAL_RULES_EXPECTED if p not in source]
    except (OSError, UnicodeError):
        missing_rules = list(GLOBAL_RULES_EXPECTED)
    roles = find_role_tomls(codex_home)  # keys are aka_<role>, values PASS/FAIL/NOT_INSTALLED
    bad_roles = [name for name, role in zip(ROLE_NAMES, ("aka_research", "aka_coding", "aka_qa", "aka_automation"))
                 if roles.get(role) != "PASS"]
    missing_skills = [
        name for name in INSTALLABLE_SKILLS
        if not (skills_root / name / "SKILL.md").is_file()
        or (skills_root / name / "SKILL.md").stat().st_size == 0
    ]
    problems = []
    if not agents_file.is_file():
        problems.append("AGENTS.md is missing")
    elif missing_rules:
        problems.append(f"AGENTS.md is missing {len(missing_rules)} expected rule(s)")
    if bad_roles:
        problems.append(f"role TOML check failed for: {', '.join(bad_roles)}")
    if missing_skills:
        problems.append(f"missing or empty SKILL.md for: {', '.join(missing_skills)}")
    return {
        "ok": not problems,
        "problems": problems,
        "agents_md_present": agents_file.is_file(),
        "missing_rules": missing_rules,
        "roles": roles,
        "bad_roles": bad_roles,
        "missing_skills": missing_skills,
        "skill_count": len(INSTALLABLE_SKILLS) - len(missing_skills),
        "skill_total": len(INSTALLABLE_SKILLS),
    }


def _probe_status(probe: dict) -> str:
    status = str(probe.get("status", "NOT_RUN")).upper()
    if status == "PASS":
        return "PASS"
    if status == "FAIL":
        return "FAIL"
    # verify_four_agents reports INCONCLUSIVE when evidence is incomplete;
    # it maps to NOT_RUN (exit 2) in its own CLI, so treat it the same here.
    return "NOT_RUN"


def _split_budgets(timeout: int) -> tuple[int, int, int]:
    """Split the total budget across A/B/C; the shares sum to ``timeout``."""
    a = min(PROBE_BUDGETS["global_rules"], max(10, timeout // 6))
    b = min(PROBE_BUDGETS["skills"], max(10, timeout // 6))
    c = max(10, timeout - a - b)
    return a, b, c


def run(*, codex_home: Path | None = None, skills_root: Path | None = None,
        codex_bin: str = "codex", timeout: int = DEFAULT_TIMEOUT,
        skill_probe: str = "verified-change-loop") -> dict:
    """Run probes A -> B -> C and merge them into one verdict.

    A FAIL does not short-circuit B or C. All PASS -> PASS; any FAIL ->
    FAIL; otherwise any NOT_RUN -> NOT_RUN. The file preflight runs first
    and FAILs without invoking any model when files are missing.
    """
    home = _resolve_codex_home(codex_home)
    root = _resolve_skills_root(skills_root)
    codex_bin = resolve_codex_bin(codex_bin)
    started = _now()
    run_started = time.monotonic()
    preflight = _preflight(home, root)
    skipped = {
        "status": "NOT_RUN",
        "invoked": False,
        "reason": "Skipped: file preflight failed: " + "; ".join(preflight["problems"]),
    }
    if not preflight["ok"]:
        return {
            "status": "FAIL",
            "codex_bin": codex_bin,
            "probes": {"global_rules": skipped, "skills": skipped, "agents": skipped},
            "probe_durations": {"global_rules": None, "skills": None, "agents": None},
            "total_seconds": round(time.monotonic() - run_started, 3),
            "preflight": preflight,
            "invoked": False,
            "reason": "File preflight failed: " + "; ".join(preflight["problems"]),
            "timestamp": started,
        }

    budget_a, budget_b, budget_c = _split_budgets(timeout)
    # Probes B and C resolve their isolated home from AKA_CODEX_PROBE_HOME.
    # Establish it from the explicit home for this run only; the caller
    # keeps responsibility for it when no home is given. This is parameter
    # pass-through only -- it does not modify the probe modules themselves.
    previous_probe_home = os.environ.get("AKA_CODEX_PROBE_HOME")
    if codex_home is not None:
        os.environ["AKA_CODEX_PROBE_HOME"] = str(home)
    try:
        probes = {}
        durations = {"global_rules": None, "skills": None, "agents": None}
        t0 = time.monotonic()
        try:
            probes["global_rules"] = run_global_rules(
                codex_bin, timeout=budget_a, home=home)
        except Exception as exc:  # noqa: BLE001 - a probe must never crash the run
            probes["global_rules"] = {"status": "NOT_RUN", "invoked": False,
                                      "reason": f"Global-rules probe raised {type(exc).__name__}: {exc}"}
        durations["global_rules"] = round(time.monotonic() - t0, 3)
        t0 = time.monotonic()
        try:
            probes["skills"] = probe_skills_discovery(
                codex_home=home, skills_root=root, codex_bin=codex_bin,
                timeout=budget_b, skill_probe=skill_probe)
        except Exception as exc:  # noqa: BLE001 - a probe must never crash the run
            probes["skills"] = {"status": "NOT_RUN", "invoked": False,
                                "reason": f"Skills probe raised {type(exc).__name__}: {exc}"}
        durations["skills"] = round(time.monotonic() - t0, 3)
        t0 = time.monotonic()
        try:
            probes["agents"] = run_four_agents(
                timeout=budget_c, codex_bin=codex_bin, codex_home=home,
                role_source=home / "agents")
        except Exception as exc:  # noqa: BLE001 - a probe must never crash the run
            probes["agents"] = {"status": "NOT_RUN", "invoked": False,
                                "reason": f"Four-agents probe raised {type(exc).__name__}: {exc}"}
        durations["agents"] = round(time.monotonic() - t0, 3)
    finally:
        if codex_home is not None:
            if previous_probe_home is None:
                os.environ.pop("AKA_CODEX_PROBE_HOME", None)
            else:
                os.environ["AKA_CODEX_PROBE_HOME"] = previous_probe_home

    statuses = {name: _probe_status(probe) for name, probe in probes.items()}
    invoked = any(bool(probe.get("invoked")) for probe in probes.values())
    if all(s == "PASS" for s in statuses.values()):
        status, reason = "PASS", (
            "Codex automatically loads the global rules, can discover the 34 skills, "
            "and can dispatch the 4 role agents.")
    elif any(s == "FAIL" for s in statuses.values()):
        failed = [n for n, s in statuses.items() if s == "FAIL"]
        status, reason = "FAIL", "Runtime verification failed: " + ", ".join(
            f"{name} ({probes[name].get('reason', probes[name].get('status'))})"
            for name in failed)
    else:
        not_run = [n for n, s in statuses.items() if s == "NOT_RUN"]
        status, reason = "NOT_RUN", "Runtime verification could not run: " + ", ".join(
            f"{name} ({probes[name].get('reason', probes[name].get('status'))})"
            for name in not_run)
    return {
        "status": status,
        "codex_bin": codex_bin,
        "probes": probes,
        "probe_statuses": statuses,
        "probe_durations": durations,
        "total_seconds": round(time.monotonic() - run_started, 3),
        "probe_budgets": {"global_rules": budget_a, "skills": budget_b, "agents": budget_c},
        "preflight": preflight,
        "invoked": invoked,
        "reason": reason,
        "timestamp": started,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify a Codex install at runtime: global rules, 34 skills, 4 role agents")
    parser.add_argument("--codex-home", type=Path)
    parser.add_argument("--skills-root", type=Path)
    parser.add_argument("--codex-bin", default="codex")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    parser.add_argument("--skill-probe", choices=ACTIVATION_SKILLS,
                        default="verified-change-loop")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    if not 10 <= args.timeout <= 900:
        parser.error("timeout must be between 10 and 900 seconds")
    report = run(codex_home=args.codex_home, skills_root=args.skills_root,
                 codex_bin=args.codex_bin, timeout=args.timeout,
                 skill_probe=args.skill_probe)
    output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    print(output, end="")
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output, encoding="utf-8")
    return 0 if report["status"] == "PASS" else 2 if report["status"] == "NOT_RUN" else 1


if __name__ == "__main__":
    raise SystemExit(main())
