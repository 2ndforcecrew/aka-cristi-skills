"""Tests for the character identity and shot-continuity profile validator."""
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "character-film-studio" / "scripts" / "character_profile.py"
NAMESPACE = {"__name__": "character_profile_validator"}
exec(compile(SCRIPT.read_text(encoding="utf-8"), str(SCRIPT), "exec"), NAMESPACE)
validate_profile = NAMESPACE["validate_profile"]
main = NAMESPACE["main"]


def valid_profile():
    root = Path(__file__).resolve().parents[1] / "skills" / "character-film-studio"
    return json.loads((root / "assets" / "character-profile.template.json").read_text(encoding="utf-8"))


class CharacterProfileTests(unittest.TestCase):
    def test_canonical_template_is_ready_for_human_review(self):
        result = validate_profile(valid_profile())
        self.assertEqual(result["status"], "READY_FOR_HUMAN_REVIEW")
        self.assertEqual(result["summary"]["reference_count"], 2)
        self.assertEqual(result["summary"]["shot_count"], 1)
        self.assertTrue(result["summary"]["identity_lock"])
        self.assertTrue(result["summary"]["body_lock"])

    def test_identity_lock_cannot_be_disabled(self):
        profile = valid_profile()
        profile["identity_lock"] = False
        result = validate_profile(profile)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("identity_lock" in error for error in result["errors"]))

    def test_at_least_one_canonical_reference_is_required(self):
        profile = valid_profile()
        profile["references"] = []
        result = validate_profile(profile)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("canonical reference" in error for error in result["errors"]))

    def test_duplicate_reference_ids_are_blocked(self):
        profile = valid_profile()
        profile["references"][1]["id"] = profile["references"][0]["id"]
        result = validate_profile(profile)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("duplicate reference ID" in error for error in result["errors"]))

    def test_missing_identity_anchor_is_blocked(self):
        profile = valid_profile()
        profile["identity_anchors"]["nose"] = ""
        result = validate_profile(profile)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("identity_anchors.nose" in error for error in result["errors"]))

    def test_body_proportions_must_remain_locked_and_unmodified(self):
        profile = valid_profile()
        profile["body_proportions"]["beautify"] = True
        profile["body_proportions"]["alter_body"] = True
        result = validate_profile(profile)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("beautify" in error for error in result["errors"]))
        self.assertTrue(any("alter_body" in error for error in result["errors"]))

    def test_explicit_body_ratio_requires_positive_upper_and_lower_values(self):
        profile = valid_profile()
        profile["body_proportions"]["ratio"] = {"upper": 3, "lower": 0}
        result = validate_profile(profile)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("body_proportions.ratio" in error for error in result["errors"]))

    def test_body_ratio_rejects_non_finite_values(self):
        profile = valid_profile()
        profile["body_proportions"]["ratio"] = {"upper": float("inf"), "lower": 7}
        result = validate_profile(profile)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("body_proportions.ratio" in error for error in result["errors"]))

    def test_identity_features_cannot_be_allowed_variations(self):
        profile = valid_profile()
        profile["allowed_variations"].append("face_shape")
        result = validate_profile(profile)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("conflicts with identity lock" in error for error in result["errors"]))

    def test_required_identity_invariants_must_be_forbidden_changes(self):
        profile = valid_profile()
        profile["forbidden_changes"].remove("body_proportions")
        result = validate_profile(profile)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("missing identity invariants" in error for error in result["errors"]))

    def test_outfit_change_requires_explicit_profile_approval(self):
        profile = valid_profile()
        profile["shots"][0]["wardrobe_change"] = True
        result = validate_profile(profile)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("not approved by the profile" in error for error in result["errors"]))

    def test_malformed_reference_role_returns_blocked_instead_of_crashing(self):
        profile = valid_profile()
        profile["references"][0]["role"] = []
        result = validate_profile(profile)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("references[0].role" in error for error in result["errors"]))

    def test_schema_and_template_are_valid_json(self):
        root = Path(__file__).resolve().parents[1] / "skills" / "character-film-studio"
        schema = json.loads((root / "references" / "character-profile.schema.json").read_text(encoding="utf-8"))
        template = json.loads((root / "assets" / "character-profile.template.json").read_text(encoding="utf-8"))
        self.assertIs(schema["properties"]["identity_lock"]["const"], True)
        self.assertEqual(validate_profile(template)["status"], "READY_FOR_HUMAN_REVIEW")

    def test_cli_writes_new_report_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "profile.json"
            output = root / "report.json"
            source.write_text(json.dumps(valid_profile()), encoding="utf-8")
            self.assertEqual(main(["validate", str(source), "--output", str(output)]), 0)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8"))["status"], "READY_FOR_HUMAN_REVIEW")
            self.assertEqual(main(["validate", str(source), "--output", str(output)]), 2)

    def test_cli_rejects_symlink_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "profile.json"
            link = root / "linked.json"
            source.write_text(json.dumps(valid_profile()), encoding="utf-8")
            try:
                link.symlink_to(source)
            except (OSError, NotImplementedError):
                self.skipTest("symlink creation is unavailable on this host")
            self.assertEqual(main(["validate", str(link)]), 2)


if __name__ == "__main__":
    unittest.main()
