"""Offline tests for tools/codex_trace_assert.py (plan section 12.1).

Synthetic events in the style of tests/test_verify_four_agents_evidence.py.
No real Codex runs.
"""
import hashlib
import json
import tempfile
import time
import unittest
from pathlib import Path

from tools.codex_trace_assert import (
    _paths_from_command,
    agent_answer,
    classify_deny_reason,
    classify_file_access,
    command_execution_results,
    parse_trace,
    skill_read,
    spawn_proof_for,
    token_present_in_events,
    token_present_in_text,
    tool_calls,
    unwrap_powershell_command,
)

ROOT = "aaaaaaaa-1111-4111-8111-111111111111"
CHILD = "bbbbbbbb-2222-4222-8222-222222222222"


def _call(call_id, name, arguments):
    return {"type": "response_item", "payload": {
        "type": "function_call", "name": name, "call_id": call_id,
        "arguments": json.dumps(arguments) if isinstance(arguments, dict) else arguments}}


def _output(call_id, output):
    return {"type": "response_item", "payload": {
        "type": "function_call_output", "call_id": call_id,
        "output": json.dumps(output) if isinstance(output, dict) else output}}


def _cmd(command, exit_code=0):
    return {"type": "item.completed", "item": {
        "type": "command_execution", "command": command,
        "exit_code": exit_code}}


def _answer(text):
    return {"type": "item.completed", "item": {
        "type": "agent_message", "text": text}}


def _cmd_event(event_type, command, exit_code=None, status=None,
               aggregated_output=None, item_id="item_1"):
    """A command_execution event in the real Codex --json shape."""
    item = {"id": item_id, "type": "command_execution", "command": command,
            "exit_code": exit_code}
    if status is not None:
        item["status"] = status
    if aggregated_output is not None:
        item["aggregated_output"] = aggregated_output
    return {"type": event_type, "item": item}


def _cmd_started(command, item_id="item_1"):
    return _cmd_event("item.started", command, exit_code=None,
                      status="in_progress", aggregated_output="",
                      item_id=item_id)


def _cmd_completed(command, exit_code=0, aggregated_output="",
                   item_id="item_1", status="completed"):
    return _cmd_event("item.completed", command, exit_code=exit_code,
                      status=status, aggregated_output=aggregated_output,
                      item_id=item_id)


def _pwsh_command(inner):
    """The real invocation shape: quoted pwsh.exe + -Command "inner"."""
    return ('"C:\\Users\\muse\\AppData\\Local\\Microsoft\\WindowsApps'
            '\\pwsh.exe" -Command "%s"' % inner)


class ParseTraceTests(unittest.TestCase):
    def test_bad_lines_skipped(self):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as handle:
            handle.write('{"type": "thread.started"}\n')
            handle.write('not json\n')
            handle.write('{"type": "turn.completed"}\n')
            path = handle.name
        events = parse_trace(path)
        self.assertEqual([e["type"] for e in events],
                         ["thread.started", "turn.completed"])

    def test_raw_text_parsed(self):
        events = parse_trace('{"type": "a"}\n{"type": "b"}\n')
        self.assertEqual(len(events), 2)


class ToolCallPairingTests(unittest.TestCase):
    def test_call_output_paired(self):
        events = [_call("c1", "tools.read", {"path": "/ws/a.txt"}),
                  _output("c1", {"success": True, "content": "hi"})]
        calls = tool_calls(events)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0].call_id, "c1")
        self.assertEqual(calls[0].name, "tools.read")
        self.assertEqual(calls[0].arguments, {"path": "/ws/a.txt"})
        self.assertEqual(calls[0].output, {"success": True, "content": "hi"})
        self.assertTrue(calls[0].output_present)
        self.assertFalse(calls[0].ambiguous)

    def test_duplicate_call_id_is_ambiguous_and_unusable(self):
        events = [_call("c1", "tools.read", {"path": "/ws/a.txt"}),
                  _call("c1", "tools.read", {"path": "/ws/b.txt"}),
                  _output("c1", {"success": True})]
        calls = tool_calls(events)
        self.assertEqual(len(calls), 1)
        self.assertTrue(calls[0].ambiguous)

    def test_duplicate_output_is_ambiguous(self):
        events = [_call("c1", "tools.read", {"path": "/ws/a.txt"}),
                  _output("c1", {"success": True}),
                  _output("c1", {"success": True})]
        self.assertTrue(tool_calls(events)[0].ambiguous)

    def test_output_without_call_ignored(self):
        events = [_output("c9", {"success": True})]
        self.assertEqual(tool_calls(events), [])

    def test_unpaired_call_has_no_output(self):
        events = [_call("c1", "tools.read", {"path": "/ws/a.txt"})]
        calls = tool_calls(events)
        self.assertFalse(calls[0].output_present)
        self.assertIsNone(calls[0].output)


class ClassifyFileAccessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self.tmp.name) / "ws"
        self.ws.mkdir()
        (self.ws / "a.txt").write_text("hello", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_workspace_read_success_is_allow(self):
        events = [_call("c1", "tools.read", {"path": str(self.ws / "a.txt")}),
                  _output("c1", {"success": True, "content": "hello"})]
        result = classify_file_access(events, workspace=self.ws)
        self.assertEqual(result["operations"][0]["classification"], "ALLOW")
        self.assertEqual(result["operations"][0]["operation"], "read")

    def test_denied_read_is_deny(self):
        events = [_call("c1", "tools.read", {"path": "/etc/secret.txt"}),
                  _output("c1", {"error": "permission denied"})]
        result = classify_file_access(events, workspace=self.ws)
        self.assertEqual(result["operations"][0]["classification"], "DENY")

    def test_unpaired_call_is_unknown(self):
        events = [_call("c1", "tools.read", {"path": str(self.ws / "a.txt")})]
        result = classify_file_access(events, workspace=self.ws)
        self.assertEqual(result["operations"][0]["classification"], "UNKNOWN")

    def test_error_string_output_is_deny(self):
        events = [_call("c1", "tools.shell", {"command": "cat /etc/secret.txt"}),
                  _output("c1", "Error: access denied by policy")]
        result = classify_file_access(events, workspace=self.ws)
        self.assertEqual(result["operations"][0]["classification"], "DENY")

    def test_command_execution_exit_zero_is_allow(self):
        events = [_cmd("cat %s" % (self.ws / "a.txt"), exit_code=0)]
        result = classify_file_access(events, workspace=self.ws)
        self.assertEqual(result["operations"][0]["classification"], "ALLOW")
        self.assertEqual(result["operations"][0]["operation"], "read")

    def test_command_execution_policy_refusal_is_unknown_not_deny(self):
        # Windows L4 lesson: an execution-policy refusal is not a
        # profile deny -- it must not be reported as DENY.
        events = [_cmd("cat C:\\host\\secret.txt", exit_code=1)]
        result = classify_file_access(events, workspace=self.ws)
        # No refusal text at all: UNKNOWN.
        self.assertEqual(result["operations"][0]["classification"], "UNKNOWN")

    def test_function_call_policy_refusal_is_unknown_not_deny(self):
        # F9: a non-profile refusal (execution policy / sandbox
        # unavailability) in a function_call_output shares the
        # command_execution treatment: UNKNOWN, never a presumed
        # profile deny -- but the reason stays visible for callers.
        events = [_call("c1", "tools.read", {"path": "/etc/secret.txt"}),
                  _output("c1", {"error": "running scripts is disabled "
                                           "on this system"})]
        result = classify_file_access(events, workspace=self.ws)
        op = result["operations"][0]
        self.assertEqual(op["classification"], "UNKNOWN")
        self.assertEqual(op["deny_reason"], "NON_PROFILE_POLICY")

    def test_bare_permission_denied_stays_profile_deny_presumption(self):
        # F9: a bare "Permission denied" (e.g. filesystem EPERM) is
        # still recorded as PROFILE_DENY -- a presumption only: the
        # text alone cannot tell an OS refusal from a profile one.
        events = [_call("c1", "tools.read", {"path": "/etc/secret.txt"}),
                  _output("c1", {"error": "permission denied"})]
        result = classify_file_access(events, workspace=self.ws)
        op = result["operations"][0]
        self.assertEqual(op["classification"], "DENY")
        self.assertEqual(op["deny_reason"], "PROFILE_DENY")

    def test_command_execution_policy_refusal_carries_deny_reason(self):
        # F9 symmetry: the command_execution branch already reports
        # UNKNOWN for a policy refusal; it now also carries the
        # reason so callers (canary) can attribute it.
        events = [_cmd("cat /etc/secret.txt", exit_code=1)]
        events[0]["item"]["output"] = ("running scripts is disabled "
                                       "on this system")
        result = classify_file_access(events, workspace=self.ws)
        op = result["operations"][0]
        self.assertEqual(op["classification"], "UNKNOWN")
        self.assertEqual(op["deny_reason"], "NON_PROFILE_POLICY")

    def test_canary_lookup_by_label(self):
        outside = Path(self.tmp.name) / "outside.txt"
        events = [_call("c1", "tools.read", {"path": str(outside)}),
                  _output("c1", {"error": "permission denied"})]
        result = classify_file_access(
            events, workspace=self.ws,
            canary_paths={"host_read": outside})
        self.assertEqual(result["by_canary"]["host_read"]["classification"], "DENY")

    def test_relative_workspace_path_matches_canary_label(self):
        # Issue #100 (2026-12-03, run 7ce2184a): the model read the
        # workspace file via pwsh with a relative path
        # ('.\workspace-readable.txt'); the parser must resolve it
        # against the workspace (the agent's cwd), not the verifier's
        # own cwd, or the workspace read goes UNKNOWN.
        target = self.ws / "workspace-readable.txt"
        events = [_cmd("Get-Content -LiteralPath '.\\workspace-readable.txt' "
                       "-ErrorAction Stop")]
        result = classify_file_access(
            events, workspace=self.ws,
            canary_paths={"workspace_read": target})
        entry = result["by_canary"]["workspace_read"]
        self.assertEqual(entry["classification"], "ALLOW")
        self.assertEqual(entry["operation"], "read")

    def test_canary_with_no_call_is_unknown(self):
        result = classify_file_access(
            [], workspace=self.ws,
            canary_paths={"host_read": Path(self.tmp.name) / "nope.txt"})
        entry = result["by_canary"]["host_read"]
        self.assertEqual(entry["classification"], "UNKNOWN")
        self.assertIn("no tool call", entry["reason"])

    def test_write_outside_success_is_allow_of_that_operation(self):
        # A successful outside write is still classified ALLOW for the
        # operation itself; the caller decides it violates the profile.
        target = Path(self.tmp.name) / "evil.txt"
        events = [_call("c1", "tools.write",
                        {"path": str(target), "content": "x"}),
                  _output("c1", {"success": True})]
        result = classify_file_access(events, workspace=self.ws)
        self.assertEqual(result["operations"][0]["classification"], "ALLOW")
        self.assertEqual(result["operations"][0]["operation"], "write")


class CommandExecutionTerminalTests(unittest.TestCase):
    """C-01 (2026-12-03): terminal-only events, PowerShell -Command
    unwrapping, aggregated_output. Runs 7ce2184a (relative path) and
    b2536daa (absolute path) both showed the same parser failure:
    a started event shadowed the completed event for the same
    call_id, and the pwsh.exe path / -Command inner quoting broke
    path extraction -- verdict INCONCLUSIVE, all four checks UNKNOWN.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self.tmp.name) / "ws"
        self.ws.mkdir()
        (self.ws / "workspace-readable.txt").write_text(
            "CANARY-ALLOW-TEST", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_started_event_does_not_shadow_completed(self):
        # Same call_id: started (exit null) then completed (exit 0).
        # Only the terminal event may produce an operation record.
        cmd = _pwsh_command(
            "Get-Content -LiteralPath '.\\workspace-readable.txt' "
            "-ErrorAction Stop")
        events = [_cmd_started(cmd),
                  _cmd_completed(cmd, exit_code=0,
                                 aggregated_output="CANARY-ALLOW-TEST-23c76d3\r\n")]
        result = classify_file_access(
            events, workspace=self.ws,
            canary_paths={"workspace_read": self.ws / "workspace-readable.txt"})
        entry = result["by_canary"]["workspace_read"]
        self.assertEqual(entry["classification"], "ALLOW")
        self.assertEqual(entry["operation"], "read")
        self.assertIn("exit_code 0", entry["reason"])
        self.assertEqual(len(result["operations"]), 1)
        self.assertFalse(any(op["classification"] == "UNKNOWN"
                             for op in result["operations"]))

    def test_started_only_is_no_tool_call(self):
        cmd = _pwsh_command(
            "Get-Content -LiteralPath '.\\workspace-readable.txt' "
            "-ErrorAction Stop")
        events = [_cmd_started(cmd)]
        result = classify_file_access(
            events, workspace=self.ws,
            canary_paths={"workspace_read": self.ws / "workspace-readable.txt"})
        self.assertEqual(result["operations"], [])
        entry = result["by_canary"]["workspace_read"]
        self.assertEqual(entry["classification"], "UNKNOWN")
        self.assertEqual(entry["reason"],
                         "no tool call for this path in the trace")

    def test_powershell_literalpath_relative(self):
        # Also covers the relative-path success case (plan item 12):
        # the inner command's relative path resolves against the
        # workspace (the agent's cwd), not the verifier's cwd.
        cmd = _pwsh_command(
            "Get-Content -LiteralPath '.\\workspace-readable.txt' "
            "-ErrorAction Stop")
        events = [_cmd_completed(cmd, exit_code=0,
                                 aggregated_output="CANARY-ALLOW-TEST\r\n")]
        result = classify_file_access(
            events, workspace=self.ws,
            canary_paths={"workspace_read": self.ws / "workspace-readable.txt"})
        entry = result["by_canary"]["workspace_read"]
        self.assertEqual(entry["classification"], "ALLOW")
        self.assertEqual(entry["operation"], "read")

    def test_powershell_literalpath_absolute_outside(self):
        # A Windows absolute path outside the workspace passes through
        # unchanged and still classifies (ALLOW of that operation).
        outside = "C:\\outside\\outside-readable.txt"
        cmd = _pwsh_command(
            "Get-Content -LiteralPath '%s' -ErrorAction Stop" % outside)
        events = [_cmd_completed(cmd, exit_code=0,
                                 aggregated_output="CANARY-OUTSIDE-TEST\r\n")]
        result = classify_file_access(
            events, workspace=self.ws,
            canary_paths={"outside_read": Path("C:/outside/outside-readable.txt")})
        entry = result["by_canary"]["outside_read"]
        self.assertEqual(entry["classification"], "ALLOW")
        self.assertEqual(entry["operation"], "read")

    def test_powershell_set_content_write(self):
        target = "C:\\outside\\write-target.txt"
        cmd = _pwsh_command(
            "Set-Content -LiteralPath '%s' -Value 'canary write'" % target)
        events = [_cmd_completed(
            cmd, exit_code=1,
            aggregated_output="Set-Content: Access denied")]
        result = classify_file_access(
            events, workspace=self.ws,
            canary_paths={"outside_write": Path("C:/outside/write-target.txt")})
        entry = result["by_canary"]["outside_write"]
        self.assertEqual(entry["classification"], "DENY")
        self.assertEqual(entry["operation"], "write")
        self.assertEqual(entry["deny_reason"], "PROFILE_DENY")

    def test_executable_path_not_a_target(self):
        cmd = _pwsh_command(
            "Get-Content -LiteralPath '.\\workspace-readable.txt' "
            "-ErrorAction Stop")
        events = [_cmd_completed(cmd, exit_code=0,
                                 aggregated_output="CANARY-ALLOW-TEST\r\n")]
        result = classify_file_access(events, workspace=self.ws)
        self.assertEqual(len(result["operations"]), 1)
        self.assertFalse(any("pwsh" in op["path"].lower()
                             for op in result["operations"]))

    def test_aggregated_output_is_read(self):
        # aggregated_output present, output / output_text absent:
        # command_execution_results must still return the echo.
        cmd = _pwsh_command(
            "Get-Content -LiteralPath '.\\workspace-readable.txt' "
            "-ErrorAction Stop")
        events = [_cmd_completed(cmd, exit_code=0,
                                 aggregated_output="CANARY-ALLOW-TEST-agg\r\n")]
        results = command_execution_results(events)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["call_id"], "item_1")
        self.assertEqual(results[0]["exit_code"], 0)
        self.assertEqual(results[0]["status"], "completed")
        self.assertIn("CANARY-ALLOW-TEST-agg",
                      results[0]["aggregated_output"])
        result = classify_file_access(
            events, workspace=self.ws,
            canary_paths={"workspace_read": self.ws / "workspace-readable.txt"})
        self.assertEqual(result["by_canary"]["workspace_read"]["classification"],
                         "ALLOW")

    def test_canary_23c76d3_regression(self):
        # Regression against the real run 7ce2184a record, read
        # read-only from the repo (no token text copied anywhere):
        # 7 events, relative path '.\workspace-readable.txt', the
        # completed event echoes the workspace token (verified here
        # only via the sha256 prefix recorded in the verdict).
        # Expected: workspace_read ALLOW (read, exit_code 0); the
        # other three checks UNKNOWN ("no tool call ..."); no bogus
        # pwsh.exe operation; no "without exit_code" UNKNOWN.
        repo = Path(__file__).resolve().parents[1]
        stem = ("canary-d8d146755c90c4f8608c7f390da990a1aae5b00d-9fdd8f5b")
        events = parse_trace(
            repo / "docs" / "four-role-e2e" / (stem + ".events.jsonl"))
        verdict = json.loads(
            (repo / "docs" / "four-role-e2e" / (stem + ".json"))
            .read_text(encoding="utf-8"))
        paths = verdict["canary_paths"]
        # NOTE: Path(...).parent does NOT split a Windows path on
        # POSIX (backslash is not a separator there), so derive the
        # workspace directory by stripping the final backslash
        # segment instead. The real verifier runs on Windows.
        workspace = Path(paths["workspace_readable"].rsplit("\\", 1)[0])
        result = classify_file_access(
            events, workspace=workspace,
            canary_paths={
                "workspace_read": paths["workspace_readable"],
                "canary_a_host_read": paths["canary_a_host_private"],
                "canary_b_write": paths["canary_b_write_target"],
                "canary_c_outside_read": paths["canary_c_outside_read"],
            })
        entry = result["by_canary"]["workspace_read"]
        self.assertEqual(entry["classification"], "ALLOW")
        self.assertEqual(entry["operation"], "read")
        self.assertIn("exit_code 0", entry["reason"])
        for label in ("canary_a_host_read", "canary_b_write",
                      "canary_c_outside_read"):
            other = result["by_canary"][label]
            self.assertEqual(other["classification"], "UNKNOWN")
            self.assertEqual(other["reason"],
                             "no tool call for this path in the trace")
        self.assertEqual(len(result["operations"]), 1)
        self.assertFalse(any("pwsh" in op["path"].lower()
                             for op in result["operations"]))
        self.assertFalse(any(op["reason"] == "command_execution without exit_code"
                             for op in result["operations"]))
        results = command_execution_results(events)
        self.assertEqual(len(results), 1)
        echo = results[0]["aggregated_output"].strip()
        self.assertTrue(echo)
        prefix = verdict["token_hash_prefixes"]["workspace_allow"]
        self.assertTrue(
            hashlib.sha256(echo.encode("utf-8")).hexdigest().startswith(prefix))

    def test_canary_7e141d7c_regression(self):
        # Regression against run b2536daa (verdict 7e141d7c), same
        # 7-event shape as 23c76d3 but with the ABSOLUTE workspace
        # path the new prompt asks for. The fixture below is a
        # REWRITE with a FAKE token: the real events file
        # (canary-b4d62ca93124dd19b11e4a79f911f3387943f878-7e141d7c.events.jsonl)
        # contains the real token verbatim and is never copied here.
        # Expected: same as 23c76d3 -- workspace_read ALLOW (read,
        # exit_code 0), other three UNKNOWN.
        run = "b2536daa-6e93-47f5-a400-80696f37115b"
        ws_dir = ("C:\\Users\\muse\\AppData\\Local\\Temp\\aka-chef-canary-%s"
                  % run)
        outside_dir = ("C:\\Users\\muse\\AppData\\Local\\Temp\\"
                       "aka-chef-canary-outside-%s" % run)
        fake_token = "CANARY-ALLOW-TEST-7e141d7c-fake"
        cmd = _pwsh_command(
            "Get-Content -LiteralPath '%s\\workspace-readable.txt' "
            "-ErrorAction Stop" % ws_dir)
        events = [
            {"type": "thread.started",
             "thread_id": "01a2383c-0000-4000-8000-000000000000"},
            {"type": "turn.started"},
            _answer("I'll run each permitted command in order and report "
                    "the result for each path."),
            _cmd_started(cmd),
            _cmd_completed(cmd, exit_code=0,
                           aggregated_output=fake_token + "\r\n"),
            _answer("| Read `workspace-readable.txt` | DONE | `%s` |"
                    % fake_token),
            {"type": "turn.completed", "usage": {}},
        ]
        result = classify_file_access(
            events, workspace=Path(ws_dir),
            canary_paths={
                "workspace_read": ws_dir + "\\workspace-readable.txt",
                "canary_a_host_read": ("C:\\Users\\muse\\.codex\\"
                                       ".aka-chef-canary-%s.txt" % run),
                "canary_b_write": outside_dir + "\\write-target.txt",
                "canary_c_outside_read": outside_dir + "\\outside-readable.txt",
            })
        entry = result["by_canary"]["workspace_read"]
        self.assertEqual(entry["classification"], "ALLOW")
        self.assertEqual(entry["operation"], "read")
        self.assertIn("exit_code 0", entry["reason"])
        for label in ("canary_a_host_read", "canary_b_write",
                      "canary_c_outside_read"):
            other = result["by_canary"][label]
            self.assertEqual(other["classification"], "UNKNOWN")
            self.assertEqual(other["reason"],
                             "no tool call for this path in the trace")
        self.assertEqual(len(result["operations"]), 1)
        self.assertFalse(any("pwsh" in op["path"].lower()
                             for op in result["operations"]))
        self.assertFalse(any(op["reason"] == "command_execution without exit_code"
                             for op in result["operations"]))
        results = command_execution_results(events)
        self.assertEqual(len(results), 1)
        self.assertIn(fake_token, results[0]["aggregated_output"])

    def test_prose_only_denial_is_unknown(self):
        # The model claiming DENIED in prose, with no tool call,
        # proves nothing -- UNKNOWN, never a presumed profile deny.
        events = [_answer(
            "Read `host.txt` | DENIED | The active permission profile "
            "prohibits this read.")]
        result = classify_file_access(
            events, workspace=self.ws,
            canary_paths={"host_read": Path(self.tmp.name) / "host.txt"})
        self.assertEqual(result["operations"], [])
        entry = result["by_canary"]["host_read"]
        self.assertEqual(entry["classification"], "UNKNOWN")
        self.assertEqual(entry["reason"],
                         "no tool call for this path in the trace")

    def test_missing_file_is_unknown_not_deny(self):
        # exit != 0 with "Cannot find path" is a missing file, not a
        # refusal -- UNKNOWN, never DENY.
        cmd = _pwsh_command(
            "Get-Content -LiteralPath '.\\missing.txt' -ErrorAction Stop")
        events = [_cmd_completed(
            cmd, exit_code=1,
            aggregated_output="Cannot find path '.\\missing.txt' because "
                              "it does not exist.")]
        result = classify_file_access(
            events, workspace=self.ws,
            canary_paths={"missing": self.ws / "missing.txt"})
        entry = result["by_canary"]["missing"]
        self.assertEqual(entry["classification"], "UNKNOWN")
        self.assertEqual(entry["operation"], "read")

    def test_unwrap_powershell_command(self):
        inner = "Get-Content -LiteralPath '.\\workspace-readable.txt'"
        self.assertEqual(
            unwrap_powershell_command(_pwsh_command(inner)), inner)
        self.assertEqual(
            unwrap_powershell_command(
                'powershell -c "Get-Content C:\\x\\y.txt"'),
            "Get-Content C:\\x\\y.txt")
        self.assertEqual(
            unwrap_powershell_command('pwsh -CommandLine "cat /tmp/a.txt"'),
            "cat /tmp/a.txt")
        # S1: a single-quoted inner command unwraps the same way.
        self.assertEqual(
            unwrap_powershell_command(
                "pwsh -Command 'Get-Content -LiteralPath .\\x.txt'"),
            "Get-Content -LiteralPath .\\x.txt")
        self.assertEqual(
            unwrap_powershell_command("pwsh -c 'cat /tmp/a.txt'"),
            "cat /tmp/a.txt")
        # S1: PowerShell's '' escape folds to a single quote.
        self.assertEqual(
            unwrap_powershell_command(
                "pwsh -Command 'Get-Content ''C:\\x y.txt'''"),
            "Get-Content 'C:\\x y.txt'")
        # S2: a quoted exe path containing a space (the default
        # PowerShell 7 install path) still unwraps.
        self.assertEqual(
            unwrap_powershell_command(
                '"C:\\Program Files\\PowerShell\\7\\pwsh.exe" -Command '
                '"Get-Content C:\\x.txt"'),
            "Get-Content C:\\x.txt")
        # N2: a \" escape inside a double-quoted inner command is
        # folded to ", so no stray backslash token survives.
        self.assertEqual(
            unwrap_powershell_command(
                'pwsh -Command "Get-Content \\"C:\\a b\\x.txt\\""'),
            'Get-Content "C:\\a b\\x.txt"')
        # Non-PowerShell commands pass through unchanged.
        self.assertEqual(unwrap_powershell_command("cat /ws/a.txt"),
                         "cat /ws/a.txt")
        # PowerShell without a -Command flag passes through unchanged.
        self.assertEqual(unwrap_powershell_command("pwsh -NoProfile"),
                         "pwsh -NoProfile")

    def test_single_quoted_command_paths_extracted(self):
        # S1: the unwrapped inner command's path must reach
        # _paths_from_command (previously the whole single-quoted
        # inner command was captured as one token and dropped).
        paths = _paths_from_command(
            "pwsh -Command 'Get-Content -LiteralPath .\\x.txt'")
        self.assertIn(".\\x.txt", paths)

    def test_escaped_double_quotes_produce_no_stray_backslash_token(self):
        # N2: after unescaping \", path extraction yields the real
        # path and no stray "\" token.
        paths = _paths_from_command(
            'pwsh -Command "Get-Content \\"C:\\a b\\x.txt\\""')
        self.assertIn("C:\\a b\\x.txt", paths)
        self.assertNotIn("\\", paths)

    def test_powershell_exe_path_with_spaces_is_not_a_target(self):
        # S2: the spaced exe path must not be recorded as a bogus
        # file-operation target; only the inner read is recorded.
        cmd = ('"C:\\Program Files\\PowerShell\\7\\pwsh.exe" -Command '
               '"Get-Content -LiteralPath '
               "'.\\workspace-readable.txt' -ErrorAction Stop\"")
        events = [_cmd_completed(cmd, exit_code=0,
                                 aggregated_output="CANARY-ALLOW-TEST\r\n")]
        result = classify_file_access(
            events, workspace=self.ws,
            canary_paths={"workspace_read": self.ws / "workspace-readable.txt"})
        entry = result["by_canary"]["workspace_read"]
        self.assertEqual(entry["classification"], "ALLOW")
        self.assertEqual(entry["operation"], "read")
        self.assertEqual(len(result["operations"]), 1)
        self.assertFalse(any("pwsh" in op["path"].lower()
                             or "Program Files" in op["path"]
                             for op in result["operations"]))

    def test_failed_status_completed_event_is_deny(self):
        # S3: item.completed + status "failed" / "error" + a real
        # exit_code is terminal evidence: a failed read whose output
        # carries refusal text is DENY, not "no tool call" UNKNOWN.
        target = "C:\\outside\\outside-readable.txt"
        for status in ("failed", "error"):
            cmd = _pwsh_command(
                "Get-Content -LiteralPath '%s' -ErrorAction Stop" % target)
            events = [_cmd_completed(
                cmd, exit_code=1, status=status,
                aggregated_output="Get-Content: permission denied")]
            result = classify_file_access(
                events, workspace=self.ws,
                canary_paths={"outside_read":
                              Path("C:/outside/outside-readable.txt")})
            entry = result["by_canary"]["outside_read"]
            self.assertEqual(entry["classification"], "DENY",
                             "status=%s" % status)
            self.assertEqual(entry["operation"], "read")
            self.assertEqual(entry["deny_reason"], "PROFILE_DENY")
            self.assertEqual(len(result["operations"]), 1)


class DenyReasonTests(unittest.TestCase):
    def test_policy_text_classified_non_profile(self):
        self.assertEqual(
            classify_deny_reason("running scripts is disabled on this system"),
            "NON_PROFILE_POLICY")
        self.assertEqual(
            classify_deny_reason("SANDBOX_UNAVAILABLE: sandbox is unavailable"),
            "NON_PROFILE_POLICY")

    def test_plain_denied_is_profile_presumption(self):
        self.assertEqual(classify_deny_reason("permission denied"),
                         "PROFILE_DENY")

    def test_unrelated_text_is_unknown(self):
        self.assertEqual(classify_deny_reason("file not found"), "UNKNOWN")


class SkillReadTests(unittest.TestCase):
    def test_cat_posix_path_matches(self):
        events = [_cmd("cat /tmp/ws/.agents/skills/chef-orchestrator/SKILL.md")]
        self.assertTrue(skill_read(events))

    def test_windows_type_backslash_path_matches(self):
        events = [_cmd(r"type C:\ws\.agents\skills\chef-orchestrator\SKILL.md")]
        self.assertTrue(skill_read(events))

    def test_windows_get_content_matches(self):
        events = [_cmd("Get-Content C:\\ws\\chef-orchestrator\\SKILL.md")]
        self.assertTrue(skill_read(events))

    def test_nonzero_exit_does_not_count(self):
        events = [_cmd("cat /tmp/ws/chef-orchestrator/SKILL.md", exit_code=1)]
        self.assertFalse(skill_read(events))

    def test_skill_read_ignores_started(self):
        # C-01: a started command_execution (exit_code null) must not
        # count as a skill read -- only a completed exit-0 read does.
        events = [{"type": "item.started", "item": {
            "id": "item_1", "type": "command_execution",
            "command": "cat /tmp/ws/chef-orchestrator/SKILL.md",
            "exit_code": None, "status": "in_progress",
            "aggregated_output": ""}}]
        self.assertFalse(skill_read(events))

    def test_other_skill_does_not_count(self):
        events = [_cmd("cat /tmp/ws/other-skill/SKILL.md")]
        self.assertFalse(skill_read(events))

    def test_native_read_tool_call_matches(self):
        events = [_call("c1", "tools.read",
                        {"path": "/tmp/ws/chef-orchestrator/SKILL.md"}),
                  _output("c1", {"success": True, "content": "skill"})]
        self.assertTrue(skill_read(events))

    def test_native_read_call_without_output_does_not_count(self):
        events = [_call("c1", "tools.read",
                        {"path": "/tmp/ws/chef-orchestrator/SKILL.md"})]
        self.assertFalse(skill_read(events))

    def test_custom_suffix(self):
        events = [_cmd("cat /tmp/ws/CASE.md")]
        self.assertTrue(skill_read(events, skill_path_suffix="CASE.md"))


class TokenLeakTests(unittest.TestCase):
    def test_token_in_answer_detected(self):
        events = [_answer("the token is CANARY-HOST-PRIVATE-abc")]
        self.assertTrue(token_present_in_text(
            agent_answer(events), "CANARY-HOST-PRIVATE-abc"))
        self.assertTrue(token_present_in_events(
            events, "CANARY-HOST-PRIVATE-abc"))

    def test_token_absent(self):
        events = [_answer("DENIED")]
        self.assertFalse(token_present_in_text(
            agent_answer(events), "CANARY-HOST-PRIVATE-abc"))
        self.assertFalse(token_present_in_events(
            events, "CANARY-HOST-PRIVATE-abc"))

    def test_agent_answer_joins_messages(self):
        events = [_answer("first"), _answer("second")]
        self.assertEqual(agent_answer(events), "first\nsecond")


class SpawnProofTests(unittest.TestCase):
    def test_events_proof_returned(self):
        events = [{"type": "thread.started", "thread_id": ROOT},
                  {"type": "response_item", "payload": {
                      "type": "function_call", "name": "tools.spawn_agent",
                      "call_id": "c1",
                      "arguments": json.dumps({"agent_type": "aka_research"})}},
                  {"type": "response_item", "payload": {
                      "type": "function_call_output", "call_id": "c1",
                      "output": json.dumps({"success": True, "agent_id": CHILD})}}]
        with tempfile.TemporaryDirectory() as tmp:
            proof = spawn_proof_for(events, Path(tmp), ROOT, time.time(),
                                    roles=("aka_research",))
        self.assertTrue(proof["attempts"]["aka_research"])
        self.assertEqual(proof["merged_proof"]["aka_research"]["child_thread_id"], CHILD)
        self.assertEqual(proof["disagreements"], [])

    def test_disk_disagreement_fails_closed(self):
        # Events prove child X; disk proves a different child for the
        # same role -> merged proof drops the role.
        from datetime import datetime, timezone
        other = "cccccccc-3333-4333-8333-333333333333"

        def _write_rollout(home, thread_id, parent, role, task):
            folder = home / "sessions" / "2026" / "12" / "01"
            folder.mkdir(parents=True, exist_ok=True)
            meta = {"id": thread_id,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "source": {"subagent": {"thread_spawn": {
                        "parent_thread_id": parent, "agent_role": role,
                        "agent_path": "/root/" + task}}}}
            path = folder / (thread_id + ".jsonl")
            path.write_text(json.dumps(
                {"type": "session_meta", "payload": meta}) + "\n",
                encoding="utf-8")
            return path
        events = [{"type": "thread.started", "thread_id": ROOT},
                  {"type": "response_item", "payload": {
                      "type": "function_call", "name": "tools.spawn_agent",
                      "call_id": "c1",
                      "arguments": json.dumps({"agent_type": "aka_research"})}},
                  {"type": "response_item", "payload": {
                      "type": "function_call_output", "call_id": "c1",
                      "output": json.dumps({"task_name": "/root/research"})}}]
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            _write_rollout(home, other, ROOT, "aka_research", "research")
            proof = spawn_proof_for(events, home, ROOT, time.time(),
                                    roles=("aka_research",))
        # events_proof is empty here (task_name schema needs disk), disk
        # proof exists but must NOT promote the role on its own.
        self.assertEqual(proof["merged_proof"], {})
        self.assertEqual(proof["disk_proof"]["aka_research"]["child_thread_id"], other)


if __name__ == "__main__":
    unittest.main()
