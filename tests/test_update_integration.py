"""Fault injection across update repair and stable installer dispatch."""
import io
import json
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
        with patch.object(discovery, "open_release_request", side_effect=failure) as request, \
                patch.object(discovery.update_repair, "trusted_ca_bundle", return_value=None):
            result = discovery.discover("1.0.0")
            self.assertEqual(result["status"], "BLOCKED")
            self.assertEqual(result["diagnostics"], [{"attempt": 1, "diagnosis": "TLS_REJECTED"}])
            request.assert_called_once()

    def test_transient_failure_and_tls_fallback_share_one_request_limit(self):
        certificate_error = urllib.error.URLError(ssl.SSLCertVerificationError("private upstream detail"))
        available = io.BytesIO(json.dumps({"tag_name": "v1.1.0", "draft": False,
                                          "prerelease": False}).encode())
        context = ssl.create_default_context()
        with patch.object(discovery, "open_release_request",
                          side_effect=[certificate_error, TimeoutError(), available]) as request, \
                patch.object(discovery.update_repair, "trusted_ca_bundle", return_value=("/local/CA", context)):
            result = discovery.discover("1.0.0")
        self.assertEqual(result["status"], "UPDATE_AVAILABLE")
        self.assertEqual(result["attempts"], 3)
        self.assertEqual(result["tls_repairs"], ["TRUSTED_CA_RETRY"])
        self.assertEqual([call.args[2] for call in request.call_args_list], [None, context, context])
        self.assertNotIn("private upstream detail", str(result))
        self.assertTrue(context.check_hostname)
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)

    def test_fallback_cannot_repeat_or_exceed_network_budget(self):
        certificate_error = urllib.error.URLError(ssl.SSLCertVerificationError("bad certificate"))
        for failures, status, attempts in (
            ([certificate_error, certificate_error], "BLOCKED", 2),
            ([certificate_error, TimeoutError(), TimeoutError()], "RETRY_EXHAUSTED", 3),
        ):
            with self.subTest(status=status), patch.object(discovery, "open_release_request", side_effect=failures) as request, \
                    patch.object(discovery.update_repair, "trusted_ca_bundle", return_value=("/local/CA", Mock())) as bundle:
                result = discovery.discover("1.0.0")
                self.assertEqual(result["status"], status)
                self.assertEqual(request.call_count, attempts)
                self.assertEqual(result["attempts"], attempts)
                bundle.assert_called_once()

    def test_invalid_release_metadata_is_sanitized_and_not_retried(self):
        malformed = io.BytesIO(b'{"tag_name":"v2.0.0","draft":"false","prerelease":false}')
        with patch.object(discovery, "open_release_request", return_value=malformed) as request:
            result = discovery.discover("1.0.0")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["diagnostics"], [{"attempt": 1, "diagnosis": "INVALID_RELEASE_DATA"}])
        request.assert_called_once()
