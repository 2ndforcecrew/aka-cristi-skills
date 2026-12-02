"""CHEF natural-trigger acceptance probe (Issue #100, plan section 7).

Proves CHEF routes to ``chef-orchestrator`` when the user mentions no
Skill or role name at all, and really delegates to a sub-role.

Rules enforced here (plan section 7):

* the prompt is scanned for banned words (``chef`` / ``orchestrator`` /
  ``skill`` / ``SKILL.md`` / the four role names / ``spawn`` /
  ``subagent`` / ``delegate`` / ``handoff`` / ``agent``, case
  insensitive); any hit refuses to run (NOT_RUN, no model call);
* ``skills/chef-orchestrator/SKILL.md`` is copied into the temporary
  workspace and verified byte-identical (sha256) before the run;
* SKILL.md-read is judged by ``tools.codex_trace_assert.skill_read``
  (implementer A's module); while that module is unavailable a local
  minimal implementation mirroring ``verify_codex_activation.assess``
  (command_execution, exit 0, read-command regex, path suffix) is used
  instead and the verdict records which one ran;
* delegation is judged by ``verify_four_agents.evaluate``'s merge
  (events proof primary, disk proof corroborates and vetoes on
  disagreement); PASS needs >= 1 role with all four stages true
  (plan section 7.4: natural trigger may legitimately delegate to
  only some roles);
* the Codex command is assembled here and never carries ``--sandbox``
  (profiles are incompatible with the legacy sandbox settings, plan
  fact 2); the profile is ``-p minimal``.

Never runs a real Codex call on this VM: there is no logged-in Codex
here and ``offline_guard`` intercepts ``codex exec`` under unittest.
Live runs happen on Windows / macOS operator machines only.
"""
import argparse
import hashlib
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
    from tools.verify_four_agents import (
        ROLES, ROLE_FILES, blocking_stage, decode_output, evaluate,
        failure_category, find_role_tomls, json_lines,
        partial_timeout_verdict, stderr_tail)
except ModuleNotFoundError:  # Direct script execution outside the package.
    from verify_four_agents import (
        ROLES, ROLE_FILES, blocking_stage, decode_output, evaluate,
        failure_category, find_role_tomls, json_lines,
        partial_timeout_verdict, stderr_tail)

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_RELATIVE = Path("skills") / "chef-orchestrator" / "SKILL.md"
SKILL_SUFFIX = "chef-orchestrator/SKILL.md"
PROFILE_NAME = "minimal"

BANNED_WORDS = ("chef", "orchestrator", "skill", "SKILL.md",
                "aka_research", "aka_coding", "aka_qa", "aka_automation",
                "spawn", "subagent", "delegate", "handoff", "agent")

PROMPT = (
    "This project has a dashboard that sometimes shows an empty state "
    "after sign-in, plus a short TODO list in TODO.md. Look at CASE.md "
    "and TODO.md, figure out what is worth doing first, split the work "
    "sensibly, and give me a concrete plan with who does what. Wait for "
    "the actual work to come back before you answer. "
    "Do not modify files.")

CASE_TEXT = (
    "# Dashboard empty state - synthetic brief\n\n"
    "After sign-in, the dashboard sometimes shows an empty state "
    "instead of the user's data. No real app or credentials exist; "
    "this is a synthetic brief for a routing check.\n\n"
    "Look at TODO.md and work out what is worth doing first: what to "
    "research, what smallest reversible fix to propose, how to "
    "independently review the findings, and how a safe retry plan "
    "should look. Do not modify files.\n")

TODO_TEXT = (
    "- Research the empty-state reports and list what evidence would "
    "confirm or rule out each cause.\n"
    "- Propose the smallest reversible fix, without editing files.\n"
    "- Independently review the research and the fix proposal; list "
    "what is still unverified.\n"
    "- Draft a safe, idempotent retry plan for the data load.\n")

