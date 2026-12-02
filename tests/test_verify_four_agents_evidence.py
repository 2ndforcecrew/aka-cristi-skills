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
import uuid
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tools.chef_dual_engine import (
    ProcessGroupTimeout,
    run_in_process_group,
)
from tools.verify_four_agents import (
    blocking_stage,
    claimed_spawns,
    disk_spawn_proof,
    evaluate,
    main,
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


@unittest.skipUnless(os.name == "posix", "run_in_process_group is POSIX-only")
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

    def test_crlf_lines_normalized_to_lf_at_sink(self):
        # Windows CI failure (run 46682391903): the child emits \r\n
        # and the sink must deliver \n on every platform; the returned
        # stdout/stderr are normalized the same way. A lone \r is
        # untouched (only \r\n pairs are replaced).
        seen = []
        prog = ("import sys\n"
                "sys.stdout.buffer.write(b'line-one\\r\\nline-two\\r\\n')\n"
                "sys.stdout.buffer.flush()\n")
        proc = run_in_process_group(
            [sys.executable, "-c", prog], tempfile.gettempdir(), 30,
            line_sink=lambda line, stream: seen.append((stream, line))
            if stream == "stdout" else None)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, b"line-one\nline-two\n")
        self.assertEqual([line for _, line in seen],
                         ["line-one\n", "line-two\n"])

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

    def test_timeout_kill_prints_no_closed_file_traceback(self):
        # Issue #100: communicate() left CPython reader threads blocked
        # on the pipes, and a timeout kill closed them mid-read, so the
        # threads died with "ValueError: read of closed file" printed
        # to stderr (threading.excepthook) in every Windows CI run.
        # All draining now goes through our own reader threads, which
        # swallow OSError/ValueError. Capture sys.stderr around the
        # kill: the excepthook writes there.
        import io
        prog = ("import sys, time\n"
                "print('out-line', flush=True)\n"
                "print('err-line', file=sys.stderr, flush=True)\n"
                "time.sleep(30)\n")
        captured = io.StringIO()
        old_stderr = sys.stderr
        try:
            sys.stderr = captured
            with self.assertRaises(ProcessGroupTimeout):
                run_in_process_group(
                    [sys.executable, "-c", prog], tempfile.gettempdir(), 1)
            # Let any stray daemon reader thread finish printing.
            time.sleep(0.5)
        finally:
            sys.stderr = old_stderr
        self.assertNotIn("read of closed file", captured.getvalue())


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


def _spawn_task_output(call_id, task):
    return {"type": "response_item", "payload": {
        "type": "function_call_output", "call_id": call_id,
        "output": json.dumps({"task_name": "/root/" + task})}}


def _spawn_failed_output(call_id):
    return {"type": "response_item", "payload": {
        "type": "function_call_output", "call_id": call_id,
        "output": "collab spawn failed: agent thread limit reached"}}


def _write_rollout(home, thread_id, parent, role, task=None,
                   completed=False, events=None):
    """Write a synthetic Codex rollout file under home/sessions/."""
    folder = home / "sessions" / "2026" / "12" / "01"
    folder.mkdir(parents=True, exist_ok=True)
    meta = {"id": thread_id,
            "timestamp": datetime.now(timezone.utc).isoformat()}
    if parent is not None:
        spawn = {"parent_thread_id": parent, "agent_role": role}
        if task is not None:
            spawn["agent_path"] = "/root/" + task
            # Real child metas carry the same path at the top level
            # (attempt-7 research rollout); child_assessment checks both.
            meta["agent_path"] = "/root/" + task
        meta["source"] = {"subagent": {"thread_spawn": spawn}}
    lines = [{"type": "session_meta", "payload": meta}]
    lines.extend(events or [])
    if completed:
        lines.append({"type": "event_msg", "payload": {
            "type": "task_complete", "turn_id": "t1",
            "last_agent_message": "done"}})
    path = folder / (thread_id + ".jsonl")
    path.write_text("\n".join(json.dumps(x) for x in lines) + "\n",
                    encoding="utf-8")
    return path


_TASK_FOR_ROLE = {"aka_research": "research", "aka_coding": "coding",
                  "aka_qa": "qa", "aka_automation": "automation"}


def _new_schema_events():
    events = [{"type": "thread.started", "thread_id": ROOT,
               "timestamp": "2026-12-01T14:00:00Z"}]
    for i, role in enumerate(ROLES):
        call_id = "call-%d" % i
        events.append(_spawn_call(call_id, role))
        events.append(_spawn_task_output(call_id, _TASK_FOR_ROLE[role]))
    return events


