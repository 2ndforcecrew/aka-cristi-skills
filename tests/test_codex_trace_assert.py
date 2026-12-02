"""Offline tests for tools/codex_trace_assert.py (plan section 12.1).

Synthetic events in the style of tests/test_verify_four_agents_evidence.py.
No real Codex runs.
"""
import json
import tempfile
import time
import unittest
from pathlib import Path

from tools.codex_trace_assert import (
    agent_answer,
    classify_deny_reason,
    classify_file_access,
    parse_trace,
    skill_read,
    spawn_proof_for,
    token_present_in_events,
    token_present_in_text,
    tool_calls,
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
