"""Terminate a real transaction between a skill write and its checkpoint."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from tools import install_transaction as txn

REPO = Path(__file__).resolve().parents[1]
NAME = "interview-me"
DRIVER = """
import os, sys, time
from pathlib import Path
from tools import install_transaction as txn
source, home, skills, marker, window = sys.argv[1:]

def park():
    path = Path(marker)
    stage = path.with_suffix(".tmp")
    stage.write_text("ready", encoding="ascii")
    os.replace(stage, path)
    while True:
        time.sleep(1)

install = txn.skill_installer.install
def interrupted(*args, **kwargs):
    result = install(*args, **kwargs)
    if window == "complete" and result["applied"]:
        park()
    return result

replace = os.replace
def interrupted_replace(src, dest):
    replace(src, dest)
    dest = Path(dest)
    if window == "rules-published" and dest == Path(home) / "AGENTS.md":
        park()
    if window == "rules-backed-up" and dest.parent.name == ".aka-chef-backups" and dest.name.startswith("AGENTS-"):
        park()
    if window == "role-backed-up" and dest.parent.name == txn.codex_subagents.STATE and dest.name.startswith("research-"):
        park()
    if window == "role-published" and dest == Path(home) / "agents" / "research.toml":
        park()
    if window == "role-state" and dest == Path(home) / txn.codex_subagents.STATE / "state.json":
        park()
    if window == "backup" and dest.parent.name == "backups" and dest.name.startswith("interview-me-"):
        park()
    if window == "publish" and dest == Path(skills) / "interview-me":
        park()
    if window == "state" and dest == Path(skills) / txn.skill_installer.STATE / "state.json":
        park()

txn.skill_installer.install = interrupted
os.replace = interrupted_replace
save = txn._save
def interrupted_save(path, record):
    save(path, record)
    if window == "prepared" and "skill_intent" in record:
        park()
    if window == "rules-prepared" and "file_intent" in record:
        moves = record["file_intent"]["moves"]
        if any(dest == "home/AGENTS.md" for _, dest in moves):
            park()
    if window == "role-prepared" and "file_intent" in record:
        moves = record["file_intent"]["moves"]
        if any(dest.startswith("home/agents/") and dest.endswith(".toml") for _, dest in moves):
            park()
txn._save = interrupted_save
txn.install(txn.preview(source, home, skills, names=("interview-me",)), consent=True)
"""
RECOVERY_DRIVER = """
import os, sys, time
from pathlib import Path
from tools import install_transaction as txn
journal, marker = sys.argv[1:]
save = txn._save
def interrupted_save(path, record):
    if path.name == "restore.json" and record["next"] == 2:
        ready = Path(marker)
        stage = ready.with_suffix(".tmp")
        stage.write_text("ready", encoding="ascii")
        os.replace(stage, ready)
        while True:
            time.sleep(1)
    save(path, record)
