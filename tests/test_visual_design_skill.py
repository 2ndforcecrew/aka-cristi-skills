"""Offline checks for the brand-neutral Visual Design Skill V0.1 contract."""
from pathlib import Path
import hashlib
import json
import re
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


    def test_visual_design_keeps_16px_floor_and_field_validation_gate(self):
        text = SKILL.read_text(encoding="utf-8").lower()
        self.assertIn("16px", text)
        self.assertNotIn("14px", text)
        self.assertIn("field validation remains pending", text)
        self.assertIn("field validation on real website, poster/editorial and brand-identity briefs remains required", text)


    def test_skill_index_matches_visual_design_frontmatter_and_digest(self):
        text = SKILL.read_text(encoding="utf-8")
        frontmatter = re.match(r"^---\\s*\\n(.*?)\\n---\\s*\\n", text, re.DOTALL)
        self.assertIsNotNone(frontmatter)
        description_match = re.search(r"^description:\\s*(.*)$", frontmatter.group(1), re.MULTILINE)
        self.assertIsNotNone(description_match)
        description = description_match.group(1).strip()
        normalized = " ".join(description.split())
        first_sentence = re.split(r"\\.\\s+", normalized, maxsplit=1)[0].strip()
        if not first_sentence.endswith("."):
            first_sentence += "."
        trigger_match = re.search(r"use when\\b", description, re.IGNORECASE)
        triggers = " ".join(description[trigger_match.start():].strip().split()) if trigger_match else ""
        if len(triggers) > 300:
            triggers = triggers[:300].rsplit(" ", 1)[0] + " …"

        index = json.loads((ROOT / "docs" / "skill-index.json").read_text(encoding="utf-8"))
        entry = next(item for item in index["skills"] if item["name"] == "visual-design")
        self.assertEqual(entry["description"], first_sentence)
        self.assertEqual(entry["triggers"], triggers)
        self.assertEqual(entry["sha256"], hashlib.sha256(text.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    unittest.main()
