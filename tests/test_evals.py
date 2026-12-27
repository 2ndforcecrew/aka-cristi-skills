"""Evals regression tests; deterministic, no LLM, no network.

Two layers:

1. Fixture tests (green now): synthetic skills and orchestrator
   text prove the runner logic itself — section aliases, frontmatter
   parsing, routing matching, exit-code contract.

2. Final-state gates for the real repo: 40 skills (15 format-standard
   with all six structure concepts, 25 legacy-format with frontmatter
   only), every routing case resolved by chef-orchestrator, and the
   generated index covering all 40. These gates are green on main; a
   failure here is a todo list, not a broken runner — do not weaken
   the assertions to force green.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from evals.run_evals import (
    EXPECTED_FINAL_SKILLS,
    LEGACY_FORMAT_SKILLS,
    check_index_coverage,
    check_legacy_frontmatter,
    check_routing,
    check_skill_structure,
    load_routing_cases,
    orchestrator_mentions_skill,
    run_all,
)
from tools.generate_skill_index import build_index, render

REPO_ROOT = Path(__file__).resolve().parents[1]
CASES_PATH = REPO_ROOT / "evals" / "routing-cases.json"
INDEX_PATH = REPO_ROOT / "docs" / "skill-index.json"

# Format-standard skills that carry routing cases (3 each, except
# interview-me which carries a 4th: its converted case merged in
# 2026-12-10). The gap is closed: awwwards-web-design,
# chef-control-center and dual-engine-routing now have cases too.
FORMAT_STANDARD_WITH_CASES = (
    "awwwards-web-design",
    "business-automation-engine",
    "character-film-studio",
    "chef-control-center",
    "chef-orchestrator",
    "dual-engine-routing",
    "verified-change-loop",
    "feature-journey-map",
    "skill-evaluation-gate",
    "visual-design",
    "gsap-animation-engineering",
    "st-web-design",
    "industry-research-engine",
    "interview-me",
    "premium-commercial-web-design",
)

CONFORMING_SKILL = """---
name: demo-skill
description: Do demo work. Use when a demo is needed.
---

# Demo Skill

## Overview

Demo overview text.

## When to Use

When a demo is needed.

## Process

1. Do the demo.

## Common Rationalizations

| Rationalization | Rebuttal |
| --- | --- |
| Skip it | No. |

## Red Flags

- Skipping verification.

## Verification

- Tests pass.
"""

# Standard headings (docs/skill-format.md) but a description
# without "Use when" — the missing trigger language is a soft
# recommendation only, never a hard failure.
STANDARD_NO_USE_WHEN_SKILL = """---
name: demo-skill
description: Do demo work.
---

# Demo Skill

## Overview

Demo overview text.

## When to Use

When a demo is needed.

## Process

1. Do the demo.

## Common Rationalizations

| Rationalization | Rebuttal |
| --- | --- |
| Skip it | No. |

## Red Flags

- Skipping verification.

## Verification

