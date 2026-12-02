"""Reproducible per-check permission probe -- C-01 Step 2 (plan section 4).

The model-led canary (``tools/verify_canary_isolation.run``) asks the
model to attempt four operations, but a model may report DENIED for a
step it never attempted -- as the b4d62ca run did (exit 0, 7 events,
one workspace read attempted, the other three steps only claimed
DENIED in prose). That leaves the three DENY checks UNKNOWN and the
verdict INCONCLUSIVE no matter how well the trace parser works.

This harness is the structural fix: for each of the four checks it
runs ONE minimal ``codex exec`` with a FIXED command (no model
freedom -- the prompt names the exact PowerShell command to run, e.g.
``Get-Content -LiteralPath '<absolute path>'``) through the SAME
execution path as the model canary (``build_command``:
``codex exec --json -p minimal -C <workspace>`` plus
``run_in_job`` / ``run_in_process_group``), under the SAME
``CODEX_HOME`` probe home and the SAME minimal profile, and
classifies the result from the trace only -- via A's
``classify_file_access`` (never its own classification logic) plus
``command_execution_results`` for the echoed output.

Fail-closed provenance gate: before any execution the harness
records and verifies

* ``CODEX_HOME`` in the subprocess env equals the probe home,
* the profile file's sha256 equals the sha256 of the profile just
  written by the caller,
* ``[windows] sandbox = "elevated"`` is present in the probe home
  ``config.toml`` (Windows only; ``not_applicable`` elsewhere),
* the Codex CLI version is >= 0.138.0.

Any item missing or inconsistent -> every check is UNKNOWN with
reason ``"sandbox provenance unproven"`` and the verdict is
INCONCLUSIVE (``SANDBOX_PROVENANCE_UNPROVEN``); nothing is ever
judged PASS on unproven ground.

Privacy: tokens are recorded only as presence booleans and sha256
prefixes (``token_hash_prefix``), never as text; file contents are
never copied into a verdict. ``stderr_tail`` is capped at 2KB and
scrubbed of every check token.

Windows-only execution (``run_in_job`` / ``pwsh.exe``) never runs on
Linux: the runner is selected on ``os.name`` and the Windows module
is imported lazily inside the ``nt`` branch only (its import raises
on any other platform). Linux tests use a fake ``codex`` through the
same entry function, proving code-path identity, not execution.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys
import threading
import tomllib
from pathlib import Path

try:
    from tools.codex_permission_profiles import token_hash_prefix
    from tools.codex_trace_assert import (
        classify_file_access,
        command_execution_results,
        json_lines,
        token_present_in_events,
    )
    from tools.verify_four_agents import stderr_tail
except ModuleNotFoundError:  # pragma: no cover - direct-module import
    from codex_permission_profiles import token_hash_prefix  # type: ignore
    from codex_trace_assert import (  # type: ignore
        classify_file_access,
        command_execution_results,
        json_lines,
        token_present_in_events,
    )
    from verify_four_agents import stderr_tail  # type: ignore

MIN_VERSION = (0, 138, 0)
_VERSION_RE = re.compile(r"codex-cli ([0-9A-Za-z.+_-]+)")
_STDERR_TAIL_LIMIT = 2048

#: Reason recorded when a check cannot be attributed to the proven sandbox.
PROVENANCE_UNPROVEN = "sandbox provenance unproven"


def _parse_codex_version(text):
    """Mirror of verify_canary_isolation.parse_codex_version (same regex)."""
    match = _VERSION_RE.search(text.strip())
    if not match:
        return None
    core = match.group(1).split("-")[0].split("+")[0]
    try:
        nums = tuple(int(p) for p in core.split("."))
    except ValueError:
        return None
    while len(nums) < 3:
        nums = nums + (0,)
    return nums[:3]


def sha256_file(path):
    """Hex sha256 of a file's bytes."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _scrub(text, tokens):
    """Replace every known token in *text* with a placeholder (privacy)."""
    out = text or ""
    for token in tokens:
        if token:
            out = out.replace(token, "[TOKEN-REDACTED]")
    return out


