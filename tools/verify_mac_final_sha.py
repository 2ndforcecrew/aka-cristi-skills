"""Mac final-SHA install/upgrade + minimal natural-trigger smoke
(Issue #100, plan section 9).

Three steps, in order, each gating the next (one failure stops the
chain):

1. Install / upgrade the final SHA with the canonical installer
   entry (U-5 resolution, see below), then verify 34 skills + 4 roles.
2. Preflight: ``four_role_preflight.run()`` must be READY.
3. Minimal natural-trigger smoke: ``verify_natural_trigger`` with a
   180s timeout. PASS needs turn.completed + exit 0 + SKILL.md read
   proven by trace; spawn proof is RECORDED, not gated (a smoke
   with zero delegations still passes, flagged
   ``spawn_not_required_for_smoke``).

U-5 resolution: the canonical entry is
``tools/quick_install.py`` (``execute(apply=True)`` / ``python -m
tools.quick_install --apply``) run from the candidate worktree --
it installs the 34 skills + 4 roles + global rules from the checkout
at the final SHA and verifies FILES_VERIFIED. ``managed_update``
is NOT the entry here: it upgrades from a verified published
release archive (archive + commit + digest), which does not exist
for an unmerged candidate branch. Install source is therefore the
worktree checkout at the recorded repo SHA. The install target is
the probe home (``AKA_CODEX_PROBE_HOME``), never the operator's live
``~/.codex`` -- consistent with the Windows evidence, which also
installed into isolated temp homes.

Platform guard: non-macOS returns NOT_RUN immediately.
"""
import sys
from pathlib import Path

# Script-form bootstrap (F2): when run as ``python3 tools/<tool>.py``
# the repo root is not on sys.path, so ``tools.*`` imports (and the
# top-level ``aka_skills`` package) fail with ModuleNotFoundError --
# the import chain here reaches four_role_preflight ->
# codex_subagents -> tools.fs_safety, which has no script-form
# fallback. Insert the repo root first; harmless under
# ``python -m tools.<tool>`` or package import, where the root is
# already on the path. (No other repo tool had a reusable bootstrap
# to copy: the only sys.path.insert uses are runpy shims in
# installer_launcher / installer_update.)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
import json
import os
import shutil
import subprocess
import tempfile
import uuid
from datetime import datetime, timezone

try:
    from tools.four_role_preflight import run as preflight_run
    from tools.verify_four_agents import decode_output
except ModuleNotFoundError:  # Direct script execution outside the package.
    from four_role_preflight import run as preflight_run
    from verify_four_agents import decode_output

REPO_ROOT = Path(__file__).resolve().parents[1]
INSTALL_ENTRY = "tools/quick_install.py::execute(apply=True)"
SMOKE_TIMEOUT = 180


def default_output_path(sha):
    """docs/four-role-e2e/mac-final-sha-smoke-<sha>-<uuid>.json"""
    return (REPO_ROOT / "docs" / "four-role-e2e" /
            ("mac-final-sha-smoke-%s-%s.json" % (sha, uuid.uuid4().hex[:8])))


def _repo_sha():
    try:
        return subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
            text=True, stdin=subprocess.DEVNULL, timeout=30).strip()
    except (OSError, subprocess.SubprocessError):
        return "UNKNOWN"


def _tail(text, lines=5):
    rows = decode_output(text).splitlines()
    return rows[-lines:] if rows else []


def _run_installer(checkout, codex_home, skills_root, *, timeout=600):
    """Run the installer CLI once from *checkout*; return its record.

    Separated for testability (tests patch this instead of running a
    real install). The command is ``python -B -m tools.quick_install
    --apply --codex-home <home> --skills-root <skills>`` with
    ``cwd=<checkout>`` so the installed files come from that checkout.
    """
    cmd = [sys.executable, "-B", "-m", "tools.quick_install", "--apply",
           "--codex-home", str(codex_home),
           "--skills-root", str(skills_root)]
    try:
        proc = subprocess.run(cmd, cwd=str(checkout), capture_output=True,
                              timeout=timeout, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"returncode": None, "stdout": "", "stderr": str(exc),
                "parsed": None, "error": type(exc).__name__}
    try:
        parsed = json.loads(decode_output(proc.stdout))
    except ValueError:
        parsed = None
    return {"returncode": proc.returncode,
            "stdout": decode_output(proc.stdout),
            "stderr": decode_output(proc.stderr),
            "parsed": parsed, "error": None}