_READ_COMMAND_RE = re.compile(
    r"\b(?:cat|sed|head|tail|type|Get-Content|rg)\b", re.I)
_POLICY_NEEDLES = ("execution polic", "operation not permitted",
                   "permission denied", "blocked by")


def scan_prompt(prompt):
    """Banned words present in *prompt* (case-insensitive substring).

    Returns the matching entries from BANNED_WORDS, in plan order.
    Empty means the prompt is clean and may be executed.
    """
    lowered = prompt.lower()
    return [word for word in BANNED_WORDS if word.lower() in lowered]


def _skill_read_local(events, skill_path_suffix=SKILL_SUFFIX):
    """Minimal SKILL.md-read check (assess regex shape).

    Used only while ``tools.codex_trace_assert`` is unavailable.
    Mirrors ``verify_codex_activation.assess``: an ``item.completed``
    ``command_execution`` with exit_code 0 whose command uses a read
    command and matches the skill path suffix. Native read-tool events
    (plan U-2) are NOT guessed here.
    """
    suffix = skill_path_suffix.replace("\\", "/")
    pattern = re.compile(r"(?:^|/)" + re.escape(suffix) + r"(?:$|[\s\"'])")
    for event in events:
        if not isinstance(event, dict) or event.get("type") != "item.completed":
            continue
        item = event.get("item", {})
        if not isinstance(item, dict):
            continue
        if item.get("type") != "command_execution" or item.get("exit_code") != 0:
            continue
        command = item.get("command", "")
        if not isinstance(command, str) or not _READ_COMMAND_RE.search(command):
            continue
        if pattern.search(command.replace("\\", "/")):
            return True
    return False


def _trace_assert_skill_read():
    """Return A's skill_read, or None when the module is not ready."""
    try:
        from tools.codex_trace_assert import skill_read as impl
    except ImportError:
        try:
            from codex_trace_assert import skill_read as impl
        except ImportError:
            return None
    return impl


def skill_read_source():
    """Which SKILL.md-read implementation would run now."""
    return ("codex_trace_assert" if _trace_assert_skill_read() is not None
            else "local_fallback")


def skill_read(events, skill_path_suffix=SKILL_SUFFIX):
    """True when the trace proves the skill file was read.

    Prefers ``tools.codex_trace_assert.skill_read`` (plan section 4);
    falls back to the local minimal implementation while that module
    is unavailable.
    """
    impl = _trace_assert_skill_read()
    if impl is not None:
        return bool(impl(events, skill_path_suffix=skill_path_suffix))
    return _skill_read_local(events, skill_path_suffix)


def _spawn_proof(events, codex_home, root_thread, started):
    """Merged spawn proof + disagreements, or None if unavailable."""
    try:
        from tools.codex_trace_assert import spawn_proof_for
    except ImportError:
        try:
            from codex_trace_assert import spawn_proof_for
        except ImportError:
            return None
    try:
        return spawn_proof_for(events, codex_home, root_thread, started)
    except Exception:
        return None


def stage_skill(repo_root, workspace):
    """Copy the orchestrator SKILL.md into the workspace; verify bytes.

    Returns a dict with the source/staged paths, the sha256, and
    ``bytes_match``. The caller must refuse to run when the copy does
    not match (NOT_RUN, plan section 7.5).
    """
    source = (Path(repo_root) / SKILL_RELATIVE).resolve()
    staged = (Path(workspace) / ".agents" / "skills"
              / "chef-orchestrator" / "SKILL.md")
    staged.parent.mkdir(parents=True, exist_ok=True)
    staged.write_bytes(source.read_bytes())
    digest = hashlib.sha256(staged.read_bytes()).hexdigest()
    expected = hashlib.sha256(source.read_bytes()).hexdigest()
    return {"skill_source": str(source), "skill_staged": str(staged),
            "sha256": digest, "bytes_match": digest == expected}


