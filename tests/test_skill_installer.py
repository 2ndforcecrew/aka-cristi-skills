import tempfile
import unittest
from pathlib import Path

from tools.skill_installer import InstallError, inspect, install, verify, remove, rollback, main


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name).resolve()
        self.src=self.base/"sources"/"sample-skill"
        self.src.mkdir(parents=True)
        self.out=self.base/"installed"
        self.write_skill("Procedure one")

    def write_skill(self,text):
        (self.src/"SKILL.md").write_text(
            "---\nname: sample-skill\ndescription: Sample safe skill\n---\n\n# Sample\n"+text+"\n",
            encoding="utf-8")

    def test_preview_no_write(self):
        result=inspect(self.src,root=self.out)
        self.assertEqual(result["action"],"install")
        self.assertFalse(self.out.exists())

    def test_install_explicit_apply_and_integrity(self):
        result=install(self.src,root=self.out,apply=False)
        self.assertFalse(result["applied"])
        self.assertFalse(self.out.exists())
        result=install(self.src,root=self.out,apply=True)
        self.assertTrue(result["applied"])
        self.assertEqual(verify("sample-skill",root=self.out)["integrity"],"PASS")
        self.assertEqual(verify("sample-skill",root=self.out)["activation"],"NOT_RUN")
        self.assertEqual(inspect(self.src,root=self.out)["action"],"already_installed")

    def test_upgrade_and_rollback(self):
        install(self.src,root=self.out,apply=True)
        original=(self.out/"sample-skill"/"SKILL.md").read_text()
        self.write_skill("Procedure two")
        self.assertEqual(inspect(self.src,root=self.out)["action"],"upgrade")
        upgraded=install(self.src,root=self.out,apply=True)
        self.assertIsNotNone(upgraded["backup"])
        self.assertNotEqual(original,(self.out/"sample-skill"/"SKILL.md").read_text())
        self.assertFalse(rollback("sample-skill",root=self.out)["applied"])
        rb=rollback("sample-skill",root=self.out,apply=True)
        self.assertTrue(rb["applied"])
        self.assertEqual(original,(self.out/"sample-skill"/"SKILL.md").read_text())

    def test_uninstall_keeps_archive(self):
        install(self.src,root=self.out,apply=True)
        self.assertTrue((self.out/"sample-skill").exists())
        self.assertFalse(remove("sample-skill",root=self.out)["applied"])
        result=remove("sample-skill",root=self.out,apply=True)
        self.assertTrue(result["applied"])
        self.assertFalse((self.out/"sample-skill").exists())
        self.assertTrue(Path(result["archive"]).is_dir())

    def test_adopt_matching_content_no_state(self):
        # Manually copied skill, byte-identical, no state record: adopt
        # writes the state record only; the skill files are untouched.
        import shutil
        from tools.skill_installer import adopt, load_state, package

        shutil.copytree(self.src, self.out / "sample-skill")
        before = package(self.out / "sample-skill")["sha256"]
        result = adopt(self.src, root=self.out)
        self.assertTrue(result["adopted"])
        self.assertEqual(result["action"], "adopted")
        self.assertEqual(package(self.out / "sample-skill")["sha256"], before)
        self.assertEqual(
            load_state(self.out)["installed"]["sample-skill"]["sha256"], before
        )
        self.assertEqual(inspect(self.src, root=self.out)["action"],
                         "already_installed")

    def test_adopt_mismatched_content_refused(self):
        import shutil
        from tools.skill_installer import adopt, load_state

        shutil.copytree(self.src, self.out / "sample-skill")
        (self.out / "sample-skill" / "SKILL.md").write_text(
            "---\nname: sample-skill\ndescription: Sample safe skill\n---\n\n# Edited\n",
            encoding="utf-8")
        result = adopt(self.src, root=self.out)
        self.assertFalse(result["adopted"])
        self.assertEqual(result["action"], "conflict_unmanaged")
        self.assertEqual(load_state(self.out)["installed"], {})

    def test_adopt_with_state_is_noop(self):
        from tools.skill_installer import adopt

        install(self.src, root=self.out, apply=True)
        result = adopt(self.src, root=self.out)
        self.assertFalse(result["adopted"])
        self.assertEqual(result["action"], "already_installed")

    def test_unmanaged_skill_never_overwritten(self):
        target=self.out/"sample-skill"
        target.mkdir(parents=True)
        (target/"SKILL.md").write_text("user owned",encoding="utf-8")
        self.assertEqual(inspect(self.src,root=self.out)["action"],"conflict_unmanaged")
        with self.assertRaises(InstallError):
            install(self.src,root=self.out,apply=True)
        self.assertEqual((target/"SKILL.md").read_text(),"user owned")

    def test_external_edit_blocks_removal(self):
        install(self.src,root=self.out,apply=True)
        (self.out/"sample-skill"/"SKILL.md").write_text("external edit")
        with self.assertRaises(InstallError):
            remove("sample-skill",root=self.out,apply=True)

    def test_missing_files_uninstall_clears_state_then_reinstalls(self):
        # Release acceptance (2026-12-02): files deleted after install
        # report conflict_missing, and the old code then refused every
        # recovery path — install, uninstall and rollback all failed —
        # leaving hand-edited state.json as the only way out. Uninstall
        # of an already-missing skill now clears its state entry, so a
        # fresh install works again.
        import shutil
        install(self.src, root=self.out, apply=True)
        shutil.rmtree(self.out / "sample-skill")
        self.assertEqual(inspect(self.src, root=self.out)["action"],
                         "conflict_missing")
        result = remove("sample-skill", root=self.out, apply=True)
        self.assertTrue(result["applied"])
        self.assertIsNone(result["archive"])
        self.assertEqual(inspect(self.src, root=self.out)["action"],
                         "install")
        result = install(self.src, root=self.out, apply=True)
        self.assertTrue(result["applied"])
        self.assertEqual(verify("sample-skill", root=self.out)["integrity"],
                         "PASS")

    def test_missing_files_rollback_restores_backup_directly(self):
        # Same missing-files recovery via rollback: with no installed
        # directory to swap out, the recorded backup is restored
        # directly instead of failing on the swap.
        import shutil
        install(self.src, root=self.out, apply=True)
        self.write_skill("Procedure two")
        install(self.src, root=self.out, apply=True)
        shutil.rmtree(self.out / "sample-skill")
        result = rollback("sample-skill", root=self.out, apply=True)
        self.assertTrue(result["applied"])
        self.assertEqual(
            (self.out / "sample-skill" / "SKILL.md").read_text(),
            "---\nname: sample-skill\ndescription: Sample safe skill\n---\n\n# Sample\nProcedure one\n")
        self.assertEqual(verify("sample-skill", root=self.out)["integrity"],
                         "PASS")

    def test_broken_partial_install_uninstall_archives_remains(self):
        # Partial deletion is the other shape of the same recovery gap:
        # SKILL.md deleted, the rest of the directory still present.
        # The old code refused (package() could not read the directory);
        # uninstall now archives the remains and clears state.
        install(self.src, root=self.out, apply=True)
        (self.out / "sample-skill" / "SKILL.md").unlink()
        self.assertEqual(inspect(self.src, root=self.out)["action"],
                         "conflict_missing")
        result = remove("sample-skill", root=self.out, apply=True)
        self.assertTrue(result["applied"])
        self.assertIsNotNone(result["archive"])
        self.assertFalse((self.out / "sample-skill").exists())
        self.assertEqual(inspect(self.src, root=self.out)["action"],
                         "install")

    def test_symlinks_in_source_rejected(self):
        other=self.base/"outside.txt"
        other.write_text("private")
        try:
            (self.src/"shortcut").symlink_to(other)
        except OSError as exc:
            if getattr(exc, "winerror", None) == 1314:
                self.skipTest("Windows symlink privilege unavailable (WinError 1314)")
            raise
        with self.assertRaises(InstallError):
            inspect(self.src,root=self.out)

    def test_invalid_metadata_rejected(self):
        (self.src/"SKILL.md").write_text("---\nname: unexpected\n"
                                        "description: okay\n---\n")
        with self.assertRaises(InstallError):
            inspect(self.src,root=self.out)

    def test_no_mutation_on_cli_preview(self):
        self.assertEqual(main(["preview",str(self.src),"--target","directory",
                               "--root",str(self.out)]),0)
        self.assertFalse(self.out.exists())

    def test_reject_unavailable_adapter(self):
        with self.assertRaises(InstallError):
            inspect(self.src,"hermes",self.out)


class PublishedSkillSmokeTests(unittest.TestCase):
    def test_all_three_public_skills_install_and_verify(self):
        published = Path(__file__).resolve().parents[1] / "skills"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve() / "installed"
            for name in ("verified-change-loop", "feature-journey-map",
                         "skill-evaluation-gate"):
                source = published / name
                plan = inspect(source, root=root)
                self.assertEqual(plan["action"], "install")
                self.assertFalse((root / name).exists())
                installed = install(source, root=root, apply=True)
                self.assertTrue(installed["applied"])
                result = verify(name, root=root)
                self.assertEqual(result["integrity"], "PASS")
                self.assertEqual(result["activation"], "NOT_RUN")
            for name in ("verified-change-loop", "feature-journey-map",
                         "skill-evaluation-gate"):
                self.assertTrue(remove(name, root=root, apply=True)["applied"])
                self.assertFalse((root / name).exists())


if __name__=="__main__":
    unittest.main()
