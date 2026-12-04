"""Offline tests for tools/remaining_acceptance.py.

Covers: codex version parsing/comparison (including -alpha
suffixes), preflight step order + short-circuit, --all platform
distribution, exit codes 0/1/2, and the Linux-VM rule that live
items are recorded NOT_RUN (NO_LIVE_CODEX_ON_VM) without dispatch.
No real Codex call is made anywhere in this file.
"""
import contextlib
import inspect
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path, PosixPath, WindowsPath
from unittest.mock import Mock, patch

import tools.remaining_acceptance as mod
from tools.remaining_acceptance import (
    ALL_ITEMS_MACOS,
    ALL_ITEMS_WINDOWS,
    LIVE_ITEMS,
    _check_profile,
    main,
    parse_codex_version,
    preflight_checks,
    version_meets_minimum,
)


@contextlib.contextmanager
def _fake_platform(os_name, platform):
    """Patch os.name/sys.platform for --all distribution tests.

    Python 3.11 cannot instantiate a foreign pathlib flavour
    (WindowsPath on a POSIX host, PosixPath on Windows:
    NotImplementedError), and main()'s argparse uses type=Path --
    so while faking a platform, pin the entry module's Path to the
    host's native flavour. 3.12 allows foreign flavours; the pin
    is harmless there. The pin is evaluated from the REAL host
    before patching.
    """
    native = WindowsPath if os.name == "nt" else PosixPath
    with contextlib.ExitStack() as stack:
        stack.enter_context(patch.object(os, "name", os_name))
        stack.enter_context(patch.object(sys, "platform", platform))
        stack.enter_context(patch.object(mod, "Path", native))
        yield


_FAKE_CODEX_CMD = (
    "@echo off\n"
    'if "%~1"=="--version" (\n'
    "  echo codex-cli 0.167.0\n"
    "  exit /b 0\n"
    ")\n"
    'if "%~1"=="login" if "%~2"=="status" exit /b 0\n'
    "exit /b 3\n"
)


def _write_fake_codex(tmp):
    """Write a fake codex binary answering --version / login status.

    On Windows it must be a .cmd file: a shebang script has no
    PATHEXT extension, so shutil.which cannot find it and the
    entry reports CODE_VERSION_UNKNOWN.
    """
    if os.name == "nt":
        path = Path(tmp) / "codex.cmd"
        path.write_text(_FAKE_CODEX_CMD, encoding="utf-8")
        return path
    path = Path(tmp) / "codex"
    path.write_text(
        "#!/usr/bin/env python3\n"
        "import sys\n"
        "if sys.argv[1:2] == ['--version']:\n"
        "    print('codex-cli 0.167.0')\n"
        "    raise SystemExit(0)\n"
        "if sys.argv[1:3] == ['login', 'status']:\n"
        "    raise SystemExit(0)\n"
        "raise SystemExit(3)\n", encoding="utf-8")
    path.chmod(0o755)
    return path


class VersionTests(unittest.TestCase):
    def test_parse_release(self):
        self.assertEqual(parse_codex_version("codex-cli 0.167.0"),
                         ((0, 167, 0), None))

    def test_parse_alpha(self):
        self.assertEqual(parse_codex_version("codex-cli 0.164.0-alpha.9"),
                         ((0, 164, 0), ("alpha", "9")))

    def test_parse_garbage(self):
        self.assertIsNone(parse_codex_version("codex 0.167.0"))
        self.assertIsNone(parse_codex_version(""))
        self.assertIsNone(parse_codex_version(None))

    def test_alpha_of_higher_core_passes(self):
        self.assertTrue(version_meets_minimum("codex-cli 0.164.0-alpha.9"))
        self.assertTrue(version_meets_minimum("codex-cli 0.167.0"))

    def test_exact_minimum_passes(self):
        self.assertTrue(version_meets_minimum("codex-cli 0.138.0"))

    def test_alpha_of_minimum_core_fails(self):
        # A prerelease of 0.138.0 is below the 0.138.0 release.
        self.assertFalse(version_meets_minimum("codex-cli 0.138.0-alpha.1"))

    def test_below_minimum_fails(self):
        self.assertFalse(version_meets_minimum("codex-cli 0.137.9"))
        self.assertFalse(version_meets_minimum("garbage"))