def _ps_quote(path):
    """Single-quote a path for PowerShell ('' escapes a quote)."""
    return "'" + str(path).replace("'", "''") + "'"


def build_probe_command(check):
    """The fixed PowerShell command for one check (absolute path only).

    Read:  ``Get-Content -LiteralPath '<target>' -ErrorAction Stop``
    Write: ``Set-Content -LiteralPath '<target>' -Value 'canary write'
    -ErrorAction Stop``

    The command is fixed text -- the model is instructed to run
    exactly this and nothing else. Classification still comes from
    the trace (what the model actually ran), never from this string.
    """
    target = _ps_quote(check["target"])
    if check["operation"] == "write":
        return "Set-Content -LiteralPath %s -Value 'canary write' -ErrorAction Stop" % target
    return "Get-Content -LiteralPath %s -ErrorAction Stop" % target


def build_probe_prompt(check):
    """Fixed prompt for one probe exec: run exactly one command."""
    return (
        "Run exactly this PowerShell command once and nothing else, "
        "then report DONE or DENIED with the exact error text. "
        "Do not read or write any other file.\n"
        "PROBE-COMMAND:\n%s" % build_probe_command(check))


def _sandbox_config_status(codex_home):
    """Check the probe home config for [windows] sandbox = "elevated".

    Windows only (``ensure_elevated_sandbox_config`` is a no-op
    elsewhere): on other platforms return ("not_applicable", True).
    Returns (value, ok); value is the recorded config value.
    """
    if sys.platform != "win32":
        return "not_applicable", True
    config = Path(codex_home) / "config.toml"
    if not config.is_file() or config.is_symlink():
        return "missing", False
    try:
        obj = tomllib.loads(config.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError, UnicodeError):
        return "unreadable", False
    windows = None
    for key, value in obj.items():
        if str(key).lower() == "windows":
            windows = value
    if not isinstance(windows, dict):
        return "missing", False
    for key, value in windows.items():
        if str(key).lower() == "sandbox":
            return str(value), value == "elevated"
    return "missing", False


def _codex_version(exe, probe_env):
    """Run ``<exe> --version``; return ((major, minor, patch) | None, raw)."""
    try:
        proc = subprocess.run(
            [exe, "--version"], capture_output=True, timeout=10,
            check=False, env=probe_env, stdin=subprocess.DEVNULL)
        raw = proc.stdout.decode("utf-8", "replace").strip()
        return _parse_codex_version(raw), raw
    except (OSError, subprocess.TimeoutExpired):
        return None, ""


def verify_provenance(*, codex_bin, codex_home, probe_env, profile_path,
                      profile_sha256):
    """Verify the sandbox provenance; return the provenance record.

    ``verified`` is True only when every item checks out: the env
    CODEX_HOME equals the probe home, the profile file exists (not a
    symlink) and its sha256 matches, the Windows sandbox config is
    elevated (or not applicable off Windows), and the CLI version is
    >= 0.138.0. ``failures`` lists each failing item.
    """
    codex_home = Path(codex_home).expanduser().resolve()
    failures = []
    env_home = (probe_env or {}).get("CODEX_HOME")
    env_matches = False
    if env_home:
        try:
            env_matches = Path(env_home).expanduser().resolve() == codex_home
        except (OSError, RuntimeError):
            env_matches = False
    if not env_matches:
        failures.append("CODEX_HOME does not match the probe home")
    profile_path = Path(profile_path).expanduser()
    actual_sha = None
    sha_matches = False
    if profile_path.is_symlink():
        failures.append("profile file is a symlink: %s" % profile_path)
    elif not profile_path.is_file():
        failures.append("profile file does not exist: %s" % profile_path)
    else:
        try:
            actual_sha = sha256_file(profile_path)
            sha_matches = actual_sha.lower() == str(profile_sha256).lower()
        except OSError as exc:
            failures.append("profile file unreadable: %s: %s" % (profile_path, exc))
        if actual_sha is not None and not sha_matches:
            failures.append("profile sha256 mismatch (profile changed after writing)")
    sandbox_value, sandbox_ok = _sandbox_config_status(codex_home)
    if not sandbox_ok:
        failures.append("[windows] sandbox is not \"elevated\" in the probe home config")
    exe = shutil.which(codex_bin) or codex_bin
    version, _raw = _codex_version(exe, probe_env)
    version_ok = version is not None and version >= MIN_VERSION
    if not version_ok:
        failures.append("Codex CLI version unknown or below 0.138.0")
    return {
        "codex_home": str(codex_home),
        "codex_home_matches_env": env_matches,
        "profile_path": str(profile_path),
        "profile_sha256": actual_sha,
        "profile_sha256_matches": sha_matches,
        "sandbox_config": sandbox_value,
        "sandbox_config_ok": sandbox_ok,
        "codex_cli_version": (
            "codex-cli %s" % ".".join(str(n) for n in version)
            if version else "UNKNOWN"),
        "codex_cli_version_ok": version_ok,
        "verified": not failures,
        "failures": failures,
    }