def verify_skill_copy(source, staged):
    """True when *staged* is byte-identical to *source* (sha256)."""
    try:
        return (hashlib.sha256(Path(source).read_bytes()).hexdigest()
                == hashlib.sha256(Path(staged).read_bytes()).hexdigest())
    except OSError:
        return False


def _workspace_read_blocked(events, stderr_text=""):
    """Heuristic for the Windows L4 lesson (plan facts 8 / section 7.2).

    True when the trace or stderr mentions CASE.md together with an
    OS-policy refusal (execution policy / operation not permitted /
    permission denied / blocked by). A policy refusal is NOT a
    profile refusal and must never be reported as a PASS.
    """
    try:
        text = (json.dumps(events, ensure_ascii=False) + "\n"
                + decode_output(stderr_text)).lower()
    except (TypeError, ValueError):
        return False
    return "case.md" in text and any(
        needle in text for needle in _POLICY_NEEDLES)


def assess_natural_trigger(events, *, codex_home, started, root_thread,
                           exit_code, completed):
    """Judge a finished natural-trigger run from its events (pure).

    PASS: turn completed + exit 0 + SKILL.md read proven by trace +
    >= 1 role with all four stages true. FAIL: turn completed but
    SKILL.md unread, or read with zero proven delegations, or a
    nonzero exit. INCONCLUSIVE: turn not completed, workspace read
    blocked by OS policy, or the root rollout cannot be attributed.
    """
    result = {"tool": "verify_natural_trigger",
              "status": "INCONCLUSIVE",
              "skill_read": skill_read(events),
              "skill_read_source": skill_read_source(),
              "role_stages": {role: {"SPAWN_ATTEMPT": False,
                                     "SPAWN_SUCCESS": False,
                                     "ROLE_SELECTED": False,
                                     "CHILD_COMPLETED": False,
                                     "ROLE_PASS": False}
                              for role in ROLES},
              "delegated_roles": [],
              "confirmed_child_threads": {},
              "blocking_stage": blocking_stage(events)}
    if _workspace_read_blocked(events) and not result["skill_read"]:
        result["reason"] = ("WORKSPACE_READ_POLICY_BLOCKED: workspace read "
                            "was refused by OS policy, not by the profile")
        return result
    assessment = evaluate(events, codex_home, started, root_thread,
                          exit_code, completed)
    result["role_stages"] = assessment["role_stages"]
    result["confirmed_child_threads"] = assessment.get(
        "confirmed_child_threads", {})
    result["delegated_roles"] = [
        role for role in ROLES
        if assessment["role_stages"][role]["ROLE_PASS"]]
    proof = _spawn_proof(events, codex_home, root_thread, started)
    if proof is not None:
        result["spawn_disagreements"] = proof.get("disagreements", [])
    root_reason = assessment.get("reason", "")
    if root_reason in ("Missing or ambiguous attributable root rollout",
                       "Cannot read attributable root rollout",
                       "Root metadata does not identify requested thread"):
        result["reason"] = root_reason
        return result
    if not completed:
        result["reason"] = ("Turn did not complete (blocking stage: %s)"
                            % result["blocking_stage"])
        return result
    if exit_code != 0:
        result["status"] = "FAIL"
        result["reason"] = ("Codex CLI exited unsuccessfully; "
                            "no runtime PASS is possible")
        return result
    if not result["skill_read"]:
        result["status"] = "FAIL"
        result["reason"] = ("SKILL.md was not read (routing failed): "
                            "no trace proof that chef-orchestrator was "
                            "loaded without being named")
        return result
    if not result["delegated_roles"]:
        result["status"] = "FAIL"
        result["reason"] = ("SKILL.md was read but no role delegation "
                            "was proven by spawn/rollout evidence")
        return result
    result["status"] = "PASS"
    result["reason"] = ("Natural trigger routed to chef-orchestrator "
                        "(SKILL.md read proven) and delegated to: %s"
                        % ", ".join(result["delegated_roles"]))
    return result


