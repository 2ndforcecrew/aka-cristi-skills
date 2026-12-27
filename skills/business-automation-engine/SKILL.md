---
name: business-automation-engine
description: Designs safe, observable and idempotent business workflows with least-privilege permissions, approval gates, bounded retries, compensating actions and operational monitoring. Use when the user requests business process automation, order or inventory workflows, fulfillment orchestration, CRM operations, data synchronization or recurring business reporting.
---

# Business Automation Engine

## Overview

Translate business operations into controlled workflows that are explicit about triggers, data, permissions, approvals, retries, compensation, auditability and failure handling. Prefer reversible, observable steps. A valid workflow contract is a design artifact, not permission to execute live actions.

## When to Use

Use for order-to-cash, inventory reservation, fulfillment, returns, CRM updates, customer communications, data synchronization, reporting and other recurring business processes. For a small or medium independent storefront, start with the narrowest high-value workflow and prove duplicate handling, reconciliation and rollback before expanding.

Do not use this workflow to bypass a provider's authorization, platform terms, privacy obligations or a human approval requirement. Do not store credentials or customer secrets in workflow manifests.

## Process

1. **Map the business outcome.** Identify the trigger, owner, systems of record, inputs, outputs, service-level target and measurable success condition.
2. **Define invariants.** Specify what must never happen: duplicate capture, overselling, duplicate shipment, lost refund, double notification or silent data drift.
3. **Design the contract.** Start from assets/order-inventory-workflow.json or create a workflow manifest with stable step IDs, exact permissions, explicit environment and a failure route for every write.
4. **Make writes safe.** Every write action needs an idempotency key, duplicate detection and a compensating action or documented manual recovery. Reconcile unknown outcomes before retrying financial or destructive actions.
5. **Apply least privilege.** Grant only the scopes each step needs. Use secret references such as secret://provider/account/key; never put token values, passwords or private keys in JSON.
6. **Add approval gates.** Financial actions, refunds, destructive changes, production publication and customer-facing messages require explicit approval. Production workflows require a separate production approval.
7. **Bound retries and concurrency.** Set retry attempts, backoff, rate limits and concurrency caps. Never use unbounded retries or retry an unknown financial outcome blindly.
8. **Instrument operations.** Add redacted audit events, alerts, a dead-letter route, reconciliation reports and clear ownership for manual exceptions.
9. **Validate the contract.** Run python skills/business-automation-engine/scripts/workflow_contract.py validate <workflow.json>. Fix blockers and review warnings before any execution.
10. **Prove the workflow in stages.** Test dry-run, duplicate events, timeout after provider acceptance, partial failure, compensation, rate limiting and recovery. Move from sandbox to production only after explicit approval and observed evidence.

## Common Rationalizations

| Rationalization | Correction |
|---|---|
| "The trigger fires once, so duplicates are impossible." | Webhooks and queues are at-least-once in many systems. Every write needs idempotency and reconciliation. |
| "Just retry the payment or shipment step." | First determine whether the provider accepted the original request. Unknown outcomes must be reconciled before retry. |
| "The workflow file is private, so credentials are safe there." | Manifests are versioned and copied. Store only secret references; resolve secrets at runtime through an approved secret store. |
| "A customer message is harmless." | External messages are irreversible and can expose private data or create commitments. Require approval and a tested suppression path. |
| "The validator passed, so production is safe." | The validator checks contract structure. It does not test live integrations, permissions, provider behavior or business correctness. |

## Red Flags

- No idempotency key on a write action.
- Missing compensation, reconciliation or manual recovery path.
- Financial, destructive or customer-facing actions without approval.
- Wildcard/admin permissions or credentials embedded in JSON.
- Unlimited retries, missing rate limits or uncontrolled concurrency.
- Workflow silently continues after partial failure.
- Logs contain customer PII, payment tokens or full provider payloads.
- A sandbox manifest is described as production-ready without live acceptance evidence.

## Verification

- [ ] Trigger, owner, systems of record, input/output contracts and success metrics are explicit.
- [ ] Every write has an idempotency key and a compensation or manual recovery route.
- [ ] Every step has least-privilege permissions and a failure route.
- [ ] Financial, destructive, external and customer-facing actions have explicit approval.
- [ ] Retries are bounded, backoff is defined, and unknown outcomes are reconciled before retry.
- [ ] Rate limits and concurrency caps are configured.
- [ ] Secrets are references only; logs and audit events redact sensitive fields.
- [ ] Dry-run, duplicate delivery, timeout, partial failure and compensation tests pass.
- [ ] The contract validator passes; this is not live integration or production approval.