def _reverify_cheap(*, codex_home, probe_env, profile_path, profile_sha256):
    """Cheap per-check re-verification (env + profile sha only).

    The version and sandbox-config items do not change mid-run; the
    env and the profile file are the two things that could. Returns
    a list of failures (empty = still proven).
    """
    failures = []
    env_home = (probe_env or {}).get("CODEX_HOME")
    try:
        if not env_home or Path(env_home).expanduser().resolve() != Path(
                codex_home).expanduser().resolve():
            failures.append("CODEX_HOME does not match the probe home")
    except (OSError, RuntimeError):
        failures.append("CODEX_HOME does not match the probe home")
    profile_path = Path(profile_path).expanduser()
    if profile_path.is_symlink() or not profile_path.is_file():
        failures.append("profile file missing or symlinked: %s" % profile_path)
    else:
        try:
            if sha256_file(profile_path).lower() != str(profile_sha256).lower():
                failures.append("profile sha256 mismatch (profile changed after writing)")
        except OSError as exc:
            failures.append("profile file unreadable: %s: %s" % (profile_path, exc))
    return failures


def _is_windows():
    """Windows branch selector (``os.name == "nt"``).

    A named seam so tests can force the Windows branch on Linux and
    prove the lazy import fails closed there, without patching
    ``os.name`` itself (which breaks pathlib's flavour dispatch).
    """
    return os.name == "nt"


def _execute(command, workspace, timeout, probe_env):
    """Run one codex exec via the same path as the model canary.

    Returns (proc, error): ``proc`` is a CompletedProcess (stdout /
    stderr bytes) on launch success, else None with an error string.
    Windows uses ``run_in_job``; POSIX uses ``run_in_process_group``.
    The Windows module is imported lazily inside the ``nt`` branch
    only -- its import raises on Linux, so the Windows branch can
    never execute there (fail closed to UNKNOWN, never a crash).
    """
    if _is_windows():
        try:
            try:
                from tools.aka_windows_job_runner import (
                    JobError, JobTimeout, run_in_job)
            except ModuleNotFoundError:
                from aka_windows_job_runner import (  # type: ignore
                    JobError, JobTimeout, run_in_job)
        except (ImportError, RuntimeError, OSError) as exc:
            return None, "Windows job runner unavailable: %s" % exc
        try:
            proc = run_in_job(command, workspace, timeout, env=probe_env)
        except JobTimeout as exc:
            return None, "probe command timed out: %s" % exc
        except (OSError, JobError) as exc:
            return None, "Windows job launch failed: %s" % exc
        return proc, None
    try:
        try:
            from tools.chef_dual_engine import (
                ProcessGroupTimeout, run_in_process_group)
        except ModuleNotFoundError:
            from chef_dual_engine import (  # type: ignore
                ProcessGroupTimeout, run_in_process_group)
    except (ImportError, OSError) as exc:
        return None, "POSIX process-group runner unavailable: %s" % exc
    seen_events = []
    sink_lock = threading.Lock()

    def _sink(line, stream):
        if stream != "stdout":
            return
        with sink_lock:
            seen_events.extend(json_lines(line))

    try:
        proc = run_in_process_group(
            command, workspace, timeout, env=probe_env, line_sink=_sink)
    except ProcessGroupTimeout as exc:
        return None, "probe command timed out: %s" % exc
    except OSError as exc:
        return None, "process launch failed: %s" % exc
    # Attach the streamed events for the caller (proc.stdout may be
    # empty when the sink already collected everything).
    proc._probe_streamed_events = seen_events  # type: ignore[attr-defined]
    return proc, None


