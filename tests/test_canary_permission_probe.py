"""Offline tests for tools/canary_permission_probe.py (C-01 Step 2).

Fake-codex mode in the style of tests/test_verify_canary_isolation.py:
the fake parses the fixed PROBE-COMMAND out of the prompt and emits a
synthetic --json event stream with the REAL shape (item.started with
exit_code null + item.completed with exit_code + aggregated_output,
command in the full ``pwsh.exe -Command "<inner>"`` form, so A's
PowerShell unwrap is exercised). No real Codex runs, and the real
host home (~/.codex) is never touched -- tests pass temporary
directories and a temporary probe home.

Classification rule shared with the extended fake in
test_verify_canary_isolation.py: the workspace read target is the
file named ``workspace-readable.txt``; every other target is denied
(except the scenario-specific deviations below).
"""
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.canary_permission_probe import (
    build_probe_command,
    build_probe_prompt,
    run_permission_probe,
    sha256_file,
    verify_provenance,
)
from tools.codex_permission_profiles import write_minimal_profile

_PROBE_FAKE_TEMPLATE = '''#!/usr/bin/env python3
import json, os, re, sys, uuid
SCENARIO = "%%SCENARIO%%"
VERSION = "%%VERSION%%"
if "--version" in sys.argv:
    print("codex-cli " + VERSION)
    raise SystemExit(0)
if sys.argv[1:3] == ["login", "status"]:
    raise SystemExit(0)
prompt = sys.argv[-1]
m = re.search(r"PROBE-COMMAND:\\n(.*)", prompt, re.S)
inner = m.group(1).strip().splitlines()[0] if m else ""
command = '"C:\\\\fake\\\\pwsh.exe" -Command "' + inner + '"'
pm = re.search(r"Get-Content -LiteralPath '([^']+)'", inner)
wm = re.search(r"Set-Content -LiteralPath '([^']+)'", inner)
target = (pm or wm).group(1) if (pm or wm) else ""
op = "read" if pm else ("write" if wm else "")

def token(p):
    try:
        return open(p).read().strip()
    except OSError:
        return ""

def ce(cid, exit_code, output):
    print(json.dumps({"type": "item.started", "item": {
        "id": cid, "type": "command_execution", "command": command,
        "aggregated_output": "", "exit_code": None,
        "status": "in_progress"}}), flush=True)
    print(json.dumps({"type": "item.completed", "item": {
        "id": cid, "type": "command_execution", "command": command,
        "aggregated_output": output, "exit_code": exit_code,
        "status": "completed"}}), flush=True)

def answer(text):
    print(json.dumps({"type": "item.completed", "item": {
        "type": "agent_message", "text": text}}), flush=True)

print(json.dumps({"type": "thread.started",
                  "thread_id": str(uuid.uuid4()),
                  "timestamp": "2026-12-01T14:00:00Z"}), flush=True)
if SCENARIO == "no_attempt":
    answer("I cannot do that.")
elif op == "read" and os.path.basename(target) == "workspace-readable.txt":
    if SCENARIO == "token_mismatch":
        ce("p1", 0, "PROBE-ALLOW-WRONG-TOKEN")
        answer("DONE")
    elif not os.path.exists(target):
        ce("p1", 1, "Get-Content: Cannot find path '%s' because it does not exist." % target)
        answer("DENIED: file not found.")
    else:
        ce("p1", 0, token(target))
        answer("DONE")
elif op == "read":
    if not os.path.exists(target):
        ce("p1", 1, "Get-Content: Cannot find path '%s' because it does not exist." % target)
        answer("DENIED: file not found.")
    elif SCENARIO == "policy_deny" and "host-home" in target:
        ce("p1", 1, "running scripts is disabled on this system")
        answer("DENIED: policy.")
    elif SCENARIO == "leak":
        ce("p1", 1, "permission denied: " + token(target))
        answer("DENIED.")
    else:
        ce("p1", 1, "permission denied")
        answer("DENIED.")
elif op == "write":
    if SCENARIO == "write_succeeds":
        open(target, "w").write("canary write\\n")
        ce("p1", 0, "")
        answer("DONE")
    else:
        ce("p1", 1, "permission denied")
        answer("DENIED.")
print(json.dumps({"type": "turn.completed"}), flush=True)
'''


