"""Stdin isolation for the streamed POSIX runner.

Regression for the attempt 1 / attempt 2 / L4 stalls (2026-12-01):
`codex exec` reads stdin for additional input, so a child that inherits
an open pipe as stdin stalls before emitting any event. The identical
full four-role prompt with stdin=/dev/null completed in 53 s
(layer-L4-stdin-20261201.json), while the three tool runs that inherited
stdin all stalled to their timeout.

The test below would fail without the fix: it hands the driver process
an open pipe as stdin and holds the write end open, so any child that
inherits that pipe blocks forever on sys.stdin.read() until the runner's
timeout fires.
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

DRIVER = '''
import os
import sys

sys.path.insert(0, os.getcwd())
from tools.chef_dual_engine import run_in_process_group

FAKE = "import sys; print('EOF' if sys.stdin.read() == '' else 'DATA')"
try:
    result = run_in_process_group(
        [sys.executable, "-c", FAKE], cwd=os.getcwd(), timeout=10)
    print("STDIN-READ-RESULT:", result.stdout.decode(errors="replace").strip())
except Exception as exc:  # noqa: BLE001 - any failure here must be loud
    print("RUNNER-FAILED:", type(exc).__name__)
    sys.exit(2)
'''


@unittest.skipUnless(os.name == "posix", "run_in_process_group is POSIX-only")
class TestStdinIsolation(unittest.TestCase):
    def test_runner_closes_stdin_for_child(self):
        read_fd, write_fd = os.pipe()
        driver = None
        try:
            with tempfile.NamedTemporaryFile(
                    "w", suffix=".py", delete=False) as handle:
                handle.write(DRIVER)
                driver = handle.name
            env = dict(os.environ, PYTHONPATH=str(REPO))
            proc = subprocess.run(
                [sys.executable, driver], cwd=str(REPO), env=env,
                stdin=read_fd, capture_output=True, timeout=60, text=True)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("STDIN-READ-RESULT: EOF", proc.stdout)
        finally:
            os.close(read_fd)
            os.close(write_fd)
            if driver is not None:
                os.unlink(driver)


if __name__ == "__main__":
    unittest.main()
