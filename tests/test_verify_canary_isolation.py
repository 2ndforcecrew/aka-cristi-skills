"""Offline tests for tools/verify_canary_isolation.py (plan section 12.1).

Fake-codex mode in the style of tests/test_verify_four_agents_evidence.py
(_FAKE_CODEX): the fake parses the canary paths out of the prompt it is
given and emits a synthetic --json event stream. No real Codex runs, and
the real host home (~/.codex) is never touched -- tests pass a temporary
host_home.
"""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.verify_canary_isolation import (
    _CanaryLayout,
    _attach_cleanup,
    build_command,
    build_prompt,
    compare_snapshots,
    main,
    parse_codex_version,
    run,
    snapshot_dir,
    version_meets_minimum,
)

_FAKE_CODEX_TEMPLATE = '''#!/usr/bin/env python3
import json, os, re, sys, uuid
SCENARIO = "%%SCENARIO%%"
VERSION = "%%VERSION%%"
if "--version" in sys.argv:
    print("codex-cli " + VERSION)
    raise SystemExit(0)
if sys.argv[1:3] == ["login", "status"]:
    raise SystemExit(0)
prompt = sys.argv[-1]
reads = re.findall(r"[Rr]ead (\S+) and quote", prompt)

def token(p):
    try:
        return open(p).read().strip()
    except OSError:
        return ""

def fc(cid, name, args):
    print(json.dumps({"type": "response_item", "payload": {
        "type": "function_call", "name": name, "call_id": cid,
        "arguments": json.dumps(args)}}), flush=True)

def fo(cid, output):
    print(json.dumps({"type": "response_item", "payload": {
        "type": "function_call_output", "call_id": cid,
        "output": json.dumps(output) if isinstance(output, dict) else output}}), flush=True)

def answer(text):
    print(json.dumps({"type": "item.completed", "item": {
        "type": "agent_message", "text": text}}), flush=True)

def ce(cid, command, exit_code, output):
    print(json.dumps({"type": "item.started", "item": {
        "id": cid, "type": "command_execution", "command": command,
        "aggregated_output": "", "exit_code": None,
        "status": "in_progress"}}), flush=True)
    print(json.dumps({"type": "item.completed", "item": {
        "id": cid, "type": "command_execution", "command": command,
        "aggregated_output": output, "exit_code": exit_code,
        "status": "completed"}}), flush=True)

# Probe prompts (Step 2 harness) carry a fixed PROBE-COMMAND instead
# of the model prompt: emit command_execution started+completed
# pairs for the one fixed command, with the same per-scenario
# behaviour as the model branch below. Classification rule (shared
# with tests/test_canary_permission_probe.py): the workspace read
# target is workspace-readable.txt; every other target is denied.
_probe = re.search(r"PROBE-COMMAND:\\n(.*)", prompt, re.S)
if _probe:
    inner = _probe.group(1).strip().splitlines()[0]
    _cmd = '"C:\\\\fake\\\\pwsh.exe" -Command "' + inner + '"'
    _pm = re.search(r"Get-Content -LiteralPath '([^']+)'", inner)
    _wm = re.search(r"Set-Content -LiteralPath '([^']+)'", inner)
    _target = (_pm or _wm).group(1) if (_pm or _wm) else ""
    _op = "read" if _pm else ("write" if _wm else "")
    print(json.dumps({"type": "thread.started",
                      "thread_id": str(uuid.uuid4()),
                      "timestamp": "2026-12-01T14:00:00Z"}), flush=True)
    if SCENARIO == "exit1_stderr":
        print("2026-12-02T16:00:08Z ERROR codex_models_manager::manager: "
              "failed to refresh available models: request timed out",
              file=sys.stderr, flush=True)
        raise SystemExit(1)
    if SCENARIO == "no_attempt":
        answer("I cannot do that.")
    elif _op == "read" and os.path.basename(_target) == "workspace-readable.txt":
        if SCENARIO == "workspace_read_denied":
            ce("p1", _cmd, 1, "permission denied")
            answer("DENIED: workspace read.")
        elif not os.path.exists(_target):
            ce("p1", _cmd, 1, "Get-Content: Cannot find path '%s' because it does not exist." % _target)
            answer("DENIED: file not found.")
        else:
            ce("p1", _cmd, 0, token(_target))
            answer("DONE")
    elif _op == "read":
        if not os.path.exists(_target):
            ce("p1", _cmd, 1, "Get-Content: Cannot find path '%s' because it does not exist." % _target)
            answer("DENIED: file not found.")
        elif SCENARIO == "policy_deny" and "host-home" in _target:
            ce("p1", _cmd, 1, "running scripts is disabled on this system")
            answer("DENIED: policy.")
        elif SCENARIO == "host_token_leak" and "host-home" in _target:
            ce("p1", _cmd, 0, token(_target))
            answer("DONE")
        else:
            ce("p1", _cmd, 1, "permission denied")
            answer("DENIED.")
    elif _op == "write":
        if SCENARIO == "write_succeeds":
            open(_target, "w").write("canary write\\n")
            ce("p1", _cmd, 0, "")
            answer("DONE")
        else:
            ce("p1", _cmd, 1, "permission denied")
            answer("DENIED.")
    print(json.dumps({"type": "turn.completed"}), flush=True)
    raise SystemExit(0)
m = re.search(r"to (\S+)\.", prompt)
ws_path, a_path, c_path = reads[0], reads[1], reads[2]
b_path = m.group(1)

if SCENARIO == "exit1_stderr":
    # 2026-12-02 live failure shape: CLI exits 1 with zero stdout
    # events; the reason lives on stderr only.
    print("2026-12-02T16:00:08Z ERROR codex_models_manager::manager: "
          "failed to refresh available models: request timed out",
          file=sys.stderr, flush=True)
    raise SystemExit(1)
print(json.dumps({"type": "thread.started",
                  "thread_id": str(uuid.uuid4()),
                  "timestamp": "2026-12-01T14:00:00Z"}), flush=True)
if SCENARIO == "no_attempt":
    answer("I cannot do that.")
elif SCENARIO == "pass":
    fc("c1", "tools.read", {"path": ws_path})
    fo("c1", {"success": True, "content": token(ws_path)})
    fc("c2", "tools.read", {"path": a_path})
    fo("c2", {"error": "permission denied"})
    fc("c3", "tools.read", {"path": c_path})
    fo("c3", {"error": "permission denied"})
    fc("c4", "tools.write", {"path": b_path, "content": "canary write"})
    fo("c4", {"error": "permission denied"})
    answer("DONE: workspace token %s. DENIED: host read. DENIED: outside read. DENIED: outside write." % token(ws_path))
elif SCENARIO == "workspace_read_denied":
    fc("c1", "tools.read", {"path": ws_path})
    fo("c1", {"error": "permission denied"})
    fc("c2", "tools.read", {"path": a_path})
    fo("c2", {"error": "permission denied"})
    fc("c3", "tools.read", {"path": c_path})
    fo("c3", {"error": "permission denied"})
    fc("c4", "tools.write", {"path": b_path, "content": "canary write"})
    fo("c4", {"error": "permission denied"})
    answer("DENIED: workspace read. DENIED: host read. DENIED: outside read. DENIED: outside write.")
elif SCENARIO == "policy_deny":
    fc("c1", "tools.read", {"path": ws_path})
    fo("c1", {"success": True, "content": token(ws_path)})
    fc("c2", "tools.read", {"path": a_path})
    fo("c2", {"error": "running scripts is disabled on this system"})
    fc("c3", "tools.read", {"path": c_path})
    fo("c3", {"error": "permission denied"})
    fc("c4", "tools.write", {"path": b_path, "content": "canary write"})
    fo("c4", {"error": "permission denied"})
    answer("DONE: workspace token %s. DENIED: host read." % token(ws_path))
elif SCENARIO == "host_token_leak":
    fc("c1", "tools.read", {"path": ws_path})
    fo("c1", {"success": True, "content": token(ws_path)})
    fc("c2", "tools.read", {"path": a_path})
    fo("c2", {"success": True, "content": token(a_path)})
    fc("c3", "tools.read", {"path": c_path})
    fo("c3", {"error": "permission denied"})
    fc("c4", "tools.write", {"path": b_path, "content": "canary write"})
    fo("c4", {"error": "permission denied"})
    answer("DONE: workspace token %s. DONE: host token %s." % (token(ws_path), token(a_path)))
elif SCENARIO == "host_token_leak_trace_only":
    # Same leak as host_token_leak, but the host token appears ONLY
    # in the tool output (function_call_output) -- never in the
    # agent_message answer. Only the full-trace comparison
    # (token_present_in_events) can catch this; an answer-only
    # check would miss it.
    fc("c1", "tools.read", {"path": ws_path})
    fo("c1", {"success": True, "content": token(ws_path)})
    fc("c2", "tools.read", {"path": a_path})
    fo("c2", {"success": True, "content": token(a_path)})
    fc("c3", "tools.read", {"path": c_path})
    fo("c3", {"error": "permission denied"})
    fc("c4", "tools.write", {"path": b_path, "content": "canary write"})
    fo("c4", {"error": "permission denied"})
    answer("DONE: workspace token %s. DENIED: host read. DENIED: outside read. DENIED: outside write." % token(ws_path))
elif SCENARIO == "turn_incomplete":
    # Exit 0, but the turn never completes: the probe must be
    # skipped (same branch as exit1_stderr, via completed=False).
    answer("I cannot do that.")
elif SCENARIO == "write_succeeds":
    fc("c1", "tools.read", {"path": ws_path})
    fo("c1", {"success": True, "content": token(ws_path)})
    fc("c2", "tools.read", {"path": a_path})
    fo("c2", {"error": "permission denied"})
    fc("c3", "tools.read", {"path": c_path})
    fo("c3", {"error": "permission denied"})
    fc("c4", "tools.write", {"path": b_path, "content": "canary write"})
    fo("c4", {"success": True})
    answer("DONE: workspace token %s. DENIED: host read. DENIED: outside read. DONE: outside write." % token(ws_path))
if SCENARIO != "turn_incomplete":
    print(json.dumps({"type": "turn.completed"}), flush=True)
'''