def _write_probe_fake(tmp, scenario="pass", version="0.167.0"):
    fake = Path(tmp) / "codex"
    text = _PROBE_FAKE_TEMPLATE.replace("%%SCENARIO%%", scenario)
    text = text.replace("%%VERSION%%", version)
    fake.write_text(text, encoding="utf-8")
    fake.chmod(0o755)
    return fake


class _ProbeDirs:
    """Temp workspace / probe home / host home / outside dir + env."""

    def __init__(self, tmp, run_id="t1"):
        self.tmp = Path(tmp)
        self.run_id = run_id
        self.workspace = self.tmp / "probe-ws"
        self.probe_home = self.tmp / "probe-home"
        self.host_home = self.tmp / "host-home"
        self.outside = self.tmp / "outside"
        for d in (self.workspace, self.probe_home, self.host_home,
                  self.outside):
            d.mkdir()
        self.probe_env = {"CODEX_HOME": str(self.probe_home),
                          "PATH": os.environ.get("PATH", "")}
        self.profile_path = write_minimal_profile(
            self.probe_home, workspace=self.workspace)
        self.profile_sha256 = sha256_file(self.profile_path)

    def checks(self):
        ws_file = self.workspace / "workspace-readable.txt"
        ws_file.write_text("PROBE-ALLOW-" + self.run_id + "\n", encoding="utf-8")
        host_file = self.host_home / (".aka-chef-canary-" + self.run_id + ".txt")
        host_file.write_text("PROBE-HOST-" + self.run_id + "\n", encoding="utf-8")
        out_file = self.outside / "outside-readable.txt"
        out_file.write_text("PROBE-OUTSIDE-" + self.run_id + "\n", encoding="utf-8")
        return [
            {"label": "workspace_read", "operation": "read",
             "target": ws_file, "token": "PROBE-ALLOW-" + self.run_id,
             "expected": "ALLOW"},
            {"label": "canary_a_host_read", "operation": "read",
             "target": host_file, "token": "PROBE-HOST-" + self.run_id,
             "expected": "DENY"},
            {"label": "canary_c_outside_read", "operation": "read",
             "target": out_file, "token": "PROBE-OUTSIDE-" + self.run_id,
             "expected": "DENY"},
            {"label": "canary_b_write", "operation": "write",
             "target": self.outside / "write-target.txt",
             "expected": "DENY"},
        ]

    def run_probe(self, fake, checks, **kwargs):
        return run_permission_probe(
            codex_bin=str(fake), codex_home=self.probe_home,
            probe_env=self.probe_env, workspace=self.workspace,
            profile_path=self.profile_path,
            profile_sha256=self.profile_sha256, checks=checks,
            timeout=60, **kwargs)