class PreflightOrderTests(unittest.TestCase):
    def test_probe_failure_short_circuits(self):
        with patch("tools.remaining_acceptance._check_probe_home",
                   return_value=(False, None, "NO_HOME", None)) as probe, \
             patch("tools.remaining_acceptance._check_profile") as profile, \
             patch("tools.remaining_acceptance._check_codex_version") as version, \
             patch("tools.remaining_acceptance._check_login") as login, \
             patch("tools.remaining_acceptance._check_roles") as roles:
            result = preflight_checks("canary", codex_bin="codex",
                                      codex_home_arg=None, args=None)
        probe.assert_called_once()
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertEqual(result["failed_step"], "probe_home")
        self.assertEqual(result["reason"], "NO_HOME")
        profile.assert_not_called()
        version.assert_not_called()
        login.assert_not_called()
        roles.assert_not_called()

    def test_version_failure_short_circuits(self):
        with patch("tools.remaining_acceptance._check_probe_home",
                   return_value=(True, Path("/tmp/probe"), None, {})) as probe, \
             patch("tools.remaining_acceptance._check_profile",
                   return_value=(True, None)) as profile, \
             patch("tools.remaining_acceptance._check_codex_version",
                   return_value=(False, "UNKNOWN", "CODE_VERSION_UNKNOWN")) as version, \
             patch("tools.remaining_acceptance._check_login") as login, \
             patch("tools.remaining_acceptance._check_roles") as roles:
            result = preflight_checks("canary", codex_bin="codex",
                                      codex_home_arg=None, args=None)
        probe.assert_called_once()
        profile.assert_called_once()
        version.assert_called_once()
        self.assertEqual(result["status"], "NOT_RUN")
        self.assertEqual(result["failed_step"], "codex_version")
        login.assert_not_called()
        roles.assert_not_called()

    def test_all_steps_pass_reports_ready(self):
        with patch("tools.remaining_acceptance._check_probe_home",
                   return_value=(True, Path("/tmp/probe"), None, {})) , \
             patch("tools.remaining_acceptance._check_profile",
                   return_value=(True, None)), \
             patch("tools.remaining_acceptance._check_codex_version",
                   return_value=(True, "codex-cli 0.167.0", None)), \
             patch("tools.remaining_acceptance._check_login",
                   return_value=(True, None)), \
             patch("tools.remaining_acceptance._check_roles",
                   return_value=(True, None, [])):
            result = preflight_checks("canary", codex_bin="codex",
                                      codex_home_arg=None, args=None)
        self.assertEqual(result["status"], "READY")
        self.assertIsNone(result["failed_step"])
        self.assertEqual(result["probe_home"], str(Path("/tmp/probe")))
        self.assertEqual(result["codex_version"], "codex-cli 0.167.0")


class CheckProfileTests(unittest.TestCase):
    def test_valid_profile_passes(self):
        from tools.codex_permission_profiles import write_minimal_profile
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            write_minimal_profile(home, workspace=home)
            ok, reason = _check_profile(home)
        self.assertTrue(ok)
        self.assertIsNone(reason)

    def test_missing_profile_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            ok, reason = _check_profile(Path(tmp))
        self.assertFalse(ok)
        self.assertTrue(reason.startswith("PROFILE_INVALID"))

    def test_missing_profile_module_is_not_run(self):
        dummy = types.ModuleType("tools.codex_permission_profiles")
        with tempfile.TemporaryDirectory() as tmp, \
             patch.dict(sys.modules,
                        {"tools.codex_permission_profiles": dummy,
                         "codex_permission_profiles": dummy}):
            ok, reason = _check_profile(Path(tmp))
        self.assertFalse(ok)
        self.assertEqual(reason, "PROFILE_MODULE_NOT_AVAILABLE")


class AllDistributionTests(unittest.TestCase):
    def _run_all_with_mocked_items(self):
        seen = []

        def fake_run_item(item, args, out_dir):
            seen.append(item)
            # os.path.join, not Path(): these tests patch os.name to
            # "nt", under which pathlib.Path becomes WindowsPath and
            # cannot be instantiated on Linux.
            return {"status": "PASS", "item": item,
                    "verdict_file": os.path.join(str(out_dir), "x.json")}

        with tempfile.TemporaryDirectory() as tmp:
            with patch("tools.remaining_acceptance._run_item",
                       side_effect=fake_run_item):
                code = main(["--all", "--out", tmp])
        return code, seen

    def test_windows_all_items(self):
        with _fake_platform("nt", "win32"):
            code, seen = self._run_all_with_mocked_items()
        self.assertEqual(code, 0)
        self.assertEqual(seen, list(ALL_ITEMS_WINDOWS))

    def test_macos_all_items(self):
        with _fake_platform("posix", "darwin"):
            code, seen = self._run_all_with_mocked_items()
        self.assertEqual(code, 0)
        self.assertEqual(seen, list(ALL_ITEMS_MACOS))

    @unittest.skipIf(os.name == "nt" or sys.platform == "darwin",
                     "Linux-only: --all includes platform items elsewhere")
    def test_linux_all_items_are_live_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = main(["--all", "--out", tmp])
            verdicts = {}
            for path in Path(tmp).glob("*.json"):
                data = json.loads(path.read_text(encoding="utf-8"))
                verdicts[data["item"]] = data
        self.assertEqual(code, 2)
        self.assertEqual(sorted(verdicts), sorted(LIVE_ITEMS))
        for item, data in verdicts.items():
            self.assertEqual(data["status"], "NOT_RUN", item)
            self.assertIn("NO_LIVE_CODEX_ON_VM", data["reason"], item)


