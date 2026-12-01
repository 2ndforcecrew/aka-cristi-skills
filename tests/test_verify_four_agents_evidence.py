"""Offline tests for issue #97 evidence persistence (no real Codex runs).

Covers: the streamed POSIX runner keeps lines and partial output on
timeout; the blocking-stage classifier; the partial timeout verdict;
and run()'s timeout path writing the events file.
"""
import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.chef_dual_engine import (
    ProcessGroupTimeout,
    run_in_process_group,
)
from tools.verify_four_agents import (
    blocking_stage,
    partial_timeout_verdict,
    run,
)

ROOT = "aaaaaaaa-1111-4111-8111-111111111111"
CHILDREN = {
    "aka_research": "bbbbbbbb-2222-4222-8222-222222222222",
    "aka_coding": "cccccccc-3333-4333-8333-333333333333",
    "aka_qa": "dddddddd-4444-4444-8444-444444444444",
    "aka_automation": "eeeeeeee-5555-4555-8555-555555555555",
}
ROLES = tuple(CHILDREN)


def _spawn_call(call_id, role):
    return {"type": "response_item", "payload": {
        "type": "function_call", "name": "tools.spawn_agent",
        "call_id": call_id,
        "arguments": json.dumps({"agent_type": role})}}


def _spawn_output(call_id, child):
    return {"type": "response_item", "payload": {
        "type": "function_call_output", "call_id": call_id,
        "output": json.dumps({"success": True, "agent_id": child})}}


def _all_spawns():
    events = [{"type": "thread.started", "thread_id": ROOT,
               "timestamp": "2026-12-01T14:00:00Z"}]
    for i, role in enumerate(ROLES):
        call_id = "call-%d" % i
        events.append(_spawn_call(call_id, role))
        events.append(_spawn_output(call_id, CHILDREN[role]))
    return events


class StreamedRunnerTests(unittest.TestCase):
    def test_lines_arrive_before_exit(self):
        seen = []
        prog = ("import sys, time\n"
                "for i in range(3):\n"
                "    print('line%d' % i, flush=True)\n"
                "    time.sleep(0.05)\n")
        proc = run_in_process_group(
            [sys.executable, "-c", prog], tempfile.gettempdir(), 30,
            line_sink=lambda line, stream: seen.append((stream, line))
            if stream == "stdout" else None)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, b"line0\nline1\nline2\n")
        self.assertEqual([line for _, line in seen],
                         ["line0\n", "line1\n", "line2\n"])

    def test_timeout_keeps_partial_output(self):
        prog = ("import sys, time\n"
                "for i in range(3):\n"
                "    print('early%d' % i, flush=True)\n"
                "    time.sleep(0.05)\n"
                "time.sleep(30)\n")
        with self.assertRaises(ProcessGroupTimeout) as ctx:
            run_in_process_group(
                [sys.executable, "-c", prog], tempfile.gettempdir(), 1)
        exc = ctx.exception
        self.assertIn(b"early0", exc.partial_stdout)
        self.assertIn(b"early2", exc.partial_stdout)
        self.assertTrue(exc.descendants_verified_terminated)


class BlockingStageTests(unittest.TestCase):
    def test_pre_spawn(self):
        self.assertEqual(
            blocking_stage([{"type": "thread.started", "thread_id": ROOT}]),
            "PRE_SPAWN")

    def test_spawning(self):
        events = [{"type": "thread.started", "thread_id": ROOT},
                  _spawn_call("c1", "aka_research")]
        self.assertEqual(blocking_stage(events), "SPAWNING")

    def test_child_running(self):
        events = [{"type": "thread.started", "thread_id": ROOT},
                  _spawn_call("c1", "aka_research"),
                  _spawn_output("c1", CHILDREN["aka_research"])]
        self.assertEqual(blocking_stage(events), "CHILD_RUNNING")

    def test_awaiting_completion(self):
        self.assertEqual(blocking_stage(_all_spawns()),
                         "AWAITING_COMPLETION")

    def test_done(self):
        events = _all_spawns() + [{"type": "turn.completed"}]
        self.assertEqual(blocking_stage(events), "DONE")


