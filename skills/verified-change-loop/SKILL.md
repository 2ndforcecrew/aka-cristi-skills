---
name: verified-change-loop
description: Reproduce defects, inspect evidence, apply a minimal reversible patch, replay the same user scenario, and compare outcomes before handing off a change. Use when a user reports a defect, a CI failure, a broken workflow, or requests a code change whose outcome must be independently verified.
---

# Verified Change Loop

## Overview

A repeatable verification method for code changes: reproduce the defect, inspect evidence, apply a minimal reversible patch, replay the same user scenario, and compare outcomes before handing off a change. It is a verification method, not permission to modify production or publish changes.

## When to Use
A user reports a defect, a CI failure, a broken workflow, or requests a code change whose outcome must be independently verified. This Skill is a repeatable verification method, **not** permission to modify production or publish changes.

## Process
1. **Scope**: inspect instructions and current configuration; record baseline revision, allowed files, safety boundaries, required approvals and stop conditions.
2. **Reproduce**: follow the real user journey; record steps, starting state, inputs, observed output, exact errors, environment and artifacts. If the failure cannot be reproduced, record uncertainty instead of guessing.
3. **Inspect**: compare logs, code, dependency versions and visible UI behavior; form a specific root-cause hypothesis.
4. **Patch**: apply the smallest cohesive reversible change using existing repository patterns. Do not replace unrelated code or data.
5. **Replay**: rerun the **same** scenario with equivalent inputs and record outputs, screenshots or traces; execute relevant unit, lint, type, security and performance checks as applicable.
6. **Compare**: evaluate before/after evidence and regressions, distinguish *behavior*, *performance* and *quality*; do not claim one passing dimension proves the others.
7. **Repair loop**: on failure, inspect the new evidence, revise the root-cause hypothesis, choose a materially different targeted fix and rerun. A retry budget limits repetition of an unchanged strategy, not the overall responsibility to resolve the defect.
8. **Handoff**: report revision, changed paths, evidence references, individual checks as `PASS`, `FAIL` or `NOT RUN`, limitations, rollback and next steps; obtain review from someone other than the executor before `verified` status.

## Inputs and prerequisites
- Authorized repository or project; working tree status and current revision recorded.
- Clear user-facing target outcome, a reproducible baseline and a comparable post-change scenario.
- Commands permitted by the project owner and a safe rollback route.
- An independent reviewer or, if unavailable, a clear **NOT RUN** review status.

## Stop conditions
- Missing permission or necessary evidence; irreversible or production changes not explicitly approved.
- Same failure persists and no new evidence-based hypothesis or safe alternative remains; unsafe scope growth; a genuine external permission/approval/dependency blocker.
- Independent review or user-visible verification unavailable: mark `NOT RUN`, never `PASS`.

## Mandatory repair-until-resolved policy

**Do not stop at detection, diagnosis, a failed patch, or a red test.** The purpose of this Skill is to make the reported defect work again, not merely to produce an audit report.

1. Read the real failure output and reproduce the same scenario before changing code where feasible.
2. Trace the failure across the relevant code, configuration, workflow, permissions, dependency and runtime boundaries. Do not assume the first visible error is the root cause.
3. Apply a minimal, reversible repair and rerun the exact failing scenario with equivalent inputs.
4. If it fails again, inspect the changed logs/state and revise the hypothesis. Do not rerun the same failed fix without a reason. Research official documentation, inspect upstream behavior, or switch to another supported implementation when appropriate.
5. Treat retry caps as per-strategy safeguards against blind repetition. Exhausting one strategy requires a new strategy, not abandonment of the task.
6. Continue until the original failure is resolved and relevant regressions are addressed, or a genuine blocker makes further action impossible or unsafe.
7. A genuine blocker must be specific and evidenced (for example: an owner-only permission, login, explicit approval, paid operation, unavailable upstream service, or destructive action). State what was attempted and the narrow user intervention needed. Do not call an ordinary debugging difficulty a blocker.
8. Checks are internal feedback for the repair loop. They do not transfer routine testing work to the user and do not replace actually completing the fix.

## Common Rationalizations

| Rationalization | Rebuttal |
| --- | --- |
| "I already know the cause; reproducing is a waste of time." | Without a reproduced baseline there is no before/after comparison — the patch is a guess, not a fix. |
| "It failed once in CI; that is reproduction enough." | CI output is not the real user journey. Replay the actual scenario with equivalent inputs. |
| "One passing check proves the fix." | One passing dimension does not prove the others. Compare behavior, performance and quality separately. |
| "The patch is urgent; I will add the test later." | Reproduce → patch → replay is the loop. Skipping replay breaks the contract this skill exists to enforce. |
| "The reviewer is busy; my own check is enough." | Handoff requires review by someone other than the executor before verified status. No exception for urgency. |
| "Same failure, same fix — just retry harder." | Never repeat an unchanged fix blindly. Inspect new evidence, revise the hypothesis and switch strategy; the cap applies to one approach, not the overall task. |

## Red Flags

- A patch applied before any reproduction evidence exists.
- Replay run with different inputs or a different scenario than the baseline.
- `evidence.json` validates structurally, but no real reviewer inspected the artifacts.
- Checks reported PASS that were never run.
- The same repair strategy is repeated beyond its per-strategy cap without new evidence, a revised hypothesis or a changed approach.
- A regression in an unrelated area dismissed without before/after evidence.

## Verification
Use `evidence.json` with the schema specified in this repository's `tools/skill_evidence.py`. Run:
```bash
python -m tools.skill_evidence --file evidence.json
```
This command validates structure and reviewer separation; it **does not** execute or attest the described tests. Source links and artifacts must be checked by a real reviewer.

## Provenance
Adapted into an original AKA.CRISTI workflow from the user-supplied Lauren Tan/Grok Bot verification-engineering reference (November 2026). Attribution is for methodological inspiration; this is not Lauren Tan's official Skill. Use on supported, authorized projects; retain local policies and human approvals.
