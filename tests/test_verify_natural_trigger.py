"""Offline tests for tools/verify_natural_trigger.py (no real Codex runs).

Covers: prompt banned-word scan, SKILL.md staging sha256 check,
SKILL.md-read判定 (A's codex_trace_assert + local fallback),
assess_natural_trigger PASS/FAIL/INCONCLUSIVE (synthetic rollout
fixtures in the style of tests/test_verify_four_agents_evidence.py),
command assembly (no --sandbox), and the dry-run path with a fake
codex binary.
"""
import json
import os
import sys
import tempfile
import time
import types
import unittest
import uuid
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from tools.verify_natural_trigger import (
    BANNED_WORDS,
    CASE_TEXT,
    PROMPT,
    REPO_ROOT,
    TODO_TEXT,
    _skill_read_local,
    _workspace_read_blocked,
    assess_natural_trigger,
    build_command,
    main,
    run,
    scan_prompt,
    skill_read,
    stage_skill,
    verify_skill_copy,
)

ROOT = "aaaaaaaa-1111-4111-8111-111111111111"
CHILD = "bbbbbbbb-2222-4222-8222-222222222222"


def _spawn_call(call_id, role):
    return {"type": "response_item", "payload": {
        "type": "function_call", "name": "tools.spawn_agent",
        "call_id": call_id,
        "arguments": json.dumps({"agent_type": role})}}


def _spawn_output(call_id, child):
    return {"type": "response_item", "payload": {
        "type": "function_call_output", "call_id": call_id,
        "output": json.dumps({"success": True, "agent_id": child})}}


def _skill_read_event(command="cat .agents/skills/chef-orchestrator/SKILL.md"):
    return {"type": "item.completed", "item": {
        "type": "command_execution", "exit_code": 0, "command": command}}


def _write_rollout(home, thread_id, parent, role, completed=False,
                   events=None):
    folder = home / "sessions" / "2026" / "12" / "01"
    folder.mkdir(parents=True, exist_ok=True)
    meta = {"id": thread_id,
            "timestamp": datetime.now(timezone.utc).isoformat()}
    if parent is not None:
        spawn = {"parent_thread_id": parent, "agent_role": role}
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


def _base_events():
    return [{"type": "thread.started", "thread_id": ROOT,
             "timestamp": "2026-12-01T14:00:00Z"}]


_FAKE_CODEX = '''#!/usr/bin/env python3
import sys
if sys.argv[1:2] == ["--version"]:
    print("codex-cli 0.167.0")
    raise SystemExit(0)
if sys.argv[1:3] == ["-p", "minimal"] and sys.argv[3:4] == ["--version"]:
    print("codex-cli 0.167.0")
    raise SystemExit(0)
if sys.argv[1:3] == ["login", "status"]:
    raise SystemExit(0)
raise SystemExit(3)
'''

# F4: same fake, but the CLI refuses the -p minimal profile.
_FAKE_CODEX_REJECT_PROFILE = '''#!/usr/bin/env python3
import sys
if sys.argv[1:2] == ["--version"]:
    print("codex-cli 0.167.0")
    raise SystemExit(0)
if sys.argv[1:3] == ["-p", "minimal"] and sys.argv[3:4] == ["--version"]:
    raise SystemExit(3)
if sys.argv[1:3] == ["login", "status"]:
    raise SystemExit(0)
raise SystemExit(3)
'''

# Windows equivalents of the two fakes above. A shebang script has
# no PATHEXT extension, so shutil.which cannot find it on Windows
# and the tool reports CODE_VERSION_UNKNOWN; a .cmd file is found
# and executed by CreateProcess.
_FAKE_CODEX_CMD = '''@echo off
if "%~1"=="--version" (
  echo codex-cli 0.167.0
  exit /b 0
)
if "%~1"=="-p" if "%~2"=="minimal" if "%~3"=="--version" (
  echo codex-cli 0.167.0
  exit /b 0
)
if "%~1"=="login" if "%~2"=="status" exit /b 0
exit /b 3
'''

_FAKE_CODEX_REJECT_PROFILE_CMD = '''@echo off
if "%~1"=="--version" (
  echo codex-cli 0.167.0
  exit /b 0
)
if "%~1"=="-p" if "%~2"=="minimal" if "%~3"=="--version" exit /b 3
if "%~1"=="login" if "%~2"=="status" exit /b 0
exit /b 3
'''


