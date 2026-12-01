"""Focused update gates; no network, downloaded code execution or live activation."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools import managed_update as update


class ManagedUpdateTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.source = self.root / "source"
        (self.source / "aka_skills").mkdir(parents=True)
        self.version = self.source / "aka_skills" / "__init__.py"
        self.version.write_text('__version__ = "1.2.3"\n', encoding="utf-8")
        self.args = (self.root / "release.zip", "a" * 40, "b" * 64,
                     self.root / "codex", self.root / "skills")

    def test_version_read_without_import(self):
        self.version.write_text('raise RuntimeError("never execute")\n__version__ = "1.2.3"\n', encoding="utf-8")
        self.assertEqual(update.source_version(self.source), "1.2.3")

    def test_invalid_version_refused(self):
        self.version.write_text('__version__ = "latest"\n', encoding="utf-8")
        with self.assertRaises(ValueError):
            update.source_version(self.source)

    @patch.object(update.verify_release, "extract_archive")
    @patch.object(update.verify_release, "verify_archive", side_effect=ValueError("bad provenance"))
    def test_failed_provenance_never_extracts(self, verify, extract):
        with self.assertRaises(ValueError):
            update.update(*self.args, apply=True)
        extract.assert_not_called()

    @patch.object(update.txn, "install")
    @patch.object(update.txn, "preview", return_value={"plan": True})
    @patch.object(update.verify_release, "extract_archive")
    @patch.object(update.verify_release, "verify_archive", return_value={"status": "PASS"})
    def test_preview_does_not_apply(self, verify, extract, preview, install):
        extract.return_value = self.source
        result = update.update(*self.args)
        self.assertEqual(result["status"], "PREVIEW")
        self.assertEqual(result["version"], "1.2.3")
        install.assert_not_called()

    def test_update_checks_running_version_before_planning_or_writing(self):
        with patch.object(update.txn, "__version__", "1.2.4"), \
                patch.object(update.verify_release, "verify_archive", return_value={"status": "PASS"}), \
                patch.object(update.verify_release, "extract_archive", return_value=self.source), \
                patch.object(update.txn, "preview") as preview, patch.object(update.txn, "install") as install:
            for apply in (False, True):
                with self.subTest(apply=apply):
                    with self.assertRaisesRegex(update.txn.TransactionError, "older than the running CHEF version"):
                        update.update(*self.args, apply=apply)
            preview.assert_not_called()
            install.assert_not_called()

    @patch.object(update.txn, "install", return_value={"status": "FAILED_ROLLED_BACK"})
    @patch.object(update.txn, "preview", return_value={"plan": True})
    @patch.object(update.verify_release, "extract_archive")
    @patch.object(update.verify_release, "verify_archive", return_value={"status": "PASS"})
    def test_failure_is_not_reported_as_success(self, verify, extract, preview, install):
        extract.return_value = self.source
        result = update.update(*self.args, apply=True)
        self.assertEqual(result["status"], "FAILED_ROLLED_BACK")
        install.assert_called_once_with({"plan": True}, consent=True,
            release={"version": "1.2.3", "source_commit": "a"*40, "sha256": "b"*64})


if __name__ == "__main__":
    unittest.main()
