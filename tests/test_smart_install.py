import tempfile
import unittest
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch, Mock

from tools import smart_install as installer


class SmartInstallTests(unittest.TestCase):
    def env(self, **overrides):
        return dict({"python_supported": True, "git": "git", "codex": "codex",
                     "node": "node", "requires_node": False,
                     "requires_pytest": False, "requires_mcp": False}, **overrides)

    @patch.object(installer, "call")
    @patch.object(installer.quick_install, "execute")
    def test_preview_never_executes_installer(self, execute, call):
        result = installer.setup(profile="all")
        self.assertEqual(result["status"], "PREVIEW")
        execute.assert_called_once_with(codex_home=None, skills_root=None)
        call.assert_not_called()

    @patch.object(installer, "call")
    @patch.object(installer.quick_install, "execute")
    def test_missing_system_dependency_blocks_writes(self, execute, call):
        with patch.object(installer, "plan", return_value=self.env(codex=None)):
            result = installer.setup(apply=True)
        self.assertEqual(result["status"], "DEPENDENCY_REQUIRED")
        self.assertIn("codex", result["missing"])
        execute.assert_called_once_with(codex_home=None, skills_root=None)
        call.assert_not_called()

    @patch.object(installer, "call", return_value=(True, "ok"))
    @patch.object(installer.quick_install, "execute", return_value={"status": "FILES_VERIFIED"})
    def test_core_uses_unified_installer(self, execute, call):
        with tempfile.TemporaryDirectory() as tmp:
            home, skills = Path(tmp).resolve() / "codex", Path(tmp).resolve() / "skills"
            with patch.object(installer, "plan", return_value=self.env()), \
                 patch.object(installer.install_transaction, "preview", return_value={"plan": True}) as preview, \
                 patch.object(installer.install_transaction, "install", return_value={"status": "FILES_VERIFIED"}) as install:
                result = installer.setup(apply=True, codex_home=home, skills_root=skills)
            preview.assert_called_once_with(installer.ROOT, home, skills, names=installer.quick_install.SKILLS)
            install.assert_called_once_with({"plan": True}, consent=True, progress=None)
            execute.assert_called_once_with(codex_home=home, skills_root=skills)
            self.assertFalse(home.exists())
            self.assertFalse(skills.exists())
        self.assertEqual(result["status"], "FILES_VERIFIED")
        self.assertEqual(result["activation"], "NOT_RUN")

    @patch.object(installer.quick_install, "execute")
    def test_tls_failure_cleans_new_runtime_without_configuration_writes(self, execute):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(installer.Path, "home", return_value=Path(tmp).resolve()), \
                 patch.object(installer, "plan", return_value=self.env(requires_pytest=True)), \
                 patch.object(installer, "retry_with_local_ca", return_value=(False, "CERTIFICATE_VERIFY_FAILED")), \
                 patch.object(installer, "call", side_effect=[(True, ""), (False, "CERTIFICATE_VERIFY_FAILED")]) as call:
                result = installer.setup(apply=True, profile="pytest")
            self.assertEqual(result["status"], "DEPENDENCY_INSTALL_FAILED")
            self.assertEqual(result["diagnostic"], "TLS_VERIFY_FAILED")
            self.assertEqual(list((Path(tmp) / ".aka-chef-runtimes").glob("runtime-*")), [])
            execute.assert_called_once_with(codex_home=None, skills_root=None)
            self.assertNotIn("--trusted-host", call.call_args.args[0])

    @patch.object(installer, "call", return_value=(True, "ok"))
    @patch.object(installer.quick_install, "execute", return_value={"status": "FILES_VERIFIED"})
    @patch.object(installer.system_dependencies, "provision")
    def test_authorized_install_rediscovers_dependencies(self, provision, execute, call):
        provision.side_effect = [{"status": "PREVIEW"}, {"status": "COMMANDS_COMPLETED_RECHECK_REQUIRED"}]
        with tempfile.TemporaryDirectory() as tmp:
            home, skills = Path(tmp).resolve() / "codex", Path(tmp).resolve() / "skills"
            with patch.object(installer, "plan", side_effect=[self.env(codex=None), self.env()]), \
                 patch.object(installer.install_transaction, "preview", return_value={"plan": True}) as preview, \
                 patch.object(installer.install_transaction, "install", return_value={"status": "FILES_VERIFIED"}) as install:
                result = installer.setup(apply=True, install_dependencies=True, codex_home=home, skills_root=skills)
            preview.assert_called_once_with(installer.ROOT, home, skills, names=installer.quick_install.SKILLS)
            install.assert_called_once_with({"plan": True}, consent=True, progress=None)
            execute.assert_called_once_with(codex_home=home, skills_root=skills)
            self.assertFalse(home.exists())
            self.assertFalse(skills.exists())
        self.assertEqual(result["status"], "FILES_VERIFIED")
        self.assertTrue(provision.call_args.kwargs["apply"])

    def test_supported_system_provision_executes_only_after_apply(self):
        runner = Mock(return_value=Mock(returncode=0))
        finder = lambda name: "/path/to/brew" if name == "brew" else None
        manager = installer.system_dependencies
        self.assertEqual(manager.provision("Darwin", ["git"], runner=runner, which=finder)["status"], "PREVIEW")
        runner.assert_not_called()
        report = manager.provision("Darwin", ["git"], apply=True, runner=runner, which=finder)
        self.assertEqual(report["installed"], ["git"])
        runner.assert_called_once_with(["/path/to/brew", "install", "git"], check=False, timeout=900,
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    @patch.object(installer, "call")
    @patch.object(installer.quick_install, "execute")
    @patch.object(installer.system_dependencies, "provision")
    def test_successful_package_command_is_not_proof_of_availability(self, provision, execute, call):
        provision.side_effect = [{"status": "PREVIEW"}, {"status": "COMMANDS_COMPLETED_RECHECK_REQUIRED"}]
        with patch.object(installer, "plan", return_value=self.env(codex=None)):
            result = installer.setup(apply=True, install_dependencies=True)
        self.assertEqual(result["status"], "DEPENDENCY_REQUIRED")
        execute.assert_called_once_with(codex_home=None, skills_root=None)
        call.assert_not_called()

    def test_tls_retry_uses_verified_bundle_without_bypass(self):
        with tempfile.TemporaryDirectory() as tmp:
            ca = Path(tmp) / "ca.pem"
            ca.write_text("mock CA")
            context = Mock()
            context.cert_store_stats.return_value = {"x509_ca": 1}
            command = ["python", "-m", "pip", "--isolated", "install", "pytest"]
            with patch.object(installer.ssl, "get_default_verify_paths", return_value=Mock(cafile=str(ca))), \
                 patch.object(installer.ssl, "create_default_context", return_value=context), \
                 patch.object(installer, "call", return_value=(True, "ok")) as call:
                self.assertEqual(installer.retry_with_local_ca(command, "CERTIFICATE_VERIFY_FAILED"), (True, "ok"))
                self.assertEqual(call.call_args.args[0], command[:3] + ["--cert", str(ca)] + command[3:])
                self.assertNotIn("--trusted-host", call.call_args.args[0])

    def test_non_tls_error_never_retries_with_ca(self):
        with patch.object(installer, "call") as call:
            self.assertEqual(installer.retry_with_local_ca([], "other error"), (False, "other error"))
            call.assert_not_called()

    def test_pip_tls_repair_resets_private_runtime_before_one_retry(self):
        command = ["python", "-m", "pip", "--isolated", "install", "pytest"]
        repair = Mock()
        with patch.object(installer.update_repair, "trusted_ca_bundle", return_value=("/approved/CA", Mock())), \
                patch.object(installer, "call", side_effect=[(True, ""), (False, "CERTIFICATE_VERIFY_FAILED")]) as call:
            self.assertEqual(installer.retry_with_local_ca(command, "CERTIFICATE_VERIFY_FAILED",
                runtime=Path("private-runtime"), on_repair=repair), (False, "CERTIFICATE_VERIFY_FAILED"))
        self.assertEqual(call.call_args_list[0].args[0][1:], ["-m", "venv", "--clear", "private-runtime"])
        self.assertEqual(call.call_args_list[1].args[0], command[:3] + ["--cert", "/approved/CA"] + command[3:])
        self.assertEqual(call.call_count, 2)
        repair.assert_called_once()

    def test_isolated_runtime_reaps_only_interrupted_managed_processes(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder).resolve()
            with installer.installer_runtime.provision(home) as (retained, keep, _):
                (retained / "keep").write_text("retained", encoding="utf-8")
                keep()
            unrelated = retained.parent / "unmanaged"
            unrelated.mkdir()
            crash = """
import os, sys
from pathlib import Path
from tools.installer_runtime import provision
with provision(Path(sys.argv[1])) as (runtime, keep, _):
    (runtime / "partial").write_text("incomplete", encoding="utf-8")
    os._exit(72)
"""
            failed = subprocess.run([sys.executable, "-B", "-c", crash, str(home)],
                                    cwd=installer.ROOT, timeout=30, check=False)
            self.assertEqual(failed.returncode, 72)
            interrupted, = [path for path in retained.parent.glob("runtime-*")
                            if path.is_dir() and path != retained]
            self.assertTrue((interrupted / "partial").exists())
            with installer.installer_runtime.provision(home) as (current, _, recovered):
                self.assertEqual(recovered, 1)
                self.assertFalse(interrupted.exists())
                self.assertTrue((retained / "keep").is_file())
                self.assertTrue(unrelated.is_dir())
            self.assertFalse(current.exists())

    def test_runtime_removal_previews_then_removes_only_selected_receipt(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder).resolve()
            with installer.installer_runtime.provision(home) as (first, keep, _):
                keep()
            with installer.installer_runtime.provision(home) as (second, keep, _):
                keep()
            manager = installer.installer_runtime
            self.assertEqual(manager.remove(home, first.name)["status"], "RUNTIME_REMOVAL_PREVIEW")
            self.assertTrue(first.exists())
            self.assertEqual(manager.remove(home, first.name, apply=True)["status"], "RUNTIME_REMOVED")
            self.assertFalse(first.exists())
            self.assertTrue(second.exists())

    def test_profile_requirements(self):
        self.assertFalse(installer.plan("core")["requires_pytest"])
        self.assertTrue(installer.plan("all")["requires_node"])
        self.assertTrue(installer.plan("all")["requires_mcp"])
        with self.assertRaises(ValueError):
            installer.plan("unknown")


if __name__ == "__main__":
    unittest.main()