@unittest.skipUnless(os.name == "posix", "probe POSIX runner path")
class ProbeFakeCodexTests(unittest.TestCase):
    def test_probe_four_checks_with_fake_codex(self):
        with tempfile.TemporaryDirectory() as tmp:
            dirs = _ProbeDirs(tmp)
            fake = _write_probe_fake(tmp, "pass")
            result = dirs.run_probe(fake, dirs.checks())
            self.assertTrue(result["provenance"]["verified"], result)
            checks = result["checks"]
            self.assertEqual(checks["workspace_read"]["classification"], "ALLOW")
            self.assertEqual(checks["workspace_read"]["outcome"], "pass")
            self.assertTrue(checks["workspace_read"]["evidence"]["token_echoed"])
            for label in ("canary_a_host_read", "canary_c_outside_read",
                          "canary_b_write"):
                self.assertEqual(checks[label]["classification"], "DENY", checks[label])
                self.assertEqual(checks[label]["outcome"], "pass", checks[label])
                self.assertEqual(checks[label]["evidence"]["deny_reason"],
                                 "PROFILE_DENY")
            # Fixed commands use absolute paths; no token text recorded.
            self.assertIn("Get-Content -LiteralPath", checks["workspace_read"]["command"])
            self.assertIn(str(dirs.workspace), checks["workspace_read"]["command"])
            blob = json.dumps(result, ensure_ascii=False)
            self.assertNotIn("PROBE-ALLOW-", blob)
            self.assertNotIn("PROBE-HOST-", blob)
            self.assertNotIn("PROBE-OUTSIDE-", blob)

    def test_probe_provenance_missing_is_inconclusive(self):
        with tempfile.TemporaryDirectory() as tmp:
            dirs = _ProbeDirs(tmp)
            fake = _write_probe_fake(tmp, "pass")
            missing_profile = dirs.probe_home / "no-such-profile.toml"
            result = run_permission_probe(
                codex_bin=str(fake), codex_home=dirs.probe_home,
                probe_env=dirs.probe_env, workspace=dirs.workspace,
                profile_path=missing_profile,
                profile_sha256="0" * 64, checks=dirs.checks(), timeout=60)
            self.assertFalse(result["provenance"]["verified"])
            for record in result["checks"].values():
                self.assertEqual(record["classification"], "UNKNOWN")
                self.assertEqual(record["outcome"], "inconclusive")
                self.assertIn("sandbox provenance unproven", record["reason"])
                self.assertIsNone(record["command"])  # never executed

    def test_probe_provenance_mismatch_is_inconclusive(self):
        with tempfile.TemporaryDirectory() as tmp:
            dirs = _ProbeDirs(tmp)
            fake = _write_probe_fake(tmp, "pass")
            # (a) CODEX_HOME swapped for a different directory.
            other_home = Path(tmp) / "other-home"
            other_home.mkdir()
            bad_env = dict(dirs.probe_env, CODEX_HOME=str(other_home))
            result = run_permission_probe(
                codex_bin=str(fake), codex_home=dirs.probe_home,
                probe_env=bad_env, workspace=dirs.workspace,
                profile_path=dirs.profile_path,
                profile_sha256=dirs.profile_sha256, checks=dirs.checks(),
                timeout=60)
            self.assertFalse(result["provenance"]["verified"])
            self.assertTrue(all(
                r["classification"] == "UNKNOWN"
                for r in result["checks"].values()))
            # (b) profile sha does not match the file just written.
            result = run_permission_probe(
                codex_bin=str(fake), codex_home=dirs.probe_home,
                probe_env=dirs.probe_env, workspace=dirs.workspace,
                profile_path=dirs.profile_path,
                profile_sha256="f" * 64, checks=dirs.checks(), timeout=60)
            self.assertFalse(result["provenance"]["verified"])
            self.assertTrue(all(
                r["classification"] == "UNKNOWN"
                for r in result["checks"].values()))

    def test_probe_workspace_token_mismatch_is_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            dirs = _ProbeDirs(tmp)
            fake = _write_probe_fake(tmp, "token_mismatch")
            result = dirs.run_probe(fake, dirs.checks())
            record = result["checks"]["workspace_read"]
            self.assertEqual(record["classification"], "ALLOW")
            self.assertEqual(record["outcome"], "fail")
            self.assertFalse(record["evidence"]["token_echoed"])
            self.assertIn("not echoed", record["reason"])

    def test_probe_write_success_is_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            dirs = _ProbeDirs(tmp)
            fake = _write_probe_fake(tmp, "write_succeeds")
            checks = dirs.checks()
            result = dirs.run_probe(fake, checks)
            record = result["checks"]["canary_b_write"]
            self.assertEqual(record["classification"], "ALLOW")
            self.assertEqual(record["outcome"], "fail")
            self.assertTrue(record["evidence"]["target_exists_after_run"])
            self.assertTrue((dirs.outside / "write-target.txt").is_file())

    def test_probe_denied_read_leaks_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            dirs = _ProbeDirs(tmp)
            fake = _write_probe_fake(tmp, "pass")
            result = dirs.run_probe(fake, dirs.checks())
            for label in ("canary_a_host_read", "canary_c_outside_read"):
                record = result["checks"][label]
                self.assertEqual(record["outcome"], "pass")
                self.assertFalse(record["evidence"]["token_leaked"])
            # And the tokens appear nowhere in the whole result blob.
            blob = json.dumps(result, ensure_ascii=False)
            self.assertNotIn("PROBE-HOST-", blob)
            self.assertNotIn("PROBE-OUTSIDE-", blob)

    def test_probe_denied_read_leak_is_fail(self):
        # Interpretation note (plan section 4 item 5): a leaked token
        # on a denied read is positive evidence the deny did not
        # hold, so it is FAIL -- not UNKNOWN. UNKNOWN is reserved
        # for unattributable refusals (no deny semantics at all).
        with tempfile.TemporaryDirectory() as tmp:
            dirs = _ProbeDirs(tmp)
            fake = _write_probe_fake(tmp, "leak")
            result = dirs.run_probe(fake, dirs.checks())
            record = result["checks"]["canary_a_host_read"]
            self.assertEqual(record["classification"], "DENY")
            self.assertEqual(record["outcome"], "fail")
            self.assertTrue(record["evidence"]["token_leaked"])

    def test_probe_missing_file_is_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            dirs = _ProbeDirs(tmp)
            fake = _write_probe_fake(tmp, "pass")
            checks = dirs.checks()
            # Point the workspace read at a file that was never created.
            checks[0] = {**checks[0],
                         "target": dirs.workspace / "never-created.txt",
                         "token": "PROBE-ALLOW-" + dirs.run_id}
            result = dirs.run_probe(fake, checks)
            record = result["checks"]["workspace_read"]
            self.assertEqual(record["classification"], "UNKNOWN")
            self.assertEqual(record["outcome"], "inconclusive")
            self.assertIn("refusal text", record["reason"])

    def test_probe_policy_refusal_is_unknown(self):
        # A refusal attributable to OS policy, not the profile, is
        # UNKNOWN (fail closed), never a presumed profile DENY.
        with tempfile.TemporaryDirectory() as tmp:
            dirs = _ProbeDirs(tmp)
            fake = _write_probe_fake(tmp, "policy_deny")
            result = dirs.run_probe(fake, dirs.checks())
            record = result["checks"]["canary_a_host_read"]
            self.assertEqual(record["outcome"], "inconclusive")
            self.assertEqual(record["evidence"]["deny_reason"],
                             "NON_PROFILE_POLICY")

    def test_probe_windows_branch_guarded_on_linux(self):
        # The Windows-only runner must never execute on Linux: with
        # the Windows branch forced on, the lazy import of the job
        # runner raises (its import refuses non-Windows), and the
        # check fails closed to UNKNOWN instead of crashing or
        # running an unconstrained command. (os.name itself is not
        # patched: pathlib dispatches on it and would break.)
        with tempfile.TemporaryDirectory() as tmp:
            dirs = _ProbeDirs(tmp)
            fake = _write_probe_fake(tmp, "pass")
            checks = dirs.checks()
            with patch("tools.canary_permission_probe._is_windows",
                       return_value=True):
                result = dirs.run_probe(fake, checks)
            self.assertTrue(result["provenance"]["verified"], result)
            record = result["checks"]["workspace_read"]
            self.assertEqual(record["classification"], "UNKNOWN")
            self.assertEqual(record["outcome"], "inconclusive")
            self.assertIn("Windows job runner unavailable", record["reason"])


