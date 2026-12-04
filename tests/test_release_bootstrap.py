"""PowerShell security contract; Windows CI additionally parses/runs the script."""
import os
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from tools.system_dependencies import _merge_windows_path

ROOT = Path(__file__).resolve().parents[1]


class BootstrapReleaseTests(unittest.TestCase):
    def test_unverified_remote_sources_are_blocked_before_dependencies(self):
        raw = (ROOT / "install.ps1").read_text()
        self.assertIn('Remote source bootstrap is BLOCKED', raw)
        self.assertLess(raw.index('Remote source bootstrap is BLOCKED'), raw.index('$python = Get-PythonExecutable'))
        self.assertNotIn('chatgpt.com/codex/install.ps1', raw)
        self.assertNotIn('Expand-Archive', raw)
        self.assertNotIn('Invoke-WebRequest', raw)
        self.assertIn('--expected-sha256', raw)
        self.assertIn('--expected-commit', raw)

    @unittest.skipUnless(os.name == "posix" and shutil.which("bash"), "requires a POSIX Bash launcher")
    def test_eof_declines_install_and_macos_wrapper_runs_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve() / "private-home"
            codex = home / "codex"
            env = {**os.environ, "HOME": str(home), "CODEX_HOME": str(codex)}
            for args in ([str(ROOT / "install-chef.sh")], [str(ROOT / "Install CHEF.command"), "--preview"],
                         [str(ROOT / "Install CHEF Linux.sh"), "--preview"]):
                with self.subTest(launcher=args[0]):
                    run = subprocess.run(args, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                                         text=True, timeout=30, check=False)
                    self.assertEqual(run.returncode, 0, run.stderr)
                    self.assertEqual(json.loads(run.stdout)["status"], "PREVIEW")
                    self.assertFalse(home.exists())

    def test_windows_path_refresh_appends_only_qualified_unique_paths(self):
        current = r'C:\Windows;C:\Tools'
        additions = [r'c:\tools\.', r'"C:\Program Files\Git\cmd"', r'C:relative', r'\rooted',
                     r'%CHEF_TEST_UNKNOWN_PATH%\bin']
        self.assertEqual(_merge_windows_path(current, additions),
                         current + r';C:\Program Files\Git\cmd')


if __name__ == '__main__':
    unittest.main()
