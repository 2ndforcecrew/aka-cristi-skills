"""Forced offline isolation (item 1).

Regression for the 2026-12-01 incident: a runner refactor renamed the
function the tests mocked, so two tests executed the real Codex CLI
live and consumed model quota. The guard (tools/offline_guard.py)
refuses ``codex exec`` — the only model-consuming subcommand — inside
any unittest process; read-only probes (--version, login status) stay
allowed. These tests prove the guard arms, blocks real exec calls,
lets fake binaries and read-only probes through, stays off outside
unittest, and can be opted out of explicitly with
AKA_ALLOW_LIVE_CODEX=1.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
REAL_CODEX = shutil.which("codex")


@unittest.skipUnless(os.name == "posix", "run_in_process_group is POSIX-only")
class TestOfflineIsolation(unittest.TestCase):
    def setUp(self):
        # Final QA (2026-12-02): the env-prefix test runs alphabetically
        # before test_guard_is_armed (the only test importing a runner),
        # so on a standalone run the guard was never armed and
        # _is_real_codex_exec saw _REAL_CODEX=None. Arm it here so
        # every test in this class verifies its own subject; install()
        # is idempotent. Subprocess-spawned tests are unaffected (fresh
        # interpreters).
        from tools import offline_guard
        offline_guard.install()

    def test_guard_is_armed(self):
        import tools.chef_dual_engine  # noqa: F401 - import arms the guard
        self.assertTrue(
            getattr(subprocess.Popen, "_aka_offline_guard", False))
        self.assertTrue(
            getattr(subprocess.run, "_aka_offline_guard", False))

    @unittest.skipUnless(REAL_CODEX, "Codex CLI not installed")
    def test_real_codex_exec_popen_blocked(self):
        with self.assertRaises(RuntimeError):
            subprocess.Popen([REAL_CODEX, "exec", "x"])

    @unittest.skipUnless(REAL_CODEX, "Codex CLI not installed")
    def test_real_codex_exec_run_blocked(self):
        with self.assertRaises(RuntimeError):
            subprocess.run([REAL_CODEX, "exec", "x"], capture_output=True)

    @unittest.skipUnless(REAL_CODEX, "Codex CLI not installed")
    def test_readonly_probes_allowed(self):
        # --version / login status consume no quota and the install
        # CLI's tests legitimately exercise them against the real binary.
        for args in ([REAL_CODEX, "--version"],
                     [REAL_CODEX, "login", "status"]):
            proc = subprocess.run(args, capture_output=True, timeout=10)
            self.assertIsInstance(proc.returncode, int)

    @unittest.skipUnless(REAL_CODEX, "Codex CLI not installed")
    def test_env_prefix_string_form_still_blocked(self):
        # QA follow-up: "FOO=1 codex exec" must not slip past the
        # guard. Checked at the predicate level only — never executed
        # (a real exec would consume model quota).
        from tools.offline_guard import _is_real_codex_exec
        self.assertTrue(
            _is_real_codex_exec("FOO=1 %s exec x" % REAL_CODEX))
        self.assertTrue(
            _is_real_codex_exec("env FOO=1 BAR=2 %s exec x" % REAL_CODEX))
        self.assertFalse(
            _is_real_codex_exec("FOO=1 %s --version" % REAL_CODEX))
        self.assertFalse(
            _is_real_codex_exec("%s --version" % REAL_CODEX))
        self.assertTrue(
            _is_real_codex_exec([REAL_CODEX, "exec", "x"]))

    @unittest.skipUnless(REAL_CODEX, "Codex CLI not installed")
    def test_runner_refuses_real_codex(self):
        from tools import chef_dual_engine
        with self.assertRaises(RuntimeError):
            chef_dual_engine.run_in_process_group(
                [REAL_CODEX, "exec", "x"], cwd=str(REPO), timeout=5)

    def test_fake_codex_script_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "codex"
            fake.write_text("#!/bin/sh\necho fake-codex\n")
            fake.chmod(0o755)
            proc = subprocess.run(
                [str(fake)], capture_output=True, timeout=10, text=True)
            self.assertEqual(proc.stdout.strip(), "fake-codex")

    def test_other_binaries_allowed(self):
        proc = subprocess.run(
            [sys.executable, "-c", "print(1)"],
            capture_output=True, timeout=10, text=True)
        self.assertEqual(proc.stdout.strip(), "1")

    def test_guard_not_armed_outside_unittest(self):
        code = (
            "import subprocess, sys; sys.path.insert(0, %r); "
            "import tools.chef_dual_engine; "
            "print('ARMED' if getattr(subprocess.Popen, "
            "'_aka_offline_guard', False) else 'CLEAR')" % str(REPO))
        proc = subprocess.run(
            [sys.executable, "-c", code], capture_output=True,
            timeout=30, text=True, cwd=str(REPO))
        self.assertIn("CLEAR", proc.stdout, proc.stdout + proc.stderr)

    @unittest.skipUnless(REAL_CODEX, "Codex CLI not installed")
    def test_opt_out_disarms_guard(self):
        # Opt-out is verified by the guard being absent, never by
        # running a real exec (that would consume model quota).
        code = (
            "import subprocess, sys; sys.path.insert(0, %r); "
            "import tools.chef_dual_engine; "
            "print('ARMED' if getattr(subprocess.Popen, "
            "'_aka_offline_guard', False) else 'CLEAR')" % str(REPO))
        env = dict(os.environ, AKA_ALLOW_LIVE_CODEX="1")
        proc = subprocess.run(
            [sys.executable, "-c", code], capture_output=True,
            timeout=30, text=True, cwd=str(REPO), env=env)
        self.assertIn("CLEAR", proc.stdout, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
