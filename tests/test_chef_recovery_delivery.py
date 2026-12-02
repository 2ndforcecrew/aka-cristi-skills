"""Regression tests using isolated Git repositories and mocked model turns."""
from contextlib import closing
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import chef_dual_engine as chef


class RecoveryDeliveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.repo = self.root / "source"
        self.repo.mkdir()
        self.db = self.root / "chef.sqlite3"
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        (self.repo / "calculator.py").write_text("def add(a,b): return a-b\n")
        (self.repo / "test_calculator.py").write_text(
            "import unittest\nfrom calculator import add\n"
            "class T(unittest.TestCase):\n"
            "    def test_add(self): self.assertEqual(add(2,3),5)\n")
        self.git("add", ".")
        self.git("commit", "-qm", "baseline")
        self.calls = []

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args])

    def fake(self, role, prompt, workspace, timeout, **kwargs):
        self.calls.append(role)
        if role == "factory":
            (workspace / "calculator.py").write_text("def add(a,b): return a+b\n")
        if role == "studio" and self.calls.count("studio") == 1:
            return {"status": "FAILED", "reason": "timeout"}
        return {"status": "COMPLETED", "thread_ids": [role],
                "output": "CHEF_QA_VERDICT: PASS" if role == "qa" else "review"}

    def run_task(self, **kwargs):
        with patch.object(chef, "run_codex", side_effect=self.fake):
            return chef.orchestrate("hybrid", "fix addition", self.repo, self.db, **kwargs)

    def test_resume_budget_and_delivery(self):
        first = self.run_task(timeout=5)
        self.assertEqual(first["status"], "BLOCKED")
        second = self.run_task(timeout=10, task_id=first["task_id"], deliver_unittest=True)
        self.assertEqual(second["delivery"]["status"], "DELIVERED")
        self.assertEqual(self.calls, ["factory", "studio", "studio", "qa"])
        self.assertIn(b"return a+b", self.git("diff", "--cached"))
        self.assertEqual(second["release"], "BLOCKED")

    def test_auto_recovery(self):
        result = self.run_task(timeout=10, auto_recover=True)
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        self.assertEqual(self.calls, ["factory", "studio", "studio", "qa"])
        self.assertEqual(self.git("status", "--porcelain"), b"")
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM events WHERE status='AUTO_RETRY'").fetchone()[0], 1)

    def test_prompt_mismatch_still_rejected(self):
        first = self.run_task(timeout=5)
        with self.assertRaisesRegex(ValueError, "prompt"):
            chef.orchestrate("hybrid", "different task", self.repo, self.db,
                             timeout=10, task_id=first["task_id"])

    def test_delivery_requires_qa_verdict(self):
        result = self.run_task(timeout=10, auto_recover=True)
        result["results"]["qa"]["output"] = "No explicit verdict"
        head = self.git("rev-parse", "HEAD").decode().strip()
        delivery = chef.deliver_verified_unittest(self.repo, head, result["results"], 10)
        self.assertEqual(delivery["status"], "BLOCKED")
        self.assertEqual(self.git("status", "--porcelain"), b"")


    def test_completed_legacy_qa_missing_verdict_reaudited(self):
        original = self.fake
        def legacy(role, prompt, workspace, timeout, **kwargs):
            result = original(role, prompt, workspace, timeout, **kwargs)
            if role == "qa":
                result["output"] = "Legacy review with no delivery verdict"
            return result
        with patch.object(chef, "run_codex", side_effect=legacy):
            first = chef.orchestrate("hybrid", "fix addition", self.repo, self.db,
                                     timeout=10, auto_recover=True)
        self.assertEqual(first["status"], "REVIEW_REQUIRED")
        second = self.run_task(timeout=10, task_id=first["task_id"],
                               deliver_unittest=True, auto_recover=True)
        self.assertEqual(second["delivery"]["status"], "DELIVERED")
        self.assertEqual(self.calls, ["factory", "studio", "studio", "qa", "qa"])

    def test_explicit_qa_fail_not_retried(self):
        original = self.fake
        def reject(role, prompt, workspace, timeout, **kwargs):
            result = original(role, prompt, workspace, timeout, **kwargs)
            if role == "qa":
                result["output"] = "CHEF_QA_VERDICT: FAIL"
            return result
        with patch.object(chef, "run_codex", side_effect=reject):
            first = chef.orchestrate("hybrid", "fix addition", self.repo, self.db,
                                     timeout=10, auto_recover=True, deliver_unittest=True)
        second = self.run_task(timeout=10, task_id=first["task_id"],
                               deliver_unittest=True, auto_recover=True)
        self.assertEqual(second["delivery"]["status"], "BLOCKED")
        self.assertEqual(self.calls.count("qa"), 1)
        self.assertEqual(self.git("status", "--porcelain"), b"")


    def test_preflight_failure_preserves_attempt_budget(self):
        with patch.object(chef, "codex_preflight", return_value={"status": "FAILED"}):
            result = self.run_task(timeout=10, preflight=True, auto_recover=True)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(self.calls, [])
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM attempts").fetchone()[0], 0)

    def test_network_retry_has_separate_budget(self):
        original = self.fake
        def flaky(role, prompt, workspace, timeout, **kwargs):
            if role == "qa" and self.calls.count("qa") < 3:
                self.calls.append(role)
                if self.calls.count("qa") == 1:
                    return {"status": "FAILED", "reason": "network transport failure",
                            "failure_class": "NETWORK"}
                return {"status": "FAILED", "reason": "timeout"}
            return original(role, prompt, workspace, timeout, **kwargs)
        with patch.object(chef, "run_codex", side_effect=flaky):
            result = chef.orchestrate("hybrid", "fix addition", self.repo, self.db,
                                      timeout=10, auto_recover=True, deliver_unittest=True)
        self.assertEqual(result["delivery"]["status"], "DELIVERED")
        self.assertEqual(self.calls.count("qa"), 4)
        self.assertIn(b"return a+b", self.git("diff", "--cached"))

    def test_network_budget_stops_automatic_retry(self):
        original = self.fake
        def offline(role, prompt, workspace, timeout, **kwargs):
            if role == "qa":
                self.calls.append(role)
                return {"status": "FAILED", "reason": "network transport failure",
                        "failure_class": "NETWORK"}
            return original(role, prompt, workspace, timeout, **kwargs)
        with patch.object(chef, "run_codex", side_effect=offline):
            first = chef.orchestrate("hybrid", "fix addition", self.repo, self.db,
                                     timeout=10, auto_recover=True, deliver_unittest=True)
        self.assertEqual(first["status"], "BLOCKED")
        self.assertEqual(self.calls.count("qa"), 2)
        second = self.run_task(timeout=10, task_id=first["task_id"],
                               deliver_unittest=True, auto_recover=True)
        self.assertEqual(second["delivery"]["status"], "DELIVERED")
        self.assertEqual(self.calls.count("qa"), 3)

    def test_transport_classifier_ignores_agent_prose(self):
        self.assertTrue(chef._network_failure([{"type": "error",
                        "message": "Transport channel closed"}], ""))
        self.assertFalse(chef._network_failure([{"type": "item.completed",
                         "item": {"type": "agent_message", "text": "connection failed"}}], ""))

    def test_verdict_only_from_final_agent_message(self):
        event = lambda text: {"type": "item.completed",
                              "item": {"type": "agent_message", "text": text}}
        result = {"output": "CHEF_QA_VERDICT: PASS",
                  "events": [event("CHEF_QA_VERDICT: PASS"), event("Review incomplete")]}
        self.assertEqual(chef._qa_verdict_lines(result), [])

    def test_delivery_rejects_duplicate_thread_identity(self):
        result = self.run_task(timeout=10, auto_recover=True)
        result["results"]["qa"]["thread_ids"] = result["results"]["factory"]["thread_ids"]
        head = self.git("rev-parse", "HEAD").decode().strip()
        delivery = chef.deliver_verified_unittest(self.repo, head, result["results"], 10)
        self.assertEqual(delivery["status"], "BLOCKED")
        self.assertEqual(self.git("status", "--porcelain"), b"")


    def test_pytest_profile_runs_real_tests_and_delivers(self):
        import importlib.util
        if importlib.util.find_spec("pytest") is None:
            self.skipTest("pytest not installed")
        result = self.run_task(timeout=30, auto_recover=True, delivery_profile="pytest")
        self.assertEqual(result["delivery"]["status"], "DELIVERED", result["delivery"])
        self.assertEqual(result["delivery"]["profile"], "pytest")
        self.assertIn("1 passed", result["delivery"]["test_output"])
        self.assertIn(b"return a+b", self.git("diff", "--cached"))
        self.assertEqual(result["release"], "BLOCKED")

    def test_node_profile_runs_real_tests_and_delivers(self):
        import shutil
        if shutil.which("node") is None:
            self.skipTest("Node.js not installed")
        (self.repo / "calculator.js").write_text("module.exports = (a,b) => a-b;\n")
        (self.repo / "calculator.test.js").write_text(
            "const test = require('node:test');\n"
            "const assert = require('node:assert/strict');\n"
            "const add = require('./calculator');\n"
            "test('addition', () => assert.equal(add(2,3),5));\n")
        self.git("add", ".")
        self.git("commit", "-qm", "node baseline")
        def worker(role, prompt, workspace, timeout, **kwargs):
            self.calls.append(role)
            if role == "factory":
                (workspace / "calculator.js").write_text("module.exports = (a,b) => a+b;\n")
            return {"status": "COMPLETED", "thread_ids": [role],
                    "output": "CHEF_QA_VERDICT: PASS" if role == "qa" else "review"}
        with patch.object(chef, "run_codex", side_effect=worker):
            result = chef.orchestrate("hybrid", "fix node addition", self.repo, self.db,
                                      timeout=30, delivery_profile="node-test")
        self.assertEqual(result["delivery"]["status"], "DELIVERED", result["delivery"])
        self.assertEqual(result["delivery"]["profile"], "node-test")
        self.assertIn(b"a+b", self.git("diff", "--cached"))
        self.assertEqual(result["release"], "BLOCKED")

    def test_unknown_delivery_profile_rejected(self):
        with self.assertRaisesRegex(ValueError, "unsupported delivery profile"):
            self.run_task(timeout=10, delivery_profile="arbitrary-shell")
        self.assertEqual(self.calls, [])

    def test_delivery_requires_hybrid_roles(self):
        with self.assertRaisesRegex(ValueError, "hybrid"):
            chef.orchestrate("factory", "fix addition", self.repo, self.db,
                             timeout=10, delivery_profile="unittest")
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