txn._save = interrupted_save
txn.recover(journal, consent=True)
"""


class SkillCrashTests(unittest.TestCase):
    def fixture(self, root, *, upgrade=True):
        source = root / "candidate"
        (source / "templates").mkdir(parents=True)
        (source / "templates" / "AGENTS.global.md").write_text("test policy\n", encoding="utf-8")
        (source / "agents").mkdir()
        for role in txn.codex_subagents.ROLE_NAMES:
            (source / "agents" / (role + ".toml")).write_text(
                f'name = "aka_{role}"\ndescription = "test"\ndeveloper_instructions = "test"\n',
                encoding="utf-8",
            )
        old = root / "v1" / NAME
        new = source / "skills" / NAME
        for directory, version in ((old, "old"), (new, "new")):
            directory.mkdir(parents=True)
            (directory / "SKILL.md").write_text(
                f"---\nname: {NAME}\ndescription: test\n---\n{version}\n", encoding="utf-8"
            )
        home = root / "home"
        skills = root / "skills"
        home.mkdir()
        (home / "AGENTS.md").write_bytes(b"personal policy\r\n")
        (home / "unrelated.txt").write_bytes(b"preserve\r\n")
        if upgrade:
            txn.skill_installer.install(old, "directory", skills, apply=True)
        roots = {**txn._roots(home, skills), "names": (NAME,)}
        return source, home, skills, roots

    def kill_child(self, source, home, skills, marker, window):
        self.kill_at_marker(DRIVER, marker, source, home, skills, marker, window)

    def kill_at_marker(self, script, marker, *params):
        args = [sys.executable, "-B", "-c", script, *map(str, params)]
        with subprocess.Popen(args, cwd=REPO, stdin=subprocess.DEVNULL) as child:
            try:
                limit = time.monotonic() + 20
                while not marker.is_file():
                    self.assertIsNone(child.poll(), "child exited before the crash window")
                    self.assertLess(time.monotonic(), limit, "crash window was not reached")
                    time.sleep(.02)
                self.assertEqual(marker.read_text(encoding="ascii"), "ready")
                self.assertIsNone(child.poll())
                child.kill()
                self.assertNotEqual(child.wait(timeout=10), 0)
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait(timeout=10)

    def test_hard_kill_restores_known_skill_mutations(self):
        for window in ("prepared", "complete", "backup", "publish", "state"):
            with self.subTest(window=window), tempfile.TemporaryDirectory() as folder:
                source, home, skills, roots = self.fixture(Path(folder).resolve())
                before = txn._snapshot(roots)
                self.kill_child(source, home, skills, home.parent / "marker", window)
                journal, = txn.pending(home)
                persisted = json.loads(Path(journal).read_text(encoding="utf-8"))
                self.assertNotEqual(txn._snapshot(roots), persisted["after"])
                recovery = txn.recover_pending(home, skills, consent=True)
                self.assertEqual(recovery["status"], "RECOVERED_ROLLED_BACK")
                self.assertEqual(txn._snapshot(roots), before)
                self.assertEqual((home / "unrelated.txt").read_bytes(), b"preserve\r\n")
                self.assertEqual(txn.pending(home), [])

    def test_hard_kill_during_first_install_leaves_no_managed_files(self):
        with tempfile.TemporaryDirectory() as folder:
            source, home, skills, roots = self.fixture(Path(folder).resolve(), upgrade=False)
            before = txn._snapshot(roots)
            self.kill_child(source, home, skills, home.parent / "marker", "publish")
            self.assertTrue((skills / NAME / "SKILL.md").is_file())
            result = txn.recover_pending(home, skills, consent=True)
            self.assertEqual(result["status"], "RECOVERED_ROLLED_BACK")
            self.assertEqual(txn._snapshot(roots), before)

    def test_hard_kill_recovers_rules_and_roles(self):
        for window in ("rules-backed-up", "rules-published", "role-backed-up", "role-published", "role-state"):
            with self.subTest(window=window), tempfile.TemporaryDirectory() as folder:
                source, home, skills, roots = self.fixture(Path(folder).resolve())
                legacy = home.parent / "legacy-roles"
                legacy.mkdir()
                (legacy / "research.toml").write_text(
                    'name = "aka_research"\ndescription = "old"\ndeveloper_instructions = "test"\n',
                    encoding="utf-8",
                )
                txn.codex_subagents.install("research", home, legacy, apply=True)
                before = txn._snapshot(roots)
                self.kill_child(source, home, skills, home.parent / "marker", window)
                journal, = txn.pending(home)
                persisted = json.loads(Path(journal).read_text(encoding="utf-8"))
                self.assertNotEqual(txn._snapshot(roots), persisted["after"])
                result = txn.recover_pending(home, skills, consent=True)
                self.assertEqual(result["status"], "RECOVERED_ROLLED_BACK")
                self.assertEqual(txn._snapshot(roots), before)
                self.assertEqual(txn.pending(home), [])

    def test_hard_kill_first_install_rules_rolls_back(self):
        # No pre-existing AGENTS.md: the rules step has no backup move, only
        # staged -> target. A kill after publication must still roll back to
        # an empty managed state, not leave the new rules behind.
        with tempfile.TemporaryDirectory() as folder:
            source, home, skills, roots = self.fixture(Path(folder).resolve())
            (home / "AGENTS.md").unlink()
            before = txn._snapshot(roots)
            self.kill_child(source, home, skills, home.parent / "marker", "rules-published")
            journal, = txn.pending(home)
            persisted = json.loads(Path(journal).read_text(encoding="utf-8"))
            self.assertNotEqual(txn._snapshot(roots), persisted["after"])
            result = txn.recover_pending(home, skills, consent=True)
            self.assertEqual(result["status"], "RECOVERED_ROLLED_BACK")
            self.assertEqual(txn._snapshot(roots), before)
            self.assertFalse((home / "AGENTS.md").exists())
            self.assertEqual(txn.pending(home), [])

    def test_hard_kill_first_install_role_rolls_back(self):
        # No pre-existing role: the role step has no backup move, only
        # staged role -> target and staged state -> state.json.
        for window in ("role-published", "role-state"):
            with self.subTest(window=window), tempfile.TemporaryDirectory() as folder:
                source, home, skills, roots = self.fixture(Path(folder).resolve())
                before = txn._snapshot(roots)
                self.kill_child(source, home, skills, home.parent / "marker", window)
                journal, = txn.pending(home)
                persisted = json.loads(Path(journal).read_text(encoding="utf-8"))
                self.assertNotEqual(txn._snapshot(roots), persisted["after"])
                result = txn.recover_pending(home, skills, consent=True)
                self.assertEqual(result["status"], "RECOVERED_ROLLED_BACK")
                self.assertEqual(txn._snapshot(roots), before)
                self.assertFalse((home / "agents" / "research.toml").exists())
                self.assertEqual(txn.pending(home), [])

    def test_hard_kill_after_file_intent_journal_rolls_back(self):
        # Kill after the file intent is journaled but before any move: the
        # staged files exist, nothing published yet. Recovery must reconcile
        # the journal and roll back to the pre-install snapshot.
        for window in ("rules-prepared", "role-prepared"):
            with self.subTest(window=window), tempfile.TemporaryDirectory() as folder:
                source, home, skills, roots = self.fixture(Path(folder).resolve())
                legacy = home.parent / "legacy-roles"
                legacy.mkdir()
                (legacy / "research.toml").write_text(
                    'name = "aka_research"\ndescription = "old"\ndeveloper_instructions = "test"\n',
                    encoding="utf-8",
                )
                txn.codex_subagents.install("research", home, legacy, apply=True)
                before = txn._snapshot(roots)
                self.kill_child(source, home, skills, home.parent / "marker", window)
                journal, = txn.pending(home)
                persisted = json.loads(Path(journal).read_text(encoding="utf-8"))
                self.assertIn("file_intent", persisted)
                result = txn.recover_pending(home, skills, consent=True)
                self.assertEqual(result["status"], "RECOVERED_ROLLED_BACK")
                self.assertEqual(txn._snapshot(roots), before)
                self.assertEqual(txn.pending(home), [])

    def test_concurrent_rules_edit_during_publish_is_not_overwritten(self):
        # External edit to AGENTS.md between the rules backup move and the
        # publish move: the checkpoint validator must refuse, the install
        # must fail closed, and the external bytes must survive untouched.
        with tempfile.TemporaryDirectory() as folder:
            source, home, skills, _ = self.fixture(Path(folder).resolve())
            rules = home / "AGENTS.md"
            external = b"external rules edit\r\n"
            backups = home / ".aka-chef-backups"
            replace = os.replace

            def edit_rules(src, dest):
                replace(src, dest)
                if Path(dest).parent == backups and Path(dest).name.startswith("AGENTS-"):
                    rules.write_bytes(external)

            plan = txn.preview(source, home, skills, names=(NAME,))
            with patch.object(os, "replace", side_effect=edit_rules):
                result = txn.install(plan, consent=True)
            self.assertEqual(result["status"], "BLOCKED_ROLLBACK_REQUIRED")
            self.assertEqual(rules.read_bytes(), external)

    def test_concurrent_role_edit_during_publish_is_not_overwritten(self):
        # External edit to the role file between the role backup move and
        # the publish move: same fail-closed behaviour as for rules.
        with tempfile.TemporaryDirectory() as folder:
            source, home, skills, _ = self.fixture(Path(folder).resolve())
            legacy = home.parent / "legacy-roles"
            legacy.mkdir()
            (legacy / "research.toml").write_text(
                'name = "aka_research"\ndescription = "old"\ndeveloper_instructions = "test"\n',
                encoding="utf-8",
            )
            txn.codex_subagents.install("research", home, legacy, apply=True)
            role = home / "agents" / "research.toml"
            external = b"external role update\n"
            replace = os.replace

            def edit_role(src, dest):
                replace(src, dest)
                if Path(src) == role:
                    role.write_bytes(external)

            plan = txn.preview(source, home, skills, names=(NAME,))
            with patch.object(os, "replace", side_effect=edit_role):
                result = txn.install(plan, consent=True)
            self.assertEqual(result["status"], "BLOCKED_ROLLBACK_REQUIRED")
            self.assertEqual(role.read_bytes(), external)

    def test_concurrent_role_state_edit_during_publish_is_not_overwritten(self):
        # External edit to the role state file between the role publish move
        # and the state move: the install must fail closed and the external
        # state bytes must survive.
        with tempfile.TemporaryDirectory() as folder:
            source, home, skills, _ = self.fixture(Path(folder).resolve())
            legacy = home.parent / "legacy-roles"
            legacy.mkdir()
            (legacy / "research.toml").write_text(
                'name = "aka_research"\ndescription = "old"\ndeveloper_instructions = "test"\n',
                encoding="utf-8",
            )
            txn.codex_subagents.install("research", home, legacy, apply=True)
            role = home / "agents" / "research.toml"
            state = home / txn.codex_subagents.STATE / "state.json"
            external = b'{"version": 1, "installed": {}, "external": true}\n'
            replace = os.replace

            def edit_state(src, dest):
                replace(src, dest)
                if Path(dest) == role:
                    state.write_bytes(external)

            plan = txn.preview(source, home, skills, names=(NAME,))
            with patch.object(os, "replace", side_effect=edit_state):
                result = txn.install(plan, consent=True)
            self.assertEqual(result["status"], "BLOCKED_ROLLBACK_REQUIRED")
            self.assertEqual(state.read_bytes(), external)

    def test_interrupted_role_leaves_external_edit_untouched(self):
        with tempfile.TemporaryDirectory() as folder:
            source, home, skills, roots = self.fixture(Path(folder).resolve())
            self.kill_child(source, home, skills, home.parent / "marker", "role-published")
            role = home / "agents" / "research.toml"
            role.write_bytes(b"external role update\n")
            changed = txn._snapshot(roots)
            result = txn.recover_pending(home, skills, consent=True)
            self.assertEqual(result["status"], "BLOCKED_ROLLBACK_REQUIRED")
            self.assertEqual(txn._snapshot(roots), changed)

    def test_rules_and_role_replace_from_their_destination_parents(self):
        with tempfile.TemporaryDirectory() as folder:
            source, home, skills, _ = self.fixture(Path(folder).resolve())
            expected = {home / "AGENTS.md", home / "agents" / "research.toml"}
            observed = set()
            replace = os.replace

            def check_stage(src, dest):
                destination = Path(dest)
                if destination in expected:
                    staged = Path(src)
                    self.assertEqual(staged.parent, destination.parent)
                    if os.name != "nt":
                        self.assertEqual(staged.stat().st_mode & 0o777, 0o600)
                    observed.add(destination)
                replace(src, dest)

            plan = txn.preview(source, home, skills, names=(NAME,))
            with patch.object(os, "replace", side_effect=check_stage):
                result = txn.install(plan, consent=True)
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(observed, expected)
    def test_second_hard_kill_during_rollback_resumes_safely(self):
        with tempfile.TemporaryDirectory() as folder:
            source, home, skills, roots = self.fixture(Path(folder).resolve())
            before = txn._snapshot(roots)
            self.kill_child(source, home, skills, home.parent / "marker", "publish")
            journal, = txn.pending(home)
            marker = home.parent / "recovery-marker"
            self.kill_at_marker(RECOVERY_DRIVER, marker, journal, marker)
            progress = Path(journal).with_name("restore.json")
            self.assertEqual(json.loads(progress.read_text(encoding="utf8")), {"next": 1})
            result = txn.recover_pending(home, skills, consent=True)
            self.assertEqual(result["status"], "RECOVERED_ROLLED_BACK")
            self.assertEqual(txn._snapshot(roots), before)
            self.assertEqual(txn.pending(home), [])

    def test_concurrent_edit_keeps_recovery_blocked(self):
        with tempfile.TemporaryDirectory() as folder:
            source, home, skills, roots = self.fixture(Path(folder).resolve())
            self.kill_child(source, home, skills, home.parent / "marker", "complete")
            rules = home / "AGENTS.md"
            rules.write_bytes(b"external edit\r\n")
            interrupted = txn._snapshot(roots)
            result = txn.recover_pending(home, skills, consent=True)
            self.assertEqual(result["status"], "BLOCKED_ROLLBACK_REQUIRED")
            self.assertEqual(txn._snapshot(roots), interrupted)
            self.assertEqual(rules.read_bytes(), b"external edit\r\n")

    def test_shared_state_edit_after_skill_publish_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as folder:
            source, home, skills, _ = self.fixture(Path(folder).resolve())
            state = skills / txn.skill_installer.STATE / "state.json"
            target = skills / NAME
            external = b'{"version": 1, "installed": {}, "external": true}\n'
            replace = os.replace

            def change_state(src, dest):
                replace(src, dest)
                if Path(dest) == target:
                    state.write_bytes(external)

            plan = txn.preview(source, home, skills, names=(NAME,))
            with patch.object(os, "replace", side_effect=change_state):
                result = txn.install(plan, consent=True)
            self.assertEqual(result["status"], "BLOCKED_ROLLBACK_REQUIRED")
            self.assertEqual(state.read_bytes(), external)

    def test_external_target_between_backup_and_publish_is_not_deleted(self):
        with tempfile.TemporaryDirectory() as folder:
            source, home, skills, _ = self.fixture(Path(folder).resolve())
            target = skills / NAME
            external = target / "user-file.txt"
            backup_dir = skills / txn.skill_installer.STATE / "backups"
            replace = os.replace

            def create_target(src, dest):
                replace(src, dest)
                if Path(src) == target and Path(dest).parent == backup_dir:
                    target.mkdir()
                    external.write_bytes(b"external file")

            plan = txn.preview(source, home, skills, names=(NAME,))
            with patch.object(os, "replace", side_effect=create_target):
                result = txn.install(plan, consent=True)
            self.assertEqual(result["status"], "BLOCKED_ROLLBACK_REQUIRED")
            self.assertEqual(external.read_bytes(), b"external file")

    def test_unknown_staging_file_is_preserved_if_preparation_refuses(self):
        with tempfile.TemporaryDirectory() as folder:
            source, home, skills, _ = self.fixture(Path(folder).resolve())
            original = (skills / NAME / "SKILL.md").read_bytes()
            copytree = shutil.copytree
            injected = []

            def add_unknown_file(src, dst, *args, **kwargs):
                result = copytree(src, dst, *args, **kwargs)
                if Path(src) == source / "skills" / NAME:
                    external = Path(dst).parent / "external.txt"
                    external.write_bytes(b"external staging file")
                    injected.append(external)
                return result

            plan = txn.preview(source, home, skills, names=(NAME,))
            with patch.object(shutil, "copytree", side_effect=add_unknown_file):
                result = txn.install(plan, consent=True)
            self.assertEqual(result["status"], "BLOCKED_ROLLBACK_REQUIRED")
            external, = injected
            self.assertEqual(external.read_bytes(), b"external staging file")
            self.assertEqual((skills / NAME / "SKILL.md").read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