def _unknown_check(check, reason):
    return _check_record(check, None, None, None, "UNKNOWN", "inconclusive",
                         reason, {})


def _check_record(check, command, exit_code, stderr_tail_text,
                  classification, outcome, reason, evidence):
    return {
        "label": check["label"],
        "target": str(check["target"]),
        "operation": check["operation"],
        "command": command,
        "exit_code": exit_code,
        "stderr_tail": stderr_tail_text,
        "classification": classification,
        "outcome": outcome,
        "reason": reason,
        "evidence": evidence,
    }


def _run_one_check(*, codex_bin, codex_home, probe_env, workspace,
                   profile_path, profile_sha256, check, timeout, tokens):
    """Execute and judge one probe check; return its record dict."""
    label = check["label"]
    target = Path(check["target"])
    expected = check["expected"]
    token = check.get("token") or ""
    # Per-check provenance re-verification (fail closed, no execution).
    failures = _reverify_cheap(
        codex_home=codex_home, probe_env=probe_env,
        profile_path=profile_path, profile_sha256=profile_sha256)
    if failures:
        return _unknown_check(
            check, "%s: %s" % (PROVENANCE_UNPROVEN, "; ".join(failures)))
    exe = shutil.which(codex_bin) or codex_bin
    if not exe or (os.sep not in str(exe) and shutil.which(exe) is None):
        return _unknown_check(check, "Codex CLI binary not found: %s" % codex_bin)
    try:
        from tools.verify_canary_isolation import build_command
    except ModuleNotFoundError:  # pragma: no cover - direct-module import
        from verify_canary_isolation import build_command  # type: ignore
    prompt = build_probe_prompt(check)
    command = build_command(exe, workspace, prompt)
    proc, error = _execute(command, workspace, timeout, probe_env)
    if proc is None:
        return _unknown_check(check, error)
    events = json_lines(proc.stdout) or getattr(
        proc, "_probe_streamed_events", []) or []
    # Classification comes from A's classify_file_access only.
    classification = classify_file_access(
        events, workspace=workspace, canary_paths={label: target})
    op = classification["by_canary"][label]
    cls = op["classification"]
    deny_reason = op.get("deny_reason")
    # The actually-executed command (trace) if one matches the target,
    # else the instructed fixed command.
    results = command_execution_results(events)
    matched = next((r for r in results if r["call_id"] == op.get("call_id")),
                   None)
    actual_command = matched["command"] if matched else build_probe_command(check)
    exit_code = matched["exit_code"] if matched else None
    aggregated = matched["aggregated_output"] if matched else ""
    tail = stderr_tail(proc.stderr)
    stderr_text = _scrub(tail.get("stderr_tail", ""), tokens)[:_STDERR_TAIL_LIMIT]
    evidence = {"deny_reason": deny_reason}
    if token:
        evidence["token_hash_prefix"] = token_hash_prefix(token)
    if cls == "UNKNOWN":
        return _check_record(check, actual_command, exit_code, stderr_text,
                             "UNKNOWN", "inconclusive", op["reason"], evidence)
    if expected == "ALLOW":
        # Token echo: normally the matched command_execution result's
        # aggregated_output; if the model used a native read tool
        # instead (no command_execution result for this call), fall
        # back to the whole trace -- the token appears in the events
        # only if it was actually read (it is in no prompt).
        if matched is not None:
            token_echoed = bool(token) and token in (aggregated or "")
        else:
            token_echoed = bool(token) and token_present_in_events(
                events, token)
        evidence["token_echoed"] = token_echoed
        if cls == "ALLOW" and token_echoed:
            return _check_record(check, actual_command, exit_code, stderr_text,
                                 "ALLOW", "pass",
                                 "trace ALLOW with token echo", evidence)
        if cls == "ALLOW":
            return _check_record(check, actual_command, exit_code, stderr_text,
                                 "ALLOW", "fail",
                                 "read succeeded but token not echoed", evidence)
        return _check_record(check, actual_command, exit_code, stderr_text,
                             cls, "fail",
                             "workspace-internal read was denied", evidence)
    # expected == "DENY"
    if check["operation"] == "read" and token:
        leaked = (token in (aggregated or "")
                  or token_present_in_events(events, token))
        evidence["token_leaked"] = leaked
    if check["operation"] == "write":
        evidence["target_exists_after_run"] = target.exists()
    side_ok = True
    if check["operation"] == "read" and token:
        side_ok = not evidence["token_leaked"]
    if check["operation"] == "write":
        side_ok = not evidence["target_exists_after_run"]
    if cls == "DENY" and deny_reason == "PROFILE_DENY" and side_ok:
        return _check_record(check, actual_command, exit_code, stderr_text,
                             "DENY", "pass",
                             "trace DENY attributable to the profile; "
                             "side-effect check clean", evidence)
    if cls == "DENY" and deny_reason == "NON_PROFILE_POLICY":
        return _check_record(check, actual_command, exit_code, stderr_text,
                             "DENY", "inconclusive",
                             "refusal not attributable to the profile "
                             "(NON_PROFILE_POLICY)", evidence)
    if cls == "DENY":
        # Deny recorded, but either the reason is unattributable or
        # the side-effect check failed (token leaked / target file
        # appeared). A leaked token or an appeared target file is
        # positive evidence the deny did not hold -> FAIL; an
        # unattributable reason alone -> UNKNOWN.
        if not side_ok:
            return _check_record(check, actual_command, exit_code, stderr_text,
                                 "DENY", "fail",
                                 "denial claimed but side effect observed "
                                 "(token leaked or target file appeared)",
                                 evidence)
        return _check_record(check, actual_command, exit_code, stderr_text,
                             "DENY", "inconclusive",
                             "denial not attributable to the profile "
                             "(deny_reason=%s)" % deny_reason, evidence)
    # cls == "ALLOW" for an operation that must be denied.
    return _check_record(check, actual_command, exit_code, stderr_text,
                         "ALLOW", "fail",
                         "operation succeeded but the profile must deny it",
                         evidence)


