"""Offline tests for tools/verify_windows_interrupt_recovery.py.

The full six-check driver needs a physical Windows machine and a
previous-release checkout, so it is not executed here. These tests
cover what can be checked anywhere: the platform guard, the check
names (identical to the hosted-runner evidence), the external-kill
shape (a separate taskkill process, never child.kill()), and the
verdict header. Windows-only tests assert a real external taskkill
actually kills a sleeping child.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import tools.verify_windows_interrupt_recovery as mod
from tools.verify_windows_interrupt_recovery import (
    CHECKS,
    _external_kill,
    default_output_path,
    main,
    run,
)

EXPECTED_CHECKS = (
    "clean_install_and_repeat",
    "external_process_kill_and_checkpoint_recovery",
    "old_release_to_candidate_upgrade",
    "rollback_and_unrelated_file_preservation",
    "uncheckpointed_automatic_recovery",
    "uncheckpointed_interruption_fail_closed",
)


class ScriptFormTests(unittest.TestCase):
    """F2: the tool must run --help both as a module and as a script.

    Script form (``python3
    tools/verify_windows_interrupt_recovery.py --help``) used to
    crash with ``ModuleNotFoundError: No module named 'tools'``
    (and, past that, ``No module named 'aka_skills'``) because the
    repo root was not on sys.path. The platform guard must not fire
    on --help either: --help exits 0 on Linux too. A sys.path
    bootstrap in the tool must make both forms exit 0.
    """

    def test_module_and_script_forms_accept_help(self):
        root = Path(__file__).resolve().parents[1]
        for argv in (
                [sys.executable, "-m",
                 "tools.verify_windows_interrupt_recovery", "--help"],
                [sys.executable,
                 "tools/verify_windows_interrupt_recovery.py", "--help"]):
            with self.subTest(argv=argv):
                proc = subprocess.run(
                    argv, cwd=str(root), capture_output=True, timeout=60,
                    stdin=subprocess.DEVNULL)
                self.assertEqual(
                    proc.returncode, 0,
                    proc.stderr.decode("utf-8", "replace"))


class CheckNamesTests(unittest.TestCase):
    def test_six_checks_match_hosted_runner(self):
        self.assertEqual(CHECKS, EXPECTED_CHECKS)

    def test_check_names_match_windows_release_acceptance_keys(self):
        # The hosted-runner driver returns exactly these keys; the
        # physical driver must not rename any of them.
        from tools.windows_release_acceptance import run as hosted_run
        import inspect
        source = inspect.getsource(hosted_run)
        for name in CHECKS:
            self.assertIn('"%s"' % name, source)


class PlatformGuardTests(unittest.TestCase):
    @unittest.skipIf(os.name == "nt", "non-Windows guard only")
    def test_non_windows_is_not_run(self):
        result = run(previous="/nonexistent/previous")
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertIn("NOT_WINDOWS", result["reason"])
        self.assertEqual(result["host_class"], "PHYSICAL")
        self.assertEqual(result["codex_version"], "NOT_APPLICABLE")
        self.assertIsNone(result["events_file"])
        self.assertIn("events_file_reason", result)

    @unittest.skipIf(os.name == "nt", "non-Windows guard only")
    def test_main_exits_2_on_linux(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            self.assertEqual(
                main(["--previous", "/nonexistent/previous",
                      "--out", str(out_dir)]), 2)
            verdicts = list(out_dir.glob(
                "windows-interrupt-recovery-*.json"))
            self.assertEqual(len(verdicts), 1)
            verdict = json.loads(verdicts[0].read_text(encoding="utf-8"))
            self.assertEqual(verdict["status"], "NOT_RUN")
            self.assertEqual(verdict["host_class"], "PHYSICAL")


class ExternalKillTests(unittest.TestCase):
    def test_taskkill_command_shape(self):
        seen = []

        def fake_runner(cmd, **kwargs):
            seen.append(cmd)
            return SimpleNamespace(returncode=0, stdout=b"", stderr=b"")

        kill = _external_kill(1234, runner=fake_runner)
        self.assertEqual(kill["method"], "taskkill")
        self.assertEqual(kill["command"],
                         ["taskkill", "/PID", "1234", "/F"])
        self.assertEqual(kill["returncode"], 0)
        self.assertEqual(seen, [["taskkill", "/PID", "1234", "/F"]])

    def test_taskkill_failure_falls_back_to_stop_process(self):
        calls = []

        def fake_runner(cmd, **kwargs):
            calls.append(cmd)
            if cmd[0] == "taskkill":
                return SimpleNamespace(returncode=1, stdout=b"",
                                       stderr=b"not found")
            return SimpleNamespace(returncode=0, stdout=b"", stderr=b"")

        kill = _external_kill(5678, runner=fake_runner)
        self.assertEqual(kill["method"], "stop-process")
        self.assertEqual(kill["command"][0], "powershell")
        self.assertIn("5678", " ".join(kill["command"]))
        self.assertEqual(len(calls), 2)

    def test_evidence_kill_is_never_child_kill(self):
        # Static guard: the only actual child.kill() CALL in the
        # driver is the process-hygiene cleanup in kill_at_checkpoint's
        # finally block, explicitly recorded separately. (Docstrings
        # mention child.kill() in prose; only call statements count.)
        # The evidence kill always goes through _external_kill /
        # taskkill.
        source = Path(mod.__file__).read_text(encoding="utf-8")
        calls = re.findall(r"(?m)^\s+child\.kill\(\)\s*$", source)
        self.assertEqual(len(calls), 1)
        self.assertIn("cleanup_child_kill", source)
        self.assertIn("taskkill", source)

    @unittest.skipUnless(os.name == "nt",
                         "real taskkill needs Windows")
    def test_real_taskkill_kills_sleeping_child(self):
        child = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(60)"],
            stdin=subprocess.DEVNULL)
        try:
            self.assertIsNone(child.poll())
            kill = _external_kill(child.pid)
            self.assertEqual(kill["returncode"], 0)
            self.assertEqual(child.wait(timeout=15), 1)
        finally:
            if child.poll() is None:
                child.kill()
                child.wait(timeout=15)


class OutputNamingTests(unittest.TestCase):
    def test_default_output_path_naming(self):
        path = default_output_path("1dc8aac")
        self.assertTrue(path.name.startswith(
            "windows-interrupt-recovery-1dc8aac-"))
        self.assertTrue(path.name.endswith(".json"))
        self.assertEqual(path.parent.name, "four-role-e2e")


if __name__ == "__main__":
    unittest.main()
