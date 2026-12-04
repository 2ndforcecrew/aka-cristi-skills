"""Offline tests; mocked adapters do not count as live agent acceptance."""
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools import chef_dual_engine

class DualEngineTests(unittest.TestCase):
    def test_route(self):
        self.assertEqual(chef_dual_engine.route("hybrid"), ["factory", "studio"])
        with self.assertRaises(ValueError):
            chef_dual_engine.route("unknown")

    def test_missing_cli_is_not_run(self):
        with patch.object(chef_dual_engine, "codex_available", return_value=False):
            self.assertEqual(chef_dual_engine.run_codex("factory", "x", Path.cwd())["status"], "NOT_RUN")

    def test_cannot_complete_when_codex_reports_sandbox_startup_denied(self):
        denial = "error building bubblewrap command: app-server socket directory must be a user-owned directory with mode 0700"
        for command_output, status, failure in ((denial, "FAILED", "SANDBOX_UNAVAILABLE"),
                                                ("fixture test failed", "COMPLETED", None)):
            with self.subTest(command_output=command_output), \
                 patch.object(chef_dual_engine, "codex_available", return_value=True), \
                 patch.object(chef_dual_engine.subprocess, "Popen") as popen:
                events = [{"type": "item.completed", "item": {"type": "command_execution", "exit_code": 1,
                           "aggregated_output": command_output}}, {"type": "turn.completed"}]
                # run_codex drains via _start_pipe_readers (readline on
                # real binary streams), never via communicate(): feed the
                # mock process real BytesIO pipes.
                popen.return_value.stdout = io.BytesIO(
                    "\n".join(map(json.dumps, events)).encode())
                popen.return_value.stderr = io.BytesIO(b"")
                popen.return_value.wait.return_value = 0
                popen.return_value.returncode = 0
                result = chef_dual_engine.run_codex("factory", "inspect fixture", Path.cwd())
                self.assertEqual((result["status"], result["failure_class"], result["exit_code"]), (status, failure, 0))

    def test_real_execution_not_claimed_from_mock(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(chef_dual_engine, "run_codex", return_value={"status": "COMPLETED"}):
                result = chef_dual_engine.execute("hybrid", "inspect", folder, Path(folder)/"events.db")
            self.assertEqual(result["status"], "REVIEW_REQUIRED")
            self.assertEqual(result["qa"]["status"], "COMPLETED")

    def test_failed_agent_blocks_qa(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(chef_dual_engine, "run_codex", return_value={"status": "FAILED"}):
                result = chef_dual_engine.execute("hybrid", "inspect", folder, Path(folder)/"events.db")
            self.assertEqual(result["status"], "BLOCKED")
            self.assertEqual(result["qa"], "NOT_RUN")

if __name__ == "__main__":
    unittest.main()
