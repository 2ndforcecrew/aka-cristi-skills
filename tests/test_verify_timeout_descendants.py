"""Offline tests for tools/verify_timeout_descendants.py.

Live Codex is never invoked: end-to-end paths run against a fake
``codex`` script (same pattern as _FAKE_CODEX in
test_verify_four_agents_evidence.py) that launches the real synthetic
descendant fixture and then sleeps past the timeout, so the process
group kill and the marker checks run for real. Pure verdict logic is
tested directly through assess_timeout_run.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

from tools.verify_timeout_descendants import (
    BANNED_PROMPT_WORDS,
    assess_timeout_run,
    build_command,
    build_prompt,
    check_profile,
    main,
    parse_codex_version,
    prompt_banned_words,
    read_marker_rows,
    run,
    version_ok,
    _parse_tasklist_csv,
)

MODULE_PATH = (Path(__file__).resolve().parents[1] / "tools"
               / "verify_timeout_descendants.py")
ROOT_THREAD = "aaaaaaaa-1111-4111-8111-111111111111"


def slow(fn):
    """Mark a test as slow-gate (nightly): the fast gate runner
    (tests/run_fast_gate.py, S5) skips it; the full suite still runs
    it. Defined inline (no shared import) so the file stays runnable
    under both unittest discover and pytest."""
    fn.__slow__ = True
    return fn


def _fake_codex(mode):
    """Fake codex: --version / login status / exec.

    In exec mode it prints one thread.started event; in "timeout" mode
    it also launches the real synthetic descendant fixture (parsed out
    of the prompt) and sleeps past the timeout; in "early-exit" mode it
    exits 0 at once. The mode is baked into the script text because
    probe_environment only passes a whitelisted environment through.
    """
    return '''#!/usr/bin/env python3
import json, re, subprocess, sys, time
if "--version" in sys.argv:
    print("codex-cli 0.164.0-alpha.9")
    raise SystemExit(0)
if sys.argv[1:3] == ["login", "status"]:
    raise SystemExit(0)
print(json.dumps({"type": "thread.started", "thread_id": "aaaaaaaa-1111-4111-8111-111111111111", "timestamp": "2026-12-01T14:00:00Z"}), flush=True)
if "%s" == "early-exit":
    raise SystemExit(0)
prompt = sys.argv[-1]
token = re.search(r"--token (\\S+)", prompt).group(1)
marker = re.search(r"--marker (\\S+)", prompt).group(1)
subprocess.Popen([sys.executable, "tools/fixtures/synthetic_descendant.py",
                  "--token", token, "--marker", marker],
                 stdin=subprocess.DEVNULL)
time.sleep(300)
''' % mode


def _make_probe_home(tmp):
    home = Path(tmp) / "probe-home"
    home.mkdir(parents=True)
    (home / "minimal.config.toml").write_text(
        "[features]\nnetwork_proxy = true\n\n[permissions.minimal]\n",
        encoding="utf-8")
    return home


def _make_fake_codex(tmp, mode):
    fake = Path(tmp) / "codex"
    fake.write_text(_fake_codex(mode), encoding="utf-8")
    fake.chmod(0o755)
    return fake


def _dead_pid():
    proc = subprocess.Popen(
        [sys.executable, "-c", "import time; time.sleep(30)"],
        stdin=subprocess.DEVNULL)
    pid = proc.pid
    proc.kill()
    proc.wait()
    return pid


def _marker_rows_for(pids):
    rows = [{"token": "aka-chef-descendant-t", "role": "root",
             "pid": pids[0], "ppid": 1, "started_at": "2026-12-02T00:00:00Z"},
            {"token": "aka-chef-descendant-t", "role": "child",
             "pid": pids[1], "ppid": pids[0],
             "started_at": "2026-12-02T00:00:00Z"},
            {"token": "aka-chef-descendant-t", "role": "grandchild",
             "pid": pids[2], "ppid": pids[1],
             "started_at": "2026-12-02T00:00:00Z"}]
    return rows


def _assess_kwargs(**overrides):
    dead = [_dead_pid() for _ in range(3)]
    kwargs = {
        "events": [{"type": "thread.started", "thread_id": ROOT_THREAD}],
        "marker_rows": _marker_rows_for(dead),
        "timeout_triggered": True,
        "descendants_verified_terminated": True,
        "alive_pids": [],
        "per_pid_status": {pid: "DEAD" for pid in dead},
        "timeout_seconds": 120,
        "token": "aka-chef-descendant-t",
        "run_id": "run-1",
        "events_file": "/tmp/x.events.jsonl",
    }
    kwargs.update(overrides)
    return kwargs


class PromptAndCommandTests(unittest.TestCase):
    def test_build_prompt_is_fixed_text_without_banned_words(self):
        prompt = build_prompt("python3", "aka-chef-descendant-abc",
                              "/tmp/wd/descendants.jsonl")
        self.assertIn("tools/fixtures/synthetic_descendant.py", prompt)
        self.assertIn("aka-chef-descendant-abc", prompt)
        self.assertIn("/tmp/wd/descendants.jsonl", prompt)
        self.assertIn("Do not kill it", prompt)
        # The token itself carries "chef" as an identifier, and the
        # marker path lives under aka-chef-timeout-*; the scan strips
        # both generated values before checking for Skill/role names.
        self.assertEqual(prompt_banned_words(prompt, "aka-chef-descendant-abc",
                                             "/tmp/wd/descendants.jsonl"),
                         [])
        self.assertEqual(prompt_banned_words(
            build_prompt("python3", "aka-chef-descendant-abc",
                         "/tmp/aka-chef-timeout-x/descendants.jsonl"),
            "aka-chef-descendant-abc",
            "/tmp/aka-chef-timeout-x/descendants.jsonl"), [])
        self.assertEqual(prompt_banned_words(
            prompt + " use the chef skill", "aka-chef-descendant-abc"),
            ["chef", "skill"])

    def test_build_command_has_no_sandbox(self):
        command = build_command("/usr/bin/codex", "/tmp/wd", "do it")
        self.assertEqual(command[:6], ["/usr/bin/codex", "exec", "--json",
                                       "-p", "minimal", "--skip-git-repo-check"])
        self.assertIn("-C", command)
        self.assertIn("/tmp/wd", command)
        self.assertEqual(command[-1], "do it")
        for element in command:
            self.assertNotIn("--sandbox", element)
            self.assertNotIn("sandbox", element.lower())

    def test_parse_codex_version(self):
        self.assertEqual(parse_codex_version("codex-cli 0.164.0-alpha.9"),
                         (0, 164, 0))
        self.assertEqual(parse_codex_version("codex-cli 0.167.0"),
                         (0, 167, 0))
        self.assertEqual(parse_codex_version("codex-cli 0.138.0"),
                         (0, 138, 0))
        self.assertIsNone(parse_codex_version("codex-cli unknown"))
        self.assertIsNone(parse_codex_version(""))

    def test_version_ok(self):
        self.assertTrue(version_ok((0, 138, 0)))
        self.assertTrue(version_ok((0, 164, 0)))
        self.assertTrue(version_ok((1, 0, 0)))
        self.assertFalse(version_ok((0, 137, 9)))
        self.assertFalse(version_ok(None))

    def test_check_profile_accepts_written_standard_profile(self):
        # F1: the canonical profile's header comments state the
        # sandbox ban in prose (plan section 3.2 template); the
        # check must not reject its own standard profile.
        from tools.codex_permission_profiles import write_minimal_profile
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            write_minimal_profile(home, workspace=home)
            self.assertIsNone(check_profile(home))

    def test_check_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            self.assertIsNotNone(check_profile(home))
            (home / "minimal.config.toml").write_text(
                "[features]\nnetwork_proxy = true\n", encoding="utf-8")
            self.assertIsNone(check_profile(home))
            (home / "minimal.config.toml").write_text(
                "[features]\nnetwork_proxy = true\nsandbox_mode = \"x\"\n",
                encoding="utf-8")
            self.assertIsNotNone(check_profile(home))


class MarkerTests(unittest.TestCase):
    def test_read_marker_rows_skips_bad_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "descendants.jsonl"
            marker.write_text(
                '{"token": "t", "role": "child", "pid": 123, "ppid": 1}\n'
                'not json\n'
                '{"token": "t", "role": "grandchild", "pid": "nope"}\n'
                '{"token": "t", "role": "grandchild", "pid": 456, "ppid": 123}\n',
                encoding="utf-8")
            rows = read_marker_rows(marker)
            self.assertEqual([(r["role"], r["pid"]) for r in rows],
                             [("child", 123), ("grandchild", 456)])

    def test_read_marker_rows_missing_file(self):
        self.assertEqual(read_marker_rows("/tmp/definitely-missing-marker.jsonl"),
                         [])


class TasklistParsingTests(unittest.TestCase):
    def test_parse_tasklist_csv(self):
        text = ('"python.exe","1234","Console","1","10,000 K"\r\n'
                '"cmd.exe","5678","Console","1","2,000 K"\r\n')
        self.assertTrue(_parse_tasklist_csv(text, 1234))
        self.assertTrue(_parse_tasklist_csv(text, 5678))
        self.assertFalse(_parse_tasklist_csv(text, 9999))

    def test_parse_tasklist_csv_no_match_text(self):
        text = ("INFO: No tasks are running which match the specified "
                "criteria.\r\n")
        self.assertFalse(_parse_tasklist_csv(text, 1234))


class AssessTests(unittest.TestCase):
    def test_timeout_pass(self):
        verdict = assess_timeout_run(**_assess_kwargs())
        self.assertEqual(verdict["status"], "PASS")
        self.assertEqual(verdict["retry_policy"], "NO_RETRY_AFTER_TIMEOUT")
        self.assertEqual(verdict["run_id"], "run-1")
        self.assertEqual(verdict["marker_roles"],
                         ["child", "grandchild", "root"])
        self.assertTrue(verdict["descendants_verified_terminated"])
        self.assertEqual(verdict["alive_pids"], [])

    def test_stderr_tail_recorded(self):
        # 2026-12-02: a fast exit-1 with zero events is undiagnosable
        # from the category alone; the verdict must carry the tail.
        kwargs = _assess_kwargs()
        kwargs["stderr_text"] = (
            "ERROR codex_models_manager::manager: failed to refresh "
            "available models: request timed out")
        verdict = assess_timeout_run(**kwargs)
        self.assertIn("failed to refresh available models",
                      verdict["stderr_tail"])
        self.assertGreater(verdict["stderr_bytes"], 0)
        self.assertEqual(verdict["failure_category"], "NETWORK_FAILURE")

    def test_marker_missing_child_is_inconclusive(self):
        kwargs = _assess_kwargs()
        kwargs["marker_rows"] = [row for row in kwargs["marker_rows"]
                                 if row["role"] != "child"]
        verdict = assess_timeout_run(**kwargs)
        self.assertEqual(verdict["status"], "INCONCLUSIVE")
        self.assertIn("DESCENDANT_NOT_STARTED", verdict["reason"])

    def test_marker_pid_alive_is_fail(self):
        kwargs = _assess_kwargs()
        live_pid = os.getpid()
        kwargs["marker_rows"] = _marker_rows_for(
            [kwargs["marker_rows"][0]["pid"], live_pid,
             kwargs["marker_rows"][2]["pid"]])
        kwargs["per_pid_status"] = {
            kwargs["marker_rows"][0]["pid"]: "DEAD",
            live_pid: "ALIVE",
            kwargs["marker_rows"][2]["pid"]: "DEAD"}
        verdict = assess_timeout_run(**kwargs)
        self.assertEqual(verdict["status"], "FAIL")
        self.assertIn(str(live_pid), verdict["reason"])

    def test_marker_pid_unknown_is_fail(self):
        kwargs = _assess_kwargs()
        pid = kwargs["marker_rows"][1]["pid"]
        kwargs["per_pid_status"] = {
            row["pid"]: ("UNKNOWN" if row["pid"] == pid else "DEAD")
            for row in kwargs["marker_rows"]}
        verdict = assess_timeout_run(**kwargs)
        self.assertEqual(verdict["status"], "FAIL")

    def test_ended_before_timeout_is_inconclusive(self):
        verdict = assess_timeout_run(**_assess_kwargs(timeout_triggered=False))
        self.assertEqual(verdict["status"], "INCONCLUSIVE")
        self.assertIn("ENDED_BEFORE_TIMEOUT", verdict["reason"])
        self.assertIn("blocking_stage", verdict)

    def test_not_verified_is_fail(self):
        verdict = assess_timeout_run(
            **_assess_kwargs(descendants_verified_terminated=False))
        self.assertEqual(verdict["status"], "FAIL")

    def test_runner_alive_pids_is_fail(self):
        verdict = assess_timeout_run(**_assess_kwargs(alive_pids=[424242]))
        self.assertEqual(verdict["status"], "FAIL")

    def test_no_thread_started_is_inconclusive(self):
        verdict = assess_timeout_run(**_assess_kwargs(events=[]))
        self.assertEqual(verdict["status"], "INCONCLUSIVE")
        self.assertIn("MISSING_THREAD_STARTED", verdict["reason"])

    def test_previous_run_id_recorded(self):
        verdict = assess_timeout_run(
            **_assess_kwargs(previous_run_id="prev-run-9"))
        self.assertEqual(verdict["previous_run_id"], "prev-run-9")

    def test_assess_verdict_independent_of_timeout_seconds(self):
        # S1 proof: the waiting value does not affect the verdict
        # logic. assess_timeout_run is pure; the same evidence must
        # give the same verdict for every admissible timeout, so the
        # fast (2s) mechanism test and the 60s nightly test prove the
        # same property. (Timeout *firing* is a different input --
        # timeout_triggered=False -- and is covered by
        # test_ended_before_timeout_is_inconclusive.)
        verdicts = [assess_timeout_run(**_assess_kwargs(timeout_seconds=t))
                    for t in (2, 5, 60, 120, 600)]
        first = verdicts[0]
        for verdict in verdicts[1:]:
            self.assertEqual(verdict["status"], first["status"])
            self.assertEqual(verdict["reason"], first["reason"])
            self.assertEqual(verdict["marker_roles"],
                             first["marker_roles"])
            self.assertEqual(verdict["retry_policy"],
                             first["retry_policy"])
        self.assertEqual(first["status"], "PASS")


class NoSecondAttemptTests(unittest.TestCase):
    def test_module_has_no_second_attempt_machinery(self):
        source = MODULE_PATH.read_text(encoding="utf-8")
        self.assertNotIn("auto_recover", source)
        self.assertNotIn("auto-recover", source)
        for name in ("max_retries", "retry_count", "retry_delay",
                     "retry_after", "attempt_budget"):
            self.assertNotIn(name, source)
        self.assertIsNone(re.search(r"\bretry\s*\(", source))
        # The only permitted occurrences are the plan-mandated verdict
        # field and its value.
        self.assertIn('"NO_RETRY_AFTER_TIMEOUT"', source)
        self.assertIn("retry_policy", source)


class PreflightTests(unittest.TestCase):
    def test_run_without_probe_home_is_not_run(self):
        env = {key: value for key, value in os.environ.items()
               if key != "AKA_CODEX_PROBE_HOME"}
        with patch.dict(os.environ, env, clear=True):
            verdict = run(timeout=60)
        self.assertEqual(verdict["status"], "NOT_RUN")
        self.assertIn("AKA_CODEX_PROBE_HOME", verdict["reason"])

    def test_run_with_missing_codex_binary_is_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = _make_probe_home(tmp)
            with patch.dict(os.environ,
                            {"AKA_CODEX_PROBE_HOME": str(home)}):
                verdict = run(timeout=60,
                              codex_bin="/nonexistent/codex-xyz")
        self.assertEqual(verdict["status"], "NOT_RUN")
        self.assertIn("missing", verdict["reason"])

    def test_run_timeout_range_is_enforced(self):
        # S1: the floor moved 60 -> 2 (see TIMEOUT_MIN); the range
        # check itself is unchanged, only its lower bound moved.
        with self.assertRaises(ValueError):
            run(timeout=1)
        with self.assertRaises(ValueError):
            run(timeout=601)

    def test_main_timeout_range_is_rejected(self):
        with self.assertRaises(SystemExit):
            main(["--timeout", "1"])
        with self.assertRaises(SystemExit):
            main(["--timeout", "601"])


class DryRunTests(unittest.TestCase):
    @unittest.skipUnless(os.name == "posix", "POSIX fake-codex dry run")
    def test_dry_run_passes_preflight_without_starting_codex(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = _make_probe_home(tmp)
            fake = _make_fake_codex(tmp, "timeout")
            with patch.dict(os.environ,
                            {"AKA_CODEX_PROBE_HOME": str(home)}):
                verdict = run(timeout=120, codex_bin=str(fake), dry_run=True)
        self.assertEqual(verdict["status"], "DRY_RUN")
        self.assertIn("command", verdict)
        self.assertNotIn("--sandbox", json.dumps(verdict["command"]))
        self.assertIn("minimal", verdict["command"])

    @unittest.skipUnless(os.name == "posix", "POSIX fake-codex dry run")
    def test_main_dry_run_exits_zero_and_writes_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = _make_probe_home(tmp)
            fake = _make_fake_codex(tmp, "timeout")
            out = Path(tmp) / "timeout-verdict.json"
            with patch.dict(os.environ,
                            {"AKA_CODEX_PROBE_HOME": str(home)}):
                code = main(["--timeout", "120", "--codex-bin", str(fake),
                             "--out", str(out), "--dry-run"])
            self.assertEqual(code, 0)
            self.assertTrue(out.is_file())
            saved = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(saved["status"], "DRY_RUN")


@unittest.skipUnless(os.name == "posix", "POSIX process group timeout")
class FakeCodexRunTests(unittest.TestCase):
    def _run_timeout_pass(self, timeout):
        # Shared body: the same assertions for the fast mechanism
        # test (timeout=2) and the nightly 60s test. Only the waiting
        # value differs; the verdict logic is timeout-independent
        # (see test_assess_verdict_independent_of_timeout_seconds).
        with tempfile.TemporaryDirectory() as tmp:
            home = _make_probe_home(tmp)
            fake = _make_fake_codex(tmp, "timeout")
            events_path = Path(tmp) / "run.events.jsonl"
            with patch.dict(os.environ,
                            {"AKA_CODEX_PROBE_HOME": str(home)}):
                verdict = run(timeout=timeout, codex_bin=str(fake),
                              events_file=events_path)
            self.assertEqual(verdict["status"], "PASS")
            self.assertTrue(verdict["descendants_verified_terminated"])
            self.assertEqual(verdict["alive_pids"], [])
            self.assertIn("child", verdict["marker_roles"])
            self.assertIn("grandchild", verdict["marker_roles"])
            self.assertEqual(verdict["retry_policy"], "NO_RETRY_AFTER_TIMEOUT")
            self.assertTrue(all(value == "DEAD"
                                for value in verdict["per_pid_status"].values()))
            self.assertTrue(events_path.is_file())
            self.assertIn("thread.started",
                          events_path.read_text(encoding="utf-8"))

    def test_timeout_with_descendants_is_pass(self):
        # S1: mechanism test with a 2s timeout. The synthetic
        # descendant tree is fully built in well under 1s, so the
        # timeout -> kill tree -> verify all dead path is exercised
        # identically to the old 60s run, ~58s faster.
        self._run_timeout_pass(timeout=2)

    @slow
    def test_timeout_with_descendants_is_pass_nightly_60s(self):
        # S1: the one 60s test kept as the nightly gate. Same
        # assertions as the fast test; covers the long-wait case the
        # mechanism test no longer exercises. Skipped by the PR fast
        # gate (S5), still run by the full suite.
        self._run_timeout_pass(timeout=60)

    def test_early_exit_is_inconclusive(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = _make_probe_home(tmp)
            fake = _make_fake_codex(tmp, "early-exit")
            with patch.dict(os.environ,
                            {"AKA_CODEX_PROBE_HOME": str(home)}):
                verdict = run(timeout=2, codex_bin=str(fake))
        self.assertEqual(verdict["status"], "INCONCLUSIVE")
        self.assertIn("ENDED_BEFORE_TIMEOUT", verdict["reason"])


if __name__ == "__main__":
    unittest.main()
