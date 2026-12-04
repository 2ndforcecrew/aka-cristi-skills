"""Local fault injection for installer selection; no real release attestation."""
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools import installer_update as updater, install_transaction as txn


class InstallerRollbackTests(unittest.TestCase):
    def test_first_upgrade_requires_a_verified_baseline_and_can_restore_it(self):
        known = self.root / "known"
        fixtures = {letter * 40: (self.root / letter, version) for letter, version in
                    (("c", updater.__version__), ("d", "3.0.0"))}
        for source, version in fixtures.values():
            (source / "aka_skills").mkdir(parents=True)
            (source / "aka_skills" / "__init__.py").write_text(f'__version__ = "{version}"', encoding="utf-8")
            (source / "tools").mkdir()
            (source / "tools" / "__init__.py").touch()
            (source / "tools" / "smart_install.py").write_text("print('fixture startup passed')", encoding="utf-8")
        def extract(_archive, commit, destination, _digest):
            return shutil.copytree(fixtures[commit][0], destination)
        with patch.object(updater.verify_release, "verify_archive", return_value={"status": "PASS"}), \
                patch.object(updater.verify_release, "extract_archive", side_effect=extract):
            def stage(letter, **options):
                return updater.stage(self.root / "archive", letter * 40, "e" * 64, known,
                                     current=updater.__version__, apply=True, **options)
            with self.assertRaisesRegex(updater.InstallerSelectionError, "verified baseline"):
                stage("d", activate=True)
            self.assertFalse(known.exists())
            baseline = stage("c", seed_baseline=True)
            self.assertEqual(baseline["status"], "INSTALLER_BASELINE_SELECTED")
            self.assertFalse(baseline["previous_preserved"])
            updated = stage("d", activate=True)
            self.assertEqual(updated["status"], "INSTALLER_ACTIVATED")
            self.assertTrue(updated["previous_preserved"])
        (known / ("d" * 40) / "tools" / "smart_install.py").write_text("pass", encoding="utf-8")
        self.assertEqual(updater.select_for_launch(known)["status"], "INSTALLER_ROLLED_BACK")
        restored = updater._read_active(known)
        self.assertEqual(restored["version"], updater.__version__)
        self.assertEqual(restored["highest_version"], "3.0.0")

    def test_stage_only_rejects_reusing_the_floor_after_rollback(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            candidate = root / "candidate"
            candidate.mkdir()
            (candidate / "aka_skills").mkdir()
            (candidate / "aka_skills" / "__init__.py").write_text('__version__ = "2.0.0"')
            commit, digest = "c"*40, "d"*64
            installer_root = root / "installers"
            receipt = {"version": "1.1.0", "source_commit": "a"*40, "sha256": "b"*64,
                       "tree_sha256": "c"*64, "highest_version": "2.0.0"}
            updater.txn._save(installer_root / "active.json", receipt)
            with patch.object(updater.verify_release, "verify_archive", return_value={"status": "PASS"}), \
                    patch.object(updater.verify_release, "extract_archive", return_value=candidate) as extract:
                for apply in (False, True):
                    with self.assertRaisesRegex(ValueError, "downgrade or reuse"):
                        updater.stage(root / "archive", commit, digest, installer_root,
                                      current="1.0.0", apply=apply)
            self.assertEqual(extract.call_count, 2)
            self.assertFalse((installer_root / commit).exists())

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