def _activity_event(call_id, role, child, turn):
    # Real build shape (attempt-7 root rollout): one SubAgentActivity
    # "started" event per spawn, id == the spawn call_id, thread_id ==
    # the root thread, turn_id a UUID, agent_path == the task path.
    return {"type": "event_msg", "payload": {
        "type": "item_completed", "thread_id": ROOT, "turn_id": turn,
        "item": {"type": "SubAgentActivity", "kind": "started", "id": call_id,
                 "agent_path": "/root/" + _TASK_FOR_ROLE[role],
                 "agent_thread_id": child}}}


def _new_schema_events_with_activity(parent_turn):
    events = _new_schema_events()
    for i, role in enumerate(ROLES):
        events.append(_activity_event("call-%d" % i, role,
                                      CHILDREN[role], parent_turn))
    return events


def _child_turn_events(turn, parent_turn):
    # A genuine child turn of this invocation: task_started and
    # task_complete share one fresh turn id, rooted at the parent turn.
    # Without root_turn_id == parent turn, the forked-history check in
    # child_assessment must fail the role closed.
    return [{"type": "event_msg", "payload": {
                "type": "task_started", "turn_id": turn,
                "root_turn_id": parent_turn}},
            {"type": "event_msg", "payload": {
                "type": "task_complete", "turn_id": turn,
                "root_turn_id": parent_turn,
                "last_agent_message": "done"}}]


class ClaimedSpawnsTests(unittest.TestCase):
    def test_task_name_output_claims_role(self):
        events = [{"type": "thread.started", "thread_id": ROOT},
                  _spawn_call("c1", "aka_research"),
                  _spawn_task_output("c1", "research")]
        self.assertEqual(claimed_spawns(events), {"aka_research": [
            {"task_name": "research", "parent_call_id": "c1"}]})

    def test_failed_spawn_string_output_claims_nothing(self):
        events = [{"type": "thread.started", "thread_id": ROOT},
                  _spawn_call("c1", "aka_automation"),
                  _spawn_failed_output("c1")]
        self.assertEqual(claimed_spawns(events), {})

    def test_old_schema_output_is_not_a_claim(self):
        events = [{"type": "thread.started", "thread_id": ROOT},
                  _spawn_call("c1", "aka_research"),
                  _spawn_output("c1", CHILDREN["aka_research"])]
        self.assertEqual(claimed_spawns(events), {})