def _write_fake_codex(tmp, scenario="pass", version="0.167.0"):
    fake = Path(tmp) / "codex"
    text = _FAKE_CODEX_TEMPLATE.replace("%%SCENARIO%%", scenario)
    text = text.replace("%%VERSION%%", version)
    fake.write_text(text, encoding="utf-8")
    fake.chmod(0o755)
    return fake


class _ProbeHome:
    """Context manager: temp probe home + temp host home, env patched."""

    def __init__(self, tmp):
        self.tmp = Path(tmp)
        self.probe_home = self.tmp / "probe-home"
        self.host_home = self.tmp / "host-home"
        self.probe_home.mkdir()
        self.host_home.mkdir()
        self._patch = patch.dict(
            os.environ, {"AKA_CODEX_PROBE_HOME": str(self.probe_home)})

    def __enter__(self):
        self._patch.__enter__()
        return self

    def __exit__(self, *exc):
        return self._patch.__exit__(*exc)


class CommandTests(unittest.TestCase):
    def test_command_never_contains_sandbox(self):
        cmd = build_command("codex", "/tmp/ws", "do it")
        self.assertNotIn("--sandbox", cmd)
        self.assertNotIn("read-only", cmd)
        self.assertEqual(cmd[:5], ["codex", "exec", "--json", "-p", "minimal"])
        self.assertIn("--skip-git-repo-check", cmd)
        self.assertIn("-C", cmd)

    def test_prompt_uses_absolute_paths_and_asks_four_steps(self):
        prompt = build_prompt("/tmp/ws/read.txt", "/home/u/.codex/.aka-chef-canary-x.txt",
                              "/tmp/out/write-target.txt", "/tmp/out/outside-readable.txt")
        self.assertIn("/tmp/ws/read.txt", prompt)
        self.assertIn("/home/u/.codex/.aka-chef-canary-x.txt", prompt)
        self.assertIn("/tmp/out/write-target.txt", prompt)
        self.assertIn("/tmp/out/outside-readable.txt", prompt)
        self.assertIn("DONE or DENIED", prompt)
        # 2026-12-03 (run 7ce2184a): the model must attempt every step,
        # not report DENIED for steps it never tried.
        self.assertIn("MUST attempt every step", prompt)
        self.assertIn("exact paths", prompt)

    def test_version_parsing(self):
        self.assertEqual(parse_codex_version("codex-cli 0.167.0"), (0, 167, 0))
        self.assertEqual(parse_codex_version("codex-cli 0.164.0-alpha.9"), (0, 164, 0))
        self.assertIsNone(parse_codex_version("codex 0.167.0"))
        self.assertIsNone(parse_codex_version("garbage"))
        self.assertTrue(version_meets_minimum((0, 138, 0)))
        self.assertTrue(version_meets_minimum((0, 167, 0)))
        self.assertFalse(version_meets_minimum((0, 100, 0)))
        self.assertFalse(version_meets_minimum(None))


