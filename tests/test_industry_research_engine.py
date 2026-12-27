"""Tests for the industry research evidence validator."""
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "industry-research-engine" / "scripts" / "research_evidence.py"
NAMESPACE = {"__name__": "industry_research_evidence"}
exec(compile(SCRIPT.read_text(encoding="utf-8"), str(SCRIPT), "exec"), NAMESPACE)
validate_brief = NAMESPACE["validate_brief"]
main = NAMESPACE["main"]


def valid_brief():
    return {
        "schema_version": 1,
        "research_id": "food-processing-us-2026",
        "topic": "Cold-chain automation adoption",
        "industry": "Food processing",
        "geography": "United States",
        "time_window": "2024-01-01 to 2026-12-27",
        "audience": "operations leadership",
        "decision_context": "Evaluate whether to pilot warehouse automation",
        "as_of": "2026-12-27",
        "sources": [
            {
                "id": "S1", "title": "Official statistics", "publisher": "Agency A",
                "url": "https://agency-a.gov/report", "published_at": "2026-10-01",
                "accessed_at": "2026-12-27", "source_type": "government",
                "independence_group": "agency-a.gov"
            },
            {
                "id": "S2", "title": "Industry survey", "publisher": "Institute B",
                "url": "https://institute-b.org/survey", "published_at": "2026-09-15",
                "accessed_at": "2026-12-27", "source_type": "academic",
                "independence_group": "institute-b.org"
            }
        ],
        "claims": [
            {
                "id": "C1", "text": "The adoption rate increased in the period.",
                "claim_type": "fact", "source_ids": ["S1", "S2"],
                "confidence": 0.85, "status": "supported", "materiality": "high"
            }
        ]
    }


class ResearchEvidenceTests(unittest.TestCase):
    def test_independent_high_materiality_claim_is_ready_for_human_review(self):
        result = validate_brief(valid_brief())
        self.assertEqual(result["status"], "READY_FOR_HUMAN_REVIEW")
        self.assertEqual(result["summary"]["source_count"], 2)
        self.assertEqual(result["summary"]["independent_source_groups"], 2)
        self.assertEqual(result["claims"][0]["independent_source_groups"], 2)
        self.assertFalse(result["errors"])
        self.assertFalse(result["warnings"])
        self.assertIn("URL reachability", result["limitations"][0])

    def test_high_materiality_single_source_claim_is_blocked(self):
        brief = valid_brief()
        brief["claims"][0]["source_ids"] = ["S1"]
        result = validate_brief(brief)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("two independent source groups" in error for error in result["errors"]))

    def test_copied_or_same_group_sources_do_not_count_as_independent(self):
        brief = valid_brief()
        brief["sources"][1]["independence_group"] = "agency-a.gov"
        result = validate_brief(brief)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("two independent source groups" in error for error in result["errors"]))

    def test_duplicate_source_ids_and_unknown_citations_are_blocked(self):
        brief = valid_brief()
        brief["sources"].append(dict(brief["sources"][0]))
        brief["claims"][0]["source_ids"] = ["S1", "MISSING"]
        result = validate_brief(brief)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("duplicate source ID" in error for error in result["errors"]))
        self.assertTrue(any("unknown IDs" in error for error in result["errors"]))

    def test_unverified_claim_is_not_promoted_to_fact(self):
        brief = valid_brief()
        brief["claims"][0].update(status="unverified", source_ids=[], confidence=0.2)
        result = validate_brief(brief)
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        self.assertTrue(any("remains unverified" in warning for warning in result["warnings"]))

    def test_rejects_non_https_url_and_invalid_confidence(self):
        brief = valid_brief()
        brief["sources"][0]["url"] = "http://agency-a.gov/report"
        brief["claims"][0]["confidence"] = 1.5
        result = validate_brief(brief)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("HTTPS URL" in error for error in result["errors"]))
        self.assertTrue(any("from 0 to 1" in error for error in result["errors"]))

    def test_rejects_future_access_date(self):
        brief = valid_brief()
        brief["sources"][0]["accessed_at"] = "2027-01-01"
        result = validate_brief(brief)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("later than research as_of" in error for error in result["errors"]))

    def test_malformed_enum_and_url_types_return_blocked_instead_of_crashing(self):
        brief = valid_brief()
        brief["sources"][0]["source_type"] = []
        brief["sources"][1]["url"] = "https://[malformed"
        brief["claims"][0]["claim_type"] = {}
        brief["claims"][0]["status"] = []
        brief["claims"][0]["materiality"] = []
        result = validate_brief(brief)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("source_type" in error for error in result["errors"]))
        self.assertTrue(any("malformed URL" in error for error in result["errors"]))
        self.assertTrue(any("claim_type" in error for error in result["errors"]))
        self.assertTrue(any("status" in error for error in result["errors"]))
        self.assertTrue(any("materiality" in error for error in result["errors"]))

    def test_brief_schema_and_starter_template_are_valid_json(self):
        root = Path(__file__).resolve().parents[1] / "skills" / "industry-research-engine"
        schema = json.loads((root / "references" / "research-brief.schema.json").read_text(encoding="utf-8"))
        template = json.loads((root / "assets" / "industry-research-brief.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["properties"]["schema_version"]["const"], 1)
        self.assertEqual(validate_brief(template)["status"], "REVIEW_REQUIRED")

    def test_cli_writes_new_report_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "brief.json"
            output = root / "report.json"
            source.write_text(json.dumps(valid_brief()), encoding="utf-8")
            self.assertEqual(main(["validate", str(source), "--output", str(output)]), 0)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "READY_FOR_HUMAN_REVIEW")
            self.assertEqual(main(["validate", str(source), "--output", str(output)]), 2)

    def test_cli_rejects_symlink_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "brief.json"
            link = root / "linked.json"
            source.write_text(json.dumps(valid_brief()), encoding="utf-8")
            try:
                link.symlink_to(source)
            except (OSError, NotImplementedError):
                self.skipTest("symlink creation is unavailable on this host")
            self.assertEqual(main(["validate", str(link)]), 2)


if __name__ == "__main__":
    unittest.main()
