"""Offline checks for the brand-neutral Visual Design Skill V0.1 contract."""
from pathlib import Path
import hashlib
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "visual-design" / "SKILL.md"
TEMPLATE = ROOT / "skills" / "visual-design" / "references" / "decision-record.md"


class VisualDesignSkillContract(unittest.TestCase):
    def test_skill_exists_and_has_frontmatter(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        self.assertIn("name: visual-design", text)
        self.assertIn("description:", text)

    def test_workflow_stages_and_honest_qa(self):
        text = SKILL.read_text(encoding="utf-8").lower()
        for item in ("perceive", "reason", "execute", "verify", "style dna", "not_run", "reduced-motion", "brand-neutral"):
            with self.subTest(item=item):
                self.assertIn(item, text)

    def test_decision_record_has_evidence_and_statuses(self):
        text = TEMPLATE.read_text(encoding="utf-8")
        for item in ("Design Decision Record", "Style DNA", "Evidence", "NOT_RUN", "SUBJECTIVE_REVIEW", "Independent reviewer"):
            with self.subTest(item=item):
                self.assertIn(item.lower(), text.lower())


    def test_visual_design_has_16px_floor_and_real_field_validation_gate(self):
        text = SKILL.read_text(encoding="utf-8").lower()
        self.assertIn("16px", text)
        self.assertNotIn("14px minimum rule", text)
        self.assertNotIn("at least 14px", text)
        self.assertIn("real-project field validation remains pending", text)
        self.assertIn("real-project field validation remains pending", text)
        self.assertIn("required before production acceptance", text)

    def test_visual_design_index_matches_frontmatter_and_digest(self):
        text = SKILL.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        frontmatter = text.split("---", 2)[1]
        description_line = next(line for line in frontmatter.splitlines() if line.startswith("description:"))
        description = description_line.split(":", 1)[1].strip()
        normalized = " ".join(description.split())
        first_sentence = normalized.split(". ", 1)[0].strip()
        if not first_sentence.endswith("."):
            first_sentence += "."
        trigger_start = description.lower().find("use when")
        triggers = " ".join(description[trigger_start:].strip().split()) if trigger_start >= 0 else ""
        if len(triggers) > 300:
            triggers = triggers[:300].rsplit(" ", 1)[0] + " …"
        index = json.loads((ROOT / "docs" / "skill-index.json").read_text(encoding="utf-8"))
        bundled_index = json.loads((ROOT / "skills" / "chef-orchestrator" / "references" / "skill-index.json").read_text(encoding="utf-8"))
        self.assertEqual(bundled_index, index)
        entry = next(item for item in index["skills"] if item["name"] == "visual-design")
        self.assertEqual(entry["description"], first_sentence)
        self.assertEqual(entry["triggers"], triggers)
        self.assertEqual(entry["sha256"], hashlib.sha256(text.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    unittest.main()