- Tests pass.
"""


def make_skill(root, name, body):
    root = Path(root) / name
    root.mkdir(parents=True, exist_ok=True)
    (root / "SKILL.md").write_text(body, encoding="utf-8")
    return root


class RoutingCasesTests(unittest.TestCase):
    def test_cases_cover_expected_skills(self):
        cases = load_routing_cases(CASES_PATH)
        by_skill = Counter(c["expected_skill"] for c in cases)
        # interview-me carries 4 cases: 3 native (route-im-*) plus the
        # converted case (route-v-interview-001) merged in 2026-12-10.
        for skill in FORMAT_STANDARD_WITH_CASES:
            self.assertEqual(
                by_skill.get(skill, 0), 4 if skill == "interview-me" else 3, skill
            )
        for skill in LEGACY_FORMAT_SKILLS:
            self.assertEqual(by_skill.get(skill, 0), 1, skill)
        self.assertEqual(
            sorted(by_skill),
            sorted(set(FORMAT_STANDARD_WITH_CASES) | set(LEGACY_FORMAT_SKILLS)),
            "no unexpected skills",
        )

    def test_routing_cases_total_71(self):
        cases = load_routing_cases(CASES_PATH)
        self.assertEqual(len(cases), 71)

    def test_bad_cases_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "cases.json"
            bad.write_text(
                json.dumps(
                    [{"id": "x", "intent": "y", "expected_skill": "z"}]
                ),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                load_routing_cases(bad)


class StructureCheckFixtureTests(unittest.TestCase):
    def test_fully_conforming_skill_passes(self):
        with tempfile.TemporaryDirectory() as d:
            result = check_skill_structure(make_skill(d, "demo-skill", CONFORMING_SKILL))
        self.assertTrue(result["ok"])
        self.assertEqual(result["missing"], [])
        self.assertTrue(result["frontmatter"]["description_has_use_when"])

    def test_standard_headings_pass_and_missing_use_when_is_soft_only(self):
        with tempfile.TemporaryDirectory() as d:
            result = check_skill_structure(make_skill(d, "demo-skill", STANDARD_NO_USE_WHEN_SKILL))
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["missing"], [])
        self.assertFalse(result["frontmatter"]["description_has_use_when"])
        self.assertEqual(len(result["recommendations"]), 1)

    def test_missing_sections_reported_exactly(self):
        body = CONFORMING_SKILL.replace("## Common Rationalizations\n\n| Rationalization | Rebuttal |\n| --- | --- |\n| Skip it | No. |\n\n", "").replace("## Red Flags\n\n- Skipping verification.\n\n", "")
        with tempfile.TemporaryDirectory() as d:
            result = check_skill_structure(make_skill(d, "demo-skill", body))
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["missing"], ["common-rationalizations", "red-flags"]
        )

    def test_missing_frontmatter_name_fails(self):
        body = CONFORMING_SKILL.replace("name: demo-skill\n", "")
        with tempfile.TemporaryDirectory() as d:
            result = check_skill_structure(make_skill(d, "demo-skill", body))
        self.assertFalse(result["ok"])
        self.assertFalse(result["frontmatter"]["name_ok"])

    def test_safety_gates_does_not_count_as_verification(self):
        # Deliberate alias-map decision: safety constraints are not
        # verification evidence (see evals/run_evals.py docstring).
        body = CONFORMING_SKILL.replace("## Verification\n\n- Tests pass.\n", "## Safety gates\n\n- Be careful.\n")
        with tempfile.TemporaryDirectory() as d:
            result = check_skill_structure(make_skill(d, "demo-skill", body))
        self.assertFalse(result["ok"])
        self.assertEqual(result["missing"], ["verification"])

    def test_missing_skill_dir_reports_all_concepts_missing(self):
        with tempfile.TemporaryDirectory() as d:
            result = check_skill_structure(Path(d) / "nope")
        self.assertFalse(result["ok"])
        self.assertEqual(
            result["missing"],
            ["overview", "when-to-use", "process", "common-rationalizations",
             "red-flags", "verification"],
        )


class RoutingCheckFixtureTests(unittest.TestCase):
    def _fixture(self, d):
        skills_dir = Path(d) / "skills"
        make_skill(skills_dir, "alpha-skill", CONFORMING_SKILL.replace("demo-skill", "alpha-skill"))
        make_skill(skills_dir, "beta-skill", CONFORMING_SKILL.replace("demo-skill", "beta-skill"))
        make_skill(skills_dir, "delta-skill", CONFORMING_SKILL.replace("demo-skill", "delta-skill"))
        orchestrator = Path(d) / "orchestrator.md"
        orchestrator.write_text(
            "## Suggested complementary Skills\n"
            "- `alpha-skill` for A.\n"
            "- `beta-skill` for B.\n",
            encoding="utf-8",
        )
        return skills_dir, orchestrator

    def test_mentioned_skill_passes_and_unmentioned_fails(self):
        with tempfile.TemporaryDirectory() as d:
            skills_dir, orchestrator = self._fixture(d)
            cases = [
                {"id": "c1", "intent": "a", "expected_skill": "alpha-skill", "notes": "n"},
                {"id": "c2", "intent": "b", "expected_skill": "delta-skill", "notes": "n"},
            ]
            results = check_routing(skills_dir, orchestrator, cases)
        self.assertTrue(results[0]["ok"])
        self.assertEqual(results[0]["reason"], "routed")
        self.assertFalse(results[1]["ok"])
        self.assertEqual(results[1]["reason"], "not-routed-by-chef-orchestrator")

    def test_unknown_skill_fails_as_not_found(self):
        with tempfile.TemporaryDirectory() as d:
            skills_dir, orchestrator = self._fixture(d)
            cases = [
                {"id": "c1", "intent": "g", "expected_skill": "ghost-skill", "notes": "n"},
            ]
            results = check_routing(skills_dir, orchestrator, cases)
        self.assertFalse(results[0]["ok"])
        self.assertEqual(results[0]["reason"], "skill-not-found")


class RunnerCliTests(unittest.TestCase):
    def _fixture_repo(self, d, with_red_flags=True):
        # A complete fixture repo: all 39 final skills, each fully
        # conforming, plus a generated index. run_all hard-fails on an
        # expected skill that is absent and on a missing/stale index,
        # so a partial fixture would (correctly) exit 1.
        root = Path(d)
        skills_dir = root / "skills"
        for name in EXPECTED_FINAL_SKILLS:
            body = CONFORMING_SKILL.replace("demo-skill", name)
            if name == "chef-orchestrator":
                body = body.replace(
                    "## Overview\n\nDemo overview text.",
                    "## Overview\n\nRoute work; see `verified-change-loop` for fixes.",
                )
            if not with_red_flags:
                body = body.replace("## Red Flags\n\n- Skipping verification.\n\n", "")
            make_skill(skills_dir, name, body)
        cases = [
            {"id": "c1", "intent": "fix this bug and prove it",
             "expected_skill": "verified-change-loop", "notes": "n"},
        ]
        cases_path = root / "evals" / "routing-cases.json"
        cases_path.parent.mkdir(parents=True, exist_ok=True)
        cases_path.write_text(json.dumps({"cases": cases}), encoding="utf-8")
        index_path = root / "docs" / "skill-index.json"
        index_path.parent.mkdir(parents=True, exist_ok=True)
        index_path.write_text(render(build_index(root)), encoding="utf-8")
        return root, cases_path

    def _run_cli(self, root, cases_path):
        return subprocess.run(
            [sys.executable, "-m", "evals.run_evals",
             "--root", str(root), "--cases", str(cases_path)],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=60,
        )

    def test_cli_exits_zero_for_conforming_fixture_repo(self):
        with tempfile.TemporaryDirectory() as d:
            root, cases_path = self._fixture_repo(d, with_red_flags=True)
            proc = self._run_cli(root, cases_path)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_cli_exits_one_when_red_flags_missing(self):
        with tempfile.TemporaryDirectory() as d:
            root, cases_path = self._fixture_repo(d, with_red_flags=False)
            proc = self._run_cli(root, cases_path)
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn("red-flags", proc.stdout)


class RepoFinalStateTests(unittest.TestCase):
    """Final-state gates for the real repo.

    These must stay green. A failure here itemises exactly what is
    still missing, so a failure is a todo list, not a broken
    runner — do not weaken the assertions to force green.
    """

    def test_repo_structure_final_state(self):
        report = run_all(REPO_ROOT)
        failures = {
            s["skill"]: s["missing"] for s in report["structures"] if not s["ok"]
        }
        self.assertEqual(failures, {}, msg=f"structure gaps: {failures}")

    def test_repo_routing_final_state(self):
        report = run_all(REPO_ROOT)
        failures = [
            (r["id"], r["expected_skill"], r["reason"])
            for r in report["routing"]
            if not r["ok"]
        ]
        self.assertEqual(failures, [], msg=f"routing gaps: {failures}")

    def test_repo_index_final_state(self):
        report = run_all(REPO_ROOT)
        self.assertTrue(report["index"]["ok"], msg=f"index gaps: {report['index']['problems']}")


# A legacy-format skill body with frontmatter only — no standard
# sections at all. The evals check frontmatter, not sections:
# that is the Option A exemption (docs/dedup-decisions.md §4).
LEGACY_MINIMAL_SKILL = """---
name: vdemo-skill
description: Do legacy demo work. Use when a legacy demo is needed.
---

