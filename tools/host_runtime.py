"""CHEF host CLI runtime: bounded host turns plus verified cross-host dispatch.

Two entry points share this module (merged during the #45/#48 rebase):

* ``run()`` — the merged #45 host-turn runner for Claude/Gemini/OpenCode.
  Bounded, opt-in, read-only turns with strict session evidence. This is NOT
  proof of a native child-agent spawn. Official headless command interfaces
  are supported conservatively. No dynamic shell or arbitrary command.
* ``dispatch()`` — the #48 verified dispatch runner for WorkBuddy/CodeBuddy,
  Claude, Gemini, OpenCode and Hermes. Structured host traces only; safe mode
  never auto-grants tool privileges; hosts with no enforceable read-only mode
  remain blocked by default. (Named ``dispatch`` here because ``run`` was
  already taken by the merged #45 runner; the #48 branch called it ``run``.)
  Do not use this runner with production credentials/data or as a substitute
  for OS sandbox.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

from tools.fs_safety import checked_path

# --- #45 host-turn runner: verified headless adapters only -----------------
HOST_BIN = {"claude": "claude", "gemini": "gemini", "opencode": "opencode"}
UNVERIFIED = ("workbuddy", "hermes", "generic", "chatgpt")
ROLES = {
    "factory": "Prepare a concrete, testable patch proposal, without changing files.",
    "studio": "Review user journey, visual direction, accessibility and product intent without changing files.",
    "qa": "Independently review delivered evidence and regressions without changing files.",
}
MAX_PROMPT = 20000
MAX_LOG = 1024 * 1024
MAX_MESSAGE = 30000

# --- #48 verified dispatch runner: five hosts, six roles -------------------
HOSTS = {
    "workbuddy": "codebuddy",
    "claude": "claude",
    "gemini": "gemini",
    "opencode": "opencode",
    "hermes": "hermes",
}
DISPATCH_ROLES = ("research", "coding", "qa", "automation", "factory", "studio")
MAX_OUTPUT = 1024 * 1024
MAX_TEXT = 4096


def command(host: str, prompt: str) -> list[str]:
    """Allowlisted CLI args, always in host read-only/plan mode."""
    if host not in HOST_BIN:
        raise ValueError("No verified headless CLI adapter for host")
    if host == "claude":
        return ["claude", "-p", prompt, "--output-format", "json",
                "--permission-mode", "plan", "--max-turns", "5"]
    if host == "gemini":
        return ["gemini", "-p", prompt, "--output-format", "stream-json",
                "--approval-mode", "plan"]
    return ["opencode", "run", "--agent", "plan", "--format", "json", prompt]


def _objects(raw: bytes) -> list[dict]:
    text = raw.decode("utf-8", errors="replace").strip()
    if not text:
        return []
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            return [obj]
    except ValueError:
        pass
    events = []
    for line in text.splitlines():
        try:
            obj = json.loads(line)
            if isinstance(obj, dict):
                events.append(obj)
        except ValueError:
            continue
    return events[:2000]


def parse(host: str, raw: bytes, exit_code: int) -> dict:
    """Evidence: distinct host session/turn only, not child-agent ancestry."""
    if len(raw) > MAX_LOG:
        return {"status": "INCONCLUSIVE", "reason": "OUTPUT_TOO_LARGE"}
    events = _objects(raw)
    message = ""
    session = None
    ended = False
    rejected = False
    if host == "claude":
        result = next((e for e in events if e.get("type") == "result"), {})
        message = result.get("result", "")
        session = result.get("session_id")
        ended = result.get("subtype") == "success" and result.get("is_error") is False
        rejected = result.get("is_error") is True
    elif host == "gemini":
        init_ids = {e.get("session_id") for e in events
                    if e.get("type") == "init" and e.get("session_id")}
        if len(init_ids) > 1:
            return {"status": "INCONCLUSIVE", "reason": "CONFLICTING_SESSION_IDS"}
        for event in events:
            if event.get("type") == "init":
                session = event.get("session_id")
            if event.get("type") == "result":
                ended = event.get("status") in ("success", "completed") and not event.get("error")
                message = event.get("response", "")
                if not message and isinstance(event.get("result"), str):
                    message = event["result"]
            if event.get("type") == "error":
                rejected = True
    elif host == "opencode":
        ids = {e.get("sessionID") for e in events if e.get("sessionID")}
        if len(ids) > 1:
            return {"status": "INCONCLUSIVE", "reason": "CONFLICTING_SESSION_IDS"}
        parts = []
        for event in events:
            session = session or event.get("sessionID")
            part = event.get("part") if isinstance(event.get("part"), dict) else {}
            if event.get("type") == "text" and isinstance(part.get("text"), str):
                parts.append(part["text"])
            if event.get("type") == "step_finish":
                ended = part.get("reason") in ("stop", "end_turn", "end")
            if event.get("type") == "error":
                rejected = True
        message = "\n".join(parts)
    else:
        return {"status": "NOT_RUN", "reason": "UNSUPPORTED_HOST"}
    if not isinstance(message, str):
        message = ""
    if not isinstance(session, str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{8,128}", session):
        session = None
    ok = (exit_code == 0 and ended and bool(message.strip()) and bool(session)
          and not rejected)
    status = "COMPLETED" if ok else (
        "FAILED" if exit_code != 0 or rejected else "INCONCLUSIVE")
    return {
        "status": status,
        "reason": "HOST_TURN_OBSERVED" if ok else "HOST_TURN_NOT_CORRELATED",
        "output": message[:MAX_MESSAGE],
        "thread_ids": [session] if ok else [],
        "host_session_id": session,
        "native_child_agents": "NOT_VERIFIED",
        "host_event_count": len(events),
        "stdout_sha256": hashlib.sha256(raw).hexdigest(),
    }


def _launch(argv: list[str], workspace: Path, timeout: int):
    """Bound stdout memory and terminate the full process tree on timeout."""
    process = None
    # stdout/stderr never pass to shared stdout, and never remain as raw temp files.
    with tempfile.TemporaryFile() as output, tempfile.TemporaryFile() as errors:
        try:
            process = subprocess.Popen(
                argv, cwd=workspace, stdin=subprocess.DEVNULL,
                stdout=output, stderr=errors,
                start_new_session=os.name != "nt",
                creationflags=(subprocess.CREATE_NEW_PROCESS_GROUP
                               if os.name == "nt" else 0),
            )
            process.wait(timeout=timeout)
            output.seek(0)
            errors.seek(0)
            return {"status": "EXITED", "code": process.returncode,
                    "stdout": output.read(MAX_LOG + 1), "stderr": errors.read(4096)}
        except subprocess.TimeoutExpired:
            if process is not None:
                if os.name == "nt":
                    try:
                        subprocess.run(["taskkill", "/PID", str(process.pid),
                                        "/T", "/F"], capture_output=True,
                                       timeout=10, check=False,
                                       stdin=subprocess.DEVNULL)
                    except (OSError, subprocess.TimeoutExpired):
                        process.kill()
                else:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                if process.poll() is None:
                    process.kill()
                process.wait()
            return {"status": "TIMEOUT"}
        except OSError:
            if process is not None and process.poll() is None:
                process.kill()
                process.wait()
            return {"status": "SPAWN_ERROR"}


def run(host: str, role: str, prompt: str, workspace: Path, timeout=300,
        *, authorized=False) -> dict:
    """Never call a model unless the caller explicitly authorizes inference."""
    if role not in ROLES:
        raise ValueError("Unknown CHEF role")
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > MAX_PROMPT:
        raise ValueError("Invalid prompt")
    if not 1 <= timeout <= 1800:
        raise ValueError("Timeout must be 1..1800 seconds")
    workspace = checked_path(Path(workspace).expanduser().absolute())
    if not workspace.is_dir():
        raise ValueError("Existing workspace required")
    if host not in HOST_BIN:
        return {"host": host, "status": "NOT_RUN", "reason": "NO_VERIFIED_HEADLESS_ADAPTER",
                "native_child_agents": "NOT_VERIFIED"}
    binary = shutil.which(HOST_BIN[host])
    if not binary:
        return {"host": host, "status": "NOT_RUN", "reason": "HOST_CLI_MISSING",
                "native_child_agents": "NOT_VERIFIED"}
    if not authorized:
        return {"host": host, "status": "NOT_RUN", "reason": "INFERENCE_CONSENT_REQUIRED",
                "native_child_agents": "NOT_VERIFIED"}
    text = (ROLES[role] + "\n\nCHEF host turn; do not call tools that write,"
            " publish, deploy, spend money, modify credentials, or launch child agents."
            " Return concrete evidence, not a fabricated PASS.\n\nTASK:\n" + prompt)
    outcome = _launch(command(host, text), workspace, timeout)
    if outcome["status"] != "EXITED":
        return {"host": host, "status": "FAILED", "reason": outcome["status"],
                "native_child_agents": "NOT_VERIFIED"}
    result = parse(host, outcome["stdout"], outcome["code"])
    return {"host": host, **result, "exit_code": outcome["code"],
            "scope": "read_only_plan", "model_invocation": "ATTEMPTED"}


def _safe_workspace(value):
    path = checked_path(Path(value).expanduser().absolute())
    if not path.is_dir():
        raise ValueError("Workspace must exist")
    return path


def _role_prompt(role, objective):
    if role not in DISPATCH_ROLES or not isinstance(objective, str) or not 1 <= len(objective.strip()) <= 10000:
        raise ValueError("Invalid role or objective")
    return (
        f"CHEF / {role.upper()} — read-only research and planning invocation. "
        "Do not edit or create files, run arbitrary commands, deploy, publish, "
        "change permissions or access secret material. Return concrete evidence "
        "from this isolated workspace and explicitly state unverified items. "
        "This is one independent host session, NOT proof of native child-agent spawn.\n\n"
        + objective
    )


def build(host, role, objective, workspace, *, allow_risky_host=False):
    """Build argv WITHOUT shell. Preview never executes a CLI or spends quota."""
    if host not in HOSTS:
        raise ValueError("Unsupported host")
    project = _safe_workspace(workspace)
    prompt = _role_prompt(role, objective)
    # WorkBuddy requires -y for permissioned tools in headless mode; Hermes
    # can attach a gateway with toolsets from user configuration. Neither is
    # auto-authorized in default safe mode.
    if host in ("workbuddy", "hermes") and not allow_risky_host:
        return {"host": host, "role": role, "status": "HOST_PERMISSION_REVIEW_REQUIRED",
                "reason": "Read-only tool policy cannot be independently enforced by this adapter",
                "executable": HOSTS[host], "cwd": str(project),
                "command": None, "mode": "NOT_RUN"}
    if host == "workbuddy":
        cmd = ["codebuddy", "--print", "--output-format", "json",
               "--permission-mode", "plan",
               "--disallowedTools", "Bash,Write,Edit,MultiEdit,NotebookEdit",
               "-y"]
        stdin = prompt
    elif host == "claude":
        cmd = ["claude", "--print", "--output-format", "json",
               "--permission-mode", "plan", "--max-turns", "6"]
        stdin = prompt
    elif host == "gemini":
        cmd = ["gemini", "--prompt", prompt, "--output-format", "stream-json",
               "--approval-mode", "plan"]
        stdin = None
    elif host == "opencode":
        cmd = ["opencode", "run", "--agent", "plan", "--format", "json",
               "--archived", prompt]
        stdin = None
    else:
        cmd = ["hermes", "chat", "--oneshot", "--query-file", "-",
               "--format", "stream-json"]
        stdin = prompt
    return {"host": host, "role": role, "status": "READY_FOR_EXPLICIT_AUTHORIZATION",
            "command": cmd, "stdin": stdin, "cwd": str(project),
            "permission_boundary": "HOST_POLICY_NOT_OS_SANDBOX",
            "native_subagent": "NOT_VERIFIED"}


def _structured(stdout, host, exit_code):
    """Never turn a plain text assertion into a completed host invocation."""
    try:
        if host in ("claude", "workbuddy"):
            obj = json.loads(stdout)
            if not isinstance(obj, dict):
                raise ValueError("Not an object")
            sid = obj.get("session_id")
            message = obj.get("result")
            bad = obj.get("is_error", False)
            if obj.get("type") not in (None, "result"):
                raise ValueError("Wrong result event")
            success = exit_code == 0 and bad is False and isinstance(message, str) and bool(message.strip())
        else:
            items = [json.loads(line) for line in stdout.splitlines() if line.strip()]
            if not items or not all(isinstance(x, dict) for x in items):
                raise ValueError("No JSONL result")
            sid = None
            message = None
            success = False
            if host == "hermes":
                final = [x for x in items if x.get("type") == "result"]
                if final:
                    end = final[-1]
                    sid = end.get("session_id")
                    message = end.get("text")
                    success = exit_code == 0 and end.get("exit_code") == 0 and not end.get("error")
            elif host == "gemini":
                init = [x for x in items if x.get("type") == "init"]
                final = [x for x in items if x.get("type") == "result"]
                if init and final:
                    sid = init[0].get("session_id")
                    end = final[-1]
                    message = end.get("response")
                    if not isinstance(message, str):
                        chunks = [x.get("content") for x in items
                                  if x.get("type") == "message" and x.get("role") == "assistant"]
                        message = "\n".join(c for c in chunks if isinstance(c, str))
                    success = exit_code == 0 and not end.get("error") and end.get("status") not in ("error", "failed")
            elif host == "opencode":
                finish = [x for x in items if x.get("type") == "step_finish"]
                chunks = [x.get("part", {}) for x in items if x.get("type") == "text"]
                if finish:
                    sid = finish[-1].get("part", {}).get("sessionID")
                    message = "\n".join(c.get("text", "") for c in chunks if isinstance(c, dict))
                    success = exit_code == 0 and finish[-1].get("part", {}).get("reason") in ("stop", "completed")
        if not isinstance(sid, str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{5,128}", sid):
            return {"status": "INCONCLUSIVE", "reason": "NO_ATTRIBUTABLE_SESSION"}
        if not success or not isinstance(message, str) or not message.strip():
            return {"status": "FAIL" if exit_code else "INCONCLUSIVE",
                    "reason": "INCOMPLETE_OR_UNRECOGNIZED_RESULT"}
        return {"status": "COMPLETED", "session_id": sid, "output": message[:MAX_TEXT],
                "output_truncated": len(message) > MAX_TEXT}
    except (TypeError, ValueError, AttributeError):
        return {"status": "INCONCLUSIVE", "reason": "UNRECOGNIZED_HOST_TRACE"}


def _terminate(process):
    if process.poll() is not None:
        return
    if os.name != "nt":
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            process.kill()
    else:
        try:
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                           capture_output=True, timeout=10, check=False,
                           stdin=subprocess.DEVNULL)
        except (OSError, subprocess.TimeoutExpired):
            process.kill()


def dispatch(host, role, objective, workspace, *, consent=False, allow_risky_host=False,
             timeout=180):
    """#48 verified dispatch. Without consent only a redacted preview is returned.

    Same behavior as the #48 branch's ``run()``; renamed to ``dispatch()``
    because the merged #45 host-turn runner already owns the ``run`` name.
    Prompts for Claude/CodeBuddy/Hermes travel over stdin, never in argv.
    """
    if not 10 <= timeout <= 900:
        raise ValueError("Timeout outside safe bounds")
    spec = build(host, role, objective, workspace, allow_risky_host=allow_risky_host)
    preview = {"host": host, "role": role, "status": spec["status"],
               "cwd": spec["cwd"], "runtime_evidence": "NOT_RUN"}
    if spec["command"] is None:
        preview["reason"] = spec["reason"]
        return preview
    # No prompt in returned preview; keep sensitive prompts out of command logs.
    redacted_prompt = _role_prompt(role, objective)
    preview["argv_preview"] = [
        "<PROMPT_REDACTED>" if arg == redacted_prompt else arg
        for arg in spec["command"]
    ]
    if not consent:
        return preview
    binary = shutil.which(HOSTS[host])
    if not binary:
        return {**preview, "status": "NOT_RUN", "reason": "HOST_CLI_NOT_FOUND"}
    argv = [binary, *spec["command"][1:]]
    process = None
    try:
        process = subprocess.Popen(
            argv, cwd=spec["cwd"], stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            start_new_session=os.name != "nt",
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
            env={**os.environ, "CODEBUDDY_CODE_DISABLE_BACKGROUND_TASKS": "1"},
        )
        stdout, stderr = process.communicate(input=spec["stdin"], timeout=timeout)
        if not isinstance(stdout, str):
            return {**preview, "status": "INCONCLUSIVE", "reason": "HOST_STDOUT_UNREADABLE"}
        if len(stdout.encode("utf-8", errors="replace")) > MAX_OUTPUT:
            return {**preview, "status": "FAIL", "reason": "HOST_OUTPUT_TOO_LARGE"}
        parsed = _structured(stdout, host, process.returncode)
        return {"host": host, "role": role, **parsed,
                "runtime_evidence": "CLI_TRACE" if parsed["status"] == "COMPLETED" else "UNVERIFIED",
                "native_subagent": "NOT_VERIFIED", "sandbox": "HOST_POLICY_ONLY",
                "exit_code": process.returncode}
    except subprocess.TimeoutExpired:
        _terminate(process)
        process.communicate()
        return {**preview, "status": "FAIL", "reason": "HOST_TIMEOUT"}
    except OSError:
        return {**preview, "status": "FAIL", "reason": "HOST_PROCESS_ERROR"}
    except UnicodeError:
        return {**preview, "status": "INCONCLUSIVE", "reason": "HOST_ENCODING_ERROR"}


def main(argv=None):
    p = argparse.ArgumentParser(
        description="CHEF host turn / verified dispatch, no native child-spawn claims")
    p.add_argument("--host", required=True)
    p.add_argument("--role", choices=sorted(set(ROLES) | set(DISPATCH_ROLES)),
                   required=True)
    p.add_argument("--prompt", required=True)
    p.add_argument("--workspace", type=Path, required=True)
    p.add_argument("--timeout", type=int, default=300)
    p.add_argument("--authorize-inference", action="store_true",
                   help="opt in to a potentially paid model request via the host-turn runner")
    p.add_argument("--allow-live", action="store_true",
                   help="explicitly authorize one real model query via the verified dispatch runner")
    p.add_argument("--allow-host-permissions", action="store_true",
                   help="separate high-risk opt-in for WorkBuddy/Hermes: host tools may have broad access")
    args = p.parse_args(argv)
    if args.allow_live or args.allow_host_permissions:
        try:
            result = dispatch(args.host, args.role, args.prompt, args.workspace,
                              consent=args.allow_live,
                              allow_risky_host=args.allow_host_permissions,
                              timeout=args.timeout)
        except (ValueError, OSError):
            print(json.dumps({"status": "FAIL", "reason": "INVALID_OR_UNSAFE_INPUT"}))
            return 2
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0 if result["status"] in ("READY_FOR_EXPLICIT_AUTHORIZATION",
                                          "COMPLETED") else 2
    if args.authorize_inference:
        try:
            result = run(args.host, args.role, args.prompt, args.workspace,
                         args.timeout, authorized=True)
        except (OSError, ValueError):
            print(json.dumps({"status": "FAIL", "reason": "INVALID_INPUT"}))
            return 1
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0 if result.get("status") == "COMPLETED" else 2
    # No consent flag: safe dispatch preview only; never invokes a model.
    try:
        result = dispatch(args.host, args.role, args.prompt, args.workspace,
                          timeout=args.timeout)
    except (ValueError, OSError):
        print(json.dumps({"status": "FAIL", "reason": "INVALID_OR_UNSAFE_INPUT"}))
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["status"] in ("READY_FOR_EXPLICIT_AUTHORIZATION",
                                     "HOST_PERMISSION_REVIEW_REQUIRED",
                                     "COMPLETED") else 2


if __name__ == "__main__":
    raise SystemExit(main())
