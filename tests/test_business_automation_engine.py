"""Tests for the business workflow contract validator."""
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "business-automation-engine" / "scripts" / "workflow_contract.py"
NAMESPACE = {"__name__": "business_workflow_contract"}
exec(compile(SCRIPT.read_text(encoding="utf-8"), str(SCRIPT), "exec"), NAMESPACE)
validate_workflow = NAMESPACE["validate_workflow"]
main = NAMESPACE["main"]


def valid_workflow():
    root = Path(__file__).resolve().parents[1] / "skills" / "business-automation-engine"
    return json.loads((root / "assets" / "order-inventory-workflow.json").read_text(encoding="utf-8"))


class BusinessWorkflowContractTests(unittest.TestCase):
    def test_starter_order_inventory_workflow_is_ready_for_human_review(self):
        result = validate_workflow(valid_workflow())
        self.assertEqual(result["status"], "READY_FOR_HUMAN_REVIEW")
        self.assertEqual(result["summary"]["step_count"], 5)
        self.assertEqual(result["summary"]["idempotent_write_steps"], 4)
        self.assertEqual(result["summary"]["compensated_write_steps"], 4)
        self.assertFalse(result["errors"])

    def test_write_without_idempotency_key_is_blocked(self):
        workflow = valid_workflow()
        workflow["steps"][1]["idempotency_key"] = None
        result = validate_workflow(workflow)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("idempotency_key" in error for error in result["errors"]))

    def test_write_without_compensation_is_blocked(self):
        workflow = valid_workflow()
        workflow["steps"][1]["compensation"] = None
        result = validate_workflow(workflow)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("compensation" in error for error in result["errors"]))

    def test_high_risk_action_requires_approval(self):
        workflow = valid_workflow()
        step = workflow["steps"][1]
        step["category"] = "financial"
        step["approval_required"] = False
        result = validate_workflow(workflow)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("high-risk action requires explicit approval" in error for error in result["errors"]))

    def test_production_workflow_requires_production_approval(self):
        workflow = valid_workflow()
        workflow["environment"] = "production"
        workflow["production_approval"] = False
        result = validate_workflow(workflow)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("production_approval" in error for error in result["errors"]))

    def test_wildcard_and_admin_permissions_are_blocked(self):
        workflow = valid_workflow()
        workflow["steps"][1]["permissions"] = ["inventory.*"]
        result = validate_workflow(workflow)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("wildcard or admin scopes" in error for error in result["errors"]))

    def test_plaintext_secret_is_blocked(self):
        workflow = valid_workflow()
        workflow["provider"] = {"api_key": "plain-text-secret"}
        result = validate_workflow(workflow)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("secret values must be secret://" in error for error in result["errors"]))

    def test_retry_attempts_are_bounded(self):
        workflow = valid_workflow()
        workflow["steps"][1]["retry"]["max_attempts"] = 6
        result = validate_workflow(workflow)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("max_attempts" in error for error in result["errors"]))

    def test_financial_retry_requires_reconciliation_before_retry(self):
        workflow = valid_workflow()
        step = workflow["steps"][1]
        step["category"] = "financial"
        step["approval_required"] = True
        step["retry"]["max_attempts"] = 2
        step["reconcile_before_retry"] = False
        result = validate_workflow(workflow)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("reconcile_before_retry" in error for error in result["errors"]))

    def test_duplicate_step_ids_are_blocked(self):
        workflow = valid_workflow()
        workflow["steps"][1]["id"] = workflow["steps"][0]["id"]
        result = validate_workflow(workflow)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("duplicate step ID" in error for error in result["errors"]))

    def test_malformed_enum_types_return_blocked_instead_of_crashing(self):
        workflow = valid_workflow()
        workflow["environment"] = []
        workflow["steps"][0]["category"] = {}
        workflow["steps"][0]["retry"]["strategy"] = []
        result = validate_workflow(workflow)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("environment" in error for error in result["errors"]))
        self.assertTrue(any("category" in error for error in result["errors"]))
        self.assertTrue(any("retry.strategy" in error for error in result["errors"]))

    def test_schema_and_starter_template_are_valid_json(self):
        root = Path(__file__).resolve().parents[1] / "skills" / "business-automation-engine"
        schema = json.loads((root / "references" / "workflow-contract.schema.json").read_text(encoding="utf-8"))
        template = json.loads((root / "assets" / "order-inventory-workflow.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["properties"]["schema_version"]["const"], 1)
        self.assertEqual(validate_workflow(template)["status"], "READY_FOR_HUMAN_REVIEW")

    def test_cli_writes_new_report_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "workflow.json"
            output = root / "report.json"
            source.write_text(json.dumps(valid_workflow()), encoding="utf-8")
            self.assertEqual(main(["validate", str(source), "--output", str(output)]), 0)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "READY_FOR_HUMAN_REVIEW")
            self.assertEqual(main(["validate", str(source), "--output", str(output)]), 2)

    def test_cli_rejects_symlink_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "workflow.json"
            link = root / "linked.json"
            source.write_text(json.dumps(valid_workflow()), encoding="utf-8")
            try:
                link.symlink_to(source)
            except (OSError, NotImplementedError):
                self.skipTest("symlink creation is unavailable on this host")
            self.assertEqual(main(["validate", str(link)]), 2)


if __name__ == "__main__":
    unittest.main()
