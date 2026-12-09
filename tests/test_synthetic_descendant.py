"""Offline tests for tools/fixtures/synthetic_descendant.py.

No real Codex run: the fixture is launched directly and its marker
file, parent/child chain, command line and killability are checked.
"""
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
import uuid
from pathlib import Path

FIXTURE = (Path(__file__).resolve().parents[1] / "tools" / "fixtures"
           / "synthetic_descendant.py")


def _kill_pids(pids):
    """Best-effort kill of every pid (SIGKILL on POSIX, SIGTERM on Windows)."""
    sig = signal.SIGKILL if os.name == "posix" else signal.SIGTERM
    for pid in pids:
        try:
            os.kill(pid, sig)
        except (ProcessLookupError, PermissionError, OSError):
            pass


def _read_marker(marker):
    rows = []
    for line in Path(marker).read_text(encoding="utf-8").splitlines():
        rows.append(json.loads(line))
    return rows


def _read_cmdline(pid):
    """Process command line for *pid* as a space-joined string.

    Prefers /proc/<pid>/cmdline (Linux): it carries the full argv,
    while `ps -o args=` truncates long command lines -- with the
    venv interpreter path the tagged token falls past the cut and
    the pytest run fails (the system-Python unittest run passed only
    because its interpreter path is shorter). Falls back to `ps`
    on POSIX without /proc (e.g. macOS).
    """
    proc_path = Path("/proc") / str(pid) / "cmdline"
    try:
        raw = proc_path.read_bytes()
    except OSError:
        out = subprocess.run(
            ["ps", "-p", str(pid), "-o", "args="],
            capture_output=True, timeout=10,
            stdin=subprocess.DEVNULL)
        return out.stdout.decode("utf-8", errors="replace")
    return raw.replace(b"\x00", b" ").decode("utf-8", errors="replace")


def _wait_for_rows(marker, count, timeout=15.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if Path(marker).exists():
            rows = _read_marker(marker)
            if len(rows) >= count:
                return rows
        time.sleep(0.1)
    return _read_marker(marker) if Path(marker).exists() else []


def _wait_dead(pids, timeout=5.0):
    """Poll until every pid is gone (POSIX only; zombie-aware via ESRCH)."""
    deadline = time.monotonic() + timeout
    for pid in pids:
        while True:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                break
            if time.monotonic() > deadline:
                raise AssertionError("pid %d still alive after kill" % pid)
            time.sleep(0.05)


class SyntheticDescendantTests(unittest.TestCase):
    def test_three_process_tree_and_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "descendants.jsonl"
            token = "aka-chef-descendant-" + str(uuid.uuid4())
            proc = subprocess.Popen(
                [sys.executable, str(FIXTURE), "--token", token,
                 "--marker", str(marker)],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            pids = []
            try:
                rows = _wait_for_rows(marker, 3)
                self.assertEqual(len(rows), 3)
                by_role = {row["role"]: row for row in rows}
                self.assertEqual(set(by_role), {"root", "child", "grandchild"})
                for row in rows:
                    self.assertEqual(row["token"], token)
                    self.assertIsInstance(row["pid"], int)
                    self.assertIsInstance(row["ppid"], int)
                    self.assertIn("started_at", row)
                self.assertEqual(by_role["root"]["pid"], proc.pid)
                self.assertEqual(by_role["child"]["ppid"],
                                 by_role["root"]["pid"])
                self.assertEqual(by_role["grandchild"]["ppid"],
                                 by_role["child"]["pid"])
                pids = [row["pid"] for row in rows]
                if os.name == "posix":
                    # The tagged token is visible in the command line.
                    self.assertIn(token, _read_cmdline(proc.pid))
                    # All three are alive while sleeping.
                    for pid in pids:
                        os.kill(pid, 0)
            finally:
                if marker.exists():
                    pids = [row["pid"] for row in _read_marker(marker)]
                _kill_pids(pids)
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=10)
            if os.name == "posix":
                _wait_dead(pids)

    def test_grandchild_role_writes_one_row_and_spawns_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "descendants.jsonl"
            token = "aka-chef-descendant-" + str(uuid.uuid4())
            proc = subprocess.Popen(
                [sys.executable, str(FIXTURE), "--token", token,
                 "--marker", str(marker), "--role", "grandchild"],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                rows = _wait_for_rows(marker, 1)
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0]["role"], "grandchild")
                self.assertEqual(rows[0]["pid"], proc.pid)
                time.sleep(0.5)
                self.assertEqual(len(_read_marker(marker)), 1)
            finally:
                _kill_pids([proc.pid])
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=10)

    def test_missing_token_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run(
                [sys.executable, str(FIXTURE),
                 "--marker", str(Path(tmp) / "descendants.jsonl")],
                capture_output=True, timeout=30, stdin=subprocess.DEVNULL)
            self.assertEqual(proc.returncode, 2)

    def test_invalid_role_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run(
                [sys.executable, str(FIXTURE), "--token", "x",
                 "--marker", str(Path(tmp) / "descendants.jsonl"),
                 "--role", "great-grandchild"],
                capture_output=True, timeout=30, stdin=subprocess.DEVNULL)
            self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
