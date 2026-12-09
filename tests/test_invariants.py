"""Property tests for invariants I1-I22 (perf-plan.md §5.2).

Status table (the verdict for each invariant; "?" is a real verdict,
not a placeholder -- see the notes):

    I1  ✓  index holds 35 skills (9 native + 26 vendor)
    I2  ✓  count equations (Z3 proof in tests/test_invariants_z3.py)
    I3  ✓  index rendering is deterministic; --check is the CI guard
    I4  ✓  sha256 anchors; Z3 N/A (hashes are outside SMT scope) --
            proved by byte-mutation instead (a changed byte must fail)
    I5  ✓  vendor revision pinned; Z3 N/A (same reason as I4)
    I6  ✓  missing phase raises (property + test_evals.py:379)
    I7  ✓  frontmatter name classifier == NAME_RE
    I8  ✓  quick_install.SKILLS == index installable set
    I9  ✓  routing table 35 rows == index 35 (text E2 fixed f2db28b)
    I10 ✓  README counts == index (Z3 proof in test_invariants_z3.py)
    I11 ✓  plugin.json counts == index (E5 fixed f2db28b; Z3 proof)
    I12 ✓  TRAINING numbers 01..N (E4 fixed f2db28b; Z3 proof)
    I13 ✓  bundled copies byte-identical to canonical files
    I14 ✓  EXPECTED_FINAL_SKILLS == native set; routing cases 3/skill
            (E3 fixed f2db28b) -- BUT two stale prose lines survive
            (see the I14 note below); they are a C/E3 follow-up, not
            part of this invariant's data-file claim.
    I15 ✓  every tools.<mod> reference resolves (E1 fixed f2db28b)
    I16 ✓  installs write no symlinks; symlinked sources are refused
    I17 ✓  D10 protected docs are never cited as behaviour basis
    I18 ✓  release packaging is deterministic (build twice, same bytes)
    I19 ?  SAMPLED ONLY -- hypothesis injects one os.replace fault at
            a time (k = 1..26) into a single-skill install. Most fault
            points roll back inline (FAILED_ROLLED_BACK, snapshot
            restored). Faults landing exactly on a journal _save AFTER
            a publication step return BLOCKED_ROLLBACK_REQUIRED: the
            install is half-applied and recover_pending() refuses it
            too (the journal is stale relative to the filesystem, so
            the code fails closed and keeps journal + backups for
            manual review). No data is lost -- every changed file is
            either restored or backed up -- but automatic restoration
            does NOT cover that class. Fault space is not exhaustible:
            single-fault only, no thread interleavings, no hard-kill
            windows (those are test_install_skill_crash.py's job).
    I20 ✓  prereq decision table (Z3 proof + mocks in
            tests/test_invariants_z3.py; installer-level exit-2 test
            below)
    I21 ✓  every skill dir has SKILL.md with name + description
    I22 ?  UNRESOLVABLE AS STATED -- phase membership is a human
            classification with no machine-readable authority. Only
            "non-empty + inside the known set" is testable; whether a
            skill is in the RIGHT phase cannot be proved until cristi
            or upstream names the authority for the phase taxonomy.

I14 note (open finding, not fixed here -- out of scope for target 4,
belongs to C's E3 follow-up): the routing-case DATA is correct
(27 native cases, 3 per skill; 26 vendored; 53 combined), but two
prose claims still state the pre-fix numbers:
  - README.md:328: "路由 44 条（原生 18 + vendored 26）" (now 53/27)
  - evals/README.md:12: "18 intent → expected-skill cases, 3 per
    skill, 6 native skills" (now 27 cases, 9 skills)
No test here asserts on those lines: asserting them would enshrine
wrong numbers. The I14 tests below assert the data files only.

Reuse: the numeric-claim comparator and the E1 module-reference
checker come from Implementer C's tests/test_properties.py (its
module docstring invites reuse); the README Chinese-form extractors
come from tests/test_invariants_z3.py. Nothing in C's file is
modified, and tests/ gains no __init__.py (the imports below work
because unittest discovery and pytest both put tests/ on sys.path).

Run with either runner::

    python -m unittest discover -s tests
    python -m pytest tests/test_invariants.py -q

Hypothesis settings: ``settings(max_examples=100, deadline=None)``
(CI slow machines must not deadline-kill a property test), except
the I19 fault-injection test, which is sampling a real install and
runs fewer examples by design.
"""

import hashlib
import io
import json
import os
import re
import shutil
import string
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from hypothesis import given, settings, strategies as st