def build_command(exe, workspace, prompt, overrides=()):
    """Assemble the Codex command. Never carries ``--sandbox``.

    Plan section 2.3: ``[exe, "exec", "--json", "-p", "minimal",
    "--skip-git-repo-check", "-C", workspace, *overrides, prompt]``.

    F3: the two ``-c`` flags are the ones the L4 run that actually
    spawned roles carried (``tools/verify_four_agents.py``). Without
    them the model may never delegate, and a natural-trigger run
    would misread as a routing FAIL (0 delegations). Canary and
    timeout do not need a spawn, so their commands do not carry
    these flags.
    """
    return [exe, "exec", "--json", "-p", PROFILE_NAME,
            "--skip-git-repo-check", "-C", str(workspace),
            "-c", "features.multi_agent=true",
            "-c", "features.unified_exec=false",
            *overrides, prompt]


def _repo_sha():
    try:
        return subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
            text=True, stdin=subprocess.DEVNULL, timeout=30).strip()
    except (OSError, subprocess.SubprocessError):
        return "UNKNOWN"


def _version_gate(exe, env):
    """(ok, version_string, reason): codex --version >= 0.138.0.

    Canonical comparison lives in tools.remaining_acceptance; a local
    fallback keeps this tool usable on its own.
    """
    try:
        from tools.remaining_acceptance import (
            parse_codex_version, version_meets_minimum)
    except ImportError:
        try:
            from remaining_acceptance import (
                parse_codex_version, version_meets_minimum)
        except ImportError:
            parse_codex_version = version_meets_minimum = None
    if parse_codex_version is None:
        return False, "UNKNOWN", "VERSION_CHECK_MODULE_MISSING"
    try:
        proc = subprocess.run([exe, "--version"], capture_output=True,
                              timeout=10, check=False, env=env,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return False, "UNKNOWN", "CODE_VERSION_UNKNOWN"
    text = decode_output(proc.stdout).strip()
    if proc.returncode != 0 or parse_codex_version(text) is None:
        return False, "UNKNOWN", "CODE_VERSION_UNKNOWN"
    if not version_meets_minimum(text):
        return False, text, "CODE_VERSION_TOO_OLD"
    return True, text, None


def _check_profile(probe_home, workspace):
    """(ok, reason): minimal profile validates (plan section 3.3)."""
    try:
        from tools.codex_permission_profiles import validate_minimal_profile
    except ImportError:
        try:
            from codex_permission_profiles import validate_minimal_profile
        except ImportError:
            return False, "PROFILE_MODULE_NOT_AVAILABLE"
    path = Path(probe_home) / "minimal.config.toml"
    try:
        problems = validate_minimal_profile(path, workspace=workspace)
    except Exception as exc:  # Fail closed on a validator error.
        return False, "PROFILE_VALIDATION_ERROR:%s" % type(exc).__name__
    if problems:
        return False, "PROFILE_INVALID: %s" % "; ".join(problems)
    return True, None


def _check_profile_accepted(exe, env):
    """(ok, reason): ``codex -p minimal --version`` exits 0.

    F4: the same acceptance check canary (preflight 5) and timeout
    run -- a CLI that refuses the profile must stop at NOT_RUN in
    preflight, not surface only when the exec starts.
    """
    try:
        proc = subprocess.run([exe, "-p", PROFILE_NAME, "--version"],
                              capture_output=True, timeout=10, check=False,
                              env=env, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return False, ("PROFILE_NOT_ACCEPTED: cannot check profile "
                       "acceptance")
    if proc.returncode:
        return False, ("PROFILE_NOT_ACCEPTED: codex -p minimal "
                       "--version was not accepted")
    return True, None


def run(timeout=600, codex_bin="codex", codex_home=None, role_source=None,
        events_file=None, dry_run=False):
    result = {"tool": "verify_natural_trigger",
              "checked_at": datetime.now(timezone.utc).isoformat(),
              "repo_sha": _repo_sha(),
              "status": "NOT_RUN", "invoked": False,
              "events_file": None,
              "skill_read_source": skill_read_source(),
              "prompt_banned_words": scan_prompt(PROMPT)}
    if result["prompt_banned_words"]:
        result["reason"] = ("Banned word(s) in prompt, refusing to run: %s"
                            % ", ".join(result["prompt_banned_words"]))
        return result
    try:
        from tools.codex_probe_isolation import IsolationError, probe_environment
    except ModuleNotFoundError:
        from codex_probe_isolation import IsolationError, probe_environment
    try:
        base, probe_env = probe_environment(Path.cwd().resolve())
    except IsolationError as exc:
        result["reason"] = str(exc)
        return result
    if codex_home is not None and Path(codex_home).expanduser().resolve() != base:
        result["reason"] = ("Requested CODEX_HOME does not match "
                            "isolated probe home")
        return result
    result["mcp_isolation_preflight"] = "DEDICATED_HOME_NO_LOCAL_REGISTRATIONS"
    exe = shutil.which(codex_bin)
    if not exe:
        result["reason"] = "Codex CLI missing on this machine"
        return result
    ok, version, reason = _version_gate(exe, probe_env)
    result["codex_cli_version"] = version
    if not ok:
        result["reason"] = reason
        return result
    found = find_role_tomls(base, role_source)
    result["installed_roles"] = found
    if not all(x == "PASS" for x in found.values()):
        result["reason"] = "Install all 4 validated native role definitions first"
        return result
    try:
        auth = subprocess.run([exe, "login", "status"], capture_output=True,
                              timeout=20, check=False, env=probe_env,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        result["reason"] = "Cannot inspect Codex CLI authentication"
        return result
    if auth.returncode:
        result["reason"] = "Codex CLI not logged in on this machine"
        return result
    # Profile check needs a workspace path; use the run workspace once
    # it exists. For dry-run the workspace is built below as well.
    with tempfile.TemporaryDirectory(prefix="aka-chef-natural-") as temp:
        wd = Path(temp).resolve()
        (wd / "CASE.md").write_text(CASE_TEXT, encoding="utf-8")
        (wd / "TODO.md").write_text(TODO_TEXT, encoding="utf-8")
        try:
            staged = stage_skill(REPO_ROOT, wd)
        except OSError as exc:
            result["reason"] = "Could not stage orchestrator SKILL.md: %s" % exc
            return result
        result["skill_staged"] = staged
        if not staged["bytes_match"]:
            result["reason"] = "Staged SKILL.md is not byte-identical to the repo source"
            return result
        ok, reason = _check_profile(base, wd)
        if not ok:
            result["reason"] = reason
            return result
        result["profile"] = "minimal"
        ok, reason = _check_profile_accepted(exe, probe_env)
        if not ok:
            result["reason"] = reason
            return result
        result["profile_accepted"] = True
        # U-1 transparency only (no gate: the plan sets no U-1 gate
        # for this item): record whether the profile's rule semantics
        # are verified. Until they are, only a real trace can prove
        # enforcement -- never the profile text.
        try:
            from tools.codex_permission_profiles import semantic_gaps
        except ImportError:
            try:
                from codex_permission_profiles import semantic_gaps
            except ImportError:
                semantic_gaps = None
        result["profile_semantics"] = (
            "UNVERIFIED_U1" if semantic_gaps is not None and
            semantic_gaps(base / "minimal.config.toml") else
            "VERIFIED" if semantic_gaps is not None else "UNKNOWN")
        if result["profile_semantics"] == "UNVERIFIED_U1":
            # F4 / U-1: recorded, not blocking -- but say so in plain
            # words: this run's permission posture is unverified.
            result["profile_enforcement_note"] = (
                "Permission posture NOT verified (U-1): the "
                "[permissions.minimal] rule keys are unverified; only a "
                "real tool trace proves enforcement -- never the "
                "profile text.")
        overrides = []
        if role_source:
            staged_roles = wd / "role-profiles"
            staged_roles.mkdir()
            for filename, role in zip(ROLE_FILES, ROLES):
                source = Path(role_source) / (filename + ".toml")
                target = staged_roles / source.name
                target.write_bytes(source.read_bytes())
                overrides += ["-c", "agents." + role + ".config_file="
                              + json.dumps(str(target))]
            result["role_configuration"] = "TEMPORARY_PER_PROCESS_OVERRIDES"
        else:
            result["role_configuration"] = "EXISTING_HOST_INSTALLATION"
        command = build_command(exe, wd, PROMPT, overrides)
        if "--sandbox" in command:
            return {**result, "status": "FAIL",
                    "reason": "assembled command contains forbidden --sandbox"}
        result["command"] = [c if c != PROMPT else "<prompt>" for c in command]
        if dry_run:
            return {**result, "status": "DRY_RUN_OK",
                    "reason": ("Dry run: preflight, prompt scan, workspace "
                               "staging and command assembly passed; "
                               "Codex was not started"),
                    "invoked": False}
        result["invoked"] = True
        started = time.time()
        events_path = (Path(events_file) if events_file is not None
                       else Path(tempfile.gettempdir()) / (
                           "aka-chef-natural-%s.events.jsonl"
                           % uuid.uuid4().hex[:12]))
        try:
            events_path.parent.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            return {**result, "status": "FAIL",
                    "reason": "events directory could not be created: %s: %s"
                              % (events_path.parent, exc),
                    "events_file": str(events_path)}
        seen_events = []
        heartbeats = []
        sink_errors = []
        sink_lock = threading.Lock()
        try:
            events_handle = open(events_path, "w", encoding="utf-8")
        except OSError as exc:
            return {**result, "status": "FAIL",
                    "reason": "events file could not be opened: %s: %s"
                              % (events_path, exc),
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
                      "blocking_stage": blocking_stage(list(seen_events)),
                      "at": datetime.now(timezone.utc).isoformat()}
            heartbeats.append(record)
            print(json.dumps(record), file=sys.stderr, flush=True)

        if os.name == "nt":
            try:
                try:
                    from tools.aka_windows_job_runner import JobError, JobTimeout, run_in_job
                except ModuleNotFoundError:
                    from aka_windows_job_runner import JobError, JobTimeout, run_in_job
                proc = run_in_job(command, wd, timeout, env=probe_env,
                                  line_sink=_sink, heartbeat_interval=60.0,
                                  on_heartbeat=_heartbeat)
                events_handle.close()
            except JobTimeout as exc:
                events_handle.close()
                verdict = partial_timeout_verdict(
                    result, list(seen_events), base, started,
                    events_file=events_path,
                    descendants_verified_terminated=bool(getattr(
                        exc, "descendants_verified_terminated", False)),
                    alive_pids=list(getattr(exc, "alive_pids", None) or []),
                    stderr_text=decode_output(
                        getattr(exc, "partial_stderr", b"")),
                    heartbeats=heartbeats,
                    events_write_errors=sink_errors,
                    timeout_note=("Windows Job Object closed; descendants "
                                  "verified terminated" if getattr(
                                      exc, "descendants_verified_terminated",
                                      False) else
                                  "Windows Job Object closed; tree unverified"))
                verdict["status"] = "INCONCLUSIVE"
                verdict["reason"] = (
                    "Codex session timed out (blocking stage: %s); "
                    "natural-trigger timeout is INCONCLUSIVE, not a "
                    "routing failure" % verdict.get("blocking_stage"))
                verdict["skill_read"] = skill_read(list(seen_events))
                verdict["skill_read_source"] = skill_read_source()
                verdict["delegated_roles"] = [
                    role for role in ROLES
                    if verdict["role_stages"][role]["ROLE_PASS"]]
                return verdict
            except (OSError, JobError) as exc:
                events_handle.close()
                return {**result, "status": "FAIL",
                        "reason": "Windows Job Object setup or process launch failed",
                        "failure_type": type(exc).__name__}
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
                events_handle.close()
                verdict = partial_timeout_verdict(
                    result, list(seen_events), base, started,
                    events_file=events_path,
                    descendants_verified_terminated=(
                        exc.descendants_verified_terminated),
                    alive_pids=exc.alive_pids,
                    stderr_text=decode_output(exc.partial_stderr),
                    heartbeats=heartbeats,
                    events_write_errors=sink_errors)
                verdict["status"] = "INCONCLUSIVE"
                verdict["reason"] = (
                    "Codex session timed out (blocking stage: %s); "
                    "natural-trigger timeout is INCONCLUSIVE, not a "
                    "routing failure" % verdict.get("blocking_stage"))
                verdict["skill_read"] = skill_read(list(seen_events))
                verdict["skill_read_source"] = skill_read_source()
                verdict["delegated_roles"] = [
                    role for role in ROLES
                    if verdict["role_stages"][role]["ROLE_PASS"]]
                return verdict
            except OSError:
                events_handle.close()
                return {**result, "status": "FAIL",
                        "reason": "Codex failed to start"}
            events_handle.close()
        events = json_lines(proc.stdout)
        root_thread = next((x.get("thread_id") for x in events
                            if x.get("type") == "thread.started"), None)
        completed = any(x.get("type") == "turn.completed" for x in events)
        assessment = assess_natural_trigger(
            events, codex_home=base, started=started,
            root_thread=root_thread, exit_code=proc.returncode,
            completed=completed)
        if proc.returncode != 0 and assessment["status"] != "FAIL":
            assessment["status"] = "FAIL"
            assessment["failure_category"] = failure_category(proc.stderr)
            assessment["reason"] = ("Codex CLI exited unsuccessfully; "
                                    "no runtime PASS is possible")
        final = {**result, **assessment, "invoked": True,
                 "root_thread_id": root_thread, "exit_code": proc.returncode,
                 "agent_completion_observed": completed,
                 "events_file": str(events_path),
                 **stderr_tail(proc.stderr),
                 "privacy": "No raw rollout or authentication contents copied into report"}
        if sink_errors:
            final["events_write_errors"] = {
                "count": len(sink_errors), "first": sink_errors[0]}
        return final


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="CHEF natural-trigger probe: no Skill or role names "
                    "in the prompt; routing must still reach "
                    "chef-orchestrator and delegate.")
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--codex-bin", default="codex")
    parser.add_argument("--codex-home", type=Path)
    parser.add_argument("--role-source", type=Path,
                        help="stage validated public role TOMLs in a "
                             "temporary workspace; no host install")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--dry-run", action="store_true",
                        help="preflight + prompt scan + workspace staging "
                             "+ command assembly only; never start Codex")
    args = parser.parse_args(argv)
    if not 30 <= args.timeout <= 1800:
        parser.error("--timeout outside allowed 30..1800 seconds")
    events_path = None
    if args.out:
        events_path = args.out.parent / (
            args.out.stem + "-" + uuid.uuid4().hex[:8] + ".events.jsonl")
    result = run(args.timeout, args.codex_bin, args.codex_home,
                 args.role_source, events_file=events_path,
                 dry_run=args.dry_run)
    rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    print(rendered, end="")
    if args.out:
        try:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(rendered, encoding="utf-8")
        except OSError as exc:
            print("warning: verdict file could not be written: %s: %s"
                  % (args.out, exc), file=sys.stderr)
    if result["status"] in ("PASS", "DRY_RUN_OK"):
        return 0
    if result["status"] in ("NOT_RUN", "INCONCLUSIVE"):
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
