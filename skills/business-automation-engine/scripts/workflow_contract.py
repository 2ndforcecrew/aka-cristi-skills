#!/usr/bin/env python3
"""Validate the safety contract for a business automation workflow.

This validates a manifest only. It never executes actions or connects to providers.
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

MAX_BYTES = 1024 * 1024
WORKFLOW_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
CATEGORIES = {"read", "internal_write", "external_write", "financial", "customer_message", "destructive"}
WRITE_CATEGORIES = CATEGORIES - {"read"}
HIGH_RISK_CATEGORIES = {"external_write", "financial", "customer_message", "destructive"}
RETRY_STRATEGIES = {"fixed", "exponential"}
SECRET_KEYS = {"api_key", "access_token", "refresh_token", "password", "client_secret", "private_key", "secret_value", "secret", "token", "secret_ref"}


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def _positive_int(value, minimum, maximum):
    return isinstance(value, int) and not isinstance(value, bool) and minimum <= value <= maximum


def _scan_secret_literals(value, path, errors):
    if isinstance(value, dict):
        for key, item in value.items():
            key_name = str(key).casefold()
            if key_name in SECRET_KEYS and item not in (None, ""):
                if not isinstance(item, str) or not item.startswith("secret://"):
                    errors.append(f"{path}.{key}: secret values must be secret:// references")
            _scan_secret_literals(item, f"{path}.{key}", errors)
    elif isinstance(value, list):
        for index, item in enumerate(value):
            _scan_secret_literals(item, f"{path}[{index}]", errors)


def validate_workflow(workflow):
    errors = []
    warnings = []
    if not isinstance(workflow, dict):
        return {"status": "BLOCKED", "errors": ["workflow must be a JSON object"], "warnings": [], "summary": {}}

    if workflow.get("schema_version") != 1:
        errors.append("schema_version: expected 1")
    workflow_id = workflow.get("workflow_id")
    if not _nonempty(workflow_id) or not WORKFLOW_ID_RE.fullmatch(workflow_id.strip() if isinstance(workflow_id, str) else ""):
        errors.append("workflow_id: required stable identifier")
    if not _nonempty(workflow.get("name")):
        errors.append("name: required non-empty string")

    environment = workflow.get("environment")
    if not isinstance(environment, str) or environment not in {"sandbox", "staging", "production"}:
        errors.append("environment: expected sandbox, staging or production")
        environment = "INVALID"
    if environment == "production" and workflow.get("production_approval") is not True:
        errors.append("production_approval: production workflows require explicit approval")

    currency = workflow.get("currency")
    if currency is not None and (not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency)):
        errors.append("currency: expected an ISO-style three-letter uppercase code")
    warehouse_count = workflow.get("warehouse_count")
    if warehouse_count is not None and not _positive_int(warehouse_count, 1, 10000):
        errors.append("warehouse_count: expected a positive integer")
    concurrency = workflow.get("max_concurrency")
    if not _positive_int(concurrency, 1, 100):
        errors.append("max_concurrency: expected integer from 1 to 100")

    trigger = workflow.get("trigger")
    if not isinstance(trigger, dict) or not _nonempty(trigger.get("event")) or not _nonempty(trigger.get("source")):
        errors.append("trigger: expected event and source strings")

    rate_limit = workflow.get("rate_limit")
    if not isinstance(rate_limit, dict) or not _positive_int(rate_limit.get("max_per_minute"), 1, 1000):
        errors.append("rate_limit.max_per_minute: expected integer from 1 to 1000")

    secrets = workflow.get("secrets", [])
    if not isinstance(secrets, list):
        errors.append("secrets: expected an array of secret:// references")
        secrets = []
    for index, reference in enumerate(secrets):
        if not isinstance(reference, str) or not reference.startswith("secret://"):
            errors.append(f"secrets[{index}]: must be a secret:// reference")
    _scan_secret_literals(workflow, "workflow", errors)

    observability = workflow.get("observability")
    if not isinstance(observability, dict):
        errors.append("observability: required object")
    else:
        for key in ("dead_letter_queue", "alert_channel"):
            if not _nonempty(observability.get(key)):
                errors.append(f"observability.{key}: required non-empty string")
        redact_fields = observability.get("redact_fields")
        if not isinstance(redact_fields, list) or not redact_fields or any(not _nonempty(x) for x in redact_fields):
            errors.append("observability.redact_fields: expected non-empty field-path array")
        if observability.get("audit_log") is not True:
            errors.append("observability.audit_log: must be true")

    steps = workflow.get("steps")
    if not isinstance(steps, list) or not steps:
        errors.append("steps: expected a non-empty array")
        steps = []
    if len(steps) > 100:
        errors.append("steps: maximum 100 entries")

    seen_ids = set()
    category_counts = Counter()
    approval_count = 0
    idempotent_writes = 0
    compensated_writes = 0
    for index, step in enumerate(steps):
        label = f"steps[{index}]"
        if not isinstance(step, dict):
            errors.append(f"{label}: expected object")
            continue
        step_id = step.get("id")
        if not _nonempty(step_id):
            errors.append(f"{label}.id: required non-empty string")
        elif step_id in seen_ids:
            errors.append(f"{label}.id: duplicate step ID {step_id}")
        else:
            seen_ids.add(step_id)
        if not _nonempty(step.get("action")):
            errors.append(f"{label}.action: required non-empty string")

        category = step.get("category")
        if not isinstance(category, str) or category not in CATEGORIES:
            errors.append(f"{label}.category: unsupported action category")
            category = "INVALID"
        else:
            category_counts[category] += 1

        permissions = step.get("permissions")
        if not isinstance(permissions, list) or not permissions or any(not _nonempty(x) for x in permissions):
            errors.append(f"{label}.permissions: expected non-empty permission scope array")
            permissions = []
        elif any("*" in x or x.strip().casefold() == "admin" or x.strip().casefold().startswith("admin:") for x in permissions):
            errors.append(f"{label}.permissions: wildcard or admin scopes are not allowed")

        approval = step.get("approval_required")
        if not isinstance(approval, bool):
            errors.append(f"{label}.approval_required: expected boolean")
            approval = False
        if category in HIGH_RISK_CATEGORIES and not approval:
            errors.append(f"{label}.approval_required: high-risk action requires explicit approval")
        if approval:
            approval_count += 1

        retry = step.get("retry")
        if not isinstance(retry, dict):
            errors.append(f"{label}.retry: required object")
            retry = {}
        attempts = retry.get("max_attempts")
        if not _positive_int(attempts, 1, 5):
            errors.append(f"{label}.retry.max_attempts: expected integer from 1 to 5")
            attempts = 1
        if not isinstance(retry.get("strategy"), str) or retry.get("strategy") not in RETRY_STRATEGIES:
            errors.append(f"{label}.retry.strategy: expected fixed or exponential")
        if not _positive_int(retry.get("backoff_seconds"), 1, 300):
            errors.append(f"{label}.retry.backoff_seconds: expected integer from 1 to 300")
        if category in {"financial", "destructive"} and attempts > 1 and step.get("reconcile_before_retry") is not True:
            errors.append(f"{label}.reconcile_before_retry: financial/destructive retries require reconciliation")

        if category in WRITE_CATEGORIES:
            idempotency_key = step.get("idempotency_key")
            if not _nonempty(idempotency_key):
                errors.append(f"{label}.idempotency_key: every write action requires an idempotency key")
            else:
                idempotent_writes += 1
            compensation = step.get("compensation")
            if not _nonempty(compensation):
                errors.append(f"{label}.compensation: every write action requires compensation or manual recovery")
            else:
                compensated_writes += 1
        if not _nonempty(step.get("on_failure")):
            errors.append(f"{label}.on_failure: every step requires a failure route")

    if not warnings and errors:
        warnings.append("Fix all blockers and rerun validation before human review.")
    status = "BLOCKED" if errors else ("REVIEW_REQUIRED" if warnings else "READY_FOR_HUMAN_REVIEW")
    return {
        "status": status,
        "workflow_id": workflow_id,
        "environment": environment,
        "summary": {
            "step_count": len([step for step in steps if isinstance(step, dict)]),
            "category_counts": dict(sorted(category_counts.items())),
            "approval_steps": approval_count,
            "idempotent_write_steps": idempotent_writes,
            "compensated_write_steps": compensated_writes,
            "secret_reference_count": len(secrets),
        },
        "errors": errors,
        "warnings": warnings,
        "limitations": [
            "No workflow action was executed and no external provider was contacted.",
            "Declared permissions, secret references and compensations are not verified against live systems.",
            "READY_FOR_HUMAN_REVIEW is not production approval or proof of business correctness.",
        ],
    }


def load_workflow(path):
    source = Path(path)
    if source.is_symlink() or not source.is_file():
        raise ValueError("input must be an existing regular file, not a symlink")
    if source.stat().st_size > MAX_BYTES:
        raise ValueError("input exceeds 1 MiB")
    return json.loads(source.read_text(encoding="utf-8"))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate an AKA.CRISTI business workflow contract")
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate", help="check permissions, idempotency, approvals, retries and recovery")
    validate.add_argument("input")
    validate.add_argument("--output", help="write a new JSON report; existing files are never overwritten")
    args = parser.parse_args(argv)
    try:
        report = validate_workflow(load_workflow(args.input))
        rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            destination = Path(args.output)
            if destination.exists() or destination.is_symlink():
                raise ValueError("output already exists; choose a new report path")
            with destination.open("x", encoding="utf-8") as handle:
                handle.write(rendered)
        print(rendered, end="")
        return 2 if report["status"] == "BLOCKED" else 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