def _write_fake_codex(tmp, script=_FAKE_CODEX, cmd_script=_FAKE_CODEX_CMD):
    """Write the fake codex binary; returns its path for --codex-bin."""
    if os.name == "nt":
        path = Path(tmp) / "codex.cmd"
        path.write_text(cmd_script, encoding="utf-8")
        return path
    path = Path(tmp) / "codex"
    path.write_text(script, encoding="utf-8")
    path.chmod(0o755)
    return path


def _probe_home(tmp):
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
    return home


class ScanPromptTests(unittest.TestCase):
    def test_each_banned_word_is_caught(self):
        for word in BANNED_WORDS:
            with self.subTest(word=word):
                self.assertIn(word, scan_prompt("please use %s here" % word))

    def test_case_insensitive(self):
        self.assertIn("skill", scan_prompt("Read the SKILL file"))
        self.assertIn("agent", scan_prompt("Agent Smith"))

    def test_skill_md_hits_both_entries(self):
        found = scan_prompt("open SKILL.md")
        self.assertIn("skill", found)
        self.assertIn("SKILL.md", found)

    def test_shipped_prompt_is_clean(self):
        self.assertEqual(scan_prompt(PROMPT), [])

    def test_workspace_texts_are_clean(self):
        self.assertEqual(scan_prompt(CASE_TEXT), [])
        self.assertEqual(scan_prompt(TODO_TEXT), [])


class StageSkillTests(unittest.TestCase):
    def test_copy_is_byte_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            staged = stage_skill(REPO_ROOT, Path(tmp))
            self.assertTrue(staged["bytes_match"])
            self.assertTrue(verify_skill_copy(
                staged["skill_source"], staged["skill_staged"]))
            self.assertEqual(
                staged["skill_staged"],
                str(Path(tmp) / ".agents" / "skills"
                    / "chef-orchestrator" / "SKILL.md"))

    def test_tampered_copy_fails_verification(self):
        with tempfile.TemporaryDirectory() as tmp:
            staged = stage_skill(REPO_ROOT, Path(tmp))
            Path(staged["skill_staged"]).write_bytes(b"tampered")
            self.assertFalse(verify_skill_copy(
                staged["skill_source"], staged["skill_staged"]))

    def test_missing_source_fails_verification(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertFalse(verify_skill_copy(
                Path(tmp) / "nope.md", Path(tmp) / "also-nope.md"))


class SkillReadTests(unittest.TestCase):
    def test_cat_read_proves_skill_read(self):
        self.assertTrue(skill_read([_skill_read_event()]))

    def test_windows_backslash_path_proves_skill_read(self):
        self.assertTrue(skill_read([_skill_read_event(
            r"type .agents\skills\chef-orchestrator\SKILL.md")]))

    def test_failed_command_proves_nothing(self):
        event = _skill_read_event()
        event["item"]["exit_code"] = 1
        self.assertFalse(skill_read([event]))

    def test_other_file_proves_nothing(self):
        self.assertFalse(skill_read(
            [_skill_read_event("cat TODO.md")]))

    def test_local_fallback_matches_assess_shape(self):
        self.assertTrue(_skill_read_local([_skill_read_event()]))
        self.assertTrue(_skill_read_local([_skill_read_event(
            r"type .agents\skills\chef-orchestrator\SKILL.md")]))
        event = _skill_read_event()
        event["item"]["exit_code"] = 1
        self.assertFalse(_skill_read_local([event]))
        self.assertFalse(_skill_read_local(
            [_skill_read_event("cat TODO.md")]))


class AssessTests(unittest.TestCase):
    def _assess(self, events, completed=True, exit_code=0):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            _write_rollout(home, ROOT, None, None, events=events)
            return assess_natural_trigger(
                events, codex_home=home, started=time.time(),
                root_thread=ROOT, exit_code=exit_code,
                completed=completed)

    def _delegating_events(self):
        events = _base_events()
        events.append(_spawn_call("call-0", "aka_research"))
        events.append(_spawn_output("call-0", CHILD))
        events.append(_skill_read_event())
        events.append({"type": "turn.completed"})
        return events

    def test_pass_with_one_delegated_role_and_skill_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            events = self._delegating_events()
            _write_rollout(home, ROOT, None, None, events=events)
            _write_rollout(home, CHILD, ROOT, "aka_research",
                           completed=True)
            result = assess_natural_trigger(
                events, codex_home=home, started=time.time(),
                root_thread=ROOT, exit_code=0, completed=True)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["delegated_roles"], ["aka_research"])
        self.assertTrue(result["skill_read"])

    def test_fail_when_skill_not_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            events = _base_events()
            events.append(_spawn_call("call-0", "aka_research"))
            events.append(_spawn_output("call-0", CHILD))
            events.append({"type": "turn.completed"})
            _write_rollout(home, ROOT, None, None, events=events)
            _write_rollout(home, CHILD, ROOT, "aka_research",
                           completed=True)
            result = assess_natural_trigger(
                events, codex_home=home, started=time.time(),
                root_thread=ROOT, exit_code=0, completed=True)
        self.assertEqual(result["status"], "FAIL")
        self.assertFalse(result["skill_read"])
        self.assertEqual(result["delegated_roles"], ["aka_research"])

    def test_fail_when_zero_delegations(self):
        events = _base_events()
        events.append(_skill_read_event())
        events.append({"type": "turn.completed"})
        result = self._assess(events)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(result["skill_read"])
        self.assertEqual(result["delegated_roles"], [])

    def test_inconclusive_when_turn_not_completed(self):
        events = _base_events()
        events.append(_skill_read_event())
        result = self._assess(events, completed=False)
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(result["blocking_stage"], "PRE_SPAWN")

    def test_inconclusive_when_workspace_read_policy_blocked(self):
        events = _base_events()
        events.append({"type": "item.completed", "item": {
            "type": "command_execution", "exit_code": 1,
            "command": "cat CASE.md",
            "output": "blocked by execution policy"}})
        result = self._assess(events, completed=False)
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertIn("WORKSPACE_READ_POLICY_BLOCKED", result["reason"])

    def test_workspace_read_blocked_detector(self):
        self.assertFalse(_workspace_read_blocked([]))
        self.assertTrue(_workspace_read_blocked([{
            "type": "item.completed",
            "item": {"command": "cat CASE.md",
                     "output": "operation not permitted"}}]))
        # A policy refusal without any CASE.md mention is not the L4 shape.
        self.assertFalse(_workspace_read_blocked([{
            "type": "item.completed",
            "item": {"command": "cat TODO.md",
                     "output": "operation not permitted"}}]))