# Legacy Demo Skill

Some prose, no standard sections.
"""


class LegacyFrontmatterFixtureTests(unittest.TestCase):
    def test_frontmatter_only_skill_passes(self):
        with tempfile.TemporaryDirectory() as d:
            result = check_legacy_frontmatter(
                make_skill(d, "vdemo-skill", LEGACY_MINIMAL_SKILL)
            )
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["problems"], [])
        self.assertTrue(result["frontmatter"]["description_has_use_when"])

    def test_name_must_match_directory(self):
        body = LEGACY_MINIMAL_SKILL.replace("name: vdemo-skill", "name: other-skill")
        with tempfile.TemporaryDirectory() as d:
            result = check_legacy_frontmatter(make_skill(d, "vdemo-skill", body))
        self.assertFalse(result["ok"])
        self.assertIn("!= directory", result["problems"][0])

    def test_missing_use_when_is_soft_only(self):
        body = LEGACY_MINIMAL_SKILL.replace(
            "description: Do legacy demo work. Use when a legacy demo is needed.",
            "description: Do legacy demo work.",
        )
        with tempfile.TemporaryDirectory() as d:
            result = check_legacy_frontmatter(make_skill(d, "vdemo-skill", body))
        self.assertTrue(result["ok"], result)
        self.assertEqual(len(result["recommendations"]), 1)


class IndexFixtureTests(unittest.TestCase):
    # Fixture skills use real PHASES-covered names (native interview-me
    # and test-driven-development): generate_skill_index raises on
    # any collected skill without a PHASES entry, so demo names that
    # are not in the taxonomy cannot be used to build an index.
    def _fixture_repo(self, d):
        root = Path(d)
        make_skill(
            root / "skills",
            "interview-me",
            CONFORMING_SKILL.replace("demo-skill", "interview-me"),
        )
        make_skill(
            root / "skills",
            "test-driven-development",
            LEGACY_MINIMAL_SKILL.replace(
                "vdemo-skill", "test-driven-development"
            ),
        )
        index_path = root / "docs" / "skill-index.json"
        index_path.parent.mkdir(parents=True, exist_ok=True)
        index_path.write_text(render(build_index(root)), encoding="utf-8")
        return root, index_path

    def test_missing_phase_raises(self):
        # A collected skill with no PHASES entry must fail loud, never
        # land in the index with a silent empty phase (WP4 issue 2).
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            make_skill(root / "skills", "demo-skill", CONFORMING_SKILL)
            with self.assertRaises(ValueError) as ctx:
                build_index(root)
        self.assertIn("no routing phase", str(ctx.exception))
        self.assertIn("native/demo-skill", str(ctx.exception))

    def test_generated_index_covers_fixture_repo(self):
        with tempfile.TemporaryDirectory() as d:
            root, index_path = self._fixture_repo(d)
            result = check_index_coverage(root, index_path)
        self.assertTrue(result["ok"], result["problems"])
        self.assertEqual(result["counts"], {"native": 2, "index_entries": 2})

    def test_crlf_line_endings_do_not_break_hash_check(self):
        # Windows checkout converts LF to CRLF (git autocrlf). The index
        # records hashes of LF-normalised text (generate_skill_index reads
        # in text mode), so the verifier must hash the same normalised
        # content, not raw disk bytes — otherwise every skill mismatches
        # on Windows (CI: test (windows-latest) failed on all skills).
        with tempfile.TemporaryDirectory() as d:
            root, index_path = self._fixture_repo(d)
            for skill_path in (
                root / "skills" / "interview-me" / "SKILL.md",
                root / "skills" / "test-driven-development" / "SKILL.md",
            ):
                # Read via read_text first: on Windows the fixture files
                # are already CRLF on disk (text-mode writes), so a raw
                # byte-level \n -> \r\n replace would double-convert
                # \r\n into \r\r\n and the check would (correctly) fail
                # on genuinely different content. Normalise to LF first,
                # then write pure CRLF — exactly what a Windows checkout
                # produces — on every platform.
                text = skill_path.read_text(encoding="utf-8")
                skill_path.write_bytes(
                    text.replace("\n", "\r\n").encode("utf-8")
                )
            result = check_index_coverage(root, index_path)
        self.assertTrue(result["ok"], result["problems"])

    def test_tampered_skill_file_fails_hash_check(self):
        with tempfile.TemporaryDirectory() as d:
            root, index_path = self._fixture_repo(d)
            skill = root / "skills" / "test-driven-development" / "SKILL.md"
            skill.write_text(
                skill.read_text(encoding="utf-8") + "\nTampered.\n",
                encoding="utf-8",
            )
            result = check_index_coverage(root, index_path)
        self.assertFalse(result["ok"])
        self.assertTrue(
            any("sha256 mismatch" in p for p in result["problems"]),
            result["problems"],
        )

    def test_missing_index_entry_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            root, index_path = self._fixture_repo(d)
            index = json.loads(index_path.read_text(encoding="utf-8"))
            index["skills"] = [
                s for s in index["skills"] if s["name"] != "test-driven-development"
            ]
            index_path.write_text(json.dumps(index), encoding="utf-8")
            result = check_index_coverage(root, index_path)
        self.assertFalse(result["ok"])
        self.assertTrue(
            any(
                "index missing skill: test-driven-development" in p
                for p in result["problems"]
            ),
            result["problems"],
        )


class IndexFinalStateTests(unittest.TestCase):
    """Final-state gates for the generated index and routing table."""

    def test_chef_routing_names_all_40_skills(self):
        index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        chef_text = (
            REPO_ROOT / "skills" / "chef-orchestrator" / "SKILL.md"
        ).read_text(encoding="utf-8")
        missing = [
            f"{e['source']}/{e['name']}"
            for e in index["skills"]
            if not orchestrator_mentions_skill(chef_text, e["name"])
        ]
        self.assertEqual(missing, [], msg=f"chef routing table misses: {missing}")

    def test_every_index_entry_has_phase(self):
        # PHASES coverage lock (WP4 issue 2): every collected skill
        # must carry a non-empty routing phase; a missing entry raises
        # in build_index (see test_missing_phase_raises), this gate
        # pins the real repo at 38/38.
        index = build_index(REPO_ROOT)
        self.assertEqual(len(index["skills"]), 40)
        missing = [
            f"{e['source']}/{e['name']}"
            for e in index["skills"]
            if not e["phase"]
        ]
        self.assertEqual(missing, [], msg=f"skills without phase: {missing}")

    def test_skill_index_is_fresh(self):
        proc = subprocess.run(
            [sys.executable, "tools/generate_skill_index.py", "--check"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