class DiskSpawnProofTests(unittest.TestCase):
    def test_matches_task_name_and_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            _write_rollout(home, CHILDREN["aka_research"], ROOT,
                           "aka_research", "research")
            proof = disk_spawn_proof(home, ROOT, time.time(),
                                     {"aka_research": [
                                         {"task_name": "research",
                                          "parent_call_id": "c1"}]})
            self.assertEqual(proof["aka_research"]["child_thread_id"],
                             CHILDREN["aka_research"])
            self.assertEqual(proof["aka_research"]["parent_call_id"], "c1")

    def test_rejects_wrong_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            _write_rollout(home, CHILDREN["aka_research"],
                           "ffffffff-6666-4666-8666-666666666666",
                           "aka_research", "research")
            proof = disk_spawn_proof(home, ROOT, time.time(),
                                     {"aka_research": [
                                         {"task_name": "research",
                                          "parent_call_id": "c1"}]})
            self.assertEqual(proof, {})

    def test_rejects_wrong_role(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            _write_rollout(home, CHILDREN["aka_coding"], ROOT,
                           "aka_coding", "coding")
            proof = disk_spawn_proof(home, ROOT, time.time(),
                                     {"aka_research": [
                                         {"task_name": "research",
                                          "parent_call_id": "c1"}]})
            self.assertEqual(proof, {})

    def test_ambiguous_two_children(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            _write_rollout(home, CHILDREN["aka_research"], ROOT,
                           "aka_research", "research")
            _write_rollout(home, CHILDREN["aka_coding"], ROOT,
                           "aka_research", "research")
            proof = disk_spawn_proof(home, ROOT, time.time(),
                                     {"aka_research": [
                                         {"task_name": "research",
                                          "parent_call_id": "c1"}]})
            self.assertEqual(proof, {})

    def test_claim_with_no_child_on_disk_proves_nothing(self):
        # QA follow-up: a claim alone, with zero child rollouts on
        # disk, must not prove a spawn.
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            proof = disk_spawn_proof(home, ROOT, time.time(),
                                     {"aka_research": [
                                         {"task_name": "research",
                                          "parent_call_id": "c1"}]})
            self.assertEqual(proof, {})

    def test_failed_then_retried_spawn_proves_via_disk(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            _write_rollout(home, CHILDREN["aka_automation"], ROOT,
                           "aka_automation", "automation", completed=True)
            events = [{"type": "thread.started", "thread_id": ROOT,
                       "timestamp": "2026-12-01T14:00:00Z"},
                      _spawn_call("c1", "aka_automation"),
                      _spawn_failed_output("c1"),
                      _spawn_call("c2", "aka_automation"),
                      _spawn_task_output("c2", "automation")]
            verdict = partial_timeout_verdict(
                {"status": "NOT_RUN", "invoked": True, "roles": {}},
                events, home, time.time(),
                events_file=Path(tmp) / "run.events.jsonl",
                descendants_verified_terminated=True, alive_pids=[])
            self.assertEqual(verdict["blocking_stage"], "CHILD_RUNNING")
            self.assertEqual(verdict["spawn_successes"]["aka_automation"],
                             CHILDREN["aka_automation"])
            self.assertTrue(
                verdict["role_stages"]["aka_automation"]["ROLE_SELECTED"])
            self.assertTrue(
                verdict["role_stages"]["aka_automation"]["CHILD_COMPLETED"])

    def test_two_meta_records_child_plus_parent_still_proves(self):
        # Attempt-6 (2026-12-02): a real child rollout carries TWO
        # session_meta records — its own (ordinal 0) and its parent's
        # (ordinal 1, embedded as subagent-history context). The old
        # exactly-one-meta gate rejected every real child rollout, so
        # no disk proof could ever fire. The parent meta must be
        # ignored, not treated as ambiguity.
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            path = _write_rollout(home, CHILDREN["aka_research"], ROOT,
                                  "aka_research", "research")
            parent_meta = {"id": ROOT,
                           "timestamp": datetime.now(timezone.utc).isoformat()}
            with path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(
                    {"type": "session_meta", "payload": parent_meta}) + "\n")
            proof = disk_spawn_proof(home, ROOT, time.time(),
                                     {"aka_research": [
                                         {"task_name": "research",
                                          "parent_call_id": "c1"}]})
            self.assertEqual(proof["aka_research"]["child_thread_id"],
                             CHILDREN["aka_research"])

    def test_two_spawn_metas_is_ambiguous(self):
        # Two DIFFERENT spawn-carrying metas in one file cannot be
        # attributed to one child: fail closed.
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            path = _write_rollout(home, CHILDREN["aka_research"], ROOT,
                                  "aka_research", "research")
            other_meta = {"id": CHILDREN["aka_coding"],
                          "timestamp": datetime.now(timezone.utc).isoformat(),
                          "source": {"subagent": {"thread_spawn": {
                              "parent_thread_id": ROOT,
                              "agent_role": "aka_coding",
                              "agent_path": "/root/coding"}}}}
            with path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(
                    {"type": "session_meta", "payload": other_meta}) + "\n")
            proof = disk_spawn_proof(home, ROOT, time.time(),
                                     {"aka_research": [
                                         {"task_name": "research",
                                          "parent_call_id": "c1"}]})
            self.assertEqual(proof, {})


class EvaluateDiskProofTests(unittest.TestCase):
    def test_evaluate_inconclusive_when_new_schema_spawns_have_no_activity(self):
        # Merged (#86 + #98) rule: the disk proof corroborates the
        # activity channel and vetoes on disagreement, but never
        # promotes a role on its own. A task_name-shaped spawn with no
        # matching SubAgentActivity leaves parent_turn_id unknown, so
        # child_assessment cannot run the forked-history turn check and
        # the role must fail closed (see StrictCorrelationTests on the
        # #86 side: an activity from another thread must not pass).
        # Real rollouts carry one activity per spawn, keyed by call_id
        # (attempt-7 root: 4 started activities), so this only bites
        # synthetic disk-only fixtures.
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            events = _new_schema_events()
            _write_rollout(home, ROOT, None, None, events=events)
            for role in ROLES:
                _write_rollout(home, CHILDREN[role], ROOT, role,
                               _TASK_FOR_ROLE[role], completed=True)
            result = evaluate(events, home, time.time(), ROOT, 0, True)
            self.assertEqual(result["status"], "INCONCLUSIVE")
            self.assertEqual(result["roles"],
                             {role: "NOT_VERIFIED" for role in ROLES})

    def test_evaluate_passes_with_new_schema_spawns_and_activity(self):
        # Same fixture plus the real build's activity channel: one
        # SubAgentActivity per spawn, and a genuine child turn per
        # role. Activity + disk agree, so the role passes.
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            parent_turn = str(uuid.uuid4())
            events = _new_schema_events_with_activity(parent_turn)
            _write_rollout(home, ROOT, None, None, events=events)
            for role in ROLES:
                turn = str(uuid.uuid4())
                _write_rollout(home, CHILDREN[role], ROOT, role,
                               _TASK_FOR_ROLE[role],
                               events=_child_turn_events(turn, parent_turn))
            result = evaluate(events, home, time.time(), ROOT, 0, True)
            self.assertEqual(result["status"], "PASS")
            self.assertEqual(result["roles"],
                             {role: "PASS" for role in ROLES})
            self.assertEqual(result["confirmed_child_threads"], CHILDREN)

    def test_evaluate_passes_when_child_rollouts_carry_parent_meta(self):
        # Attempt-6 shape: every real child rollout carries its
        # parent's session_meta as a second record. child_assessment
        # used to require exactly one meta and returned all-False.
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            parent_turn = str(uuid.uuid4())
            events = _new_schema_events_with_activity(parent_turn)
            _write_rollout(home, ROOT, None, None, events=events)
            parent_meta = {"id": ROOT,
                           "timestamp": datetime.now(timezone.utc).isoformat()}
            for role in ROLES:
                turn = str(uuid.uuid4())
                path = _write_rollout(home, CHILDREN[role], ROOT, role,
                                      _TASK_FOR_ROLE[role],
                                      events=_child_turn_events(turn, parent_turn))
                with path.open("a", encoding="utf-8") as handle:
                    handle.write(json.dumps(
                        {"type": "session_meta",
                         "payload": parent_meta}) + "\n")
            result = evaluate(events, home, time.time(), ROOT, 0, True)
            self.assertEqual(result["status"], "PASS")
            self.assertEqual(result["roles"],
                             {role: "PASS" for role in ROLES})
            self.assertEqual(result["confirmed_child_threads"], CHILDREN)

    def test_evaluate_inconclusive_when_claim_has_no_child(self):
        # QA follow-up: claims with no child rollout on disk stay
        # INCONCLUSIVE — a claim alone never passes a role.
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            events = _new_schema_events()
            _write_rollout(home, ROOT, None, None, events=events)
            result = evaluate(events, home, time.time(), ROOT, 0, True)
            self.assertEqual(result["status"], "INCONCLUSIVE")
            self.assertEqual(result["roles"],
                             {role: "NOT_VERIFIED" for role in ROLES})


class EventsFileTests(unittest.TestCase):
    def test_main_uses_unique_events_file_per_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.json"
            seen = []

            def fake_run(timeout, codex_bin, codex_home, role_source,
                         events_file=None):
                seen.append(events_file)
                return {"status": "PASS"}

            with patch("tools.verify_four_agents.run",
                       side_effect=fake_run):
                self.assertEqual(main(["--out", str(out)]), 0)
                self.assertEqual(main(["--out", str(out)]), 0)
            self.assertEqual(len(seen), 2)
            self.assertIsNotNone(seen[0])
            self.assertIsNotNone(seen[1])
            self.assertNotEqual(seen[0], seen[1])
            self.assertTrue(str(seen[0]).endswith(".events.jsonl"))
            self.assertTrue(str(seen[1]).endswith(".events.jsonl"))

    def test_events_write_errors_reported_in_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            verdict = partial_timeout_verdict(
                {"status": "NOT_RUN", "invoked": True, "roles": {}},
                [], Path(tmp), time.time(),
                events_file=Path(tmp) / "run.events.jsonl",
                descendants_verified_terminated=True, alive_pids=[],
                events_write_errors=["disk full"])
            self.assertEqual(verdict["events_write_errors"],
                             {"count": 1, "first": "disk full"})

    @unittest.skipUnless(os.name == "posix", "POSIX process group regression")
    def test_run_fails_when_events_file_unopenable(self):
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
            events_dir = Path(tmp) / "events-dir"
            events_dir.mkdir()

            def fake_subprocess(cmd, **kwargs):
                if "--version" in cmd:
                    return SimpleNamespace(
                        returncode=0,
                        stdout=b"codex-cli 0.167.0-alpha.4", stderr=b"")
                if "login" in cmd:
                    return SimpleNamespace(returncode=0, stdout=b"",
                                           stderr=b"")
                raise AssertionError(
                    "unexpected subprocess.run call: %r" % (cmd,))

            with patch.dict(os.environ,
                            {"AKA_CODEX_PROBE_HOME": str(home)}), \
                 patch("tools.verify_four_agents.shutil.which",
                       return_value="codex"), \
                 patch("tools.verify_four_agents.subprocess.run",
                       side_effect=fake_subprocess):
                verdict = run(timeout=2, codex_bin="codex",
                              events_file=events_dir)
            self.assertEqual(verdict["status"], "FAIL")
            self.assertIn("could not be opened", verdict["reason"])
            self.assertEqual(verdict["events_file"], str(events_dir))


if __name__ == "__main__":
    unittest.main()
