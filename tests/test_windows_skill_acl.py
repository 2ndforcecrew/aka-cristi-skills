"""Offline ACL workflow tests. No Codex, PowerShell or real ACL changes."""
import json
import os
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import quick_install, skill_installer, windows_skill_acl


def _sddl_aces(sddl):
    return set(re.findall(r"\(([^()]*)\)", sddl or ""))


def _normalize_sddl(sddl):
    # Mirror of Normalize-Sddl in tools/windows_skill_acl.py: Windows
    # rewrites a descriptor when it is written back (AI control flag
    # appears; inherited ACEs are materialized as explicit copies), so
    # exact SDDL string equality fails on semantically identical
    # descriptors (run 46782733477). Compare the ACE set instead.
    if not sddl or not sddl.startswith("D:"):
        return sddl
    out = set()
    for ace in _sddl_aces(sddl):
        parts = ace.split(";")
        if len(parts) != 6:
            return sddl
        parts[1] = parts[1].replace("ID", "")
        out.add(";".join(parts))
    if not out:
        return "D:"
    return "D:(" + ")(".join(sorted(out)) + ")"


def _explicit_aces(sddl):
    # ACEs without the inherited (ID) marker: the explicit DACL content.
    return {ace for ace in _sddl_aces(sddl)
            if len(ace.split(";")) == 6 and "ID" not in ace.split(";")[1]}


def _normalized_plan(plan):
    return {"sid": plan["sid"],
            "rows": [{**row, "before": _normalize_sddl(row["before"]),
                      "after": _normalize_sddl(row["after"])}
                     for row in plan["rows"]]}


class SddlNormalizationTests(unittest.TestCase):
    # Regression tests for the run 46782733477 failure: exact SDDL
    # string equality failed on descriptors that are semantically
    # identical, because Windows adds the AI control flag and
    # materializes inherited ACEs as explicit copies when a DACL is
    # written back. Normalization must equate those pairs and must
    # NOT equate a descriptor where the grant never landed.
    def test_ai_flag_and_materialized_copies_normalize_equal(self):
        expected = ("D:(A;;0x1200a9;;;SID_1)(A;OICIID;FA;;;SY)"
                    "(A;OICIID;FA;;;BA)(A;OICIID;FA;;;LA)")
        actual = ("D:AI(A;;0x1200a9;;;SID_1)(A;OICIID;FA;;;SY)"
                  "(A;OICIID;FA;;;BA)(A;OICIID;FA;;;LA)")
        self.assertEqual(_normalize_sddl(actual), _normalize_sddl(expected))

    def test_duplicated_inherited_aces_normalize_equal(self):
        expected = ("D:(A;;0x1200a9;;;SID_1)(A;OICIID;FA;;;SY)"
                    "(A;OICIID;FA;;;BA)(A;OICIID;FA;;;LA)")
        actual = ("D:AI(A;;0x1200a9;;;SID_1)"
                  "(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;FA;;;LA)"
                  "(A;OICIID;FA;;;SY)(A;OICIID;FA;;;BA)(A;OICIID;FA;;;LA)")
        self.assertEqual(_normalize_sddl(actual), _normalize_sddl(expected))

    def test_missing_grant_does_not_normalize_equal(self):
        expected = ("D:(A;;FR;;;SID_1)(A;ID;FA;;;SY)"
                    "(A;ID;FA;;;BA)(A;ID;FA;;;LA)")
        actual = ("D:AI(A;;FA;;;SY)(A;;FA;;;BA)(A;;FA;;;LA)"
                  "(A;ID;FA;;;SY)(A;ID;FA;;;BA)(A;ID;FA;;;LA)")
        self.assertNotEqual(_normalize_sddl(actual), _normalize_sddl(expected))

    def test_unparseable_sddl_returns_raw(self):
        self.assertEqual(_normalize_sddl("not a descriptor"), "not a descriptor")
        self.assertEqual(_normalize_sddl(""), "")


class FakeAcl:
    def __init__(self):
        self.calls = []
        self.acls = {}
        self.fail = False

    def __call__(self, mode, rows, sid=None):
        self.calls.append(mode)
        if mode == "plan":
            return {"sid": "S-1-5-21-1-2-3-4", "rows": [
                {"path": row["path"], "before": self.acls.get(row["path"], "original"),
                 "after": "read"} for row in rows]}
        for row in rows:
            old = row["before"] if mode == "apply" else row["after"]
            new = row["after"] if mode == "apply" else row["before"]
            if self.acls.get(row["path"], "original") not in (old, new):
                raise ValueError("external change")
        for row in rows:
            self.acls[row["path"]] = row["after"] if mode == "apply" else row["before"]
            if self.fail and mode == "apply":
                raise ValueError("partial mutation")
        return {}


class WindowsSkillAclTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.root = self.base / "skills"
        self.name = "chef-orchestrator"
        self.source = self.base / "source" / self.name
        self.source.mkdir(parents=True)
        (self.source / "SKILL.md").write_text(
            "---\nname: chef-orchestrator\ndescription: test\n---\nExample.\n",
            encoding="utf-8")
        (self.source / "references").mkdir()
        (self.source / "references" / "test.md").write_text("test", encoding="utf-8")
        skill_installer.install(self.source, "directory", self.root, apply=True)
        self.neighbor = self.root / "unrelated"
        self.neighbor.mkdir()
        self.journal = self.base / "acl.json"
        self.backend = FakeAcl()
        p = patch.object(quick_install, "skill_source", return_value=self.source)
        p.start()
        self.addCleanup(p.stop)

    def run_acl(self, mode="preview", names=None, journal=None):
        return windows_skill_acl.execute(
            self.root, names if names is not None else [self.name],
            mode=mode, journal=journal, backend=self.backend)

    def test_windows_powershell_module_path_is_child_only(self):
        exe = self.base / "WindowsPowerShell" / "v1.0" / "powershell.exe"
        request = self.base / "request.json"
        with patch.dict(os.environ, {"PSModulePath": "incompatible-pwsh7-modules"}):
            child = windows_skill_acl._powershell_env(exe, request)
            self.assertEqual(child["PSModulePath"], str(exe.parent / "Modules"))
            self.assertEqual(child["AKA_ACL_REQUEST"], str(request))
            self.assertEqual(os.environ["PSModulePath"], "incompatible-pwsh7-modules")

    def test_preview_no_mutation_or_journal(self):
        report = self.run_acl()
        self.assertEqual(report["status"], "PREVIEW")
        self.assertEqual(report["objects"], 4)
        self.assertEqual(report["effective_sandbox_read"], "NOT_RUN")
        self.assertEqual(self.backend.calls, ["plan"])
        self.assertFalse(self.journal.exists())
        self.assertFalse(self.backend.acls)

    def test_apply_and_rollback_only_verified_scope(self):
        report = self.run_acl("apply", journal=self.journal)
        self.assertEqual(report["status"], "ACL_VERIFIED")
        self.assertEqual(len(self.backend.acls), 4)
        self.assertTrue(all(Path(p).is_relative_to(self.root / self.name)
                            for p in self.backend.acls))
        self.assertNotIn(str(self.root), self.backend.acls)
        self.assertNotIn(str(self.neighbor), self.backend.acls)
        result = self.run_acl("rollback", journal=self.journal)
        self.assertEqual(result["status"], "ACL_ROLLED_BACK")
        self.assertEqual(set(self.backend.acls.values()), {"original"})

    def test_failed_apply_keeps_recovery_journal(self):
        self.backend.fail = True
        report = self.run_acl("apply", journal=self.journal)
        self.assertEqual(report["status"], "ACL_RECOVERY_REQUIRED")
        self.assertEqual(report["reason"], "ValueError")
        self.assertTrue(self.journal.is_file())
        self.assertEqual(self.backend.calls, ["plan", "apply"])
        self.backend.fail = False
        self.assertEqual(self.run_acl("rollback", journal=self.journal)["status"],
                         "ACL_ROLLED_BACK")

    def test_existing_journal_not_overwritten(self):
        self.journal.write_text("previous evidence", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            self.run_acl("apply", journal=self.journal)
        self.assertEqual(self.journal.read_text(encoding="utf-8"), "previous evidence")
        self.assertNotIn("apply", self.backend.calls)

    def test_external_acl_change_refuses_rollback(self):
        self.run_acl("apply", journal=self.journal)
        key = next(iter(self.backend.acls))
        self.backend.acls[key] = "external"
        with self.assertRaises(ValueError):
            self.run_acl("rollback", journal=self.journal)
        self.assertEqual(self.backend.acls[key], "external")

    def test_modified_skill_and_nonofficial_name_refused(self):
        with self.assertRaises(ValueError):
            self.run_acl(names=["unrelated"])
        (self.root / self.name / "SKILL.md").write_text("modified", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.run_acl()
        self.assertEqual(self.backend.calls, [])

    def test_source_revision_mismatch_refused(self):
        with (self.source / "SKILL.md").open("a", encoding="utf-8") as f:
            f.write("Different reviewed version")
        with self.assertRaises(ValueError):
            self.run_acl()
        self.assertEqual(self.backend.calls, [])

    def test_hardlinked_file_refused(self):
        outside = self.base / "outside.md"
        try:
            os.link(self.root / self.name / "SKILL.md", outside)
        except OSError:
            self.skipTest("filesystem does not support hard links")
        with self.assertRaises(ValueError):
            self.run_acl()
        self.assertEqual(self.backend.calls, [])

    def test_journal_path_tampering_refused(self):
        self.run_acl("apply", journal=self.journal)
        saved = json.loads(self.journal.read_text(encoding="utf-8"))
        saved["rows"][0]["path"] = str(self.neighbor)
        self.journal.write_text(json.dumps(saved), encoding="utf-8")
        with self.assertRaises(ValueError):
            self.run_acl("rollback", journal=self.journal)

    def test_cli_requires_explicit_scope_and_consent(self):
        with self.assertRaises(SystemExit):
            quick_install.main(["--windows-acl", "apply", "--skills-root", str(self.root)])
        with self.assertRaises(SystemExit):
            quick_install.main(["--windows-acl", "preview", "--apply", "--skills-root", str(self.root)])

    def test_cli_dispatch_does_not_reinstall(self):
        with patch.object(windows_skill_acl, "execute", return_value={"status": "ACL_VERIFIED"}) as repair:
            with patch.object(quick_install, "execute", side_effect=AssertionError("must not reinstall")):
                code = quick_install.main(["--windows-acl", "apply", "--apply",
                    "--skills-root", str(self.root), "--acl-skill", self.name,
                    "--acl-journal", str(self.journal)])
        self.assertEqual(code, 0)
        repair.assert_called_once_with(self.root, [self.name], mode="apply", journal=self.journal)


    @unittest.skipUnless(os.name == "nt" and os.environ.get("AKA_RUN_WINDOWS_ACL_TEST") == "1",
                         "explicit Windows real ACL fixture opt-in required")
    def test_real_windows_acl_readback_and_rollback(self):
        # Existing sandbox group only; no group creation or membership changes.
        # The only mutation targets are in this test's disposable fixture.
        root, _, paths = windows_skill_acl._inventory(self.root, [self.name])
        scope = [{"path": p} for p in paths]
        neighbors = [{"path": str(root)}, {"path": str(self.neighbor)}]
        backend = windows_skill_acl._backend
        before = backend("plan", scope)
        untouched = backend("plan", neighbors)
        if all(r["before"] == r["after"] for r in before["rows"]):
            self.skipTest("fixture already has sufficient ACL; no grant exercised")
        try:
            result = windows_skill_acl.execute(
                self.root, [self.name], mode="apply", journal=self.journal)
            if result["status"] != "ACL_VERIFIED":
                # Disposable CI fixture only. Stable aliases preserve SID
                # equality without printing account or machine identifiers.
                aliases = {}
                def redact(value):
                    return re.sub(r"S-1-[0-9]+(?:-[0-9]+)+",
                                  lambda m: aliases.setdefault(m.group(0),
                                      "SID_" + str(len(aliases) + 1)), value)
                print("ACL fixture primary failure:", result.get("reason", "UNKNOWN"), flush=True)
                try:
                    observed = backend("plan", scope)
                    for index, (planned, actual) in enumerate(zip(before["rows"], observed["rows"])):
                        if actual["before"] not in (planned["before"], planned["after"]):
                            print("ACL fixture drift object", index,
                                  "before:", redact(planned["before"]),
                                  "expected:", redact(planned["after"]),
                                  "actual:", redact(actual["before"]), flush=True)
                except (OSError, ValueError) as exc:
                    print("ACL fixture inspection blocked:", type(exc).__name__, flush=True)
            self.assertEqual(result["status"], "ACL_VERIFIED", result.get("reason", "UNKNOWN"))
            after = backend("plan", scope)
            # Normalized: the live descriptor carries the AI flag and
            # materialized explicit copies of inherited ACEs, which the
            # planned SDDL (from the in-memory object) does not.
            self.assertEqual([_normalize_sddl(r["before"]) for r in after["rows"]],
                             [_normalize_sddl(r["after"]) for r in before["rows"]])
            self.assertEqual(backend("plan", neighbors), untouched)
        finally:
            if self.journal.exists():
                reverted = windows_skill_acl.execute(
                    self.root, [self.name], mode="rollback", journal=self.journal)
                self.assertEqual(reverted["status"], "ACL_ROLLED_BACK")
        final = backend("plan", scope)
        self.assertEqual(_normalized_plan(final), _normalized_plan(before))
        # Rollback must leave no explicit ACEs beyond the original set:
        # the grant and the materialized copies of inherited ACEs are
        # gone, the descriptor is purely inherited again.
        for planned, restored in zip(before["rows"], final["rows"]):
            self.assertEqual(_explicit_aces(restored["before"]),
                             _explicit_aces(planned["before"]))
        self.assertEqual(backend("plan", neighbors), untouched)


if __name__ == "__main__":
    unittest.main()
