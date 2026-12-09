"""Real filesystem transaction tests; no runtime activation is simulated."""
import json
import io
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from contextlib import redirect_stdout
from unittest.mock import patch

from tools import install_transaction as txn, installer_lifecycle, quick_install

REPO = Path(__file__).resolve().parents[1]


class TransactionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.home = self.root / "codex"
        self.skills = self.root / "skills"

    def preview(self):
        return txn.preview(REPO, self.home, self.skills)

    def test_preview_readonly_has_rules_diff(self):
        plan = self.preview()
        self.assertFalse(self.home.exists())
        self.assertIn("AKA.CRISTI CHEF GLOBAL START", plan["rules_diff"])
        self.assertEqual(len(plan["additions"]), 8)
        self.assertEqual(plan["activation"], "NOT_RUN")

    def test_apply_needs_explicit_consent(self):
        with self.assertRaises(txn.TransactionError):
            txn.install(self.preview(), consent=False)
        self.assertFalse(self.home.exists())

    def test_stale_preview_refuses_all_writes(self):
        plan = self.preview()
        self.home.mkdir()
        (self.home / "AGENTS.md").write_text("new private rules", encoding="utf-8")
        with self.assertRaises(txn.TransactionError):
            txn.install(plan, consent=True)
        self.assertEqual((self.home / "AGENTS.md").read_text(encoding="utf-8"), "new private rules")
        self.assertFalse(self.skills.exists())

    def test_install_undo_preserves_original_rules_and_unrelated_files(self):
        self.home.mkdir()
        original = b"personal policy\r\n"
        (self.home / "AGENTS.md").write_bytes(original)
        (self.home / "other.txt").write_text("keep")
        result = txn.install(self.preview(), consent=True)
        self.assertEqual(result["status"], "FILES_VERIFIED")
        self.assertEqual(result["activation"], "NOT_RUN")
        self.assertTrue((self.skills / "chef-orchestrator" / "SKILL.md").exists())
        undo = txn.rollback(result["journal"], consent=True)
        self.assertEqual(undo["status"], "ROLLED_BACK")
        self.assertEqual((self.home / "AGENTS.md").read_bytes(), original)
        self.assertEqual((self.home / "other.txt").read_text(encoding="utf-8"), "keep")
        self.assertFalse((self.skills / "chef-orchestrator").exists())

    def test_rollback_refuses_modified_install(self):
        result = txn.install(self.preview(), consent=True)
        path = self.home / "AGENTS.md"
        path.write_text(path.read_text(encoding="utf-8") + "\nnew rule", encoding="utf-8")
        with self.assertRaises(txn.TransactionError):
            txn.rollback(result["journal"], consent=True)
        self.assertIn("new rule", path.read_text(encoding="utf-8"))

    def test_customer_uninstall_previews_scope_then_restores_selected_receipt(self):
        result = txn.install(self.preview(), consent=True)
        unrelated = self.home / "user-owned.txt"
        unrelated.write_text("personal file", encoding="utf-8")
        args = ["uninstall", "--journal", result["journal"]]
        for extra, status in (([], "UNINSTALL_PREVIEW"), (["--apply"], "ROLLED_BACK")):
            with io.StringIO() as stdout, redirect_stdout(stdout):
                self.assertEqual(installer_lifecycle.main([*args, *extra]), 0)
                report = json.loads(stdout.getvalue())
            self.assertEqual(report["status"], status)
            self.assertEqual(report["codex_home"], str(self.home))
            self.assertGreater(report["changed_paths"], 0)
            self.assertEqual((self.home / "AGENTS.md").exists(), not extra)
            self.assertEqual(unrelated.read_text(encoding="utf-8"), "personal file")

    def test_cancel_during_install_restores_completed_steps(self):
        cancelled = threading.Event()
        events = []
        def progress(event):
            events.append(event)
            if event == "rules_installed":
                cancelled.set()
        result = txn.install(self.preview(), consent=True, cancel=cancelled, progress=progress)
        self.assertEqual(result["status"], "CANCELLED_ROLLED_BACK")
        self.assertFalse((self.home / "AGENTS.md").exists())
        self.assertFalse((self.skills / "chef-orchestrator").exists())

    def test_partial_failure_restores_every_changed_file(self):
        with patch("tools.install_transaction.codex_subagents.install", side_effect=OSError("private error")):
            result = txn.install(self.preview(), consent=True)
        self.assertEqual(result["status"], "FAILED_ROLLED_BACK")
        self.assertFalse((self.home / "AGENTS.md").exists())
        self.assertFalse((self.skills / "chef-orchestrator").exists())
        self.assertNotIn("private error", str(result))

    def test_conflict_does_not_modify_existing_skill(self):
        p = self.skills / "chef-orchestrator"
        p.mkdir(parents=True)
        (p / "SKILL.md").write_text("private skill")
        with self.assertRaises(txn.TransactionError):
            self.preview()
        self.assertEqual((p / "SKILL.md").read_text(encoding="utf-8"), "private skill")

    def test_symlink_parent_refused(self):
        self.home.mkdir()
        link = self.root / "linked"
        try:
            link.symlink_to(self.home, target_is_directory=True)
        except OSError:
            self.skipTest("symlinks unavailable")
        with self.assertRaises((txn.TransactionError, ValueError)):
            txn.preview(REPO, link / "nested", self.skills)

    def test_snapshot_symlink_dir_inside_scope_refused(self):
        # S2: the _snapshot fast path relies on a symlinked directory
        # inside a scope being yielded as its own entry (rglob never
        # descends into it), so the entry's own lstat must refuse it.
        # A directory symlink must therefore still raise, exactly as
        # the old full _safe() parent walk did. Tested on _snapshot
        # directly: preview() would refuse earlier with
        # conflict_unmanaged for any pre-existing skill content.
        target = self.root / "outside"
        target.mkdir()
        (target / "SKILL.md").write_text("outside", encoding="utf-8")
        skill = self.skills / "chef-orchestrator"
        skill.mkdir(parents=True)
        link = skill / "linked-dir"
        try:
            link.symlink_to(target, target_is_directory=True)
        except OSError:
            self.skipTest("symlinks unavailable")
        roots = txn._roots(self.home, self.skills)
        roots["names"] = txn._names(txn.SKILLS)
        with self.assertRaises(txn.TransactionError):
            txn._snapshot(roots)

    def test_snapshot_symlink_file_inside_scope_refused(self):
        # S2: same guard for a symlinked file inside a scope.
        target = self.root / "outside.txt"
        target.write_text("outside", encoding="utf-8")
        skill = self.skills / "chef-orchestrator"
        skill.mkdir(parents=True)
        link = skill / "linked.md"
        try:
            link.symlink_to(target)
        except OSError:
            self.skipTest("symlinks unavailable")
        roots = txn._roots(self.home, self.skills)
        roots["names"] = txn._names(txn.SKILLS)
        with self.assertRaises(txn.TransactionError):
            txn._snapshot(roots)

    def test_snapshot_fast_path_matches_reference(self):
        # S2: the fast path (_snapshot_entry with _scope_root +
        # string-sliced keys) must return byte-identical snapshot
        # dicts to the reference computation (full _safe() per entry
        # + _key()), on a representative installed tree.
        result = txn.install(self.preview(), consent=True)
        self.assertEqual(result["status"], "FILES_VERIFIED")
        roots = txn._roots(self.home, self.skills)
        roots["names"] = txn._names(txn.SKILLS)
        fast = txn._snapshot(roots)
        import itertools
        reference = {}
        stages = (path for parent, prefix in txn._config_stage_parents(roots)
                  for path in txn._safe(parent).glob(prefix + "*")
                  if txn._is_config_stage(path, roots))
        for scope in itertools.chain(txn._scopes(roots), stages):
            if not scope.exists():
                continue
            paths = [scope] + (list(scope.rglob("*"))
                               if scope.is_dir() else [])
            for path in paths:
                entry, _size = txn._snapshot_entry(path)
                reference[txn._key(path, roots)] = entry
        self.assertEqual(fast, reference)

    def test_rollback_preserves_preexisting_empty_managed_directories(self):
        original = self.home / ".aka-chef-backups" / "empty-original"
        original.mkdir(parents=True)
        result = txn.install(self.preview(), consent=True)
        txn.rollback(result["journal"], consent=True)
        self.assertTrue(original.is_dir())

    def test_rollback_refuses_new_empty_directory(self):
        result = txn.install(self.preview(), consent=True)
        (self.skills / "chef-orchestrator" / "user-empty-folder").mkdir()
        with self.assertRaises(txn.TransactionError):
            txn.rollback(result["journal"], consent=True)

    def test_concurrent_edit_during_failed_step_blocks_automatic_rollback(self):
        def failed_step(*args, **kwargs):
            path = self.home / "AGENTS.md"
            path.write_text(path.read_text(encoding="utf-8") + "\nconcurrent private edit", encoding="utf-8")
            raise OSError("private details")
        with patch("tools.install_transaction.skill_installer.install", side_effect=failed_step):
            result = txn.install(self.preview(), consent=True)
        self.assertEqual(result["status"], "BLOCKED_ROLLBACK_REQUIRED")
        self.assertIn("concurrent private edit", (self.home / "AGENTS.md").read_text(encoding="utf-8"))
        self.assertNotIn("private details", str(result))

    def test_concurrent_edit_after_successful_step_blocks_automatic_rollback(self):
        real_install = txn.skill_installer.install
        def changed_step(*args, **kwargs):
            result = real_install(*args, **kwargs)
            path = self.home / "AGENTS.md"
            path.write_text(path.read_text(encoding="utf-8") + "\nconcurrent edit", encoding="utf-8")
            return result
        with patch("tools.install_transaction.skill_installer.install", side_effect=changed_step):
            result = txn.install(self.preview(), consent=True)
        self.assertEqual(result["status"], "BLOCKED_ROLLBACK_REQUIRED")
        self.assertIn("concurrent edit", (self.home / "AGENTS.md").read_text(encoding="utf-8"))

    def test_second_install_is_idempotent_and_undo_leaves_first_install(self):
        txn.install(self.preview(), consent=True)
        before = (self.home / "AGENTS.md").read_bytes()
        result = txn.install(self.preview(), consent=True)
        self.assertEqual(result["status"], "FILES_VERIFIED")
        txn.rollback(result["journal"], consent=True)
        self.assertEqual((self.home / "AGENTS.md").read_bytes(), before)
        self.assertTrue((self.skills / "chef-orchestrator" / "SKILL.md").exists())

    def test_same_or_overlapping_roots_refused(self):
        for skills in (self.home, self.home / "skills"):
            with self.assertRaises(txn.TransactionError):
                txn.preview(REPO, self.home, skills)

    def test_full_scope_failure_restores_all_skills(self):
        self.home.mkdir()
        original = b"private rules\r\n"
        (self.home / "AGENTS.md").write_bytes(original)
        plan = txn.preview(REPO, self.home, self.skills, names=quick_install.SKILLS)
        # One addition per installable skill plus one per four-role
        # agent config (research/coding/qa/automation). Derived from
        # the live skill list, not a hardcoded count: the count moved
        # 37 -> 38 when awwwards-web-design joined main (Issue #100).
        self.assertEqual(len(plan["additions"]), len(quick_install.SKILLS) + 4)
        with patch.object(txn.codex_subagents, "install", side_effect=OSError("injected")):
            result = txn.install(plan, consent=True)
        self.assertEqual(result["status"], "FAILED_ROLLED_BACK")
        self.assertEqual((self.home / "AGENTS.md").read_bytes(), original)
        for name in quick_install.SKILLS:
            self.assertFalse((self.skills / name).exists(), name)
        self.assertFalse((self.skills / txn.skill_installer.STATE / "state.json").exists())

    def test_checkpoint_interruption_recovery(self):
        def interrupt(event):
            if event == "skill_installed:chef-orchestrator":
                raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            txn.install(self.preview(), consent=True, progress=interrupt)
        journals = txn.pending(self.home)
        self.assertEqual(len(journals), 1)
        with self.assertRaises(txn.TransactionError):
            txn.recover(journals[0])
        result = txn.recover(journals[0], consent=True)
        self.assertEqual(result["status"], "RECOVERED_ROLLED_BACK")
        self.assertFalse((self.home / "AGENTS.md").exists())
        self.assertFalse((self.skills / "chef-orchestrator").exists())
        self.assertEqual(txn.pending(self.home), [])

    def test_recovery_refuses_external_changes(self):
        def interrupt(event):
            if event == "rules_installed":
                raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            txn.install(self.preview(), consent=True, progress=interrupt)
        path = self.home / "AGENTS.md"
        path.write_bytes(b"external edit")
        journal, = txn.pending(self.home)
        result = txn.recover(journal, consent=True)
        self.assertEqual(result["status"], "BLOCKED_ROLLBACK_REQUIRED")
        self.assertEqual(path.read_bytes(), b"external edit")
        self.assertEqual(txn.pending(self.home), [journal])

    def test_recovers_after_two_abrupt_subprocess_exits(self):
        self.home.mkdir()
        private_rules = self.home / "AGENTS.md"
        prior = b"personal rules\r\n"
        private_rules.write_bytes(prior)
        setup = """
import os, sys
from tools import install_transaction as txn
def interrupt(event):
    if event == "skill_installed:chef-orchestrator":
        os._exit(73)
txn.install(txn.preview(*sys.argv[1:]), consent=True, progress=interrupt)
"""
        install = subprocess.run([sys.executable, "-B", "-c", setup,
                                  str(REPO), str(self.home), str(self.skills)],
                                 cwd=REPO, timeout=30, check=False)
        self.assertEqual(install.returncode, 73)
        journal, = txn.pending(self.home)
        restore = """
import os, sys
from tools import install_transaction as txn
save = txn._save
def interrupt(path, value):
    if path.name == "restore.json" and value["next"] == 2:
        os._exit(74)
    save(path, value)
txn._save = interrupt
txn.recover(sys.argv[1], consent=True)
"""
        recovery = subprocess.run([sys.executable, "-B", "-c", restore, journal],
                                  cwd=REPO, timeout=30, check=False)
        self.assertEqual(recovery.returncode, 74)
        progress = Path(journal).with_name("restore.json")
        self.assertEqual(json.loads(progress.read_text(encoding="utf-8")), {"next": 1})
        installed_rules = private_rules.read_bytes()
        private_rules.write_bytes(installed_rules + b"\nexternal edit")
        self.assertEqual(txn.recover(journal, consent=True)["status"], "BLOCKED_ROLLBACK_REQUIRED")
        self.assertTrue(private_rules.read_bytes().endswith(b"external edit"))
        private_rules.write_bytes(installed_rules)
        self.assertEqual(txn.recover(journal, consent=True)["status"], "RECOVERED_ROLLED_BACK")
        self.assertEqual(private_rules.read_bytes(), prior)
        self.assertFalse((self.skills / "chef-orchestrator").exists())
        self.assertEqual(txn.pending(self.home), [])

    def test_reaps_private_staging_after_legacy_rollback_process_exits(self):
        self.home.mkdir()
        private_rules = self.home / "AGENTS.md"
        prior = b"private backup\r\n"
        private_rules.write_bytes(prior)
        release = {"version": "2.0.0", "source_commit": "a"*40, "sha256": "b"*64}
        journal = Path(txn.install(self.preview(), consent=True, release=release)["journal"])
        record = json.loads(journal.read_text(encoding="utf-8"))
        del record["release_verified"]
        txn._save(journal, record)
        restore = """
import os, sys
from pathlib import Path
from tools import install_transaction as txn
replace = os.replace
def interrupt(source, destination):
    if Path(source).name.startswith(".aka-chef-restore-"):
        os._exit(75)
    replace(source, destination)
os.replace = interrupt
txn.rollback(sys.argv[1], consent=True)
"""
        recovery = subprocess.run([sys.executable, "-B", "-c", restore, str(journal)],
                                  cwd=REPO, timeout=30, check=False)
        self.assertEqual(recovery.returncode, 75)
        stage, = self.home.glob(".aka-chef-restore-*")
        self.assertEqual(stage.read_bytes(), prior)
        self.assertEqual(txn.release_history(self.home, self.skills), [release])
        self.assertEqual(txn.recover(journal, consent=True)["status"], "RECOVERED_ROLLED_BACK")
        self.assertEqual(private_rules.read_bytes(), prior)
        self.assertFalse(stage.exists())
        self.assertEqual(txn.release_history(self.home, self.skills), [release])

    def test_lock_blocks_second_installer_and_releases_on_exception(self):
        plan = self.preview()
        with self.assertRaises(RuntimeError):
            with txn.installation_lock(self.home):
                with self.assertRaises(txn.InstallerBusy):
                    txn.install(plan, consent=True)
                raise RuntimeError("injected")
        with txn.installation_lock(self.home):
            self.assertEqual(txn.pending(self.home), [])

    def test_recover_pending_requires_matching_roots(self):
        def interrupt(event):
            if event == "rules_installed":
                raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            txn.install(self.preview(), consent=True, progress=interrupt)
        with self.assertRaises(txn.TransactionError):
            txn.recover_pending(self.home, self.skills)
        result = txn.recover_pending(self.home, self.root / "other", consent=True)
        self.assertEqual(result["status"], "BLOCKED_RECOVERY_ROOT_MISMATCH")
        result = txn.recover_pending(self.home, self.skills, consent=True)
        self.assertEqual(result["status"], "RECOVERED_ROLLED_BACK")
        self.assertEqual(txn.pending(self.home), [])
        self.assertFalse((self.home / "AGENTS.md").exists())

    def test_pending_blocks_new_transaction(self):
        def interrupt(event):
            if event == "rules_installed":
                raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            txn.install(self.preview(), consent=True, progress=interrupt)
        with self.assertRaises(txn.TransactionError):
            txn.install(self.preview(), consent=True)
        self.assertEqual(len(txn.pending(self.home)), 1)

    def test_uninstall_cannot_invalidate_a_pending_installation(self):
        first = txn.install(self.preview(), consent=True)
        def interrupt(event):
            if event == "rules_installed":
                raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):
            txn.install(self.preview(), consent=True, progress=interrupt)
        with self.assertRaisesRegex(txn.TransactionError, "pending installation"):
            txn.rollback_preview(first["journal"])
        with self.assertRaisesRegex(txn.TransactionError, "pending installation"):
            txn.rollback(first["journal"], consent=True)
        self.assertEqual(txn.recover_pending(self.home, self.skills, consent=True)["status"], "RECOVERED_ROLLED_BACK")
        self.assertEqual(txn.rollback(first["journal"], consent=True)["status"], "ROLLED_BACK")

    def test_release_history_rejects_downgrade_and_reused_version(self):
        first = {"version": "1.10.0", "source_commit": "a"*40, "sha256": "b"*64}
        result = txn.install(self.preview(), consent=True, release=first)
        self.assertEqual(result["status"], "FILES_VERIFIED")
        self.assertEqual(txn.release_history(self.home, self.skills), [first])
        self.assertEqual(txn.check_release(self.home, self.skills, first), first)
        for candidate in ({**first, "version": "1.9.0"},
                          {**first, "source_commit": "c"*40}):
            with self.assertRaises(txn.TransactionError):
                txn.install(self.preview(), consent=True, release=candidate)
        higher = {**first, "version": "1.11.0"}
        self.assertEqual(txn.check_release(self.home, self.skills, higher), higher)
        self.assertEqual(txn.release_history(self.home, self.skills), [first])
        txn.rollback(result["journal"], consent=True)
        with self.assertRaises(txn.TransactionError):
            txn.check_release(self.home, self.skills, {**first, "version": "1.9.0"})

    def test_failed_release_does_not_advance_history(self):
        release = {"version": "2.0.0", "source_commit": "a"*40, "sha256": "b"*64}
        with patch.object(txn.codex_subagents, "install", side_effect=OSError("injected")):
            result = txn.install(self.preview(), consent=True, release=release)
        self.assertEqual(result["status"], "FAILED_ROLLED_BACK")
        self.assertEqual(txn.release_history(self.home, self.skills), [])


if __name__ == "__main__":
    unittest.main()
