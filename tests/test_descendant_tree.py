"""Offline tests for tools/descendant_tree.py.

Linux /proc tree building is checked against the live process tree;
macOS ps parsing is checked with a fixed-string fixture (so it runs
on any platform); pid liveness covers live, dead, zombie and EPERM
(UNKNOWN) cases.
"""
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.descendant_tree import (
    _descendants,
    _kill_probe,
    _parse_ps_output,
    enumerate_descendants,
    pid_alive,
    pid_status,
)

_PS_FIXTURE = """  PID  PPID COMMAND
    1     0 /sbin/launchd
  100     1 /usr/libexec/foo
  200   100 python3 /tmp/a.py
  300   200 python3 /tmp/b.py
  400   100 python3 /tmp/c.py
"""


def _children_map(mapping):
    children = {}
    for pid, ppid in mapping.items():
        children.setdefault(ppid, []).append(pid)
    return children


class PsParsingTests(unittest.TestCase):
    def test_parse_ps_output(self):
        mapping = _parse_ps_output(_PS_FIXTURE)
        self.assertEqual(mapping, {1: 0, 100: 1, 200: 100, 300: 200, 400: 100})

    def test_parse_ps_output_skips_header_and_junk(self):
        text = "PID PPID COMMAND\nnot-a-pid x foo\n  7   1 /bin/sh\n"
        self.assertEqual(_parse_ps_output(text), {7: 1})

    def test_descendants_from_parsed_map(self):
        children = _children_map(_parse_ps_output(_PS_FIXTURE))
        self.assertEqual(sorted(_descendants(children, 100)), [200, 300, 400])
        self.assertEqual(_descendants(children, 300), [])
        self.assertEqual(sorted(_descendants(children, 1)), [100, 200, 300, 400])

    def test_descendants_unknown_root_is_empty(self):
        children = _children_map(_parse_ps_output(_PS_FIXTURE))
        self.assertEqual(_descendants(children, 999999), [])


class KillProbeTests(unittest.TestCase):
    def test_kill_probe_permission_error_is_unknown(self):
        with patch("tools.descendant_tree.os.kill",
                   side_effect=PermissionError(1, "x")):
            self.assertEqual(_kill_probe(12345), "UNKNOWN")

    def test_kill_probe_lookup_error_is_dead(self):
        with patch("tools.descendant_tree.os.kill",
                   side_effect=ProcessLookupError(3, "x")):
            self.assertEqual(_kill_probe(12345), "DEAD")

    def test_kill_probe_success_is_alive(self):
        with patch("tools.descendant_tree.os.kill", return_value=None):
            self.assertEqual(_kill_probe(12345), "ALIVE")

    def test_kill_probe_other_os_error_is_unknown(self):
        with patch("tools.descendant_tree.os.kill",
                   side_effect=OSError(22, "x")):
            self.assertEqual(_kill_probe(12345), "UNKNOWN")


@unittest.skipUnless(Path("/proc").is_dir(), "Linux /proc tree")
class ProcTreeTests(unittest.TestCase):
    def test_enumerate_live_child(self):
        proc = subprocess.Popen(
            [sys.executable, "-c", "import time; time.sleep(30)"],
            stdin=subprocess.DEVNULL)
        try:
            self.assertIn(proc.pid, enumerate_descendants(os.getpid()))
            self.assertEqual(enumerate_descendants(proc.pid), [])
        finally:
            proc.kill()
            proc.wait()
        self.assertNotIn(proc.pid, enumerate_descendants(os.getpid()))

    def test_pid_status_current_and_dead(self):
        self.assertEqual(pid_status(os.getpid()), "ALIVE")
        self.assertTrue(pid_alive(os.getpid()))
        proc = subprocess.Popen([sys.executable, "-c", "pass"],
                                stdin=subprocess.DEVNULL)
        proc.wait()
        self.assertEqual(pid_status(proc.pid), "DEAD")
        self.assertFalse(pid_alive(proc.pid))

    def test_zombie_counts_as_dead(self):
        # A child that exited but has not been reaped yet is a zombie
        # (state Z in /proc): DEAD, even though kill(pid, 0) still
        # succeeds until it is reaped. Do not poll/wait before the
        # check -- either would reap it and hide the zombie.
        proc = subprocess.Popen([sys.executable, "-c", "pass"],
                                stdin=subprocess.DEVNULL)
        try:
            time.sleep(0.5)
            self.assertEqual(pid_status(proc.pid), "DEAD")
            self.assertFalse(pid_alive(proc.pid))
        finally:
            proc.wait()


if __name__ == "__main__":
    unittest.main()
