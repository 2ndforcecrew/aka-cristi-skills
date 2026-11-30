"""Local fault injection for installer selection; no real release attestation."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools import installer_update as updater, install_transaction as txn


class InstallerRollbackTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.old = self.make_record("1.0.0", "a")
        self.new = self.make_record("2.0.0", "b")
        self.new["previous"] = self.old
        txn._save(self.root / "active.json", self.new)

    def make_record(self, version, letter):
        source = self.root / (letter * 40)
        source.mkdir()
        (source / "entry.py").write_text("pass", encoding="utf-8")
        return {"version": version, "source_commit": letter * 40,
                "sha256": "c" * 64, "tree_sha256": updater.tree_digest(source),
                "highest_version": version, "previous": None}

    @patch.object(updater, "smoke", return_value="PASS")
    def test_healthy_active(self, probe):
        result = updater.select_for_launch(self.root)
        self.assertEqual(result["status"], "INSTALLER_READY")
        self.assertEqual(updater._read_active(self.root), self.new)

    @patch.object(updater, "smoke", side_effect=["STARTUP_TIMEOUT", "PASS"])
    def test_transient_timeout_recovers(self, probe):
        result = updater.select_for_launch(self.root)
        self.assertEqual(result["repair"], "STARTUP_RETRY")
        self.assertEqual(probe.call_count, 2)

    @patch.object(updater, "smoke", side_effect=["STARTUP_EXIT_NONZERO", "PASS"])
    def test_failure_rolls_back_verified_previous(self, probe):
        result = updater.select_for_launch(self.root)
        self.assertEqual(result["status"], "INSTALLER_ROLLED_BACK")
        active = updater._read_active(self.root)
        self.assertEqual(active["version"], "1.0.0")
        self.assertEqual(active["highest_version"], "2.0.0")
        self.assertEqual(active["last_rollback"]["failed_commit"], "b"*40)

    @patch.object(updater, "smoke", return_value="STARTUP_EXIT_NONZERO")
    def test_failed_previous_preserves_pointer(self, probe):
        self.assertEqual(updater.select_for_launch(self.root)["status"], "ROLLBACK_BLOCKED")
        self.assertEqual(updater._read_active(self.root), self.new)

    @patch.object(updater, "smoke", return_value="PASS")
    def test_tampered_previous_is_not_executed(self, probe):
        (self.root / ("a"*40) / "entry.py").write_text("changed", encoding="utf-8")
        (self.root / ("b"*40) / "entry.py").write_text("changed", encoding="utf-8")
        self.assertEqual(updater.select_for_launch(self.root)["status"], "ROLLBACK_BLOCKED")
        probe.assert_not_called()