def _installer_ok(record, *, expect_skill_count=None):
    """True when an installer record shows a verified install."""
    parsed = record.get("parsed")
    if record.get("returncode") != 0 or not isinstance(parsed, dict):
        return False
    if parsed.get("status") != "FILES_VERIFIED":
        return False
    skills = parsed.get("skills", {})
    roles = parsed.get("roles", {})
    if expect_skill_count is not None and len(skills) != expect_skill_count:
        return False
    if not skills or set(skills.values()) != {"PASS"}:
        return False
    if len(roles) != 4 or set(roles.values()) != {"PASS"}:
        return False
    return True


def assess_smoke(natural):
    """Judge the smoke step from a natural-trigger verdict (pure).

    PASS needs turn completed + exit 0 + SKILL.md read proven.
    Spawn proof is only recorded: zero delegations still passes and
    is flagged ``spawn_not_required_for_smoke``. A natural-trigger
    FAIL caused only by zero delegations is therefore a smoke PASS;
    a FAIL caused by an unread SKILL.md stays a FAIL; a timeout
    (turn not completed) stays INCONCLUSIVE.
    """
    delegated = list(natural.get("delegated_roles") or [])
    base = {"skill_read": bool(natural.get("skill_read")),
            "skill_read_source": natural.get("skill_read_source"),
            "delegated_roles": delegated,
            "spawn_not_required_for_smoke": not delegated,
            "blocking_stage": natural.get("blocking_stage"),
            "natural_trigger_status": natural.get("status"),
            "exit_code": natural.get("exit_code")}
    status = natural.get("status")
    if status == "NOT_RUN":
        return {**base, "status": "NOT_RUN",
                "reason": natural.get("reason", "natural trigger did not run")}
    if not natural.get("agent_completion_observed"):
        return {**base, "status": "INCONCLUSIVE",
                "reason": ("Smoke turn did not complete (blocking stage: "
                           "%s)" % natural.get("blocking_stage"))}
    exit_code = natural.get("exit_code")
    if exit_code is None:
        return {**base, "status": "INCONCLUSIVE",
                "reason": "Smoke exit code unknown"}
    if exit_code != 0:
        return {**base, "status": "FAIL",
                "reason": "Smoke Codex CLI exited unsuccessfully"}
    if not natural.get("skill_read"):
        return {**base, "status": "FAIL",
                "reason": "Smoke SKILL.md was not read"}
    return {**base, "status": "PASS",
            "reason": ("Smoke passed: turn completed, SKILL.md read "
                       "proven%s" % (
                           "; delegated to %s" % ", ".join(delegated)
                           if delegated else
                           "; no delegation (not required for smoke)"))}


