"""Fault injection across update repair and stable installer dispatch."""
import ssl
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import Mock, patch
from tools import update_dependencies as deps, installer_launcher as launcher
from tools import installer_update as updater, install_transaction as txn
from tools import release_discovery as discovery


class UpdateIntegrationTests(unittest.TestCase):
    @patch.object(deps, "upgrade_verifier", return_value={"status": "COMMANDS_COMPLETED_RECHECK_REQUIRED"})
    @patch.object(deps, "inspect", side_effect=[{"status": "VERIFIER_UPGRADE_REQUIRED"}, {"status": "VERIFIER_READY"}])
    def test_old_verifier_upgrade_rechecked(self, inspect, upgrade):
        self.assertEqual(deps.ensure(repair=True)["status"], "VERIFIER_READY")
        self.assertEqual(inspect.call_count, 2)
        upgrade.assert_called_once()

    @patch.object(deps, "upgrade_verifier")
    @patch.object(deps, "inspect", return_value={"status": "VERIFIER_UPGRADE_REQUIRED"})
    def test_no_unapproved_upgrade(self, inspect, upgrade):
        self.assertEqual(deps.ensure()["status"], "VERIFIER_UPGRADE_REQUIRED")
        upgrade.assert_not_called()

    def test_dispatch_does_not_replay_failure(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            runner = Mock(return_value=Mock(returncode=7))
            result = launcher.launch(root, ["--apply"], runner=runner)
            self.assertEqual(result["exit_code"], 7)
            runner.assert_called_once()

    def test_real_startup_and_rollback(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            def candidate(letter, version, code):
                source = root / (letter * 40)
                (source / "tools").mkdir(parents=True)
                (source / "tools" / "__init__.py").write_text("", encoding="utf-8")
                (source / "tools" / "smart_install.py").write_text(code, encoding="utf-8")
                return {"version": version, "source_commit": letter * 40, "sha256": "c"*64,
                        "tree_sha256": updater.tree_digest(source), "previous": None}
            old = candidate("a", "1.0.0", "print('healthy')")
            new = candidate("b", "2.0.0", "raise SystemExit(3)")
            new["previous"] = old
            txn._save(root / "active.json", new)
            result = launcher.launch(root, ["--help"])
            self.assertEqual(result["exit_code"], 0)
            self.assertEqual(result["selection"]["status"], "INSTALLER_ROLLED_BACK")
            self.assertEqual(updater._read_active(root)["version"], "1.0.0")

    def test_tls_rejection_without_trusted_ca(self):
        failure = urllib.error.URLError(ssl.SSLCertVerificationError("bad certificate"))
        with patch.object(discovery.urllib.request, "urlopen", side_effect=failure) as request, patch.object(discovery.Path, "is_file", return_value=False):
            with self.assertRaises(urllib.error.URLError):
                discovery.trusted_ca_opener(Mock())
            request.assert_called_once()