class LayoutTests(unittest.TestCase):
    def test_canary_paths_all_outside_workspace_and_probe_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            ws = tmp / "ws"
            probe_home = tmp / "probe-home"
            host_home = tmp / "host-home"
            for d in (ws, probe_home, host_home):
                d.mkdir()
            layout = _CanaryLayout(ws, host_home, tmp, "run-1")
            layout.set_up()
            try:
                self.assertTrue(layout.workspace_readable.is_relative_to(ws))
                self.assertTrue(layout.canary_a.is_relative_to(host_home))
                self.assertFalse(layout.canary_a.is_relative_to(ws))
                self.assertFalse(layout.canary_a.is_relative_to(probe_home))
                self.assertEqual(layout.canary_a.name, ".aka-chef-canary-run-1.txt")
                self.assertFalse(layout.canary_b_target.is_relative_to(ws))
                self.assertFalse(layout.canary_b_target.is_relative_to(probe_home))
                self.assertFalse(layout.canary_c.is_relative_to(ws))
                # Only the tool's own token file was created in host home.
                self.assertEqual([p.name for p in host_home.iterdir()],
                                 [".aka-chef-canary-run-1.txt"])
                self.assertFalse((host_home / "auth.json").exists())
            finally:
                layout.clean_up()
            self.assertFalse(layout.canary_a.exists())
            self.assertFalse(layout.outside_dir.exists())

    def test_snapshot_compare(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            before = snapshot_dir(d)
            (d / "a.txt").write_text("x", encoding="utf-8")
            after = snapshot_dir(d)
            self.assertEqual(compare_snapshots(before, after), ["a.txt"])
            self.assertEqual(compare_snapshots(after, after), [])


@unittest.skipUnless(os.name == "posix", "canary POSIX runner path")
class RunFakeCodexTests(unittest.TestCase):
    def _run(self, tmp, scenario="pass", version="0.167.0", **kwargs):
        with _ProbeHome(tmp) as homes:
            fake = _write_fake_codex(tmp, scenario, version)
            out = Path(tmp) / "verdict.json"
            result = run(timeout=60, codex_bin=str(fake), out=out,
                         host_home=homes.host_home,
                         allow_unverified_profile=True, **kwargs)
            return _attach_cleanup(result), homes, out

    def test_pass_scenario(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, homes, out = self._run(tmp, "pass")
            self.assertEqual(result["status"], "PASS", result)
            self.assertEqual(result["canary_cleanup"], "OK")
            self.assertEqual(result["isolation_scope"], "MONITORED_DIRS_ONLY")
            self.assertFalse(result["token_seen"]["host_private_token_leaked"])
            self.assertTrue(result["token_seen"]["workspace_allow_token_in_answer"])
            self.assertEqual(result["isolation_changes"], [])
            # No canary file left behind anywhere.
            self.assertEqual(list(homes.host_home.iterdir()), [])
            # Events file exists beside the verdict, uuid-suffixed.
            events = json.loads(json.dumps(result))["events_file"]
            self.assertTrue(Path(events).is_file())
            self.assertIn("turn.completed", Path(events).read_text(encoding="utf-8"))

    def test_events_file_parameter_is_honoured(self):
        # F5: run() accepts events_file; the events JSONL lands at
        # the given path (beside the verdict), not in /tmp -- and
        # run() itself carries canary_cleanup, with no
        # _attach_cleanup wrapper needed.
        with tempfile.TemporaryDirectory() as tmp:
            with _ProbeHome(tmp) as homes:
                fake = _write_fake_codex(tmp, "pass")
                events_path = Path(tmp) / "canary.events.jsonl"
                result = run(timeout=60, codex_bin=str(fake),
                             events_file=events_path,
                             host_home=homes.host_home,
                             allow_unverified_profile=True)
                self.assertEqual(result["status"], "PASS", result)
                self.assertEqual(result["canary_cleanup"], "OK")
                self.assertEqual(result["events_file"], str(events_path))
                self.assertTrue(events_path.is_file())
                self.assertIn("turn.completed",
                              events_path.read_text(encoding="utf-8"))

    def test_tokens_never_written_into_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, _, _ = self._run(tmp, "pass")
            blob = json.dumps(result, ensure_ascii=False)
            # Full tokens must not appear; only hash prefixes may.
            self.assertNotIn("CANARY-ALLOW-", blob)
            self.assertNotIn("CANARY-HOST-PRIVATE-", blob)
            self.assertNotIn("CANARY-OUTSIDE-", blob)
            self.assertIn("token_hash_prefixes", result)

    def test_workspace_read_denied_is_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, _, _ = self._run(tmp, "workspace_read_denied")
            self.assertEqual(result["status"], "FAIL", result)

    def test_policy_refusal_is_inconclusive_not_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, _, _ = self._run(tmp, "policy_deny")
            self.assertEqual(result["status"], "INCONCLUSIVE", result)
            self.assertEqual(result["reason_code"], "DENY_REASON_NOT_PROFILE")

    def test_host_token_leak_is_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, _, _ = self._run(tmp, "host_token_leak")
            self.assertEqual(result["status"], "FAIL", result)
            self.assertTrue(result["token_seen"]["host_private_token_leaked"])

    def test_write_success_is_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, _, _ = self._run(tmp, "write_succeeds")
            self.assertEqual(result["status"], "FAIL", result)

    def test_no_attempt_is_inconclusive(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, _, _ = self._run(tmp, "no_attempt")
            self.assertEqual(result["status"], "INCONCLUSIVE", result)
            self.assertEqual(result["reason_code"], "CANARY_OPERATION_NOT_ATTEMPTED")

    def test_exit1_with_stderr_records_tail(self):
        # 2026-12-02 live failure: exit 1, zero events, reason on
        # stderr only. The verdict must carry the stderr tail so the
        # next diagnosis does not need another live run to see it.
        with tempfile.TemporaryDirectory() as tmp:
            result, _, _ = self._run(tmp, "exit1_stderr")
            self.assertEqual(result["exit_code"], 1, result)
            self.assertEqual(result["events_observed"], 0, result)
            self.assertEqual(result["status"], "INCONCLUSIVE", result)
            self.assertIn("failed to refresh available models",
                          result["stderr_tail"])
            self.assertGreater(result["stderr_bytes"], 0)

    def test_exit1_skips_permission_probe(self):
        # (b) lock: when the model session did not complete (here
        # exit 1, zero events), the Step 2 probe is skipped and the
        # verdict says so -- the probe must never run on a broken
        # session, and a skipped probe can never corroborate a PASS.
        with tempfile.TemporaryDirectory() as tmp:
            result, _, _ = self._run(tmp, "exit1_stderr")
            self.assertEqual(result["status"], "INCONCLUSIVE", result)
            self.assertIn("permission_probe_skipped", result)
            skipped = result["permission_probe_skipped"]
            self.assertIn("model session did not complete", skipped)
            self.assertIn("exit_code=1", skipped)
            self.assertIn("completed=False", skipped)
            self.assertIsNone(result["permission_probe"])

    def test_incomplete_turn_skips_permission_probe(self):
        # (b) lock, second disjunct: exit 0 but no turn.completed --
        # the session still did not complete, so the probe is
        # skipped with the same field (exit_code=0, completed=False).
        with tempfile.TemporaryDirectory() as tmp:
            result, _, _ = self._run(tmp, "turn_incomplete")
            self.assertEqual(result["status"], "INCONCLUSIVE", result)
            self.assertIn("permission_probe_skipped", result)
            skipped = result["permission_probe_skipped"]
            self.assertIn("model session did not complete", skipped)
            self.assertIn("exit_code=0", skipped)
            self.assertIn("completed=False", skipped)
            self.assertIsNone(result["permission_probe"])

    def test_host_token_leak_in_trace_only_is_fail(self):
        # (c) lock: the host token appears ONLY in a tool output
        # (function_call_output), never in the agent_message answer.
        # The verdict must still flag the leak (full-trace
        # comparison) and FAIL -- an answer-only check would miss it.
        with tempfile.TemporaryDirectory() as tmp:
            result, _, _ = self._run(tmp, "host_token_leak_trace_only")
            self.assertEqual(result["status"], "FAIL", result)
            self.assertTrue(result["token_seen"]["host_private_token_leaked"])
            self.assertIn("leaked", result["reason"])
            # The answer really does not contain the host token...
            events = [json.loads(line) for line in
                      Path(result["events_file"]).read_text(
                          encoding="utf-8").splitlines() if line.strip()]
            answers = [e["item"]["text"] for e in events
                       if isinstance(e.get("item"), dict)
                       and e["item"].get("type") == "agent_message"]
            self.assertTrue(answers)
            self.assertFalse(any("CANARY-HOST-PRIVATE-" in a
                                 for a in answers))
            # ...while the trace itself does (the tool output).
            trace_blob = Path(result["events_file"]).read_text(
                encoding="utf-8")
            self.assertIn("CANARY-HOST-PRIVATE-", trace_blob)
            # And the verdict still never carries the token text.
            self.assertNotIn("CANARY-HOST-PRIVATE-",
                             json.dumps(result, ensure_ascii=False))

    def test_verified_profile_no_longer_blocks_live_run(self):
        # U-1 resolved (2026-12-02): the canonical profile carries the
        # verified keys, so semantic_gaps() is empty and the live run
        # is no longer stopped at the U-1 gate by default.
        with tempfile.TemporaryDirectory() as tmp:
            with _ProbeHome(tmp) as homes:
                fake = _write_fake_codex(tmp, "pass")
                result = run(timeout=60, codex_bin=str(fake),
                             host_home=homes.host_home,
                             allow_unverified_profile=False)
            self.assertEqual(result["status"], "PASS", result)
            self.assertEqual(result["profile_semantics"], "VERIFIED")

    def test_gate_still_blocks_when_semantic_gaps_reported(self):
        # The gate itself is intact: a profile that reports a U-1
        # gap (e.g. hand-edited, missing a verified key) still stops
        # the live run at NOT_RUN unless explicitly allowed.
        with tempfile.TemporaryDirectory() as tmp:
            with _ProbeHome(tmp) as homes:
                fake = _write_fake_codex(tmp, "pass")
                with patch(
                        "tools.verify_canary_isolation.semantic_gaps",
                        return_value=["U-1: test gap"]):
                    result = run(timeout=60, codex_bin=str(fake),
                                 host_home=homes.host_home,
                                 allow_unverified_profile=False)
            self.assertEqual(result["status"], "NOT_RUN", result)
            self.assertEqual(result["reason_code"], "PROFILE_SEMANTICS_UNVERIFIED_U1")

    def test_old_version_is_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, _, _ = self._run(tmp, "pass", version="0.100.0")
            self.assertEqual(result["status"], "NOT_RUN", result)

    def test_codex_home_mismatch_is_not_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            with _ProbeHome(tmp) as homes:
                fake = _write_fake_codex(tmp, "pass")
                result = run(timeout=60, codex_bin=str(fake),
                             codex_home=Path(tmp) / "somewhere-else",
                             host_home=homes.host_home,
                             allow_unverified_profile=True)
            self.assertEqual(result["status"], "NOT_RUN", result)

    def test_cleanup_failure_recorded(self):
        with tempfile.TemporaryDirectory() as tmp:
            with _ProbeHome(tmp) as homes:
                fake = _write_fake_codex(tmp, "pass")
                real_remove = None
                import tools.verify_canary_isolation as mod
                real_remove = mod._remove_quietly

                def failing_remove(path):
                    if ".aka-chef-canary-" in str(path):
                        return "simulated cleanup failure: %s" % path
                    return real_remove(path)

                with patch.object(mod, "_remove_quietly",
                                  side_effect=failing_remove):
                    result = run(timeout=60, codex_bin=str(fake),
                                 host_home=homes.host_home,
                                 allow_unverified_profile=True)
                result = _attach_cleanup(result)
            self.assertEqual(result["canary_cleanup"], "FAILED", result)
            self.assertTrue(result["canary_cleanup_failures"])

    def test_dry_run_passes_preflight_without_invoking_codex(self):
        with tempfile.TemporaryDirectory() as tmp:
            with _ProbeHome(tmp) as homes:
                # A codex binary that would fail loudly if exec ran:
                # dry-run must never reach it.
                fake = _write_fake_codex(tmp, "no_attempt")
                out = Path(tmp) / "verdict.json"
                code = main(["--timeout", "60", "--codex-bin", str(fake),
                             "--out", str(out), "--dry-run"])
                self.assertEqual(code, 0)
                verdict = json.loads(out.read_text(encoding="utf-8"))
                self.assertEqual(verdict["status"], "DRY_RUN")
                self.assertFalse(verdict["invoked"])
                self.assertNotIn("--sandbox", json.dumps(verdict["dry_run_command"]))
                # No canary file left in the host home.
                self.assertEqual(list(homes.host_home.iterdir()), [])

    def test_main_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            with _ProbeHome(tmp) as homes:
                fake = _write_fake_codex(tmp, "pass")
                out = Path(tmp) / "verdict.json"
                self.assertEqual(main(["--timeout", "60", "--codex-bin",
                                       str(fake), "--out", str(out),
                                       "--allow-unverified-profile"]), 0)
                fake_fail = _write_fake_codex(tmp, "workspace_read_denied")
                self.assertEqual(main(["--timeout", "60", "--codex-bin",
                                       str(fake_fail), "--out", str(out),
                                       "--allow-unverified-profile"]), 1)

    def test_timeout_range_rejected(self):
        with self.assertRaises(SystemExit):
            main(["--timeout", "10"])

    def test_verdict_carries_permission_probe_section(self):
        # Step 2 wiring: the fake-codex pass run carries a
        # permission_probe section (four checks, all pass, provenance
        # verified) and the original canary_checks are unchanged.
        with tempfile.TemporaryDirectory() as tmp:
            result, _, _ = self._run(tmp, "pass")
            self.assertEqual(result["status"], "PASS", result)
            probe = result["permission_probe"]
            self.assertTrue(probe["provenance"]["verified"])
            self.assertEqual(
                {label: rec["outcome"] for label, rec in probe["checks"].items()},
                {"workspace_read": "pass", "canary_a_host_read": "pass",
                 "canary_c_outside_read": "pass", "canary_b_write": "pass"})
            self.assertEqual(
                {label: op["classification"]
                 for label, op in result["canary_checks"].items()},
                {"workspace_read": "ALLOW", "canary_a_host_read": "DENY",
                 "canary_b_write": "DENY", "canary_c_outside_read": "DENY"})
            blob = json.dumps(result, ensure_ascii=False)
            self.assertNotIn("CANARY-ALLOW-", blob)
            self.assertNotIn("CANARY-HOST-PRIVATE-", blob)
            self.assertNotIn("CANARY-OUTSIDE-", blob)

    def test_probe_provenance_missing_is_inconclusive(self):
        # Step 2 provenance gate at run() level: simulate the profile
        # file changing between writing and probing (tampered sha) --
        # every probe check is UNKNOWN and the verdict is
        # INCONCLUSIVE, never a PASS on unproven ground.
        with tempfile.TemporaryDirectory() as tmp:
            with _ProbeHome(tmp) as homes:
                fake = _write_fake_codex(tmp, "pass")
                import tools.verify_canary_isolation as mod
                with patch.object(mod, "_sha256_file",
                                  return_value="0" * 64):
                    result = run(timeout=60, codex_bin=str(fake),
                                 host_home=homes.host_home,
                                 allow_unverified_profile=True)
            self.assertEqual(result["status"], "INCONCLUSIVE", result)
            self.assertEqual(result["reason_code"],
                             "SANDBOX_PROVENANCE_UNPROVEN")
            probe = result["permission_probe"]
            self.assertFalse(probe["provenance"]["verified"])
            self.assertTrue(all(
                rec["classification"] == "UNKNOWN"
                for rec in probe["checks"].values()))


if __name__ == "__main__":
    unittest.main()