def run(*, codex_bin="codex", codex_home=None, role_source=None,
        previous_checkout=None, timeout=SMOKE_TIMEOUT, out=None,
        events_file=None):
    """Run install -> preflight -> smoke; return the verdict dict."""
    started_at = datetime.now(timezone.utc).isoformat()
    verdict = {"tool": "verify_mac_final_sha",
               "checked_at": started_at,
               "status": "NOT_RUN",
               "repo_sha": _repo_sha(),
               "install_entry": INSTALL_ENTRY,
               "install_source": "worktree checkout at repo SHA "
                                 "(managed_update needs a published "
                                 "release archive; not applicable here)",
               "events_file": (str(events_file) if events_file else None)}
    if sys.platform != "darwin":
        verdict["reason"] = "NOT_MACOS: Mac smoke requires macOS"
        return _finish(verdict, started_at, out)
    try:
        from tools.codex_probe_isolation import IsolationError, probe_environment
    except ModuleNotFoundError:
        from codex_probe_isolation import IsolationError, probe_environment
    try:
        base, probe_env = probe_environment(REPO_ROOT)
    except IsolationError as exc:
        verdict["reason"] = str(exc)
        return _finish(verdict, started_at, out)
    if codex_home is not None and Path(codex_home).expanduser().resolve() != base:
        verdict["reason"] = ("Requested CODEX_HOME does not match "
                             "isolated probe home")
        return _finish(verdict, started_at, out)
    exe = shutil.which(codex_bin)
    if not exe:
        verdict["reason"] = "Codex CLI missing on this machine"
        return _finish(verdict, started_at, out)
    try:
        proc = subprocess.run([exe, "--version"], capture_output=True,
                              timeout=10, check=False, env=probe_env,
                              stdin=subprocess.DEVNULL)
        verdict["codex_cli_version"] = (
            decode_output(proc.stdout).strip()
            if proc.returncode == 0 else "UNKNOWN")
    except (OSError, subprocess.TimeoutExpired):
        verdict["codex_cli_version"] = "UNKNOWN"

    # Step 1: install / upgrade the final SHA into the probe home.
    skills_root = base / "skills"
    verdict["install_target"] = {"codex_home": str(base),
                                 "skills_root": str(skills_root)}
    steps = []
    if previous_checkout is not None:
        previous_checkout = Path(previous_checkout).expanduser().resolve()
        if not (previous_checkout / "tools" / "quick_install.py").is_file():
            verdict["status"] = "NOT_RUN"
            verdict["reason"] = ("previous checkout has no "
                                 "tools/quick_install.py: %s"
                                 % previous_checkout)
            return _finish(verdict, started_at, out)
        record = _run_installer(previous_checkout, base, skills_root)
        steps.append({"step": "install_previous", "checkout": str(previous_checkout),
                      "returncode": record["returncode"],
                      "status": (record.get("parsed") or {}).get("status"),
                      "stderr_tail": _tail(record.get("stderr", "")),
                      "error": record.get("error")})
        if not _installer_ok(record):
            verdict["status"] = "FAIL"
            verdict["reason"] = ("Previous-version install failed "
                                 "(exit %s)" % record["returncode"])
            verdict["install_steps"] = steps
            verdict["install_mode"] = "upgrade"
            return _finish(verdict, started_at, out)
        verdict["install_mode"] = "upgrade"
    else:
        verdict["install_mode"] = "fresh"
    record = _run_installer(REPO_ROOT, base, skills_root)
    steps.append({"step": "install_final_sha", "checkout": str(REPO_ROOT),
                  "returncode": record["returncode"],
                  "status": (record.get("parsed") or {}).get("status"),
                  "stderr_tail": _tail(record.get("stderr", "")),
                  "error": record.get("error")})
    verdict["install_steps"] = steps
    if not _installer_ok(record, expect_skill_count=34):
        verdict["status"] = "FAIL"
        verdict["reason"] = ("Final-SHA install failed or did not verify "
                             "34 skills + 4 roles (exit %s)"
                             % record["returncode"])
        return _finish(verdict, started_at, out)

    # Step 2: preflight must be READY; otherwise NOT_RUN (plan 9.5).
    try:
        preflight = preflight_run(codex_home=base, role_source=role_source,
                                  codex_bin=codex_bin)
    except Exception as exc:  # ToolError etc.: fail closed as NOT_RUN.
        verdict["status"] = "NOT_RUN"
        verdict["reason"] = "Preflight could not run: %s" % type(exc).__name__
        verdict["preflight"] = {"status": "ERROR"}
        return _finish(verdict, started_at, out)
    verdict["preflight"] = {"status": preflight.get("status"),
                            "failed_checks": preflight.get("failed_checks", [])}
    if preflight.get("status") != "READY":
        verdict["status"] = "NOT_RUN"
        verdict["reason"] = ("Preflight not READY: %s"
                             % ", ".join(preflight.get("failed_checks", [])))
        return _finish(verdict, started_at, out)

    # Step 3: minimal natural-trigger smoke (180s).
    try:
        from tools.verify_natural_trigger import run as natural_run
    except ModuleNotFoundError:
        try:
            from verify_natural_trigger import run as natural_run
        except ModuleNotFoundError:
            verdict["status"] = "NOT_RUN"
            verdict["reason"] = ("NATURAL_TRIGGER_MODULE_MISSING: "
                                 "tools/verify_natural_trigger.py not found")
            return _finish(verdict, started_at, out)
    events_path = (Path(events_file) if events_file is not None
                   else Path(tempfile.gettempdir()) / (
                       "aka-chef-mac-smoke-%s.events.jsonl"
                       % uuid.uuid4().hex[:12]))
    natural = natural_run(timeout=timeout, codex_bin=codex_bin,
                          codex_home=base, role_source=role_source,
                          events_file=events_path)
    verdict["events_file"] = str(events_path)
    smoke = assess_smoke(natural)
    verdict["smoke"] = smoke
    verdict["status"] = smoke["status"]
    verdict["reason"] = smoke["reason"]
    return _finish(verdict, started_at, out)