class PartialVerdictTests(unittest.TestCase):
    def test_partial_verdict_keeps_root_thread_and_spawns(self):
        with tempfile.TemporaryDirectory() as home:
            events = [
                {"type": "thread.started", "thread_id": ROOT,
                 "timestamp": "2026-12-01T14:00:00Z"},
                _spawn_call("c1", "aka_research"),
                _spawn_output("c1", CHILDREN["aka_research"]),
            ]
            verdict = partial_timeout_verdict(
                {"status": "NOT_RUN", "invoked": True, "roles": {}},
                events, Path(home), time.time(),
                events_file=Path(home) / "run.events.jsonl",
                descendants_verified_terminated=True, alive_pids=[],
                stderr_text="",
                heartbeats=[{"type": "_heartbeat", "elapsed_s": 60.0,
                             "events_observed": 3,
                             "blocking_stage": "CHILD_RUNNING",
                             "at": "2026-12-01T14:01:00Z"}])
            self.assertEqual(verdict["status"], "FAIL")
            self.assertEqual(verdict["blocking_stage"], "CHILD_RUNNING")
            self.assertEqual(verdict["root_thread_id"], ROOT)
            self.assertEqual(verdict["events_observed"], 3)
            self.assertEqual(verdict["last_event_at"],
                             "2026-12-01T14:00:00Z")
            self.assertTrue(verdict["spawn_attempts"]["aka_research"])
            self.assertEqual(verdict["spawn_successes"]["aka_research"],
                             CHILDREN["aka_research"])
            self.assertTrue(
                verdict["role_stages"]["aka_research"]["SPAWN_SUCCESS"])
            # No child rollout on disk: fail closed, never claimed.
            self.assertFalse(
                verdict["role_stages"]["aka_research"]["ROLE_SELECTED"])
            self.assertEqual(verdict["events_file"],
                             str(Path(home) / "run.events.jsonl"))
            self.assertEqual(verdict["last_heartbeat"]["elapsed_s"], 60.0)

    def test_partial_verdict_with_no_events(self):
        with tempfile.TemporaryDirectory() as home:
            verdict = partial_timeout_verdict(
                {"status": "NOT_RUN", "invoked": True, "roles": {}},
                [], Path(home), time.time(),
                events_file=Path(home) / "run.events.jsonl",
                descendants_verified_terminated=True, alive_pids=[])
            self.assertEqual(verdict["blocking_stage"], "PRE_SPAWN")
            self.assertIsNone(verdict["root_thread_id"])
            self.assertIsNone(verdict["last_event_at"])
            self.assertEqual(verdict["events_observed"], 0)


_FAKE_CODEX = '''#!/usr/bin/env python3
import json, sys, time
if sys.argv[1:2] == ["--version"]:
    print("codex-cli 0.0.0-test")
    raise SystemExit(0)
if sys.argv[1:3] == ["login", "status"]:
    raise SystemExit(0)
print(json.dumps({"type": "thread.started", "thread_id": "aaaaaaaa-1111-4111-8111-111111111111", "timestamp": "2026-12-01T14:00:00Z"}), flush=True)
print(json.dumps({"type": "response_item", "payload": {"type": "function_call", "name": "tools.spawn_agent", "call_id": "call-1", "arguments": json.dumps({"agent_type": "aka_research"})}}), flush=True)
print(json.dumps({"type": "response_item", "payload": {"type": "function_call_output", "call_id": "call-1", "output": json.dumps({"success": True, "agent_id": "bbbbbbbb-2222-4222-8222-222222222222"})}}), flush=True)
time.sleep(60)
'''


class RunTimeoutEvidenceTests(unittest.TestCase):
    @unittest.skipUnless(os.name == "posix", "POSIX process group regression")
    def test_run_timeout_writes_events_file_and_partial_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "probe-home"
            (home / "agents").mkdir(parents=True)
            for filename, role in (("research", "aka_research"),
                                   ("coding", "aka_coding"),
                                   ("qa", "aka_qa"),
                                   ("automation", "aka_automation")):
                (home / "agents" / (filename + ".toml")).write_text(
                    'name = "%s"\ndescription = "test role"\n'
                    'developer_instructions = "test"\n' % role,
                    encoding="utf-8")
            fake = Path(tmp) / "codex"
            fake.write_text(_FAKE_CODEX, encoding="utf-8")
            fake.chmod(0o755)
            events_path = Path(tmp) / "run.events.jsonl"
            with patch.dict(os.environ,
                            {"AKA_CODEX_PROBE_HOME": str(home)}):
                verdict = run(timeout=2, codex_bin=str(fake),
                              events_file=events_path)
            self.assertEqual(verdict["status"], "FAIL")
            self.assertEqual(verdict["blocking_stage"], "CHILD_RUNNING")
            self.assertEqual(verdict["root_thread_id"], ROOT)
            self.assertEqual(verdict["spawn_successes"]["aka_research"],
                             CHILDREN["aka_research"])
            self.assertEqual(verdict["events_file"], str(events_path))
            self.assertTrue(events_path.is_file())
            text = events_path.read_text(encoding="utf-8")
            self.assertIn("thread.started", text)
            self.assertIn("spawn_agent", text)


if __name__ == "__main__":
    unittest.main()