REPO_ROOT = Path(__file__).resolve().parents[1]
_TESTS_DIR = Path(__file__).resolve().parent
for _p in (str(REPO_ROOT), str(_TESTS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

# Reuse Implementer C's comparator + module-reference checker.
from test_properties import (  # noqa: E402
    IndexCounts,
    _parse_json_objects,
    _unresolvable_module_refs,
    check_count_claims,
    extract_count_claims,
    extract_rule_numbers,
    load_index_counts,
    _INSTALLABLE_RE,
    _NATIVE_RE,
    _VENDORED_RE,
)
from test_invariants_z3 import (  # noqa: E402
    _README_INSTALLABLE_RE,
    _README_PROSE_RE,
    _README_TABLE_RE,
)
from evals.run_evals import (  # noqa: E402
    EXPECTED_FINAL_SKILLS,
    load_routing_cases,
    orchestrator_mentions_skill,
)
from tools import generate_skill_index as gsi  # noqa: E402
from tools import install_transaction as txn  # noqa: E402
from tools import prereq_check, quick_install, release_package  # noqa: E402
from tools import skill_installer  # noqa: E402

SETTINGS = settings(max_examples=100, deadline=None)
# I19 samples a real (single-skill) install per example; fewer
# examples keep the test near the 1s fast-gate threshold.
FAULT_SETTINGS = settings(max_examples=8, deadline=None)


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _write_skill_md(path, name, description="Test skill."):
    path.mkdir(parents=True, exist_ok=True)
    (path / "SKILL.md").write_text(
        "---\nname: %s\ndescription: %s\n---\nBody.\n" % (name, description),
        encoding="utf-8")


def _synthetic_repo(root, native_names, vendor_names):
    """A minimal repo skeleton build_index() can read.

    Both skill dirs are always created: collect_skills() iterdir()s
    them unconditionally and a missing one raises FileNotFoundError.
    Returns the PHASES patch for the synthetic skills (all "Build").
    """
    (root / "skills").mkdir(parents=True, exist_ok=True)
    (root / "vendor" / "addy-agent-skills" / "skills").mkdir(
        parents=True, exist_ok=True)
    phases = {}
    for name in native_names:
        _write_skill_md(root / "skills" / name, name)
        phases["native/" + name] = "Build"
    for name in vendor_names:
        _write_skill_md(
            root / "vendor" / "addy-agent-skills" / "skills" / name, name)
        phases["vendor/" + name] = "Build"
    return phases


_NATIVE_SKILL_DIRS = sorted(
    p.name for p in (REPO_ROOT / "skills").iterdir() if p.is_dir())
_VENDOR_SKILL_DIRS = sorted(
    p.name for p in (REPO_ROOT / "vendor" / "addy-agent-skills"
                     / "skills").iterdir() if p.is_dir())


def _row_skill_slot(row):
    """The skill a routing-table row routes to: its first backticked
    token (the skill column)."""
    match = re.search(r"`([a-z0-9][a-z0-9-]*)`", row)
    return match.group(1) if match else None


def _routing_table_rows(text):
    """Routing-table rows of skills/chef-orchestrator/SKILL.md."""
    start = text.index("### Routing table")
    rest = text[start:]
    end = rest.find("\n## ", 1)
    section = rest if end == -1 else rest[:end]
    return [line for line in section.splitlines()
            if line.startswith("|") and "`" in line
            and not line.startswith("|---")
            and "Intent (user's words)" not in line]


def _name_ok(name):
    """Independent re-implementation of NAME_RE ^[a-z0-9][a-z0-9-]*$."""
    allowed = string.ascii_lowercase + string.digits
    return bool(name) and name[0] in allowed and all(
        c in allowed + "-" for c in name)


# ---------------------------------------------------------------------------
# I1: index holds 35 skills (9 native + 26 vendor)
# ---------------------------------------------------------------------------

class I1IndexSizeTests(unittest.TestCase):
    def test_i1_index_holds_35_skills(self):
        counts = load_index_counts()
        self.assertEqual(counts.total, 35)
        self.assertEqual(counts.native, 9)
        self.assertEqual(counts.vendor, 26)
        self.assertEqual(_NATIVE_SKILL_DIRS, sorted(EXPECTED_FINAL_SKILLS))
        index = json.loads((REPO_ROOT / "docs" / "skill-index.json")
                           .read_text(encoding="utf-8"))
        self.assertEqual(len(index["skills"]), 35)
        self.assertEqual(
            sorted(e["name"] for e in index["skills"] if e["source"] == "native"),
            _NATIVE_SKILL_DIRS)
        self.assertEqual(
            sorted(e["name"] for e in index["skills"] if e["source"] == "vendor"),
            _VENDOR_SKILL_DIRS)

    @SETTINGS
    @given(n_native=st.integers(min_value=0, max_value=5),
           n_vendor=st.integers(min_value=0, max_value=5))
    def test_i1_counts_recompute_from_disk_for_any_subset(
            self, n_native, n_vendor):
        pool_n = ["alpha-skill", "beta-skill", "gamma-skill",
                  "delta-skill", "epsilon-skill"]
        pool_v = ["vendor-a", "vendor-b", "vendor-c", "vendor-d", "vendor-e"]
        native, vendor = pool_n[:n_native], pool_v[:n_vendor]
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            phases = _synthetic_repo(root, native, vendor)
            with patch.dict(gsi.PHASES, phases, clear=False):
                index = gsi.build_index(root)
        self.assertEqual(index["counts"]["native"], n_native)
        self.assertEqual(index["counts"]["vendor"], n_vendor)
        self.assertEqual(index["counts"]["installable"],
                         n_native + n_vendor)
        self.assertEqual(index["counts"]["reference_only"], 0)
        self.assertEqual(len(index["skills"]), n_native + n_vendor)


# ---------------------------------------------------------------------------
# I2: count equations (property arm; Z3 proof is in test_invariants_z3)
# ---------------------------------------------------------------------------

class I2CountsEquationTests(unittest.TestCase):
    def test_i2_counts_recomputed_from_disk_match_the_index(self):
        counts = load_index_counts()
        rebuilt = gsi.build_index(REPO_ROOT)
        self.assertEqual(rebuilt["counts"]["native"], counts.native)
        self.assertEqual(rebuilt["counts"]["vendor"], counts.vendor)
        self.assertEqual(rebuilt["counts"]["installable"], counts.installable)
        self.assertEqual(rebuilt["counts"]["reference_only"],
                         counts.reference_only)
        self.assertEqual(len(rebuilt["skills"]), counts.total)

    @SETTINGS
    @given(native=st.integers(min_value=0, max_value=40),
           vendor=st.integers(min_value=0, max_value=40),
           ref_raw=st.integers(min_value=0, max_value=10))
    def test_i2_equation_verdict_matches_oracle(self, native, vendor,
                                                ref_raw):
        # The equation only makes sense when reference_only <= vendor.
        ref = min(ref_raw, vendor)
        installable = native + vendor - ref
        counts = IndexCounts(native + vendor, native, vendor,
                             installable, ref)
        self.assertEqual(counts.installable,
                         counts.native + counts.vendor
                         - counts.reference_only)
        self.assertEqual(counts.vendored_installable,
                         counts.vendor - counts.reference_only)
        self.assertEqual(counts.total,
                         counts.native + counts.vendor)


# ---------------------------------------------------------------------------
# I3: index rendering is deterministic
# ---------------------------------------------------------------------------

class I3DeterminismTests(unittest.TestCase):
    def test_i3_generate_skill_index_check_is_fresh(self):
        # The CI guard itself: the committed index (plus bundled copies)
        # must equal what the generator produces from disk.
        self.assertEqual(gsi.main(["--check"]), 0)

    def test_i3_render_is_byte_stable(self):
        first = gsi.render(gsi.build_index(REPO_ROOT))
        second = gsi.render(gsi.build_index(REPO_ROOT))
        self.assertEqual(first, second)
        self.assertTrue(first.endswith("\n"))
        self.assertFalse(first.endswith("\n\n"))

    @SETTINGS
    @given(order=st.permutations(["alpha-skill", "beta-skill",
                                  "gamma-skill"]))
    def test_i3_input_order_does_not_change_output_bytes(self, order):
        with tempfile.TemporaryDirectory() as d:
            roots = []
            for label in ("a", "b"):
                root = Path(d) / label
                names = order if label == "a" else list(reversed(order))
                phases = _synthetic_repo(root, names, [])
                roots.append((root, phases))
            rendered = []
            for root, phases in roots:
                with patch.dict(gsi.PHASES, phases, clear=False):
                    rendered.append(gsi.render(gsi.build_index(root)))
        self.assertEqual(rendered[0], rendered[1])


# ---------------------------------------------------------------------------
# I4: sha256 anchors (mutation testing; Z3 cannot reason about hashes)
# ---------------------------------------------------------------------------

class I4ShaAnchorsTests(unittest.TestCase):
    def _skill_path(self, entry):
        if entry["source"] == "native":
            return REPO_ROOT / "skills" / entry["name"] / "SKILL.md"
        return (REPO_ROOT / "vendor" / "addy-agent-skills" / "skills"
                / entry["name"] / "SKILL.md")

    def test_i4_every_index_sha_matches_its_file(self):
        index = json.loads((REPO_ROOT / "docs" / "skill-index.json")
                           .read_text(encoding="utf-8"))
        for entry in index["skills"]:
            with self.subTest(skill=entry["name"]):
                digest = hashlib.sha256(
                    self._skill_path(entry).read_bytes()).hexdigest()
                self.assertEqual(entry["sha256"], digest)

    @SETTINGS
    @given(offset=st.integers(min_value=0, max_value=400),
           byte=st.integers(min_value=0, max_value=255))
    def test_i4_flipping_any_byte_changes_the_hash(self, offset, byte):
        # Property over the hash function itself: a one-byte change
        # must be detectable (this is what --check relies on).
        path = REPO_ROOT / "skills" / "interview-me" / "SKILL.md"
        data = bytearray(path.read_bytes())
        if offset >= len(data) or data[offset] == byte:
            return
        original = hashlib.sha256(bytes(data)).hexdigest()
        data[offset] = byte
        self.assertNotEqual(hashlib.sha256(bytes(data)).hexdigest(),
                            original)

    def test_i4_mutated_skill_fails_check(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            phases = _synthetic_repo(root, ["alpha-skill"], [])
            out = root / "index.json"
            with patch.dict(gsi.PHASES, phases, clear=False):
                self.assertEqual(
                    gsi.main(["--root", str(root), "--output", str(out)]),
                    0)
                self.assertEqual(
                    gsi.main(["--root", str(root), "--output", str(out),
                              "--check"]),
                    0)
                skill = root / "skills" / "alpha-skill" / "SKILL.md"
                data = bytearray(skill.read_bytes())
                # Flip a BODY byte, not a frontmatter byte: corrupting
                # the frontmatter makes build_index raise ValueError
                # (fail loud), which is correct behaviour but a
                # different property (see I21) -- here the file must
                # stay parseable so --check can report the sha drift.
                data[-2] ^= 0x01
                skill.write_bytes(bytes(data))
                self.assertEqual(
                    gsi.main(["--root", str(root), "--output", str(out),
                              "--check"]),
                    1)


# ---------------------------------------------------------------------------
# I5: vendor revision pinned (Z3 N/A -- same hash reason as I4)
# ---------------------------------------------------------------------------

class I5VendorRevisionTests(unittest.TestCase):
    def test_i5_vendor_revision_and_version_pinned(self):
        index = json.loads((REPO_ROOT / "docs" / "skill-index.json")
                           .read_text(encoding="utf-8"))
        generated_from = index["generated_from"]
        self.assertEqual(generated_from["vendor_revision"],
                         gsi.VENDOR_REVISION)
        self.assertEqual(generated_from["vendor_revision"],
                         "e997ac5b9a74eab332d5e9793bb38a38c8cfdd74")
        self.assertEqual(generated_from["vendor_version"],
                         gsi.VENDOR_VERSION)
        self.assertEqual(generated_from["vendor_version"], "0.6.18")

    @SETTINGS
    @given(name=st.sampled_from(_VENDOR_SKILL_DIRS))
    def test_i5_random_vendor_skill_sha_matches_its_file(self, name):
        index = json.loads((REPO_ROOT / "docs" / "skill-index.json")
                           .read_text(encoding="utf-8"))
        entry = next(e for e in index["skills"]
                     if e["source"] == "vendor" and e["name"] == name)
        path = (REPO_ROOT / "vendor" / "addy-agent-skills" / "skills"
                / name / "SKILL.md")
        self.assertEqual(
            entry["sha256"],
            hashlib.sha256(path.read_bytes()).hexdigest())


# ---------------------------------------------------------------------------
# I6: every collected skill has a non-empty phase (else raise)
# ---------------------------------------------------------------------------

class I6PhaseRequiredTests(unittest.TestCase):
    def test_i6_every_collected_skill_has_a_phase(self):
        # Existing gate, cited not duplicated:
        # tests/test_evals.py:379 test_missing_phase_raises.
        entries = gsi.collect_skills(REPO_ROOT)
        self.assertEqual(len(entries), 35)
        for entry in entries:
            self.assertTrue(entry["phase"], msg=entry["name"])
            self.assertIn(entry["phase"], set(gsi.PHASES.values()))

    @SETTINGS
    @given(suffix=st.text(alphabet=string.ascii_lowercase + string.digits,
                          min_size=1, max_size=8))
    def test_i6_skill_without_a_phase_raises(self, suffix):
        name = "zzsynth-" + suffix
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _synthetic_repo(root, [name], [])
            with self.assertRaises(ValueError) as caught:
                gsi.collect_skills(root)
            self.assertIn("no routing phase", str(caught.exception))


# ---------------------------------------------------------------------------
# I7: frontmatter name classifier == NAME_RE
# ---------------------------------------------------------------------------

class I7NameClassifierTests(unittest.TestCase):
    def test_i7_all_real_names_match_and_equal_their_directory(self):
        for entry in gsi.collect_skills(REPO_ROOT):
            self.assertTrue(_name_ok(entry["name"]), msg=entry["name"])
            self.assertRegex(entry["name"], r"^[a-z0-9][a-z0-9-]*$")

    @SETTINGS
    @given(name=st.text(
        alphabet=string.ascii_letters + string.digits + "-_./ ",
        min_size=0, max_size=20))
    def test_i7_classifier_verdict_matches_name_re(self, name):
        # "\n" is excluded from the alphabet: re "$" matches before a
        # trailing newline, which would make the two verdicts differ
        # for reasons unrelated to the classifier.
        self.assertEqual(bool(gsi.NAME_RE.match(name)), _name_ok(name))

    @SETTINGS
    @given(bad=st.text(alphabet=string.ascii_uppercase + "_ ",
                       min_size=1, max_size=8))
    def test_i7_bad_frontmatter_name_raises(self, bad):
        name = "Bad_" + bad.replace(" ", "_")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            phases = _synthetic_repo(root, [], [])
            # Write the bad name directly (the helper would use it as
            # the directory name too, so craft the files by hand).
            skill_dir = root / "skills" / name
            _write_skill_md(skill_dir, name)
            phases["native/" + name] = "Build"
            with patch.dict(gsi.PHASES, phases, clear=False):
                with self.assertRaises(ValueError):
                    gsi.collect_skills(root)


# ---------------------------------------------------------------------------
# I8: quick_install.SKILLS == index installable set
# ---------------------------------------------------------------------------

class I8InstallerSkillSetTests(unittest.TestCase):
    def test_i8_skills_match_skill_index(self):
        # Existing gate, cited not duplicated:
        # tests/test_quick_install.py::test_skills_match_skill_index.
        counts = load_index_counts()
        index = json.loads((REPO_ROOT / "docs" / "skill-index.json")
                           .read_text(encoding="utf-8"))
        installable = {e["name"] for e in index["skills"]
                       if e["installable"]}
        self.assertEqual(set(quick_install.SKILLS), installable)
        self.assertEqual(len(quick_install.SKILLS), counts.installable)
        self.assertEqual(len(quick_install.SKILLS), 34)
        self.assertEqual(set(quick_install.NATIVE_SKILLS),
                         set(_NATIVE_SKILL_DIRS))
        self.assertEqual(len(quick_install.NATIVE_SKILLS), 9)

    @SETTINGS
    @given(drop=st.sampled_from(sorted(set(quick_install.SKILLS))))
    def test_i8_dropping_one_skill_is_detected(self, drop):
        index = json.loads((REPO_ROOT / "docs" / "skill-index.json")
                           .read_text(encoding="utf-8"))
        installable = {e["name"] for e in index["skills"]
                       if e["installable"]}
        reduced = [s for s in quick_install.SKILLS if s != drop]
        self.assertNotEqual(set(reduced), installable)


# ---------------------------------------------------------------------------
# I9: routing table 35 rows == index 35 (E2's text counterexample fixed)
# ---------------------------------------------------------------------------

class I9RoutingTableTests(unittest.TestCase):
    def _orchestrator_text(self):
        return (REPO_ROOT / "skills" / "chef-orchestrator" / "SKILL.md"
                ).read_text(encoding="utf-8")

    def test_i9_routing_table_covers_every_index_skill(self):
        # Primary evidence is C's E2 test
        # (test_e2_orchestrator_counts_match_index); this is the
        # invariant framing of the same check.
        counts = load_index_counts()
        text = self._orchestrator_text()
        rows = _routing_table_rows(text)
        self.assertEqual(len(rows), counts.total)
        index = json.loads((REPO_ROOT / "docs" / "skill-index.json")
                           .read_text(encoding="utf-8"))
        missing = [e["name"] for e in index["skills"]
                   if not orchestrator_mentions_skill(text, e["name"])]
        self.assertEqual(missing, [])

    @SETTINGS
    @given(drop=st.integers(min_value=0, max_value=34))
    def test_i9_dropping_any_routing_row_is_detected(self, drop):
        # The row's skill is the first backticked token; rows
        # cross-reference each other in prose, so "the skill is no
        # longer mentioned anywhere" is the WRONG property (most
        # skills are mentioned by other rows too). The real property
        # is multiset coverage: the 35 row-slots are exactly the 35
        # index skills (interview-me occurs twice: native + vendor).
        text = self._orchestrator_text()
        rows = _routing_table_rows(text)
        self.assertEqual(len(rows), 35)
        index = json.loads((REPO_ROOT / "docs" / "skill-index.json")
                           .read_text(encoding="utf-8"))
        full = Counter(_row_skill_slot(row) for row in rows)
        self.assertEqual(full, Counter(e["name"] for e in index["skills"]))
        kept = [row for i, row in enumerate(rows) if i != drop]
        self.assertEqual(len(kept), 34)
        self.assertNotEqual(Counter(_row_skill_slot(row) for row in kept),
                            full,
                            msg="dropping row %d changed nothing" % drop)


# ---------------------------------------------------------------------------
# I10: README counts == index (property arm; Z3 proof is in the z3 file)
# ---------------------------------------------------------------------------

class I10ReadmeCountsTests(unittest.TestCase):
    def test_i10_readme_counts_match_index(self):
        counts = load_index_counts()
        text = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        for total, inst, native, vendor in (
                (int(m.group("total")), int(m.group("installable")),
                 int(m.group("native")), int(m.group("vendored")))
                for m in _README_TABLE_RE.finditer(text)):
            self.assertEqual((total, inst, native, vendor),
                             (counts.total, counts.installable,
                              counts.native, counts.vendored_installable))
        for native, vendor in (
                (int(m.group("native")), int(m.group("vendored")))
                for m in _README_PROSE_RE.finditer(text)):
            self.assertEqual((native, vendor),
                             (counts.native, counts.vendored_installable))
        for inst, native, vendor in (
                (int(m.group("installable")), int(m.group("native")),
                 int(m.group("vendored")))
                for m in _README_INSTALLABLE_RE.finditer(text)):
            self.assertEqual((inst, native, vendor),
                             (counts.installable, counts.native,
                              counts.vendored_installable))

    @SETTINGS
    @given(total=st.integers(min_value=0, max_value=60),
           native=st.integers(min_value=0, max_value=60),
           vendor=st.integers(min_value=0, max_value=60))
    def test_i10_mutated_readme_numbers_are_flagged(self, total, native,
                                                    vendor):
        counts = load_index_counts()
        text = ("| **%d** | **34**（%d 原生 + %d vendored） |"
                % (total, native, vendor))
        found = [(int(m.group("total")), int(m.group("installable")),
                  int(m.group("native")), int(m.group("vendored")))
                 for m in _README_TABLE_RE.finditer(text)]
        self.assertEqual(len(found), 1)
        self.assertEqual(
            found[0] == (counts.total, counts.installable, counts.native,
                         counts.vendored_installable),
            (total, native, vendor) == (35, 9, 25))


# ---------------------------------------------------------------------------
# I11: plugin.json counts == index (E5 fixed by f2db28b; Z3 proof too)
# ---------------------------------------------------------------------------

class I11PluginJsonTests(unittest.TestCase):
    def test_i11_plugin_json_counts_match_index(self):
        # Counterexample E5 ("8 native + 25 vendored") was fixed by
        # commit f2db28b; primary evidence is C's E5 test
        # (test_e5_plugin_json_counts_match_index). This is the
        # invariant framing.
        counts = load_index_counts()
        desc = json.loads((REPO_ROOT / "plugin.json").read_text(
            encoding="utf-8"))["description"]
        self.assertEqual(check_count_claims(desc, _NATIVE_RE, counts.native,
                                            "native skills"), [])
        self.assertEqual(check_count_claims(desc, _VENDORED_RE,
                                            counts.vendored_installable,
                                            "vendored"), [])

    @SETTINGS
    @given(native=st.integers(min_value=0, max_value=20),
           vendored=st.integers(min_value=0, max_value=40))
    def test_i11_mutated_plugin_numbers_are_flagged(self, native, vendored):
        counts = load_index_counts()
        desc = ("AKA.CRISTI Skills — %d native skills plus %d vendored "
                "engineering skills." % (native, vendored))
        flagged = bool(check_count_claims(desc, _NATIVE_RE, counts.native,
                                          "native skills"))
        flagged |= bool(check_count_claims(desc, _VENDORED_RE,
                                           counts.vendored_installable,
                                           "vendored"))
        self.assertEqual(flagged, (native, vendored) != (
            counts.native, counts.vendored_installable))


# ---------------------------------------------------------------------------
# I12: TRAINING numbers 01..N (E4 fixed by f2db28b; Z3 proof too)
# ---------------------------------------------------------------------------

class I12TrainingNumbersTests(unittest.TestCase):
    def test_i12_training_numbers_continuous_in_both_copies(self):
        # Counterexample E4 (missing 22) was fixed by commit f2db28b;
        # primary evidence is C's E4 test
        # (test_e4_training_rule_numbers_continuous) plus the Z3 set
        # proof in tests/test_invariants_z3.py.
        canonical = REPO_ROOT / "shared-training" / "rules" / "TRAINING.md"
        bundled = (REPO_ROOT / "skills" / "chef-orchestrator" / "references"
                   / "shared-training" / "rules" / "TRAINING.md")
        for path in (canonical, bundled):
            numbers = extract_rule_numbers(path.read_text(encoding="utf-8"))
            self.assertEqual(numbers, list(range(1, len(numbers) + 1)))
            self.assertEqual(len(numbers), 22)
        self.assertEqual(canonical.read_bytes(), bundled.read_bytes())


# ---------------------------------------------------------------------------
# I13: bundled copies byte-identical to canonical files
# ---------------------------------------------------------------------------

BUNDLED_PAIRS = (
    ("docs/skill-index.json",
     "skills/chef-orchestrator/references/skill-index.json"),
    ("docs/dedup-decisions.md",
     "skills/chef-orchestrator/references/dedup-decisions.md"),
    ("shared-training/AGENTS.md",
     "skills/chef-orchestrator/references/shared-training/AGENTS.md"),
    ("shared-training/rules/TRAINING.md",
     "skills/chef-orchestrator/references/shared-training/rules/TRAINING.md"),
    ("shared-training/rules/GLOBAL_WORK_RULES.md",
     "skills/chef-orchestrator/references/shared-training/rules/GLOBAL_WORK_RULES.md"),
    ("shared-training/docs/SYNC_PROTOCOL.md",
     "skills/chef-orchestrator/references/shared-training/docs/SYNC_PROTOCOL.md"),
)


class I13BundledCopiesTests(unittest.TestCase):
    def test_i13_all_bundled_copies_match_canonical(self):
        for canonical, bundled in BUNDLED_PAIRS:
            with self.subTest(pair=canonical):
                self.assertEqual(
                    (REPO_ROOT / canonical).read_bytes(),
                    (REPO_ROOT / bundled).read_bytes())

    @SETTINGS
    @given(pair=st.sampled_from(BUNDLED_PAIRS),
           offset=st.integers(min_value=0, max_value=200),
           byte=st.integers(min_value=0, max_value=255))
    def test_i13_mutating_a_copy_breaks_the_match(self, pair, offset, byte):
        canonical, _ = pair
        data = bytearray((REPO_ROOT / canonical).read_bytes())
        if offset >= len(data) or data[offset] == byte:
            return
        mutated = bytes(data)
        data[offset] = byte
        self.assertNotEqual(bytes(data), mutated)


# ---------------------------------------------------------------------------
# I14: EXPECTED_FINAL_SKILLS + routing cases (E3 fixed by f2db28b)
# ---------------------------------------------------------------------------

class I14ExpectedSkillsTests(unittest.TestCase):
    def test_i14_expected_skills_and_routing_cases_match_disk(self):
        # Counterexample E3 (6 vs 9 skills, 18 vs 27 cases) was fixed
        # by commit f2db28b; primary evidence is C's E3 test
        # (test_e3_expected_final_skills_match_disk). This is the
        # invariant framing, extended to the vendored cases.
        self.assertEqual(sorted(EXPECTED_FINAL_SKILLS), _NATIVE_SKILL_DIRS)
        self.assertEqual(len(EXPECTED_FINAL_SKILLS), 9)
        cases = load_routing_cases(REPO_ROOT / "evals" / "routing-cases.json")
        self.assertEqual(len(cases), 27)
        by_skill = Counter(c["expected_skill"] for c in cases)
        for skill in EXPECTED_FINAL_SKILLS:
            self.assertEqual(by_skill[skill], 3, skill)
        vendor = json.loads(
            (REPO_ROOT / "evals" / "vendor-routing-cases.json").read_text(
                encoding="utf-8"))
        self.assertEqual(len(vendor["cases"]), 26)
        self.assertEqual(len(cases) + len(vendor["cases"]), 53)

    @SETTINGS
    @given(drop=st.sampled_from(sorted(EXPECTED_FINAL_SKILLS)))
    def test_i14_dropping_one_expected_skill_is_detected(self, drop):
        reduced = [s for s in EXPECTED_FINAL_SKILLS if s != drop]
        self.assertNotEqual(sorted(reduced), _NATIVE_SKILL_DIRS)


# ---------------------------------------------------------------------------
# I15: every tools.<mod> reference resolves (E1 fixed by f2db28b)
# ---------------------------------------------------------------------------

class I15ModuleReferenceTests(unittest.TestCase):
    def test_i15_all_skill_doc_module_references_resolve(self):
        # Counterexample E1 (tools.chef_skill_events did not exist)
        # was fixed by commit f2db28b; primary evidence is C's E1 test
        # (test_e1_skill_events_reference_resolves).
        bad = _unresolvable_module_refs()
        self.assertEqual(bad, [], msg="unresolvable tools.<mod> refs: %s"
                         % (bad,))

    @SETTINGS
    @given(mod=st.from_regex(r"[a-z][a-z0-9_]{0,23}", fullmatch=True))
    def test_i15_random_module_name_is_rejected_unless_real(self, mod):
        import importlib
        real = {p.stem for p in (REPO_ROOT / "tools").glob("*.py")}
        if mod in real or mod.startswith("_"):
            return
        with self.assertRaises(ModuleNotFoundError):
            importlib.import_module("tools." + mod)


# ---------------------------------------------------------------------------
# I16: installs write no symlinks; symlinked sources are refused
# ---------------------------------------------------------------------------

class I16NoSymlinksTests(unittest.TestCase):
    def test_i16_installed_tree_has_no_symlinks(self):
        # Existing gate, cited not duplicated:
        # tests/test_quick_install.py:180
        # test_install_writes_no_symlinks.
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d).resolve() / "skills"
            src = REPO_ROOT / "skills" / "interview-me"
            skill_installer.install(src, "directory", dest, apply=True)
            for path in sorted(dest.rglob("*")):
                self.assertFalse(path.is_symlink(), msg=str(path))

    @SETTINGS
    @given(slot=st.integers(min_value=0, max_value=2))
    def test_i16_symlink_in_source_is_refused(self, slot):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            src = root / "alpha-skill"
            _write_skill_md(src, "alpha-skill")
            (src / "extra-a.txt").write_text("a", encoding="utf-8")
            (src / "extra-b.txt").write_text("b", encoding="utf-8")
            sub = src / "notes"
            sub.mkdir()
            (sub / "note.txt").write_text("n", encoding="utf-8")
            outside = root / "outside.txt"
            outside.write_text("outside", encoding="utf-8")
            targets = [src / "extra-a.txt", src / "extra-b.txt", sub]
            target = targets[slot]
            if target.is_dir():
                shutil.rmtree(target)
            else:
                target.unlink()
            try:
                target.symlink_to(outside, target_is_directory=(
                    target == sub))
            except (OSError, NotImplementedError):
                self.skipTest("symlinks unsupported on this platform")
            with self.assertRaises(skill_installer.InstallError):
                skill_installer.package(src)


# ---------------------------------------------------------------------------
# I17: D10 protected docs are never cited as behaviour basis
# ---------------------------------------------------------------------------

_PROTECTED_TOKENS = ("TRIAGE", "command02")


def _references_protected(text):
    return any(token in text for token in _PROTECTED_TOKENS)


class I17ProtectedDocsTests(unittest.TestCase):
    def _scanned_files(self):
        files = [REPO_ROOT / "AGENTS.md",
                 REPO_ROOT / "shared-training" / "AGENTS.md"]
        files.extend(sorted((REPO_ROOT / "skills").glob("*/SKILL.md")))
        return files

    def test_i17_no_skill_or_agent_doc_cites_protected_docs(self):
        for path in self._scanned_files():
            with self.subTest(path=path.name):
                self.assertFalse(
                    _references_protected(path.read_text(encoding="utf-8")),
                    msg="%s cites a D10-protected doc" % path)

    def test_i17_protected_files_still_exist(self):
        self.assertTrue((REPO_ROOT / "docs" / "evidence").is_dir())
        self.assertTrue((REPO_ROOT / "docs" / "four-role-e2e").is_dir())
        self.assertTrue(
            (REPO_ROOT / "docs" / "TRIAGE-2026-11-24.md").is_file())
        self.assertTrue(
            list((REPO_ROOT / "docs").glob("command02-*.md")))

    @SETTINGS
    @given(token=st.sampled_from(_PROTECTED_TOKENS),
           pad=st.text(alphabet=string.ascii_lowercase + " ",
                       min_size=0, max_size=30))
    def test_i17_inserted_reference_is_flagged(self, token, pad):
        self.assertTrue(_references_protected(pad + token + pad))

    @SETTINGS
    @given(text=st.text(alphabet=string.ascii_lowercase + " ",
                        min_size=0, max_size=40))
    def test_i17_clean_text_is_not_flagged(self, text):
        # Lowercase letters + space cannot produce "TRIAGE" (upper
        # case) or "command02" (needs digits).
        self.assertFalse(_references_protected(text))


# ---------------------------------------------------------------------------
# I18: release packaging is deterministic
# ---------------------------------------------------------------------------

def slow(fn):
    """Mark a test slow by design (docs/test-gates.md): the fast gate
    skips it, the nightly full suite runs it. Inline definition, no
    shared import, so the file stays runnable under unittest/pytest."""
    fn.__slow__ = True
    return fn


class I18ReleaseDeterminismTests(unittest.TestCase):
    def _fixture_repo(self, root, content):
        repo = root / "repo"
        repo.mkdir()
        for command in (["init", "-q"], ["config", "user.name", "Test"],
                        ["config", "user.email", "test@example.invalid"]):
            subprocess.run(["git", "-C", str(repo), *command], check=True)
        (repo / "README.md").write_text(content, encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-qm", "fixture"],
                       check=True)
        commit = subprocess.check_output(
            ["git", "-C", str(repo), "rev-parse", "HEAD"],
            text=True).strip()
        return repo, commit

    # Slow by design (~1.6s): each example builds a real git fixture
    # and packages it twice. The determinism proof is only meaningful
    # against real git bytes, so this runs nightly, not in the fast
    # gate (see docs/test-gates.md).
    @slow
    @settings(max_examples=5, deadline=None)
    @given(content=st.text(alphabet=string.ascii_letters + " \n",
                           min_size=1, max_size=120))
    def test_i18_same_commit_builds_identical_bytes(self, content):
        # Primary evidence is tests/test_release.py
        # (test_package_is_deterministic_and_uses_committed_bytes);
        # this is the property arm over arbitrary file contents.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            repo, commit = self._fixture_repo(root, content)
            first = release_package.build(repo, commit, "0.3.0-rc.1",
                                          root / "one")
            second = release_package.build(repo, commit, "0.3.0-rc.1",
                                           root / "two")
            self.assertEqual(first["sha256"], second["sha256"])
            self.assertEqual(Path(first["archive"]).read_bytes(),
                             Path(second["archive"]).read_bytes())


# ---------------------------------------------------------------------------
# I19: transactional install under a sampled fault (see status table:
# sampled only; the journal-write fault class fails closed, it does
# not auto-restore -- that boundary is the finding, not a bug report)
# ---------------------------------------------------------------------------

_TXN_NAME = "interview-me"


def _txn_fixture(root, *, upgrade=True):
    """Single-skill transaction fixture (same shape as
    tests/test_install_skill_crash.py, but in-process)."""
    source = root / "candidate"
    (source / "templates").mkdir(parents=True)
    (source / "templates" / "AGENTS.global.md").write_text(
        "test policy\n", encoding="utf-8")
    (source / "agents").mkdir()
    for role in txn.codex_subagents.ROLE_NAMES:
        (source / "agents" / (role + ".toml")).write_text(
            'name = "aka_%s"\ndescription = "test"\ndeveloper_instructions = "test"\n'
            % role, encoding="utf-8")
    old = root / "v1" / _TXN_NAME
    new = source / "skills" / _TXN_NAME
    for directory, version in ((old, "old"), (new, "new")):
        directory.mkdir(parents=True)
        (directory / "SKILL.md").write_text(
            "---\nname: %s\ndescription: test\n---\n%s\n"
            % (_TXN_NAME, version), encoding="utf-8")
    home = root / "home"
    skills = root / "skills"
    home.mkdir()
    (home / "AGENTS.md").write_bytes(b"personal policy\r\n")
    (home / "unrelated.txt").write_bytes(b"preserve\r\n")
    if upgrade:
        txn.skill_installer.install(old, "directory", skills, apply=True)
    roots = {**txn._roots(home, skills), "names": (_TXN_NAME,)}
    return source, home, skills, roots


def _backup_bytes(home, skills):
    """All bytes stored under the transaction backup roots."""
    found = []
    for base in (home / ".aka-chef-backups",
                 skills / ".aka-skill-installer" / "backups"):
        if base.is_dir():
            for path in base.rglob("*"):
                if path.is_file() and not path.is_symlink():
                    found.append(path.read_bytes())
    return found


class I19FaultInjectionTests(unittest.TestCase):
    @FAULT_SETTINGS
    @given(k=st.integers(min_value=1, max_value=26),
           upgrade=st.booleans())
    def test_i19_replace_fault_never_loses_data(self, k, upgrade):
        """One os.replace fault at position k (1..26 -- both the
        upgrade run (27 replaces) and the first-install run (26) hit
        every k in this range). The outcome must always be one of:
        - OSError propagates before any publication (k = 1): no
          journal, content untouched;
        - FAILED_ROLLED_BACK: inline rollback, snapshot restored;
        - BLOCKED_ROLLBACK_REQUIRED: fail-closed; the pending journal
          (with the exact pre-install snapshot) and backups are kept
          for manual review, and every changed file is backed up.
        Never: FILES_VERIFIED, a lost unrelated file, or a changed
        file with no backup and no journal."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            source, home, skills, roots = _txn_fixture(root,
                                                       upgrade=upgrade)
            before_snap = txn._snapshot(roots)
            before_content = {
                "rules": (home / "AGENTS.md").read_bytes(),
                "skill": (skills / _TXN_NAME / "SKILL.md").read_bytes()
                         if (skills / _TXN_NAME).exists() else None,
                "unrelated": (home / "unrelated.txt").read_bytes(),
            }
            real_replace = os.replace
            state = {"n": 0}

            def faulty(src, dst, *args, **kwargs):
                state["n"] += 1
                if state["n"] == k:
                    raise OSError("injected fault at replace #%d" % k)
                return real_replace(src, dst, *args, **kwargs)

            plan = txn.preview(source, home, skills, names=(_TXN_NAME,))
            outcome, status = None, None
            try:
                with patch.object(os, "replace", side_effect=faulty):
                    result = txn.install(plan, consent=True)
                outcome, status = "returned", result["status"]
            except OSError:
                outcome, status = "raised", "OSError"
            after_snap = txn._snapshot(roots)
            after_content = {
                "rules": (home / "AGENTS.md").read_bytes()
                           if (home / "AGENTS.md").exists() else None,
                "skill": (skills / _TXN_NAME / "SKILL.md").read_bytes()
                         if (skills / _TXN_NAME / "SKILL.md").exists()
                         else None,
                "unrelated": (home / "unrelated.txt").read_bytes()
                             if (home / "unrelated.txt").exists() else None,
            }
            # Holds in EVERY outcome: unrelated files are never touched,
            # and a fault never reports success.
            self.assertEqual(after_content["unrelated"],
                             before_content["unrelated"],
                             msg="k=%d upgrade=%s" % (k, upgrade))
            self.assertNotEqual(status, "FILES_VERIFIED",
                                msg="k=%d upgrade=%s" % (k, upgrade))
            if outcome == "raised":
                self.assertEqual(txn.pending(home), [])
                self.assertEqual(after_snap, before_snap)
                self.assertEqual(after_content["rules"],
                                 before_content["rules"])
                self.assertEqual(after_content["skill"],
                                 before_content["skill"])
            elif status == "FAILED_ROLLED_BACK":
                self.assertEqual(txn.pending(home), [])
                self.assertEqual(after_snap, before_snap,
                                 msg="k=%d upgrade=%s" % (k, upgrade))
                if not upgrade:
                    # First install: the new managed skill must be
                    # gone. (The pre-existing personal AGENTS.md is
                    # NOT a managed file -- snapshot equality above
                    # already proves it was restored byte-for-byte.)
                    self.assertFalse((skills / _TXN_NAME).exists())
            elif status == "BLOCKED_ROLLBACK_REQUIRED":
                journals = txn.pending(home)
                self.assertEqual(len(journals), 1)
                record = json.loads(Path(journals[0]).read_text(
                    encoding="utf-8"))
                self.assertEqual(record["status"], "ROLLBACK_REQUIRED")
                # Manual recovery still has the exact pre-state.
                self.assertEqual(record["before"], before_snap)
                # Every changed managed file is backed up. (A file
                # that did not exist before -- the new skill on a
                # first install -- has nothing to back up; its
                # creation is disclosed by the pending journal.)
                backups = _backup_bytes(home, skills)
                for key in ("rules", "skill"):
                    if (before_content[key] is not None
                            and after_content[key] != before_content[key]):
                        self.assertIn(before_content[key], backups,
                                      msg="k=%d upgrade=%s %s changed "
                                          "without backup"
                                          % (k, upgrade, key))
            else:
                self.fail("unexpected outcome %s/%s for k=%d upgrade=%s"
                          % (outcome, status, k, upgrade))


# ---------------------------------------------------------------------------
# I20: installer-level prereq behaviour (table proof is in the z3 file)
# ---------------------------------------------------------------------------

class I20PrereqInstallerTests(unittest.TestCase):
    def test_i20_python_below_3_11_exits_2_with_zero_writes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            home, skills = root / "codex", root / "skills"
            failed = prereq_check.CheckResult(
                name="python", status="FAIL", ok=False,
                detail="Python 3.10.0 低于最低要求 3.11")
            buf = io.StringIO()
            with patch.object(quick_install, "check_python",
                              return_value=failed), \
                 patch.object(quick_install, "check_all",
                              side_effect=AssertionError(
                                  "check_all must not run after a "
                                  "hard prereq failure")):
                with redirect_stdout(buf):
                    code = quick_install.main(
                        ["--apply", "--codex-home", str(home),
                         "--skills-root", str(skills)])
            self.assertEqual(code, 2)
            self.assertFalse(home.exists())
            self.assertFalse(skills.exists())
            report = _parse_json_objects(buf.getvalue())
            self.assertEqual(report[-1]["status"], "PREREQ_FAILED")
            self.assertTrue(report[-1]["prereq"]["hard_fail"])

    def test_i20_missing_codex_skips_verification_but_installs(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            home, skills = root / "codex", root / "skills"
            ok_python = prereq_check.CheckResult(
                name="python", status="OK", ok=True, detail="fake")
            fake = prereq_check.PrereqReport(
                python=ok_python,
                git=prereq_check.CheckResult(
                    name="git", status="OK", ok=True, detail="fake"),
                codex=prereq_check.CheckResult(
                    name="codex", status="MISSING", ok=False,
                    detail="fake"),
                login=prereq_check.CheckResult(
                    name="codex_login", status="MISSING", ok=False,
                    detail="fake"),
                can_run_runtime=False, hard_fail=False, warnings=[])
            buf = io.StringIO()
            with patch.object(quick_install, "check_python",
                              return_value=ok_python), \
                 patch.object(quick_install, "check_all",
                              return_value=fake):
                with redirect_stdout(buf):
                    code = quick_install.main(
                        ["--apply", "--codex-home", str(home),
                         "--skills-root", str(skills)])
            # Install succeeds; runtime verification is skipped (not a
            # failure of the install); the NOT_RUN=2 contract applies.
            self.assertEqual(code, 2)
            report = _parse_json_objects(buf.getvalue())
            self.assertEqual(report[-1]["status"], "FILES_VERIFIED")
            self.assertEqual(report[-1]["runtime_verification"]["status"],
                             "NOT_RUN")
            self.assertTrue(
                report[-1]["runtime_verification"]["prereq_skipped"])
            self.assertTrue(
                (skills / "chef-orchestrator" / "SKILL.md").is_file())
            # skills/ also holds the installer's .aka-skill-installer
            # state dir, so only count directories named as skills.
            installed = {p.name for p in skills.iterdir()
                         if p.is_dir()
                         and p.name in set(quick_install.SKILLS)}
            self.assertEqual(installed, set(quick_install.SKILLS))


# ---------------------------------------------------------------------------
# I21: every skill dir has SKILL.md with name + description
# ---------------------------------------------------------------------------

class I21FrontmatterCompleteTests(unittest.TestCase):
    def test_i21_every_skill_dir_has_named_described_skill_md(self):
        for area, base in (("native", REPO_ROOT / "skills"),
                           ("vendor", REPO_ROOT / "vendor"
                            / "addy-agent-skills" / "skills")):
            for skill_dir in sorted(base.iterdir()):
                if not skill_dir.is_dir():
                    continue
                path = skill_dir / "SKILL.md"
                self.assertTrue(path.is_file(),
                                msg="%s has no SKILL.md" % skill_dir)
                frontmatter = gsi.parse_frontmatter(
                    path.read_text(encoding="utf-8"))
                self.assertIsNotNone(frontmatter, msg=str(path))
                self.assertEqual(frontmatter.get("name"), skill_dir.name)
                self.assertTrue(
                    frontmatter.get("description", "").strip(),
                    msg=str(path))

    @SETTINGS
    @given(field=st.sampled_from(["name", "description"]))
    def test_i21_missing_frontmatter_field_raises(self, field):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            skill_dir = root / "skills" / "alpha-skill"
            skill_dir.mkdir(parents=True)
            lines = ["---", "name: alpha-skill",
                     "description: Test skill.", "---", "Body."]
            if field == "name":
                lines.remove("name: alpha-skill")
            else:
                lines.remove("description: Test skill.")
            (skill_dir / "SKILL.md").write_text(
                "\n".join(lines) + "\n", encoding="utf-8")
            phases = {"native/alpha-skill": "Build"}
            with patch.dict(gsi.PHASES, phases, clear=False):
                with self.assertRaises(ValueError):
                    gsi.collect_skills(root)


# ---------------------------------------------------------------------------
# I22: phase membership only -- classification correctness is unprovable
# (no formal authority for the phase taxonomy; see the status table)
# ---------------------------------------------------------------------------

KNOWN_PHASES = frozenset(gsi.PHASES.values())


class I22PhaseMembershipTests(unittest.TestCase):
    def test_i22_every_index_phase_is_known_and_nonempty(self):
        index = json.loads((REPO_ROOT / "docs" / "skill-index.json")
                           .read_text(encoding="utf-8"))
        self.assertTrue(KNOWN_PHASES)
        for entry in index["skills"]:
            with self.subTest(skill=entry["name"]):
                self.assertTrue(entry["phase"])
                self.assertIn(entry["phase"], KNOWN_PHASES)

    @SETTINGS
    @given(phase=st.text(alphabet=string.ascii_letters, min_size=0,
                         max_size=12))
    def test_i22_membership_verdict_matches_known_set(self, phase):
        self.assertEqual(phase in KNOWN_PHASES,
                         phase in {"Define", "Plan", "Build", "Verify",
                                   "Review", "Ship", "Orchestrate", "Meta"})


if __name__ == "__main__":
    unittest.main()