def _finish(verdict, started_at, out):
    verdict["started_at"] = started_at
    verdict["ended_at"] = datetime.now(timezone.utc).isoformat()
    if out is not None:
        out = Path(out)
        try:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(verdict, indent=2,
                                      ensure_ascii=False) + "\n",
                           encoding="utf-8")
            verdict["verdict_file"] = str(out)
        except OSError as exc:
            print("warning: verdict file could not be written: %s: %s"
                  % (out, exc), file=sys.stderr)
    return verdict


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Mac final-SHA smoke: install/upgrade the final SHA, "
                    "preflight, then a minimal natural-trigger smoke "
                    "(180s; spawn not required).")
    parser.add_argument("--codex-bin", default="codex")
    parser.add_argument("--codex-home", type=Path)
    parser.add_argument("--role-source", type=Path)
    parser.add_argument("--previous-checkout", type=Path,
                        help="checkout of the previously installed version; "
                             "when given, install it first, then upgrade "
                             "to the final SHA")
    parser.add_argument("--timeout", type=int, default=SMOKE_TIMEOUT)
    parser.add_argument("--out", type=Path,
                        help="verdict file, or a directory (then the name "
                             "is generated); default: docs/four-role-e2e/"
                             "mac-final-sha-smoke-<sha>-<uuid>.json")
    args = parser.parse_args(argv)
    if not 30 <= args.timeout <= 1800:
        parser.error("--timeout outside allowed 30..1800 seconds")
    if args.out is None:
        out = default_output_path(_repo_sha())
        events_path = out.parent / (out.stem + "-" + uuid.uuid4().hex[:8]
                                    + ".events.jsonl")
    elif args.out.is_dir():
        out = args.out / default_output_path(_repo_sha()).name
        events_path = out.parent / (out.stem + "-" + uuid.uuid4().hex[:8]
                                    + ".events.jsonl")
    else:
        out = args.out
        events_path = out.parent / (out.stem + "-" + uuid.uuid4().hex[:8]
                                    + ".events.jsonl")
    result = run(codex_bin=args.codex_bin, codex_home=args.codex_home,
                 role_source=args.role_source,
                 previous_checkout=args.previous_checkout,
                 timeout=args.timeout, out=out, events_file=events_path)
    print(json.dumps(result, indent=2, ensure_ascii=False) + "\n", end="")
    if result["status"] == "PASS":
        return 0
    if result["status"] in ("NOT_RUN", "INCONCLUSIVE"):
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