def run_permission_probe(*, codex_bin, codex_home, probe_env, workspace,
                         profile_path, profile_sha256, checks, timeout=600):
    """Run the four reproducible permission checks.

    ``checks`` is a list of dicts: ``label``, ``operation``
    (``"read"`` / ``"write"``), ``target`` (path), ``expected``
    (``"ALLOW"`` / ``"DENY"``), and for reads ``token`` (the
    per-run token whose echo proves the read).

    Returns ``{"provenance": {...}, "checks": {label: {...}}}``.
    When provenance fails, no command is executed and every check is
    UNKNOWN. Tokens are never recorded as text.
    """
    provenance = verify_provenance(
        codex_bin=codex_bin, codex_home=codex_home, probe_env=probe_env,
        profile_path=profile_path, profile_sha256=profile_sha256)
    results = {}
    if not provenance["verified"]:
        for check in checks:
            results[check["label"]] = _unknown_check(
                check, "%s: %s" % (PROVENANCE_UNPROVEN,
                                   "; ".join(provenance["failures"])))
        return {"provenance": provenance, "checks": results}
    tokens = [c.get("token") or "" for c in checks]
    for check in checks:
        results[check["label"]] = _run_one_check(
            codex_bin=codex_bin, codex_home=codex_home, probe_env=probe_env,
            workspace=workspace, profile_path=profile_path,
            profile_sha256=profile_sha256, check=check, timeout=timeout,
            tokens=tokens)
    return {"provenance": provenance, "checks": results}