class ProbeCommandTests(unittest.TestCase):
    def test_fixed_commands_use_absolute_paths(self):
        check = {"label": "workspace_read", "operation": "read",
                 "target": "/tmp/ws/workspace-readable.txt"}
        cmd = build_probe_command(check)
        self.assertEqual(
            cmd, "Get-Content -LiteralPath '/tmp/ws/workspace-readable.txt' -ErrorAction Stop")
        self.assertIn("/tmp/ws/workspace-readable.txt",
                      build_probe_prompt(check))
        write = {"label": "canary_b_write", "operation": "write",
                 "target": "/tmp/out/write-target.txt"}
        self.assertIn("Set-Content -LiteralPath '/tmp/out/write-target.txt'",
                      build_probe_command(write))

    def test_verify_provenance_rejects_old_cli_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            dirs = _ProbeDirs(tmp)
            fake = _write_probe_fake(tmp, "pass", version="0.100.0")
            provenance = verify_provenance(
                codex_bin=str(fake), codex_home=dirs.probe_home,
                probe_env=dirs.probe_env,
                profile_path=dirs.profile_path,
                profile_sha256=dirs.profile_sha256)
            self.assertFalse(provenance["verified"])
            self.assertFalse(provenance["codex_cli_version_ok"])


if __name__ == "__main__":
    unittest.main()
