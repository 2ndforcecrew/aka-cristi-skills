"""Synthetic protocol and safe host CLI tests, never model inference.

Merged #45 host-turn tests with #48 verified-dispatch tests in the rebase:
the #48 entry point is ``dispatch`` here (``run`` is the merged #45 runner).
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

from tools import host_runtime as rt
from tools import host_runtime as hr

class HostRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.project = Path(self.dir.name).resolve()

    def test_default_never_invokes_model_even_if_binary_exists(self):
        with patch.object(rt.shutil, "which", return_value="/bin/mock"), \
             patch.object(rt, "_launch") as launch:
            out = rt.run("claude", "qa", "Inspect", self.project)
        self.assertEqual(out["status"], "NOT_RUN")
        self.assertEqual(out["reason"], "INFERENCE_CONSENT_REQUIRED")
        launch.assert_not_called()

    def test_missing_binary_and_unverified_hosts_block_model(self):
        with patch.object(rt.shutil, "which", return_value=None), \
             patch.object(rt, "_launch") as launch:
            self.assertEqual(rt.run("gemini", "qa", "x", self.project,
                                    authorized=True)["reason"], "HOST_CLI_MISSING")
            for host in ("workbuddy", "hermes", "chatgpt", "generic"):
                self.assertEqual(rt.run(host, "factory", "x", self.project,
                                        authorized=True)["status"], "NOT_RUN")
            launch.assert_not_called()

    def test_only_allowlisted_read_only_cli_options(self):
        claude = rt.command("claude", "prompt")
        self.assertIn("plan", claude)
        self.assertNotIn("--dangerously-skip-permissions", claude)
        gemini = rt.command("gemini", "prompt")
        self.assertEqual(gemini[gemini.index("--approval-mode") + 1], "plan")
        self.assertNotIn("--yolo", gemini)
        opencode = rt.command("opencode", "prompt")
        self.assertEqual(opencode[opencode.index("--agent") + 1], "plan")
        self.assertNotIn("--auto", opencode)
        with self.assertRaises(ValueError):
            rt.command("hermes", "x")

    def test_strict_claude_session_and_completion(self):
        raw = json.dumps({"type": "result", "subtype": "success",
                          "is_error": False, "result": "Observed real reply",
                          "session_id": "sess-12345678"}).encode()
        out = rt.parse("claude", raw, 0)
        self.assertEqual(out["status"], "COMPLETED")
        self.assertEqual(out["thread_ids"], ["sess-12345678"])
        self.assertEqual(out["native_child_agents"], "NOT_VERIFIED")
        forged = rt.parse("claude", json.dumps({"type": "result",
            "subtype": "success", "is_error": False,
            "result": "I spawned four agents"}).encode(), 0)
        self.assertEqual(forged["status"], "INCONCLUSIVE")
        self.assertEqual(forged["thread_ids"], [])

    def test_gemini_requires_init_final_and_nonempty_reply(self):
        good = (json.dumps({"type": "init", "session_id": "gem-123456789"}) + "\n"
                + json.dumps({"type": "result", "status": "success",
                              "response": "Test evidence"})).encode()
        self.assertEqual(rt.parse("gemini", good, 0)["status"], "COMPLETED")
        no_id = json.dumps({"response": "Just prose"}).encode()
        self.assertEqual(rt.parse("gemini", no_id, 0)["status"], "INCONCLUSIVE")
        with_error = good + b'\n{"type":"error","error":"denied"}'
        self.assertNotEqual(rt.parse("gemini", with_error, 0)["status"], "COMPLETED")

    def test_opencode_requires_correlated_step_finish(self):
        lines = [
            {"type": "text", "sessionID": "ses_abcdefgh",
             "part": {"text": "Report"}},
            {"type": "step_finish", "sessionID": "ses_abcdefgh",
             "part": {"reason": "stop"}},
        ]
        data = ("\n".join(json.dumps(x) for x in lines)).encode()
        self.assertEqual(rt.parse("opencode", data, 0)["status"], "COMPLETED")
        self.assertNotEqual(rt.parse("opencode", data.replace(b"ses_abcdefgh",
                                      b"short"), 0)["status"], "COMPLETED")
        self.assertNotEqual(rt.parse("opencode", data, 1)["status"], "COMPLETED")

    def test_conflicting_opencode_sessions_are_not_accepted(self):
        lines = [
            {"type": "text", "sessionID": "sess-first-12345",
             "part": {"text": "Text"}},
            {"type": "step_finish", "sessionID": "sess-other-54321",
             "part": {"reason": "stop"}},
        ]
        result = rt.parse("opencode",
                          "\n".join(json.dumps(x) for x in lines).encode(), 0)
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(result["reason"], "CONFLICTING_SESSION_IDS")

    def test_conflicting_gemini_init_sessions_are_not_accepted(self):
        lines = [
            {"type": "init", "session_id": "sess-first-12345"},
            {"type": "init", "session_id": "sess-other-54321"},
            {"type": "result", "status": "success", "response": "Text"},
        ]
        result = rt.parse("gemini",
                          "\n".join(json.dumps(x) for x in lines).encode(), 0)
        self.assertEqual(result["status"], "INCONCLUSIVE")

    def test_authorized_run_uses_real_interface_and_reports_not_spawn(self):
        raw = json.dumps({"type": "result", "subtype": "success",
                          "is_error": False, "result": "Answer",
                          "session_id": "session-123456789"}).encode()
        with patch.object(rt.shutil, "which", return_value="/bin/claude"), \
             patch.object(rt, "_launch", return_value={
                 "status": "EXITED", "code": 0, "stdout": raw, "stderr": b""
             }) as launch:
            result = rt.run("claude", "studio", "Review homepage",
                            self.project, timeout=30, authorized=True)
        self.assertEqual(result["status"], "COMPLETED")
        self.assertEqual(result["native_child_agents"], "NOT_VERIFIED")
        self.assertEqual(result["scope"], "read_only_plan")
        self.assertEqual(launch.call_args[0][2], 30)

    def test_timeout_does_not_claim_completion(self):
        with patch.object(rt.shutil, "which", return_value="/bin/mock"), \
             patch.object(rt, "_launch", return_value={"status": "TIMEOUT"}):
            result = rt.run("gemini", "qa", "Review", self.project, authorized=True)
        self.assertEqual(result["status"], "FAILED")
        self.assertEqual(result["reason"], "TIMEOUT")

    def test_input_validation(self):
        with self.assertRaises(ValueError):
            rt.run("claude", "boss", "x", self.project, authorized=True)
        with self.assertRaises(ValueError):
            rt.run("claude", "qa", "", self.project, authorized=True)
        with self.assertRaises(ValueError):
            rt.run("claude", "qa", "x", self.project, timeout=99999,
                   authorized=True)
        with self.assertRaises(ValueError):
            rt.run("claude", "qa", "x", self.project / "missing",
                   authorized=True)

    def test_real_local_subprocess_completes_without_model(self):
        output = rt._launch([sys.executable, "-c", 'print("OFFLINE_FIXTURE")'],
                            self.project, 5)
        self.assertEqual(output["status"], "EXITED")
        self.assertEqual(output["code"], 0)
        self.assertIn(b"OFFLINE_FIXTURE", output["stdout"])

    def test_real_local_subprocess_timeout_is_bounded(self):
        output = rt._launch([sys.executable, "-c", "import time; time.sleep(5)"],
                            self.project, 0.1)
        self.assertEqual(output["status"], "TIMEOUT")

    def test_oversized_log_is_never_a_pass(self):
        self.assertEqual(rt.parse("claude", b"x" * (rt.MAX_LOG + 1), 0)["status"],
                         "INCONCLUSIVE")


class VerifiedDispatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cwd = Path(self.tmp.name).resolve()

    def test_no_model_call_without_explicit_consent(self):
        with patch.object(hr.subprocess, "Popen") as start:
            preview = hr.dispatch("claude", "qa", "inspect secret TEST_KEY", self.cwd)
        self.assertEqual(preview["status"], "READY_FOR_EXPLICIT_AUTHORIZATION")
        self.assertNotIn("TEST_KEY", json.dumps(preview))
        self.assertNotIn("TEST_KEY", " ".join(preview["argv_preview"]))
        self.assertNotIn("TEST_KEY", str(preview))
        start.assert_not_called()

    def test_host_tools_require_separate_permission_approval(self):
        for host in ("workbuddy", "hermes"):
            with self.subTest(host=host):
                with patch.object(hr.subprocess, "Popen") as start:
                    result = hr.dispatch(host, "studio", "Read a README", self.cwd,
                                    consent=True)
                self.assertEqual(result["status"], "HOST_PERMISSION_REVIEW_REQUIRED")
                start.assert_not_called()
        permitted = hr.build("workbuddy", "qa", "Review", self.cwd,
                             allow_risky_host=True)
        self.assertIn("-y", permitted["command"])
        self.assertIn("--disallowedTools", permitted["command"])

    def test_disabled_host_absent_is_not_run(self):
        with patch.object(hr.shutil, "which", return_value=None):
            status = hr.dispatch("claude", "qa", "Inspect", self.cwd, consent=True)
        self.assertEqual(status["status"], "NOT_RUN")
        self.assertEqual(status["reason"], "HOST_CLI_NOT_FOUND")

    def test_claude_result_must_have_structured_session(self):
        text = json.dumps({"type": "result", "session_id": "sess-cl-002",
                           "is_error": False, "result": "read-only findings"})
        self.assertEqual(hr._structured(text, "claude", 0)["status"], "COMPLETED")
        self.assertEqual(hr._structured(text.replace("sess-cl-002", ""), "claude", 0)["status"],
                         "INCONCLUSIVE")
        self.assertEqual(hr._structured("I completed this task", "claude", 0)["status"],
                         "INCONCLUSIVE")

    def test_workbuddy_real_schema_parser(self):
        text = json.dumps({"type": "result", "session_id": "session123456",
                           "result": "Findings with references", "is_error": False})
        parsed = hr._structured(text, "workbuddy", 0)
        self.assertEqual(parsed["session_id"], "session123456")
        self.assertEqual(parsed["status"], "COMPLETED")

    def test_gemini_stream_parser(self):
        events = [
            {"type": "init", "session_id": "gemini-session-999"},
            {"type": "message", "role": "assistant", "content": "UX review"},
            {"type": "result", "status": "success"},
        ]
        output = "\n".join(json.dumps(x) for x in events)
        self.assertEqual(hr._structured(output, "gemini", 0)["status"], "COMPLETED")
        self.assertEqual(hr._structured(output.replace("gemini-session-999", ""), "gemini", 0)["status"],
                         "INCONCLUSIVE")

    def test_opencode_trace_requires_final_and_session(self):
        transcript = [
            {"type": "text", "part": {"text": "review findings"}},
            {"type": "step_finish", "part": {"sessionID": "ses_09a56b", "reason": "stop"}},
        ]
        text = "\n".join(json.dumps(x) for x in transcript)
        self.assertEqual(hr._structured(text, "opencode", 0)["status"], "COMPLETED")
        self.assertEqual(hr._structured(text.splitlines()[0], "opencode", 0)["status"],
                         "INCONCLUSIVE")

    def test_hermes_verified_one_shot_result(self):
        events = [
            {"type": "system", "subtype": "init", "session_id": "hermes-100"},
            {"type": "result", "session_id": "hermes-100", "text": "read-only",
             "exit_code": 0},
        ]
        self.assertEqual(hr._structured("\n".join(json.dumps(x) for x in events),
                                        "hermes", 0)["status"], "COMPLETED")
        events[-1]["exit_code"] = 1
        self.assertNotEqual(hr._structured("\n".join(json.dumps(x) for x in events),
                                            "hermes", 1)["status"], "COMPLETED")

    def test_mock_subprocess_live_result_is_local_unit_evidence_only(self):
        process = MagicMock()
        process.communicate.return_value = (json.dumps({
            "type": "result", "session_id": "session1234",
            "result": "result", "is_error": False,
        }), "")
        process.returncode = 0
        with patch.object(hr.shutil, "which", return_value="/bin/claude"), \
             patch.object(hr.subprocess, "Popen", return_value=process) as launch:
            data = hr.dispatch("claude", "qa", "Read this repository", self.cwd,
                          consent=True)
        self.assertEqual(data["status"], "COMPLETED")
        self.assertEqual(data["native_subagent"], "NOT_VERIFIED")
        self.assertEqual(data["sandbox"], "HOST_POLICY_ONLY")
        self.assertFalse(launch.call_args.kwargs.get("shell", False))
        self.assertIn("--permission-mode", launch.call_args.args[0])
        self.assertNotIn("Read this repository", " ".join(launch.call_args.args[0]))
        self.assertIn("Read this repository", process.communicate.call_args.kwargs["input"])

    def test_invalid_timeout_and_unsafe_workspace(self):
        with self.assertRaises(ValueError):
            hr.dispatch("claude", "qa", "hi", self.cwd, timeout=5)
        with self.assertRaises(ValueError):
            hr.build("not-a-host", "qa", "hi", self.cwd)
        with self.assertRaises(ValueError):
            hr.build("claude", "qa", "hi", self.cwd / "does-not-exist")


if __name__ == "__main__":
    unittest.main()
