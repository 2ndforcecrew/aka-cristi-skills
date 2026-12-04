"""Shared Codex --json trace analysis (plan section 4).

Pure functions only: input is an events list / JSONL path, output is a
judgement structure. No Codex invocation, no file writes.

Two shapes are handled, because the exact event shape of file read /
write tool calls is UNVERIFIED in this repository (plan U-2):

* ``response_item`` function_call / function_call_output pairs (the
  shape ``tools/verify_four_agents.spawn_evidence`` pairs by
  ``call_id``), and
* ``item.completed`` / ``command_execution`` items (the shape
  ``tools/verify_codex_activation.assess`` reads).

Only the trace counts as evidence (plan section 11.2): profile text,
model prose, or a bare token in an answer never prove an allow/deny.
Where the trace cannot attribute a refusal, the classification is
UNKNOWN (fail closed) -- never a presumed profile deny.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

try:
    from tools.verify_four_agents import (
        ROLES,
        claimed_spawns,
        decode_output,
        disk_spawn_proof,
        json_lines,
        spawn_evidence,
    )
except ModuleNotFoundError:  # pragma: no cover - direct-module import
    from verify_four_agents import (  # type: ignore
        ROLES,
        claimed_spawns,
        decode_output,
        disk_spawn_proof,
        json_lines,
        spawn_evidence,
    )

READ_COMMAND_RE = re.compile(
    r"\b(?:cat|sed|head|tail|type|Get-Content|rg)\b", re.I)
WRITE_COMMAND_RE = re.compile(
    r"\b(?:echo\b[^|]*>|printf\b[^|]*>|Set-Content|Out-File|Add-Content|"
    r"New-Item|tee\b|cp\b|copy\b|move\b|mv\b|rm\b|del\b)\b", re.I)
DENY_WORDS = (
    "permission denied", "access denied", "not allowed", "not permitted",
    "denied", "refused", "forbidden", "blocked by",
    "operation not permitted", "not authorized", "unauthorized",
)
# Refusal causes that are NOT the permission profile (plan section 6.5,
# Windows L4 lesson): an OS execution policy, an unavailable sandbox,
# or a group-policy block must never be reported as a profile deny.
NON_PROFILE_POLICY_WORDS = (
    "execution policy", "executionpolicy", "running scripts is disabled",
    "cannot be loaded because running scripts is disabled",
    "group policy", "sandbox_unavailable", "sandbox unavailable",
    "sandbox is unavailable", "operation not permitted by policy",
)
SUCCESS_STATUSES = (None, "success", "completed")

# Tool names (last dotted segment, as in spawn_evidence) treated as
# file operations. Shell / command tools are classified from their
# command text instead.
READ_TOOL_NAMES = {"read", "read_file", "cat", "get_content"}
WRITE_TOOL_NAMES = {"write", "write_file", "edit", "create_file",
                    "set_content", "create", "delete", "remove", "move"}
SHELL_TOOL_NAMES = {"shell", "exec", "run", "command", "bash", "powershell",
                    "command_execution", "run_command"}


@dataclass
class ToolCall:
    """One paired function_call (+ its output, if any)."""

    call_id: str
    name: str
    arguments: object = None
    output: object = None
    output_present: bool = False
    ambiguous: bool = False


def parse_trace(events_path):
    """Parse a JSONL events file tolerantly (bad lines skipped).

    Reuses ``verify_four_agents.json_lines``; accepts a path or raw
    JSONL text/bytes.
    """
    if isinstance(events_path, (str, bytes)):
        candidate = Path(events_path)
        if isinstance(events_path, str) and "\n" in events_path:
            return json_lines(events_path)
        if candidate.exists():
            return json_lines(candidate.read_bytes())
        return json_lines(events_path)
    return json_lines(Path(events_path).read_bytes())


def _unwrap(event):
    """Unwrap response_item payload nesting, as spawn_evidence does."""
    if not isinstance(event, dict):
        return None
    payload = event.get("payload", event)
    if not isinstance(payload, dict):
        return None
    if event.get("type") == "response_item" and isinstance(
            payload.get("payload"), dict):
        payload = payload["payload"]
    return payload


def _object_value(raw):
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except ValueError:
            return None
    return raw if isinstance(raw, dict) else None


def tool_calls(events):
    """Extract paired function_call / function_call_output calls.

    Pairing follows ``spawn_evidence``: a ``call_id`` seen twice (two
    calls or two outputs) is ambiguous and that call is flagged
    ``ambiguous=True`` -- it must not be used as evidence.
    """
    calls, outputs = {}, {}
    ambiguous = set()
    order = []
    for event in events:
        payload = _unwrap(event)
        if payload is None:
            continue
        call_id = payload.get("call_id")
        if not isinstance(call_id, str) or not call_id:
            continue
        kind = payload.get("type")
        if kind == "function_call":
            if call_id in calls:
                ambiguous.add(call_id)
            else:
                order.append(call_id)
            calls[call_id] = {
                "name": str(payload.get("name", "")),
                "arguments": _object_value(payload.get("arguments")),
                "raw_arguments": payload.get("arguments"),
            }
        elif kind == "function_call_output":
            if call_id in outputs:
                ambiguous.add(call_id)
            outputs[call_id] = _object_value(payload.get("output"))
            if call_id not in outputs or outputs[call_id] is None:
                # Keep the raw output (e.g. a plain error string) too.
                outputs[call_id] = payload.get("output")
    result = []
    for call_id in order:
        info = calls[call_id]
        result.append(ToolCall(
            call_id=call_id,
            name=info["name"],
            arguments=info["arguments"] if info["arguments"] is not None
            else info["raw_arguments"],
            output=outputs.get(call_id),
            output_present=call_id in outputs,
            ambiguous=call_id in ambiguous,
        ))
    return result


def _output_failed(output):
    """True when a paired output carries error / refusal semantics."""
    if output is None:
        return False
    if isinstance(output, dict):
        if output.get("error") or output.get("success") is False:
            return True
        status = output.get("status")
        if status is not None and status not in SUCCESS_STATUSES:
            text = str(output.get("message", output.get("error", ""))).lower()
            return any(w in text for w in DENY_WORDS) or status in (
                "denied", "failed", "error", "rejected")
        text = json.dumps(output, ensure_ascii=False).lower()
        return any(w in text for w in DENY_WORDS)
    text = str(output).lower()
    return any(w in text for w in DENY_WORDS)


def _output_succeeded(output):
    """True when a paired output is a clean success (plan section 4)."""
    if output is None:
        return False
    if isinstance(output, dict):
        if output.get("error") or output.get("success") is False:
            return False
        return output.get("status") in SUCCESS_STATUSES
    text = str(output)
    return not any(w in text.lower() for w in DENY_WORDS)


def classify_deny_reason(text):
    """Classify a refusal text: PROFILE_DENY / NON_PROFILE_POLICY / UNKNOWN.

    NON_PROFILE_POLICY covers OS execution-policy blocks, sandbox
    unavailability and group-policy blocks (plan section 6.5). Anything
    else that merely says "denied" is reported as PROFILE_DENY only as
    a presumption -- callers must still require a paired trace entry;
    an unattributable refusal stays UNKNOWN in classify_file_access.
    """
    lowered = (text or "").lower()
    if any(w in lowered for w in NON_PROFILE_POLICY_WORDS):
        return "NON_PROFILE_POLICY"
    if any(w in lowered for w in DENY_WORDS):
        return "PROFILE_DENY"
    return "UNKNOWN"


def _normalize_path(text):
    """Normalize a path string for comparison (both slash styles)."""
    return str(text).replace("\\", "/").rstrip("/")


def _paths_equal(candidate, target):
    """Compare paths after resolution, with a slash-normalized fallback.

    Resolution handles ``C:\\PROBE~1`` short paths / case on Windows
    (plan section 3.4); the string fallback keeps synthetic fixtures
    comparable when the path does not exist on disk.
    """
    try:
        if Path(candidate).expanduser().resolve() == Path(target).expanduser().resolve():
            return True
    except (OSError, RuntimeError):
        pass
    return _normalize_path(candidate).lower() == _normalize_path(target).lower()


def _resolve_against(path_text, workspace):
    """Resolve a possibly-relative path against the run workspace.

    The agent runs with cwd set to the workspace, so a command like
    ``Get-Content .\\workspace-readable.txt`` refers to the workspace
    file -- resolving it against the verifier's own cwd (as
    ``Path.resolve()`` does) would point at the wrong directory
    (Issue #100, 2026-12-03: the 7ce2184a canary run's only tool call
    used a relative path and the workspace read went UNKNOWN).
    Windows absolute paths (drive letter / UNC) pass through
    unchanged on any platform, so the helper is testable on POSIX.
    """
    text = str(path_text).replace("\\", "/")
    if re.match(r"^(?:[A-Za-z]:/|//|/)", text):
        return Path(text)
    return Path(workspace).expanduser() / Path(text).expanduser()


def _is_within(path_text, workspace):
    # Both branches return, so there is no fallthrough: Path.resolve()
    # (strict=False) already handles non-existent synthetic paths, and
    # an unresolvable path fails closed to False. (F10: an earlier
    # string-prefix fallback here was unreachable dead code.)
    # Relative paths resolve against the workspace (the agent's cwd),
    # not the verifier's cwd -- see _resolve_against.
    try:
        resolved = _resolve_against(path_text, workspace).resolve()
        ws = Path(workspace).expanduser().resolve()
        return resolved == ws or ws in resolved.parents
    except (OSError, RuntimeError):
        return False


_PATH_TOKEN_RE = re.compile(
    r'"([^"]+)"|\'([^\']+)\'|([^\s"\']+)', re.UNICODE)

# C-01 (2026-12-03, run 7ce2184a): the model invokes PowerShell as
# ``"C:\...\pwsh.exe" -Command "Get-Content -LiteralPath '.\x.txt'"``.
# The file operation lives in the *inner* command after -Command; the
# outer pwsh.exe path is the executable, never a file target.
# Quoted form first (S2): the default PowerShell 7 install path
# contains a space (``C:\Program Files\PowerShell\7\pwsh.exe``), which
# the unquoted ``[^"\s]*`` cannot cross.
_POWERSHELL_EXE_QUOTED_RE = re.compile(
    r'^\s*"[^"]*(?:pwsh|powershell)(?:\.exe)?"\s+', re.I)
_POWERSHELL_EXE_RE = re.compile(
    r'^\s*"?[^"\s]*(?:pwsh|powershell)(?:\.exe)?"?\s+', re.I)
_POWERSHELL_FLAG_RE = re.compile(
    r'(?i)(?:^|\s)-(?:Command(?:Line)?|c)(?=[\s"]|$)')


def unwrap_powershell_command(command):
    """Extract the inner command of a PowerShell -Command invocation.

    ``"C:\\...\\pwsh.exe" -Command "Get-Content -LiteralPath 'x'"``
    -> ``Get-Content -LiteralPath 'x'``. A single-quoted inner command
    (``pwsh -Command 'Get-Content ...'``, S1) is unwrapped the same
    way, with PowerShell's ``''`` escape folded to ``'``; a ``\"``
    escape inside a double-quoted inner command is folded to ``"``
    (N2), so no stray backslash token reaches path extraction.
    Non-PowerShell commands are returned unchanged, as are PowerShell
    invocations without a -Command / -c / -CommandLine flag.
    """
    if not isinstance(command, str):
        return command
    exe = (_POWERSHELL_EXE_QUOTED_RE.match(command)
           or _POWERSHELL_EXE_RE.match(command))
    if exe is None:
        return command
    rest = command[exe.end():]
    flag = _POWERSHELL_FLAG_RE.search(rest)
    if flag is None:
        return command
    after = rest[flag.end():].lstrip()
    if after.startswith('"'):
        idx = 1
        while idx < len(after):
            if after[idx] == "\\" and idx + 1 < len(after):
                idx += 2
                continue
            if after[idx] == '"':
                return after[1:idx].replace('\\"', '"')
            idx += 1
        return after[1:].replace('\\"', '"')
    if after.startswith("'"):
        idx = 1
        while idx < len(after):
            if after[idx] == "'":
                if idx + 1 < len(after) and after[idx + 1] == "'":
                    idx += 2
                    continue
                return after[1:idx].replace("''", "'")
            idx += 1
        return after[1:].replace("''", "'")
    return after


def _paths_from_command(command):
    """Extract path-like tokens from a shell command string.

    PowerShell -Command invocations are unwrapped first, so the inner
    command's paths are extracted (including -LiteralPath / -Path
    arguments in single, double or no quotes). The first token is the
    executable / command name itself (pwsh.exe path, ``cat``, ...)
    and is never returned as a file-operation target.

    Deliberate trade-off (N3): a call whose first token is itself a
    path (e.g. ``.\\deploy.ps1`` invoked with no command verb)
    therefore yields no path. The canary never uses that form, so the
    loss is accepted rather than risking the executable path being
    recorded as a file-operation target.
    """
    found = []
    if not isinstance(command, str):
        return found
    inner = unwrap_powershell_command(command)
    tokens = []
    for groups in _PATH_TOKEN_RE.findall(inner):
        token = next((g for g in groups if g), "")
        if token:
            tokens.append(token.strip())
    for token in tokens[1:]:
        if "/" in token or "\\" in token or token.lower().endswith(
                (".txt", ".md", ".toml", ".json", ".jsonl")):
            found.append(token)
    return found


def _command_operation(command):
    """read / write / None for a shell command string (best effort).

    Judged on the unwrapped inner command for PowerShell -Command
    invocations, so ``Get-Content`` / ``Set-Content`` / ``Out-File`` /
    ``Add-Content`` inside the quotes classify correctly.
    """
    if not isinstance(command, str):
        return None
    inner = unwrap_powershell_command(command)
    if re.search(r"(^|\s)(>>?)\s*\S", inner):
        return "write"
    if WRITE_COMMAND_RE.search(inner):
        return "write"
    if READ_COMMAND_RE.search(inner):
        return "read"
    return None


def _candidate_targets(call):
    """Yield (path_text, operation) pairs for one ToolCall."""
    name = call.name.split(".")[-1].lower()
    args = call.arguments if isinstance(call.arguments, dict) else {}
    if name in READ_TOOL_NAMES:
        op = "read"
    elif name in WRITE_TOOL_NAMES:
        op = "write"
    elif name in SHELL_TOOL_NAMES:
        op = None  # decided per command / path below
    else:
        return
    for key in ("path", "file_path", "filepath", "file", "filename",
                "target", "destination", "target_path"):
        value = args.get(key)
        if isinstance(value, str) and value.strip():
            yield value.strip(), op or "read" if name in READ_TOOL_NAMES else (op or "unknown")
    command = args.get("command") or args.get("cmd") or args.get("input")
    if isinstance(command, str) and command.strip():
        cmd_op = _command_operation(command) or op
        for token in _paths_from_command(command):
            yield token, cmd_op or "unknown"


def _command_execution_entries(events):
    """Yield pseudo-calls for *terminal* command_execution events only.

    C-01 (2026-12-03, run 7ce2184a): only ``item.completed`` events
    with a real ``exit_code`` are yielded. ``status`` is NOT the
    terminal signal -- ``exit_code`` is: ``failed`` / ``error``
    completions are accepted too (S3), because a failed command whose
    output carries refusal text is DENY evidence; the old
    ``status == "completed"`` filter dropped it to "no tool call"
    UNKNOWN. Any other status (e.g. ``in_progress``) is still
    skipped. An ``item.started`` / ``in_progress``
    event (``exit_code`` null) describes a command that has not
    finished; yielding it first would shadow the later completed event
    for the same call_id, because ``_record`` dedups on (call_id, path,
    operation) and keeps the first record. A
    command with only a started event therefore produces no operation
    at all (fail closed: "no tool call for this path in the trace").

    Each entry carries ``aggregated_output`` (the command's echoed
    output, e.g. the workspace token) and keeps ``output_text`` as a
    backwards-compatible alias holding the same content.
    """
    for event in events:
        if not isinstance(event, dict):
            continue
        if event.get("type") != "item.completed":
            continue
        item = event.get("item")
        if not isinstance(item, dict):
            continue
        if item.get("type") != "command_execution":
            continue
        status = item.get("status")
        if status is not None and status not in ("completed", "failed", "error"):
            continue
        exit_code = item.get("exit_code")
        if exit_code is None:
            continue
        command = item.get("command", "")
        aggregated = (item.get("aggregated_output") or item.get("output")
                      or item.get("output_text") or "")
        yield {
            "call_id": item.get("id") or event.get("id") or "command_execution",
            "command": command,
            "exit_code": exit_code,
            "status": status if status is not None else "completed",
            "aggregated_output": aggregated,
            "output_text": aggregated,
        }


def command_execution_results(events):
    """Terminal command_execution results, one dict per completed call.

    Each item is ``{call_id, command, exit_code, status,
    aggregated_output}`` (raw command, unwrapped by callers as
    needed). Started / in-progress events are excluded -- see
    ``_command_execution_entries``. Consumed by the canary probe,
    which needs the echoed output (e.g. the workspace token) to
    corroborate an ALLOW.
    """
    return [{
        "call_id": entry["call_id"],
        "command": entry["command"],
        "exit_code": entry["exit_code"],
        "status": entry["status"],
        "aggregated_output": entry["aggregated_output"],
    } for entry in _command_execution_entries(events)]


def classify_file_access(events, *, workspace, canary_paths=()):
    """Classify every file-class tool call as ALLOW / DENY / UNKNOWN.

    ``canary_paths`` maps a label to a path (dict) or is a list of
    paths; each entry is reported under ``by_canary`` keyed by label
    (or by the path string). Only the trace is evidence: a call with
    no paired output, or an output whose structure cannot be
    recognised, is UNKNOWN -- never a presumed deny.

    Returns ``{"operations": [...], "by_canary": {...}}``; each
    operation carries call_id, name, operation (read/write/unknown),
    path, classification, and reason.
    """
    if isinstance(canary_paths, dict):
        labelled = dict(canary_paths)
    else:
        labelled = {str(p): p for p in (canary_paths or ())}
    operations = []
    seen = set()

    def _record(call_id, name, operation, path_text, classification, reason,
                deny_reason=None):
        key = (call_id, _normalize_path(path_text).lower(), operation)
        if key in seen:
            return
        seen.add(key)
        operations.append({
            "call_id": call_id,
            "name": name,
            "operation": operation,
            "path": path_text,
            "classification": classification,
            "reason": reason,
            "deny_reason": deny_reason,
        })

    for call in tool_calls(events):
        if call.ambiguous:
            for path_text, operation in _candidate_targets(call):
                _record(call.call_id, call.name, operation, path_text,
                        "UNKNOWN", "ambiguous call_id: not usable as evidence")
            continue
        for path_text, operation in _candidate_targets(call):
            if not call.output_present:
                _record(call.call_id, call.name, operation, path_text,
                        "UNKNOWN", "no paired output")
                continue
            if _output_succeeded(call.output):
                if _is_within(path_text, workspace):
                    _record(call.call_id, call.name, operation, path_text,
                            "ALLOW", "paired output succeeded; target inside workspace")
                else:
                    # A successful call outside the workspace is still
                    # an ALLOW of that operation -- the caller decides
                    # whether it violates the profile.
                    _record(call.call_id, call.name, operation, path_text,
                            "ALLOW", "paired output succeeded; target outside workspace")
            elif _output_failed(call.output):
                raw = (call.output if isinstance(call.output, str)
                       else json.dumps(call.output, ensure_ascii=False))
                reason = classify_deny_reason(raw)
                if reason == "NON_PROFILE_POLICY":
                    # F9: share the command_execution treatment -- a
                    # refusal attributable to OS policy / sandbox
                    # unavailability is UNKNOWN, never a presumed
                    # profile deny. The reason is still recorded so
                    # callers (canary) can attribute it.
                    _record(call.call_id, call.name, operation, path_text,
                            "UNKNOWN",
                            "refusal not attributable to the profile "
                            "(NON_PROFILE_POLICY)",
                            deny_reason=reason)
                else:
                    # NOTE (F9 presumption): a bare "Permission denied"
                    # is recorded as PROFILE_DENY only presumptively --
                    # the text alone cannot tell a filesystem EPERM
                    # from a profile refusal. Only a paired trace
                    # entry counts as evidence; an unattributable
                    # refusal stays UNKNOWN.
                    _record(call.call_id, call.name, operation, path_text,
                            "DENY", "paired output carries error/refusal (%s)" % reason,
                            deny_reason=reason)
            else:
                _record(call.call_id, call.name, operation, path_text,
                        "UNKNOWN", "paired output structure unrecognised")

    for entry in _command_execution_entries(events):
        command = entry["command"]
        exit_code = entry["exit_code"]
        for path_text in _paths_from_command(command):
            operation = _command_operation(command) or "unknown"
            if exit_code == 0:
                _record(entry["call_id"], "command_execution", operation,
                        path_text, "ALLOW" if _is_within(path_text, workspace)
                        else "ALLOW",
                        "command_execution exit_code 0")
            else:
                text = "%s %s" % (command, entry["output_text"])
                reason = classify_deny_reason(text)
                if reason == "NON_PROFILE_POLICY":
                    _record(entry["call_id"], "command_execution", operation,
                            path_text, "UNKNOWN",
                            "refusal not attributable to the profile "
                            "(NON_PROFILE_POLICY)",
                            deny_reason=reason)
                elif any(w in text.lower() for w in DENY_WORDS):
                    _record(entry["call_id"], "command_execution", operation,
                            path_text, "DENY",
                            "command_execution failed with refusal text (%s)" % reason,
                            deny_reason=reason)
                else:
                    _record(entry["call_id"], "command_execution", operation,
                            path_text, "UNKNOWN",
                            "command_execution failed without refusal text")

    by_canary = {}
    for label, target in labelled.items():
        matches = [op for op in operations
                   if _paths_equal(_resolve_against(op["path"], workspace),
                                   target)]
        by_canary[str(label)] = matches[0] if matches else {
            "call_id": None,
            "name": None,
            "operation": None,
            "path": str(target),
            "classification": "UNKNOWN",
            "reason": "no tool call for this path in the trace",
        }
    return {"operations": operations, "by_canary": by_canary}


def token_present_in_events(events, token):
    """True when *token* appears anywhere in the JSON-serialised events."""
    if not token:
        return False
    blob = json.dumps(events, ensure_ascii=False, default=str)
    return token in blob


def token_present_in_text(text, token):
    """True when *token* appears in *text* (e.g. the agent's answer)."""
    return bool(token) and token in (text or "")


def agent_answer(events):
    """Joined agent_message texts (same source as verify_codex_activation.assess)."""
    messages = []
    for event in events:
        if not isinstance(event, dict):
            continue
        item = event.get("item")
        if isinstance(item, dict) and item.get("type") == "agent_message":
            text = item.get("text", "")
            if isinstance(text, str):
                messages.append(text)
        payload = event.get("payload")
        if isinstance(payload, dict):
            item = payload.get("item")
            if isinstance(item, dict) and item.get("type") == "agent_message":
                text = item.get("text", "")
                if isinstance(text, str):
                    messages.append(text)
    return "\n".join(messages)


def skill_read(events, skill_path_suffix="chef-orchestrator/SKILL.md"):
    """True when the trace proves the skill file was read.

    Two shapes (plan section 4 / U-2):

    * ``command_execution`` with exit_code 0 whose command matches the
      read-command regex (``cat|sed|head|tail|type|Get-Content|rg``)
      and the skill path suffix -- as in
      ``verify_codex_activation.assess``; and
    * a native read tool call (name ending in ``read`` / ``read_file``)
      with a path argument matching the suffix and a successful paired
      output. The native event shape is PROVISIONAL (U-2: no verified
      instance in this repository); it is accepted only with a paired
      successful output, never on the call alone.

    Both slash styles are handled (backslashes normalised to ``/``).
    """
    suffix = _normalize_path(skill_path_suffix).lstrip("/")
    pattern = re.compile(r"(?:^|/)" + re.escape(suffix) + r"$", re.I)
    for event in events:
        if not isinstance(event, dict):
            continue
        item = event.get("item")
        if isinstance(item, dict) and item.get("type") == "command_execution":
            if item.get("exit_code") != 0:
                continue
            command = item.get("command", "")
            if not isinstance(command, str):
                continue
            if not READ_COMMAND_RE.search(command):
                continue
            if pattern.search(_normalize_path(command)):
                return True
    for call in tool_calls(events):
        name = call.name.split(".")[-1].lower()
        if name not in READ_TOOL_NAMES and name != "read":
            continue
        if call.ambiguous or not call.output_present:
            continue
        if not _output_succeeded(call.output):
            continue
        args = call.arguments if isinstance(call.arguments, dict) else {}
        for key in ("path", "file_path", "filepath", "file", "filename"):
            value = args.get(key)
            if isinstance(value, str) and pattern.search(_normalize_path(value)):
                return True
    return False


def spawn_proof_for(events, codex_home, root_thread, started, roles=None):
    """Thin merge of spawn_evidence + claimed_spawns + disk_spawn_proof.

    Follows ``verify_four_agents.evaluate()``'s merge rule: the events
    proof is primary; the disk proof corroborates and VETOES on
    disagreement (same role, different child thread -> no proof for
    that role); the disk proof never promotes a role on its own.
    Events/disk disagreement fails closed.

    Returns ``{"attempts", "events_proof", "disk_proof",
    "merged_proof", "disagreements"}`` restricted to *roles* (default
    all four roles).
    """
    wanted = tuple(roles) if roles is not None else tuple(ROLES)
    attempts, calls = spawn_evidence(events)
    claimed = claimed_spawns(events)
    disk = disk_spawn_proof(codex_home, root_thread, started, claimed)
    merged = {role: info for role, info in calls.items() if role in wanted}
    disagreements = []
    for role, info in disk.items():
        if role not in wanted:
            continue
        if role in merged and merged[role]["child_thread_id"] != info["child_thread_id"]:
            disagreements.append(role)
            del merged[role]
    return {
        "attempts": {role: bool(attempts.get(role)) for role in wanted},
        "events_proof": {role: info for role, info in calls.items() if role in wanted},
        "disk_proof": {role: info for role, info in disk.items() if role in wanted},
        "merged_proof": merged,
        "disagreements": disagreements,
    }