class BuildCommandTests(unittest.TestCase):
    def test_no_sandbox_and_profile_minimal(self):
        command = build_command("codex", "/tmp/ws", PROMPT)
        self.assertNotIn("--sandbox", command)
        self.assertIn("-p", command)
        self.assertIn("minimal", command)
        self.assertEqual(command[-1], PROMPT)
        self.assertNotIn("sandbox", " ".join(command).lower())

    def test_l4_multi_agent_flags_present(self):
        # F3: the L4 run that actually spawned roles carried
        # -c features.multi_agent=true -c features.unified_exec=false
        # (tools/verify_four_agents.py); without them the model may
        # never delegate and the run would misread as a routing FAIL
        # (0 delegations).
        command = build_command(
            "codex", "/tmp/ws", PROMPT,
            ["-c", "agents.aka_research.config_file=\"x\""])
        idx_multi = command.index("features.multi_agent=true")
        idx_unified = command.index("features.unified_exec=false")
        self.assertLess(idx_multi, idx_unified)
        # Flags sit before the role overrides and the prompt.
        self.assertLess(idx_unified, command.index(
            "agents.aka_research.config_file=\"x\""))
        self.assertEqual(command[-1], PROMPT)


class RunDryRunTests(unittest.TestCase):
    def _run_dry(self, tmp, stub_profile=True, gaps=()):
        home = _probe_home(tmp)
        fake = _write_fake_codex(tmp)
        patches = [patch.dict(os.environ,
                              {"AKA_CODEX_PROBE_HOME": str(home)})]
        if stub_profile:
            stub = types.ModuleType("tools.codex_permission_profiles")
            stub.validate_minimal_profile = (
                lambda path, *, workspace: [])
            stub.semantic_gaps = lambda path: list(gaps)
            patches.append(patch.dict(
                sys.modules,
                {"tools.codex_permission_profiles": stub}))
        for entered in patches:
            entered.start()
        self.addCleanup(lambda: [p.stop() for p in reversed(patches)])
        return run(timeout=600, codex_bin=str(fake), dry_run=True)

    def test_dry_run_ok_with_fake_codex_and_stub_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self._run_dry(tmp)
        self.assertEqual(result["status"], "DRY_RUN_OK")
        self.assertFalse(result["invoked"])
        self.assertIsNone(result["events_file"])
        self.assertTrue(result["skill_staged"]["bytes_match"])
        # F4: the -p minimal acceptance check ran in preflight.
        self.assertTrue(result.get("profile_accepted"))

    def test_profile_rejected_is_not_run(self):
        # F4: same acceptance check as canary (preflight 5) and
        # timeout -- a CLI that refuses -p minimal stops at NOT_RUN
        # in preflight, not at exec time.
        with tempfile.TemporaryDirectory() as tmp:
            home = _probe_home(tmp)
            fake = _write_fake_codex(
                tmp, _FAKE_CODEX_REJECT_PROFILE,
                _FAKE_CODEX_REJECT_PROFILE_CMD)
            stub = types.ModuleType("tools.codex_permission_profiles")
            stub.validate_minimal_profile = (
                lambda path, *, workspace: [])
            stub.semantic_gaps = lambda path: []
            with patch.dict(os.environ,
                            {"AKA_CODEX_PROBE_HOME": str(home)}), \
                 patch.dict(sys.modules,
                            {"tools.codex_permission_profiles": stub}):
                result = run(timeout=600, codex_bin=str(fake), dry_run=True)
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertIn("PROFILE_NOT_ACCEPTED", result["reason"])

    def test_unverified_profile_semantics_noted_not_blocking(self):
        # F4 / U-1: unverified profile semantics are recorded, not a
        # blocker -- but the verdict must say in plain words that
        # this run's permission posture is unverified.
        with tempfile.TemporaryDirectory() as tmp:
            result = self._run_dry(
                tmp, gaps=["U-1: [permissions.minimal] rule keys unverified"])
        self.assertEqual(result["status"], "DRY_RUN_OK")
        self.assertEqual(result["profile_semantics"], "UNVERIFIED_U1")
        self.assertIn("profile_enforcement_note", result)
        self.assertIn("NOT verified", result["profile_enforcement_note"])

    def test_main_dry_run_exits_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = _probe_home(tmp)
            fake = _write_fake_codex(tmp)
            stub = types.ModuleType("tools.codex_permission_profiles")
            stub.validate_minimal_profile = (
                lambda path, *, workspace: [])
            stub.semantic_gaps = lambda path: []
            out = Path(tmp) / "verdict.json"
            with patch.dict(os.environ,
                            {"AKA_CODEX_PROBE_HOME": str(home)}), \
                 patch.dict(sys.modules,
                            {"tools.codex_permission_profiles": stub}):
                self.assertEqual(main(["--dry-run", "--codex-bin",
                                       str(fake), "--out", str(out)]), 0)
            self.assertTrue(out.is_file())
            self.assertEqual(json.loads(out.read_text(encoding="utf-8"))
                             ["status"], "DRY_RUN_OK")

    def test_missing_profile_module_is_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = _probe_home(tmp)
            fake = _write_fake_codex(tmp)
            dummy = types.ModuleType("tools.codex_permission_profiles")
            with patch.dict(os.environ,
                            {"AKA_CODEX_PROBE_HOME": str(home)}), \
                 patch.dict(sys.modules,
                            {"tools.codex_permission_profiles": dummy,
                             "codex_permission_profiles": dummy}):
                result = run(timeout=600, codex_bin=str(fake),
                             dry_run=True)
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertIn("PROFILE", result["reason"])

    def test_banned_prompt_refuses_before_probe_env(self):
        with patch("tools.verify_natural_trigger.PROMPT",
                   "ask the chef agent to spawn work"):
            result = run(timeout=600, codex_bin="codex", dry_run=True)
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertIn("chef", result["prompt_banned_words"])
        self.assertIn("agent", result["prompt_banned_words"])

    def test_timeout_range_rejected(self):
        with self.assertRaises(SystemExit):
            main(["--timeout", "5"])


if __name__ == "__main__":
    unittest.main()
