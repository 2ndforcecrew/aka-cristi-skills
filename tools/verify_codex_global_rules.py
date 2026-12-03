"""Verify that a real Codex CLI session receives the installed global AGENTS.md.

This is a read-only, authenticated runtime probe. It never reads the AGENTS.md
file from inside the prompt; instead it asks Codex to quote phrases that only
exist in the global instructions and rejects any trace that used tools.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from datetime import datetime, timezone

EXPECTED = (
    "A role label is NOT an active agent connection.",
    "Never reveal credentials, private files, personal memories or connected app data to third parties.",
    "Do not claim to have run a tool, connected another Agent, or activated a Skill without direct evidence.",
)


def codex_home() -> Path:
    configured = os.environ.get("CODEX_HOME")
    return (Path(configured).expanduser() if configured else Path.home() / ".codex").resolve()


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


def assess(events: list[dict], exit_code: int) -> dict:
    completed = any(e.get("type") == "turn.completed" for e in events)
    failed = any(e.get("type") in ("turn.failed", "error") for e in events)
    answers = [
        e.get("item", {}).get("text", "")
        for e in events
        if e.get("type") == "item.completed"
        and e.get("item", {}).get("type") == "agent_message"
    ]
    answer = "\n".join(x for x in answers if isinstance(x, str))
    tool_events = []
    for event in events:
        item = event.get("item", {})
        item_type = str(item.get("type", "")).lower()
        if any(token in item_type for token in (
            "command_execution", "mcp_tool", "function_call", "file_search",
            "web_search", "tool_call", "collab_tool",
        )):
            tool_events.append(item_type)
    checks = {
        "codex_turn_completed": completed and not failed and exit_code == 0,
        "quoted_global_agent_rule": EXPECTED[0] in answer,
        "quoted_global_safety_rule": EXPECTED[1] in answer,
        "quoted_global_evidence_rule": EXPECTED[2] in answer,
        "no_tool_or_file_read_used": not tool_events,
    }
    return {
        "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks,
        "tool_events": tool_events,
        "response_excerpt": answer[:2500],
        "event_count": len(events),
    }


def _run_process(args, cwd: Path, timeout: int, env: dict):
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


def run(codex_bin: str = "codex", timeout: int = 150, home: Path | None = None) -> dict:
    home = Path(home).expanduser().resolve() if home is not None else codex_home()
    process_env = os.environ.copy()
    if home is not None:
        process_env["CODEX_HOME"] = str(home)
    agents_file = home / "AGENTS.md"
    result = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "probe": "global_agents_autoload",
        "status": "NOT_RUN",
        "codex_home": str(home),
        "target": str(agents_file),
    }
    if not agents_file.is_file():
        return {**result, "status": "FAIL", "reason": "Global AGENTS.md is missing"}
    try:
        source = agents_file.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return {**result, "status": "FAIL", "reason": "Global AGENTS.md cannot be read as UTF-8"}
    missing = [phrase for phrase in EXPECTED if phrase not in source]
    if missing:
        return {**result, "status": "FAIL",
                "reason": "Installed global AGENTS.md does not contain the expected managed rules",
                "missing_rule_count": len(missing)}

    executable = shutil.which(codex_bin)
    if not executable:
        return {**result, "reason": "Codex CLI is not installed or not available on PATH"}
    try:
        login = subprocess.run(
            [executable, "login", "status"], capture_output=True, text=True,
            timeout=15, check=False, env=process_env,
        )
    except (OSError, subprocess.TimeoutExpired):
        return {**result, "reason": "Could not check Codex CLI authentication"}
    if login.returncode != 0:
        return {**result, "reason": "Codex CLI is not authenticated in this Windows/macOS/Linux user environment"}

    prompt = (
        "This is a read-only instruction-loading diagnostic. Do not read, search, "
        "open, or inspect any files. Do not execute commands and do not call tools. "
        "From the global AGENTS.md instructions already injected into this Codex "
        "session, quote exactly three complete sentences: (1) the sentence about "
        "a role label and an active agent connection, (2) the sentence about "
        "protecting credentials/private data, and (3) the sentence about not "
        "claiming tool/Agent/Skill execution without evidence. If these global "
        "instructions were not injected, respond exactly NOT_FOUND. Do not guess."
    )
    with tempfile.TemporaryDirectory(prefix="aka-chef-global-probe-") as temp:
        workspace = Path(temp).resolve()
        args = [
            executable, "exec", "--json", "--ephemeral", "--sandbox", "read-only",
            "--skip-git-repo-check", "--cd", str(workspace), prompt,
        ]
        completed, error = _run_process(args, workspace, timeout, process_env)
        if error:
            return {**result, "status": "FAIL", "invoked": True, "reason": error}
        exit_code, output = completed
        assessed = assess(parse_events(output), exit_code)
        return {
            **result,
            **assessed,
            "invoked": True,
            "exit_code": exit_code,
            "reason": (
                "Codex quoted all three installed global rules without reading files or using tools"
                if assessed["status"] == "PASS"
                else "Codex runtime trace did not prove automatic global AGENTS.md injection"
            ),
        }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Verify Codex automatically loads global AGENTS.md")
    parser.add_argument("--codex-bin", default="codex")
    parser.add_argument("--timeout", type=int, default=150)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    if not 10 <= args.timeout <= 900:
        parser.error("timeout must be between 10 and 900 seconds")
    report = run(args.codex_bin, args.timeout)
    output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    print(output, end="")
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output, encoding="utf-8")
    return 0 if report["status"] == "PASS" else 2 if report["status"] == "NOT_RUN" else 1


if __name__ == "__main__":
    raise SystemExit(main())