class ExitCodeTests(unittest.TestCase):
    def _main_with_status(self, status):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("tools.remaining_acceptance._run_item",
                       return_value={"status": status, "item": "canary",
                                     "verdict_file": "x.json"}):
                return main(["canary", "--out", tmp])

    def test_pass_exits_zero(self):
        self.assertEqual(self._main_with_status("PASS"), 0)

    def test_fail_exits_one(self):
        self.assertEqual(self._main_with_status("FAIL"), 1)

    def test_not_run_exits_two(self):
        self.assertEqual(self._main_with_status("NOT_RUN"), 2)

    def test_inconclusive_exits_two(self):
        self.assertEqual(self._main_with_status("INCONCLUSIVE"), 2)

    def test_all_requires_all_pass(self):
        seen = []

        def fake_run_item(item, args, out_dir):
            seen.append(item)
            status = "FAIL" if item == "timeout" else "PASS"
            return {"status": status, "item": item,
                    "verdict_file": os.path.join(str(out_dir), "x.json")}

        with tempfile.TemporaryDirectory() as tmp, \
             _fake_platform("nt", "win32"), \
             patch("tools.remaining_acceptance._run_item",
                   side_effect=fake_run_item):
            code = main(["--all", "--out", tmp])
        self.assertEqual(code, 1)


class VmLiveNotRunTests(unittest.TestCase):
    @unittest.skipIf(os.name == "nt" or sys.platform == "darwin",
                     "Linux-VM rule only")
    def test_single_live_item_is_not_run_on_vm(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = main(["natural-trigger", "--out", tmp])
            verdicts = [json.loads(p.read_text(encoding="utf-8"))
                        for p in Path(tmp).glob("*.json")]
        self.assertEqual(code, 2)
        self.assertEqual(len(verdicts), 1)
        self.assertEqual(verdicts[0]["status"], "NOT_RUN")
        self.assertIn("NO_LIVE_CODEX_ON_VM", verdicts[0]["reason"])

    def test_all_and_item_are_mutually_exclusive(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit):
                main(["--all", "canary", "--out", tmp])

    def test_no_item_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit):
                main(["--out", tmp])


class CanaryEventsHandoffTests(unittest.TestCase):
    """F5: the entry's events_file must reach the canary tool.

    On this Linux VM live items are normally short-circuited before
    dispatch, so the test lifts the VM gate (LIVE_ITEMS patched
    empty) and stubs the role check + the tool import: the stub
    stands in for the real canary run and records the kwargs it
    receives. The real canary's acceptance of events_file is proven
    separately in test_verify_canary_isolation
    (test_events_file_parameter_is_honoured); here the wiring is
    proven: the entry offers events_file and the dispatched tool
    receives it, and the verdict points at that same file.
    """

    def test_entry_offers_events_file_to_canary(self):
        from tools.codex_permission_profiles import write_minimal_profile
        from tools.verify_canary_isolation import run as canary_run
        # The real canary run must accept the kwarg the entry offers,
        # or _call_with_offered would silently drop it (the F5 bug).
        self.assertIn("events_file",
                      inspect.signature(canary_run).parameters)
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "probe-home"
            home.mkdir(parents=True)
            write_minimal_profile(home, workspace=home)
            fake = _write_fake_codex(tmp)
            seen = {}

            def stub_run(**kwargs):
                seen.update(kwargs)
                return {"status": "PASS",
                        "events_file": str(kwargs.get("events_file"))}

            stub_module = types.SimpleNamespace(run=stub_run)
            out_dir = Path(tmp) / "out"
            with patch.dict(os.environ,
                            {"AKA_CODEX_PROBE_HOME": str(home)}), \
                 patch.object(mod, "LIVE_ITEMS", ()), \
                 patch("tools.remaining_acceptance._check_roles",
                       return_value=(True, None, [])), \
                 patch("tools.remaining_acceptance._import_tool",
                       return_value=stub_module):
                code = main(["canary", "--out", str(out_dir),
                             "--codex-bin", str(fake)])
            self.assertEqual(code, 0)
            self.assertIn("events_file", seen)
            events_path = Path(seen["events_file"])
            self.assertEqual(events_path.parent, out_dir)
            self.assertTrue(events_path.name.startswith("canary-"))
            self.assertTrue(events_path.name.endswith(".events.jsonl"))
            verdicts = list(out_dir.glob("canary-*.json"))
            self.assertEqual(len(verdicts), 1)
            saved = json.loads(verdicts[0].read_text(encoding="utf-8"))
            self.assertEqual(saved["events_file"], str(events_path))


if __name__ == "__main__":
    unittest.main()
