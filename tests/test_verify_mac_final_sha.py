"""Offline tests for tools/verify_mac_final_sha.py.

The full three-step chain needs macOS, a probe home and a real
installer run, so it is not executed here. These tests cover the
platform guard, the pure smoke assessment (spawn is recorded, never
gated), the installer-record check, and the step ordering /
short-circuit with the installer and preflight mocked.
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import tools.verify_mac_final_sha as mod
from tools.verify_mac_final_sha import (
    _installer_ok,
    _run_installer,
    assess_smoke,
    default_output_path,
    run,
)

GOOD_INSTALL = {"returncode": 0, "stdout": "", "stderr": "",
                "parsed": {"status": "FILES_VERIFIED",
                           "skills": {"skill-%02d" % i: "PASS"
                                      for i in range(34)},
                           "roles": {role: "PASS" for role in
                                     ("aka_research", "aka_coding",
                                      "aka_qa", "aka_automation")}},
                "error": None}


def _natural(status="PASS", completed=True, exit_code=0, skill_read=True,
             delegated=None, blocking_stage=None):
    return {"status": status,
            "agent_completion_observed": completed,
            "exit_code": exit_code,
            "skill_read": skill_read,
            "skill_read_source": "codex_trace_assert",
            "delegated_roles": list(delegated or []),
            "blocking_stage": blocking_stage,
            "reason": "synthetic"}


class AssessSmokeTests(unittest.TestCase):
    def test_pass_with_delegation(self):
        smoke = assess_smoke(_natural(delegated=["aka_research"]))
        self.assertEqual(smoke["status"], "PASS")
        self.assertFalse(smoke["spawn_not_required_for_smoke"])
        self.assertEqual(smoke["delegated_roles"], ["aka_research"])

    def test_pass_without_spawn_is_still_pass(self):
        # The smoke's key rule: spawn is recorded, not gated.
        smoke = assess_smoke(_natural(delegated=[]))
        self.assertEqual(smoke["status"], "PASS")
        self.assertTrue(smoke["spawn_not_required_for_smoke"])

    def test_natural_fail_from_zero_delegation_is_smoke_pass(self):
        # Natural trigger FAILs on zero delegations, but the smoke
        # only requires turn + exit 0 + SKILL.md read.
        smoke = assess_smoke(_natural(
            status="FAIL", delegated=[],
            blocking_stage=None))
        self.assertEqual(smoke["status"], "PASS")

    def test_natural_fail_from_unread_skill_is_smoke_fail(self):
        smoke = assess_smoke(_natural(status="FAIL", skill_read=False))
        self.assertEqual(smoke["status"], "FAIL")

    def test_timeout_is_inconclusive(self):
        smoke = assess_smoke(_natural(
            status="INCONCLUSIVE", completed=False,
            blocking_stage="CHILD_RUNNING"))
        self.assertEqual(smoke["status"], "INCONCLUSIVE")
        self.assertEqual(smoke["blocking_stage"], "CHILD_RUNNING")

    def test_nonzero_exit_is_fail(self):
        smoke = assess_smoke(_natural(exit_code=1))
        self.assertEqual(smoke["status"], "FAIL")

    def test_not_run_passes_through(self):
        smoke = assess_smoke(_natural(status="NOT_RUN", completed=False,
                                      exit_code=None, skill_read=False))
        self.assertEqual(smoke["status"], "NOT_RUN")


class InstallerRecordTests(unittest.TestCase):
    def test_verified_install_ok(self):
        self.assertTrue(_installer_ok(GOOD_INSTALL,
                                      expect_skill_count=34))

    def test_wrong_skill_count_rejected(self):
        bad = dict(GOOD_INSTALL)
        bad["parsed"] = {**GOOD_INSTALL["parsed"],
                         "skills": {"only-one": "PASS"}}
        self.assertFalse(_installer_ok(bad, expect_skill_count=34))

    def test_preview_status_rejected(self):
        bad = dict(GOOD_INSTALL)
        bad["parsed"] = {**GOOD_INSTALL["parsed"], "status": "PREVIEW"}
        self.assertFalse(_installer_ok(bad, expect_skill_count=34))

    def test_nonzero_exit_rejected(self):
        bad = dict(GOOD_INSTALL, returncode=1)
        self.assertFalse(_installer_ok(bad, expect_skill_count=34))

    def test_unparsed_output_rejected(self):
        bad = dict(GOOD_INSTALL, parsed=None)
        self.assertFalse(_installer_ok(bad, expect_skill_count=34))


class ScriptFormTests(unittest.TestCase):
    """F2: the tool must run --help both as a module and as a script.

    Script form (``python3 tools/verify_mac_final_sha.py --help``)
    used to crash with ``ModuleNotFoundError: No module named
    'tools'`` because the repo root was not on sys.path; the
    ``tools.*`` import chain (four_role_preflight -> codex_subagents
    -> tools.fs_safety) then failed. A sys.path bootstrap in the
    tool must make both forms exit 0.
    """

    def test_module_and_script_forms_accept_help(self):
        root = Path(__file__).resolve().parents[1]
        for argv in (
                [sys.executable, "-m", "tools.verify_mac_final_sha",
                 "--help"],
                [sys.executable, "tools/verify_mac_final_sha.py",
                 "--help"]):
            with self.subTest(argv=argv):
                proc = subprocess.run(
                    argv, cwd=str(root), capture_output=True, timeout=60,
                    stdin=subprocess.DEVNULL)
                self.assertEqual(
                    proc.returncode, 0,
                    proc.stderr.decode("utf-8", "replace"))


class PlatformGuardTests(unittest.TestCase):
    @unittest.skipIf(sys.platform == "darwin", "non-macOS guard only")
    def test_non_macos_is_not_run(self):
        result = run()
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertIn("NOT_MACOS", result["reason"])
        self.assertEqual(result["install_entry"],
                         "tools/quick_install.py::execute(apply=True)")
        self.assertIn("managed_update", result["install_source"])

    def test_default_output_path_naming(self):
        path = default_output_path("1dc8aac")
        self.assertTrue(path.name.startswith("mac-final-sha-smoke-1dc8aac-"))
        self.assertTrue(path.name.endswith(".json"))


class ChainTestsPatchedPlatform(unittest.TestCase):
    """Same short-circuit, with sys.platform patched to darwin so the
    chain can be exercised on Linux with every live step mocked."""

    def _run_chain(self, tmp, installer_records, preflight_status,
                   natural=None):
        home = Path(tmp) / "probe-home"
        home.mkdir(parents=True)
        fake = Path(tmp) / "codex"
        fake.write_text("#!/usr/bin/env python3\n"
                        "import sys\n"
                        "print('codex-cli 0.167.0')\n", encoding="utf-8")
        fake.chmod(0o755)
        installer = Mock(side_effect=list(installer_records))
        preflight = Mock(return_value={
            "status": preflight_status,
            "failed_checks": [] if preflight_status == "READY"
            else ["codex_login"]})
        natural_run = Mock(return_value=natural or _natural())
        patches = [
            patch.object(sys, "platform", "darwin"),
            patch.dict(os.environ,
                       {"AKA_CODEX_PROBE_HOME": str(home)}),
            patch("tools.verify_mac_final_sha._run_installer", installer),
            patch("tools.verify_mac_final_sha.preflight_run", preflight),
            patch("tools.verify_mac_final_sha.shutil.which",
                  return_value=str(fake)),
            patch("tools.verify_mac_final_sha.subprocess.run",
                  return_value=SimpleNamespace(
                      returncode=0, stdout=b"codex-cli 0.167.0",
                      stderr=b"")),
            patch("tools.verify_natural_trigger.run", natural_run),
        ]
        for entered in patches:
            entered.start()
        self.addCleanup(lambda: [p.stop() for p in reversed(patches)])
        result = run()
        return result, installer, preflight, natural_run

    def test_install_failure_skips_preflight_and_smoke(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = dict(GOOD_INSTALL, returncode=1, parsed=None)
            result, installer, preflight, natural_run = self._run_chain(
                tmp, [bad], "READY")
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("install", result["reason"])
        preflight.assert_not_called()
        natural_run.assert_not_called()
        self.assertEqual(installer.call_count, 1)

    def test_preflight_blocked_skips_smoke(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, installer, preflight, natural_run = self._run_chain(
                tmp, [GOOD_INSTALL], "BLOCKED")
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertIn("Preflight", result["reason"])
        self.assertEqual(result["preflight"]["failed_checks"],
                         ["codex_login"])
        natural_run.assert_not_called()

    def test_full_chain_passes_without_spawn(self):
        with tempfile.TemporaryDirectory() as tmp:
            result, installer, preflight, natural_run = self._run_chain(
                tmp, [GOOD_INSTALL], "READY",
                natural=_natural(delegated=[]))
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["smoke"]["spawn_not_required_for_smoke"])
        self.assertEqual(result["install_mode"], "fresh")
        natural_run.assert_called_once()
        call = natural_run.call_args
        self.assertEqual(call.kwargs["timeout"], 180)


if __name__ == "__main__":
    unittest.main()
