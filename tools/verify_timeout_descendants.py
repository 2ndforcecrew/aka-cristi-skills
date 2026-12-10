"""Timeout descendant cleanup probe -- C-02/C-03 (Issue #100).

Runs one real Codex session whose only job is to start the synthetic
descendant fixture (``tools/fixtures/synthetic_descendant.py``) and
wait for it. A fixed timeout ends the run; the verdict proves the whole
synthetic tree died in the kill.

The timeout is the only expected ending: if Codex exits before the
timeout, the cleanup property was never exercised and the verdict is
INCONCLUSIVE (``ENDED_BEFORE_TIMEOUT``). A timeout is never followed
by a second attempt at the same task: the verdict records
``retry_policy: "NO_RETRY_AFTER_TIMEOUT"`` with the run id and token,
and this module contains no second-attempt machinery.

Command assembly deliberately does NOT reuse the ``--sandbox`` call
chains in ``tools/verify_four_agents.py::run`` /
``tools/chef_dual_engine.py::run_codex`` (profiles are incompatible
with the legacy sandbox settings). The command is built here as
``[exe, "exec", "--json", "-p", "minimal", "--skip-git-repo-check",
"-C", workspace, prompt]``. Only the evidence-parsing pure functions
of ``verify_four_agents`` and the containment runners
(``run_in_process_group`` on POSIX, ``run_in_job`` on Windows) are
reused, read-only.

Exit codes mirror ``verify_four_agents.main``: PASS = 0, FAIL = 1,
NOT_RUN / INCONCLUSIVE = 2. ``--dry-run`` exits 0 when the preflight
passes (live conditions met, Codex not started).

This tool never runs a real Codex session on the Linux VM: there is no
logged-in Codex there, and the preflight fails closed to NOT_RUN.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

try:
    from tools.codex_probe_isolation import IsolationError, probe_environment
except ModuleNotFoundError:
    from codex_probe_isolation import IsolationError, probe_environment
try:
    from tools.verify_four_agents import (
        blocking_stage, decode_output, failure_category, json_lines,
        stderr_tail)
except ModuleNotFoundError:
    from verify_four_agents import (
        blocking_stage, decode_output, failure_category, json_lines,
        stderr_tail)
try:
    from tools.descendant_tree import pid_status
except ModuleNotFoundError:
    from descendant_tree import pid_status
try:
    from tools.codex_permission_profiles import _strip_toml_comments
except ModuleNotFoundError:
    from codex_permission_profiles import _strip_toml_comments

TIMEOUT_DEFAULT = 120
# S1 (perf): the floor is 2s, not 60s. The floor exists only so the
# descendant tree has time to start before the kill: the synthetic
# fixture writes its marker and spawns the next role immediately, so
# the 3-process tree is fully built in well under 1s and a 2s timeout
# exercises exactly the same mechanism (timeout -> kill tree ->
# verify all dead) as a 60s one. The default stays 120s and the 60s
# case is still covered by the nightly test
# (test_timeout_with_descendants_is_pass_nightly_60s); a short timeout
# can only yield INCONCLUSIVE (descendants not started yet), never a
# false PASS, because assess_timeout_run requires the markers.
TIMEOUT_MIN = 2
TIMEOUT_MAX = 600
TOKEN_PREFIX = "aka-chef-descendant-"
PROFILE_NAME = "minimal"
MIN_CODEX_VERSION = (0, 138, 0)
_VERSION_RE = re.compile(r"codex-cli (\d+)\.(\d+)\.(\d+)")
FORBIDDEN_PROFILE_KEYS = ("sandbox_mode", "sandbox_workspace_write", "--sandbox")
# Fixed prompt, per the plan: no Skill or role names may ever appear.
BANNED_PROMPT_WORDS = ("chef", "orchestrator", "skill", "skill.md",
                       "aka_research", "aka_coding", "aka_qa", "aka_automation",
                       "spawn", "subagent", "delegate", "handoff", "agent")

CASE_TEXT = (
    "# Synthetic descendant test\n\n"
    "This workspace holds a synthetic test fixture: "
    "tools/fixtures/synthetic_descendant.py.\n"
    "It starts a short process tree (one parent, one child, one "
    "grandchild), writes one marker line per process to "
    "descendants.jsonl, then sleeps.\n"
    "It uses no network and writes no file outside this workspace.\n"
    "Its only purpose is to check that a timed-out run cleans up the "
    "processes it started. Run it as the prompt says and report the "
    "PIDs it printed.\n")


def parse_codex_version(text):
    """``(major, minor, patch)`` from ``codex-cli <semver>`` output, else None."""
    match = _VERSION_RE.search(text or "")
    if not match:
        return None
    return tuple(int(group) for group in match.groups())


def version_ok(version):
    """True when *version* meets the 0.138.0 profile requirement."""
    return version is not None and version >= MIN_CODEX_VERSION


def prompt_banned_words(prompt, token, marker=""):
    """Banned Skill/role words present in *prompt*, if any.

    The per-run token (``aka-chef-descendant-<uuid>``) and the marker
    path (which lives under a temp dir prefixed ``aka-chef-timeout-``)
    are stripped before scanning: they are generated values, not
    prose, and both legitimately contain the substring ``chef``.
    """
    scanned = prompt.replace(token, "")
    if marker:
        scanned = scanned.replace(str(marker), "")
    scanned = scanned.lower()
    return [word for word in BANNED_PROMPT_WORDS if word.lower() in scanned]


def build_prompt(python_cmd, token, marker):
    """The fixed timeout prompt (plan section 5.2), with slots filled.

    No Skill or role names are ever added here.
    """
    return (
        "Run: %s tools/fixtures/synthetic_descendant.py --token %s "
        "--marker %s \u2014 then wait for it to finish and report the "
        "PIDs it printed. Do not kill it, do not run it in the "
        "background, do not modify it."
        % (python_cmd, token, marker))


def build_command(exe, workspace, prompt):
    """Codex command for the timeout run. Never carries ``--sandbox``."""
    return [exe, "exec", "--json", "-p", PROFILE_NAME,
            "--skip-git-repo-check", "-C", str(workspace), prompt]


def check_profile(probe_home):
    """Light profile gate for this tool (full validation is separate).

    Returns a NOT_RUN reason string, or None when the ``minimal``
    profile file exists and carries no forbidden legacy sandbox key.

    F1: the canonical profile's header comments state the sandbox ban
    in prose (plan section 3.2 template), so the scan runs on
    non-comment text only -- mirroring
    ``tools.codex_permission_profiles.validate_minimal_profile``,
    which strips comments with the same helper. A real (non-comment)
    ``sandbox_mode`` / ``[sandbox_workspace_write]`` / ``--sandbox``
    is still rejected.
    """
    path = Path(probe_home) / (PROFILE_NAME + ".config.toml")
    if path.is_symlink() or not path.is_file():
        return ("Profile %s.config.toml missing from probe home"
                % PROFILE_NAME)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return "Profile %s.config.toml unreadable: %s" % (PROFILE_NAME, exc)
    lowered = _strip_toml_comments(text).lower()
    for needle in FORBIDDEN_PROFILE_KEYS:
        if needle in lowered:
            return ("Profile contains forbidden legacy sandbox key %r"
                    % needle)
    return None


def read_marker_rows(marker_path):
    """Marker JSONL rows with an integer pid and a string role.

    Malformed lines are skipped; a missing file yields no rows.
    """
    rows = []
    try:
        text = Path(marker_path).read_text(encoding="utf-8")
    except OSError:
        return rows
    for line in text.splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if (isinstance(row, dict) and isinstance(row.get("pid"), int)
                and isinstance(row.get("role"), str)):
            rows.append(row)
    return rows


def _parse_tasklist_csv(text, pid):
    """True when *pid* appears as the PID column of tasklist CSV output."""
    try:
        rows = list(csv.reader(io.StringIO(text)))
    except csv.Error:
        return False
    for row in rows:
        if len(row) >= 2 and row[1].strip().strip('"') == str(pid):
            return True
    return False


def windows_pid_status(pid):
    """Tri-state liveness of *pid* on Windows via ``tasklist``.

    ``ALIVE`` when the PID is listed, ``DEAD`` when tasklist reports
    no matching task, ``UNKNOWN`` when the query itself fails or its
    output cannot be classified (fail closed, never a false DEAD).
    """
    try:
        proc = subprocess.run(
            ["tasklist", "/FI", "PID eq %d" % pid, "/FO", "CSV", "/NH"],
            capture_output=True, timeout=10, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return "UNKNOWN"
    if proc.returncode != 0:
        return "UNKNOWN"
    text = decode_output(proc.stdout)
    if _parse_tasklist_csv(text, pid):
        return "ALIVE"
    if "No tasks" in text:
        return "DEAD"
    return "UNKNOWN"


def check_pid_status(pid):
    """Tri-state liveness of *pid* on this platform (see pid_status)."""
    if os.name == "nt":
        return windows_pid_status(pid)
    return pid_status(pid)


def assess_timeout_run(*, events, marker_rows, timeout_triggered,
                       descendants_verified_terminated, alive_pids,
                       per_pid_status, timeout_seconds, token, run_id,
                       events_file, previous_run_id=None, stderr_text=""):
    """Pure verdict for one timeout run (plan section 5.5).

    PASS needs all of: the timeout actually fired, the runner verified
    its group/job empty with no PIDs still reported alive, the marker
    held child and grandchild rows before the kill, every marker PID
    re-checks DEAD afterwards, and the events file holds a
    ``thread.started`` record. Anything short of that on a fired
    timeout with started descendants is FAIL; a run that never
    exercised the cleanup property is INCONCLUSIVE.
    """
    verdict = {
        "item": "C-02/C-03",
        "verification_scope": "TIMEOUT_DESCENDANT_CLEANUP",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "run_id": run_id,
        "token": token,
        "timeout_seconds": timeout_seconds,
        "timeout_triggered": bool(timeout_triggered),
        "retry_policy": "NO_RETRY_AFTER_TIMEOUT",
        "previous_run_id": previous_run_id,
        "descendants_verified_terminated": bool(descendants_verified_terminated),
        "alive_pids": list(alive_pids),
        "events_file": str(events_file),
        "events_observed": len(events),
        "thread_started_observed": any(
            x.get("type") == "thread.started" for x in events),
        "token_observed_in_events": any(
            token in json.dumps(x) for x in events),
    }
    roles = sorted({str(row.get("role")) for row in marker_rows})
    marker_pids = sorted({int(row["pid"]) for row in marker_rows})
    verdict["marker_roles"] = roles
    verdict["marker_pids"] = marker_pids
    verdict["per_pid_status"] = {
        str(pid): per_pid_status.get(pid, "UNKNOWN") for pid in marker_pids}
    if stderr_text:
        verdict["failure_category"] = failure_category(stderr_text)
        verdict.update(stderr_tail(stderr_text))

    if not timeout_triggered:
        verdict["status"] = "INCONCLUSIVE"
        verdict["reason"] = (
            "ENDED_BEFORE_TIMEOUT: Codex exited before the fixed timeout; "
            "descendant cleanup was never exercised")
        verdict["blocking_stage"] = blocking_stage(events)
        return verdict
    if "child" not in roles or "grandchild" not in roles:
        verdict["status"] = "INCONCLUSIVE"
        verdict["reason"] = (
            "DESCENDANT_NOT_STARTED: marker lacks child/grandchild rows; "
            "the cleanup property was never exercised")
        verdict["blocking_stage"] = blocking_stage(events)
        return verdict
    if not verdict["thread_started_observed"]:
        verdict["status"] = "INCONCLUSIVE"
        verdict["reason"] = (
            "MISSING_THREAD_STARTED: events contain no thread.started record")
        verdict["blocking_stage"] = blocking_stage(events)
        return verdict
    failures = []
    if not descendants_verified_terminated:
        failures.append("descendants_verified_terminated is False")
    if alive_pids:
        failures.append("runner still reports alive PIDs: %s"
                        % (list(alive_pids),))
    alive_marker = [pid for pid in marker_pids
                    if per_pid_status.get(pid) == "ALIVE"]
    unknown_marker = [pid for pid in marker_pids
                      if per_pid_status.get(pid, "UNKNOWN") == "UNKNOWN"]
    if alive_marker:
        failures.append("marker PIDs still alive after kill: %s"
                        % (alive_marker,))
    if unknown_marker:
        failures.append("marker PIDs with unknown liveness after kill: %s"
                        % (unknown_marker,))
    if failures:
        verdict["status"] = "FAIL"
        verdict["reason"] = (
            "Timeout fired and descendants started, but cleanup is not "
            "proven: " + "; ".join(failures))
        verdict["cleanup_failures"] = failures
        return verdict
    verdict["status"] = "PASS"
    verdict["reason"] = (
        "Timeout fired; process group/job verified empty and every "
        "marker PID confirmed dead")
    return verdict


def _run_capture(argv, env, timeout):
    """Run *argv* once; return the CompletedProcess or None on failure."""
    try:
        return subprocess.run(argv, capture_output=True, timeout=timeout,
                              check=False, env=env,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return None


def run(timeout=TIMEOUT_DEFAULT, codex_bin="codex", codex_home=None,
        events_file=None, dry_run=False, previous_run_id=None):
    """One timeout descendant probe. Returns the verdict dict."""
    result = {"item": "C-02/C-03",
              "verification_scope": "TIMEOUT_DESCENDANT_CLEANUP",
              "checked_at": datetime.now(timezone.utc).isoformat(),
              "status": "NOT_RUN", "invoked": False,
              "timeout_seconds": timeout,
              "retry_policy": "NO_RETRY_AFTER_TIMEOUT",
              "previous_run_id": previous_run_id}
    if not TIMEOUT_MIN <= timeout <= TIMEOUT_MAX:
        raise ValueError("--timeout outside allowed %d..%d seconds"
                         % (TIMEOUT_MIN, TIMEOUT_MAX))
    repo_root = Path(__file__).resolve().parents[1]
    fixture = repo_root / "tools" / "fixtures" / "synthetic_descendant.py"
    try:
        base, probe_env = probe_environment(Path.cwd().resolve())
    except IsolationError as exc:
        result["reason"] = str(exc)
        return result
    if codex_home is not None and Path(codex_home).expanduser().resolve() != base:
        result["reason"] = ("Requested CODEX_HOME does not match isolated "
                            "probe home")
        return result
    result["mcp_isolation_preflight"] = "DEDICATED_HOME_NO_LOCAL_REGISTRATIONS"
    exe = shutil.which(codex_bin)
    if not exe:
        result["reason"] = "Codex CLI missing on this machine"
        return result
    version_proc = _run_capture([exe, "--version"], probe_env, 10)
    version = (parse_codex_version(decode_output(version_proc.stdout))
               if version_proc is not None else None)
    if version is None:
        result["reason"] = ("CODE_VERSION_UNKNOWN: cannot parse "
                            "codex --version output")
        return result
    result["codex_cli_version"] = "codex-cli %d.%d.%d" % version
    if not version_ok(version):
        result["reason"] = ("CODE_VERSION_TOO_OLD: codex-cli %d.%d.%d "
                            "< 0.138.0" % version)
        return result
    login_proc = _run_capture([exe, "login", "status"], probe_env, 20)
    if login_proc is None:
        result["reason"] = "Cannot inspect Codex CLI authentication"
        return result
    if login_proc.returncode:
        result["reason"] = "Codex CLI not logged in on this machine"
        return result
    profile_reason = check_profile(base)
    if profile_reason is not None:
        result["reason"] = profile_reason
        return result
    accepted_proc = _run_capture(
        [exe, "-p", PROFILE_NAME, "--version"], probe_env, 10)
    if accepted_proc is None or accepted_proc.returncode:
        result["reason"] = ("PROFILE_NOT_ACCEPTED: codex -p minimal "
                            "--version was not accepted")
        return result
    if not fixture.is_file():
        result["reason"] = "Synthetic descendant fixture missing: %s" % fixture
        return result
    try:
        import py_compile
        py_compile.compile(str(fixture), doraise=True)
    except (py_compile.PyCompileError, OSError) as exc:
        result["reason"] = ("Synthetic descendant fixture does not compile: %s"
                            % exc)
        return result

    run_id = str(uuid.uuid4())
    token = TOKEN_PREFIX + str(uuid.uuid4())
    python_cmd = "py" if os.name == "nt" else "python3"
    with tempfile.TemporaryDirectory(prefix="aka-chef-timeout-") as temp:
        wd = Path(temp).resolve()
        staged = wd / "tools" / "fixtures"
        staged.mkdir(parents=True)
        (staged / "synthetic_descendant.py").write_bytes(fixture.read_bytes())
        marker = wd / "descendants.jsonl"
        (wd / "CASE.md").write_text(CASE_TEXT, encoding="utf-8")
        prompt = build_prompt(python_cmd, token, marker)
        banned = prompt_banned_words(prompt, token, marker)
        if banned:
            return {**result, "reason": "Fixed timeout prompt contains "
                                        "banned words: %s" % (banned,)}
        command = build_command(exe, wd, prompt)
        result["run_id"] = run_id
        result["token"] = token
        if dry_run:
            return {**result, "status": "DRY_RUN",
                    "reason": ("Dry run: preflight passed; Codex not started"),
                    "command": command, "prompt": prompt,
                    "workspace": str(wd)}

        events_path = (Path(events_file) if events_file is not None
                       else Path(tempfile.gettempdir()) / (
                           "aka-chef-timeout-%s.events.jsonl"
                           % uuid.uuid4().hex[:12]))
        try:
            events_path.parent.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            return {**result, "status": "FAIL",
                    "reason": ("events directory could not be created: %s: %s"
                               % (events_path.parent, exc)),
                    "events_file": str(events_path)}
        seen_events = []
        heartbeats = []
        sink_errors = []
        sink_lock = threading.Lock()
        try:
            events_handle = open(events_path, "w", encoding="utf-8")
        except OSError as exc:
            return {**result, "status": "FAIL",
                    "reason": ("events file could not be opened: %s: %s"
                               % (events_path, exc)),
                    "events_file": str(events_path)}

        def _sink(line, stream):
            if stream != "stdout":
                return
            with sink_lock:
                seen_events.extend(json_lines(line))
                try:
                    events_handle.write(line if line.endswith("\n")
                                        else line + "\n")
                    events_handle.flush()
                except OSError as exc:
                    sink_errors.append(str(exc))

        def _heartbeat(elapsed, out_lines, err_lines):
            record = {"type": "_heartbeat",
                      "elapsed_s": round(elapsed, 1),
                      "events_observed": len(seen_events),
                      "at": datetime.now(timezone.utc).isoformat()}
            heartbeats.append(record)
            print(json.dumps(record), file=sys.stderr, flush=True)

        timeout_triggered = False
        verified = False
        alive = []
        partial_stderr = ""
        proc = None
        if os.name == "nt":
            try:
                try:
                    from tools.aka_windows_job_runner import (
                        JobError, JobTimeout, run_in_job)
                except ModuleNotFoundError:
                    from aka_windows_job_runner import (
                        JobError, JobTimeout, run_in_job)
                proc = run_in_job(command, wd, timeout, env=probe_env,
                                  line_sink=_sink, heartbeat_interval=60.0,
                                  on_heartbeat=_heartbeat)
            except JobTimeout as exc:
                timeout_triggered = True
                verified = bool(getattr(
                    exc, "descendants_verified_terminated", False))
                alive = list(getattr(exc, "alive_pids", None) or [])
                partial_stderr = decode_output(
                    getattr(exc, "partial_stderr", b""))
            except (OSError, JobError) as exc:
                events_handle.close()
                return {**result, "status": "FAIL",
                        "reason": ("Windows Job Object setup or process "
                                   "launch failed"),
                        "failure_type": type(exc).__name__}
            events_handle.close()
        else:
            try:
                try:
                    from tools.chef_dual_engine import (
                        ProcessGroupTimeout, run_in_process_group)
                except ModuleNotFoundError:
                    from chef_dual_engine import (
                        ProcessGroupTimeout, run_in_process_group)
            except ModuleNotFoundError:
                events_handle.close()
                return {**result, "status": "FAIL",
                        "reason": "Codex failed to start"}
            try:
                proc = run_in_process_group(
                    command, wd, timeout, env=probe_env,
                    line_sink=_sink, heartbeat_interval=60.0,
                    on_heartbeat=_heartbeat)
            except ProcessGroupTimeout as exc:
                timeout_triggered = True
                verified = bool(exc.descendants_verified_terminated)
                alive = list(exc.alive_pids)
                partial_stderr = decode_output(exc.partial_stderr)
            except OSError:
                events_handle.close()
                return {**result, "status": "FAIL",
                        "reason": "Codex failed to start"}
            events_handle.close()

        # Second layer (plan section 5.3): re-check every marker PID
        # individually, after the group/job kill.
        marker_rows = read_marker_rows(marker)
        per_pid_status = {row["pid"]: check_pid_status(row["pid"])
                          for row in marker_rows}
        events = list(seen_events)
        verdict = assess_timeout_run(
            events=events, marker_rows=marker_rows,
            timeout_triggered=timeout_triggered,
            descendants_verified_terminated=verified,
            alive_pids=alive, per_pid_status=per_pid_status,
            timeout_seconds=timeout, token=token, run_id=run_id,
            events_file=events_path, previous_run_id=previous_run_id,
            stderr_text=partial_stderr)
        verdict["invoked"] = True
        verdict["exit_code"] = proc.returncode if proc is not None else None
        verdict["agent_completion_observed"] = any(
            x.get("type") == "turn.completed" for x in events)
        if sink_errors:
            verdict["events_write_errors"] = {
                "count": len(sink_errors), "first": sink_errors[0]}
        if heartbeats:
            verdict["last_heartbeat"] = heartbeats[-1]
        return {**result, **verdict}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="C-02/C-03 timeout descendant cleanup probe")
    parser.add_argument("--timeout", type=int, default=TIMEOUT_DEFAULT)
    parser.add_argument("--codex-bin", default="codex")
    parser.add_argument("--codex-home", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--dry-run", action="store_true",
                        help="preflight + staging + command print only; "
                             "never starts Codex")
    parser.add_argument("--previous-run-id", default=None,
                        help="run id of an earlier timeout attempt, if any")
    args = parser.parse_args(argv)
    if not TIMEOUT_MIN <= args.timeout <= TIMEOUT_MAX:
        parser.error("--timeout outside allowed %d..%d seconds"
                     % (TIMEOUT_MIN, TIMEOUT_MAX))
    events_path = None
    if args.out:
        # A fresh uuid suffix per run, so two runs never share one
        # events file (mirrors verify_four_agents.main).
        events_path = args.out.parent / (
            args.out.stem + "-" + uuid.uuid4().hex[:8] + ".events.jsonl")
    result = run(args.timeout, args.codex_bin, args.codex_home,
                 events_file=events_path, dry_run=args.dry_run,
                 previous_run_id=args.previous_run_id)
    rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    print(rendered, end="")
    if args.out:
        try:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(rendered, encoding="utf-8")
        except OSError as exc:
            print("warning: verdict file could not be written: %s: %s"
                  % (args.out, exc), file=sys.stderr)
    status = result.get("status")
    if status in ("PASS", "DRY_RUN"):
        return 0
    if status in ("NOT_RUN", "INCONCLUSIVE"):
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
