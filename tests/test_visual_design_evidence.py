"""Contract tests for Visual Design Skill evidence ledger validation."""
import unittest
from tools.visual_design_evidence import validate


class EvidenceLedgerTests(unittest.TestCase):
    def base(self):
        return {
            "artifact": "fixtures/site/index.html",  # synthetic fixture path; no such file in the repo
            "medium": "web",
            "checks": [
                {"name": name, "status": "NOT_RUN", "method": "Browser inspection", "limitation": "Browser not available"}
                for name in ("responsive", "keyboard", "reduced-motion")
            ],
        }

    def test_valid_unverified_ledger(self):
        self.assertEqual(validate(self.base()), [])

    def test_verified_requires_evidence(self):
        data = self.base()
        data["checks"][0] = {"name": "responsive", "status": "VERIFIED", "method": "Browser"}
        self.assertTrue(any("requires evidence" in e for e in validate(data)))

    def test_no_false_interactive_coverage(self):
        data = self.base()
        data["checks"].pop()
        self.assertTrue(any("reduced-motion" in e for e in validate(data)))

    def test_failed_requires_limitation(self):
        data = self.base()
        data["checks"][0] = {"name": "responsive", "status": "FAILED", "method": "Browser"}
        self.assertTrue(any("requires limitation" in e for e in validate(data)))

    def test_duplicate_checks_rejected(self):
        data = self.base()
        data["checks"].append(data["checks"][0].copy())
        self.assertTrue(any("Duplicate" in e for e in validate(data)))

    def test_unhashable_status_is_reported_not_raised(self):
        data = self.base()
        data["checks"][0]["status"] = {"unexpected": "object"}
        self.assertTrue(any("status invalid" in e for e in validate(data)))

    def test_non_string_medium_is_reported_not_raised(self):
        data = self.base()
        data["medium"] = ["web"]
        self.assertTrue(any("medium must be a nonempty string" in e for e in validate(data)))

    def test_duplicate_names_are_normalized(self):
        data = self.base()
        duplicate = data["checks"][0].copy()
        duplicate["name"] = " Responsive "
        data["checks"].append(duplicate)
        self.assertTrue(any("Duplicate check" in e for e in validate(data)))

    def test_not_run_requires_nonempty_string_limitation(self):
        data = self.base()
        data["checks"][0]["limitation"] = []
        self.assertTrue(any("requires limitation" in e for e in validate(data)))

    def test_interactive_medium_and_names_are_case_insensitive(self):
        data = self.base()
        data["medium"] = " WEB "
        for check in data["checks"]:
            check["name"] = check["name"].upper()
        self.assertEqual(validate(data), [])

    def test_subjective_review_requires_evidence(self):
        data = self.base()
        data["checks"][0] = {
            "name": "responsive",
            "status": "SUBJECTIVE_REVIEW",
            "method": "Independent reviewer",
        }
        self.assertTrue(any("SUBJECTIVE_REVIEW requires evidence" in e for e in validate(data)))

    def test_subjective_review_accepts_evidence_reference(self):
        data = self.base()
        data["checks"][0] = {
            "name": "responsive",
            "status": "SUBJECTIVE_REVIEW",
            "method": "Independent reviewer",
            "evidence": "review.md#L12",
        }
        self.assertEqual(validate(data), [])

    def test_verified_requires_nonempty_evidence(self):
        data = self.base()
        data["checks"][0] = {
            "name": "responsive",
            "status": "VERIFIED",
            "method": "Browser",
            "evidence": "   ",
        }
        self.assertTrue(any("requires evidence" in e for e in validate(data)))


if __name__ == "__main__":
    unittest.main()
