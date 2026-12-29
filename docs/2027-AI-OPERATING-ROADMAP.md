# AKA.CRISTI 2027 AI Operating Roadmap

**Status:** Draft execution plan  
**Owner:** AKA.CRISTI  
**Planning horizon:** 2027-01-01 to 2027-12-31  
**Principle:** Build on verified assets already in this repository. Do not restart, duplicate, silently merge, release, deploy, spend quota, or change external accounts without the required authorization.

## 1. 2027 outcome

Turn the existing AKA.CRISTI skills and agent-workflow foundation into a dependable, measurable AI operating system that can take a bounded goal through research, planning, implementation, independent QA, delivery, and learning.

The goal is not maximum autonomy. The goal is **reliable autonomy within explicit permissions**.

### Year-end outcomes

1. **CHEF Control Center:** one auditable task lifecycle with durable state, role assignment, handoffs, retries, recovery, and evidence-backed status.
2. **Reliable agent execution:** verified host capabilities and real end-to-end acceptance for each supported host; no file-installation result is misrepresented as runtime activation.
3. **Premium creation pipeline:** repeatable commercial website workflow with real assets, strong art direction, motion engineering, responsive implementation, and browser-based visual QA.
4. **Research engine:** source-backed industry reports and a searchable knowledge base with clear data freshness and confidence.
5. **Business automation pilot:** one real business workflow (initially apparel commerce order/inventory operations) with human approval for financial or irreversible actions.
6. **Creative asset pipeline:** reusable character identity and production assets, with repeatable image/video workflows.
7. **Skill Evolution:** successful, independently verified methods become versioned skill candidates; promotion and retirement remain gated by evidence.

## 2. Existing baseline — reuse before building

The current repository already contains substantial foundations. Treat these as the starting point, not as greenfield work:

- CHEF orchestration rules and skills.
- Research, Coding, QA, and Automation role definitions.
- SQLite-backed experimental Dual-Engine / Factory × Studio workflow.
- Host discovery/adapters and experimental Host Runtime.
- Skill Builder, Validator, Lifecycle, Evidence, installer and evaluation tooling.
- Visual Design Skill and a developing Visual Design Engine.
- Premium commercial web design orchestration skill candidate.
- Personal AI Workspace and cross-host installation work.
- Existing CI, release provenance, safety gates, and acceptance documentation.

The repository's own feature catalogue identifies important limits: experimental runtimes are not a continuously running service; installed files do not prove a host loaded or invoked them; real cross-host parent/child orchestration is not universally verified; Personal AI Workspace OAuth and external user acceptance remain incomplete. These distinctions must remain visible in every status report.

### Baseline snapshot — 2026-12-27

The current `main` base used for this roadmap is `9c62eceba55d64826fbae5e1743298ee81d08488`.

Confirmed repository state:

- Main contains 36 native/installable Skills, a generated skill index, CHEF routing, 4 Codex role definitions, installer/CLI/MCP tooling, and the experimental Dual-Engine / Host Runtime foundations.
- Visual Design Engine integration was merged in PR #178 on 2026-12-21. PR #184 (architecture status reconciliation) was merged on 2026-12-26.
- Motion Library batches PR #180–#183 were merged; PR #183 reports 116 motion demos after the fifth batch. The README's latest-update section still describes an older 15-prototype / 0 reusable-component state and needs a documentation reconciliation against the actual main tree.
- Stable release remains v1.2.0 (2026-12-06); main has accumulated later changes that are not represented in a new stable release.
- Premium commercial web design skill is not yet present on main. Its old Draft PR #144 is not safe to merge as-is.

### Open PR reconciliation — observed 2026-12-27

| PR | Current state | Evidence / next action |
|---|---|---|
| #185 | Open Draft; this roadmap | Documentation-only; fetched back and verified. No tests, merge or release. |
| #177 | Open Draft; targets old Visual Design feature branch | Stale child branch of the original #129 line. Latest observed head has Visual Design gate success but Public Skill Installer failure. Compare with merged #178 before deciding whether to close or salvage. |
| #129 | Open Draft; not mergeable | Superseded by clean current-main integration PR #178, now merged. Keep as historical evidence until owner-approved cleanup; do not merge. |
| #144 | Open Draft; mergeable flag alone is not sufficient | Installer matrix failed on 2026-12-12: new skill lacked a `PHASES` entry, generated index entry, installer inventory entry, routing row/cases, and synchronized expected-skill fixtures/count assertions. Port to a fresh current-main branch and update every canonical/derived inventory without weakening tests. |
| #143 | Open Draft; mergeable | Public Skill Installer and Windows Job Object CI runs passed on its observed head. Windows PowerShell runtime acceptance was explicitly NOT_RUN. Run that real host test before merge. |
| #127 | Open Draft; mergeable | Documentation-only landing-page teardown. Its observed regression workflow failed; inspect whether the failure is unrelated baseline drift before merge. |

Do not equate GitHub's `mergeable=true` with passing checks or acceptance. Do not merge, close, release, deploy, or alter production state as part of baseline reconciliation without the appropriate owner decision.

### First execution priorities

Execution tracking issue: [#186 — Phase 0 baseline and first pilots](https://github.com/2ndforcecrew/aka-cristi-skills/issues/186).


1. Reconcile stale PRs #177 and #129 against the already merged #178; preserve evidence and avoid duplicate integration.
2. Repair the premium commercial web design skill from #144 on a clean current-main branch, including canonical inventory, routing, index generation, installer inventory, all expected-skill fixtures, and regression tests. Do not hardcode a count update without checking all derived references.
3. Complete real Windows PowerShell acceptance for #143.
4. Diagnose the #127 CI failure and either obtain a clean run or document why it is a baseline/environment failure.
5. Reconcile README, Feature Catalog, Evals README, skill counts, motion-library count, and release notes with the actual main tree.
6. Run a clean-environment test/eval baseline and publish a single evidence ledger before beginning CHEF runtime changes.

## 3. Strategic architecture

### Command layer — CHEF

CHEF owns task intake, goal clarification, decomposition, risk classification, tool/agent selection, permission checks, scheduling, state transitions, recovery, and final delivery.

### Execution layer — five engines

1. **Research Engine:** source discovery, evidence extraction, claims ledger, industry analysis, report generation.
2. **Creation Engine:** brand direction, design references, media provenance, image/video production, web experience.
3. **Engineering Engine:** code changes, tests, browser automation, build and release preparation.
4. **Business Engine:** order, inventory, customer support, reporting and approved business automations.
5. **Skill Evolution Engine:** capture repeated successful methods, evaluate candidates, version and maintain skills.

### Shared platform services

- Task Engine: durable task, event, attempt, artifact and approval records.
- Agent Registry: actual host, model, capabilities, version, permissions and availability.
- Handoff contract: goal, context, inputs, expected outputs, allowed actions, timeout, evidence and failure state.
- Knowledge base: project context, decisions, sources, skills and lessons, with provenance and revision history.
- Observability: cost, latency, retries, failures, approval waits and acceptance evidence.
- Safety: least privilege, secret handling, explicit inference authorization, backups, rollback and human approval for consequential actions.

## 4. Execution sequence

### Phase 0 — Baseline and backlog control (first 2 weeks)

- Record the exact main commit, open PRs/issues, CI health, release state and known blockers.
- Build a project inventory with owner, dependency, status, next action and acceptance evidence.
- Reconcile the five open PRs listed above; do not duplicate their work.
- Run repository tests and skill evaluations from a clean environment where available.
- Produce a baseline report separating PASS, FAIL, BLOCKED, NOT_RUN and INCONCLUSIVE.
- Confirm what can be executed in the connected GitHub environment versus what requires the user's Windows machine, host login, model quota or external credentials.

**Exit gate:** baseline report and prioritized issue list reviewed; no unresolved critical safety issue is hidden.

### Phase 1 — CHEF reliability foundation (Q1)

- Define and enforce a single task state machine: INTAKE → INSPECT → PLAN → APPROVAL (when required) → EXECUTE → QA → DELIVER → LEARN.
- Ensure every task has a durable ID, owner, workspace, base revision, permission envelope, deadline, attempts and artifact references.
- Make handoffs typed and schema-validated; reject missing or contradictory inputs.
- Make retries idempotent where possible; never retry consequential actions blindly.
- Add resumable execution with source-revision checks and explicit recovery evidence.
- Record real host/model identity and distinguish simulation, offline tests and live inference.
- Add a control-center view or report for task state, blockers, approvals, evidence and costs.

**Exit gate:** one bounded project completes end-to-end with durable evidence and independent QA; failure and resume paths are tested.

### Phase 2 — Premium creation pipeline (Q1–Q2)

- Reconcile Visual Design Engine and premium commercial web design work already in flight.
- Create a design brief and reference-analysis stage before implementation.
- Require media provenance/licensing and genuine photography/video where the design calls for it.
- Keep body text at or above 16 CSS px unless an explicitly documented exception is approved.
- Build motion as purposeful interactions, not decorative library name-dropping.
- Select the stack per project; do not force every site into one template or framework.
- Use real browser screenshots and Playwright for desktop/mobile interaction and regression checks.
- Add a visual review checklist covering hierarchy, typography, imagery, spacing, responsive behavior, motion, accessibility and performance.

**Exit gate:** two materially different website projects pass browser QA and independent design review before their workflows are promoted as reusable skills.

### Phase 3 — Research engine (Q2)

- Define the 20 research modules and their data schemas.
- Start with a small number of sectors; expand only after the report quality is stable.
- Every material claim must have a source, date, geography, unit and confidence note.
- Separate market facts, company claims, analyst interpretation and hypotheses.
- Include market structure, value chain, customer pain, competition, economics, regulation, risks and entry options.
- Store reports and source metadata in a searchable, versioned knowledge base.
- Establish a weekly report cadence; daily automation is optional and must be monitored.

**Exit gate:** four consecutive weekly reports pass source, freshness, completeness and usefulness review.

### Phase 4 — Business automation pilot (Q2–Q3)

Initial candidate: apparel commerce operations, based on the previously defined custom storefront, single warehouse, CNY currency and 100–1,000 monthly orders.

- Map current product, order, payment, refund, inventory and fulfilment data flows before implementation.
- Define a source of truth for stock and order state.
- Implement audit trails, idempotency keys, reconciliation and exception queues.
- Start with read-only analytics and recommendations.
- Require human approval for refunds, payments, financial postings, customer-impacting bulk actions and irreversible inventory corrections.
- Test oversell, duplicate webhook, partial fulfilment, cancellation, refund and retry scenarios.

**Exit gate:** a monitored pilot runs against real or explicitly authorized test data with reconciled results and rollback procedures.

### Phase 5 — Creative asset pipeline (Q2–Q3)

- Establish character identity records and reference-image versioning.
- Separate immutable identity traits from changeable wardrobe, pose, expression and environment.
- Define prompt/version records and output review criteria.
- Create reusable shot lists, storyboard, editing, caption and sound workflows.
- Track source rights and label synthetic media appropriately.
- Do not claim identity consistency or video quality without reviewing actual outputs.

**Exit gate:** one repeatable character-to-campaign or short-film workflow with documented consistency review.

### Phase 6 — Skill Evolution and platform hardening (Q3–Q4)

- Capture candidate lessons only from completed tasks with evidence.
- Require at least two independent successful runs, ideally across different project types, before generalizing a method.
- Add regression evals before promoting a skill.
- Track skill version, source tasks, limitations, owner and rollback version.
- Detect duplicate, stale and conflicting skills; propose consolidation rather than silently deleting.
- Run security, dependency, packaging, cross-host and external-user acceptance reviews.
- Publish a release only after the repository's required gates pass and the owner approves.

**Exit gate:** Skill Evolution operates as an evidence-backed proposal and promotion workflow, with audit trail and rollback.

## 5. Quarterly milestones

| Quarter | Main result | Evidence required |
|---|---|---|
| Q1 | Baseline reconciled; CHEF task lifecycle reliable; first premium site workflow | CI, task ledger, failure/recovery tests, browser screenshots, independent QA |
| Q2 | Research engine stable; two website cases; commerce pilot design and controlled test | Four reviewed reports, two browser-verified cases, integration test evidence |
| Q3 | Business pilot operating; creative pipeline repeatable; skill promotion workflow | Reconciled pilot logs, approval audit, reviewed creative outputs, skill evals |
| Q4 | Consolidated AKA.CRISTI AI OS 1.0 candidate | Security review, cross-host matrix, external UAT, release gate and owner approval |

## 6. Proposed scorecard

These are targets, not claims about current capability.

- 5 production-intended workflows with documented owners and acceptance criteria.
- 30 maintained, evaluated reusable skills (quality over raw count).
- 12 completed projects with delivery evidence.
- 52 weekly research reports only if the review cadence and source quality are sustainable.
- 4 distinct browser-verified premium website case studies.
- 3 monitored business automations, with human approval where required.
- At least 90% acceptance rate for clearly scoped tasks; report denominator and exclusions.
- 100% of consequential external actions have an approval or explicit authorization record.
- 100% of delivered project claims map to test, screenshot, source or user-acceptance evidence.

## 7. Operating rules

1. **Inspect before changing:** read current code, configuration, history and open work.
2. **Reuse before rebuilding:** extend existing modules and skills; document why a replacement is necessary.
3. **Evidence before status:** distinguish PASS, FAIL, BLOCKED, NOT_RUN and INCONCLUSIVE.
4. **No false autonomy:** a role file, installed skill or mock test is not proof of live agent execution.
5. **No hidden spending:** live inference, paid APIs and quota-consuming probes require explicit authorization.
6. **No silent external changes:** production deployments, account changes, financial actions, data deletion and merges require the appropriate approval.
7. **Protect user data:** never commit secrets, private conversation content, customer records or personal credentials.
8. **Keep changes reviewable:** isolated branches, small diffs, tests, independent QA and rollback.
9. **Optimize for delivery:** close work before starting parallel initiatives; report the actual artifact and remaining blockers.
10. **Learn carefully:** promote only generalizable methods supported by repeated evidence.

## 8. Immediate next actions

1. Complete the repository baseline and inspect the five open PRs.
2. Produce a dependency-ordered issue backlog for Q1.
3. Run the current clean-environment test/eval baseline and record gaps.
4. Select one bounded CHEF end-to-end pilot and one premium website pilot.
5. Ask for authorization only when a step requires local-machine access, live model quota, external credentials, paid services, production data or an irreversible action.

## 9. Explicit non-goals

- No promise of unattended 24/7 autonomy before monitoring, recovery and permissions are proven.
- No forced use of one model vendor or one frontend stack.
- No mass creation of skills without evaluation.
- No production commerce automation before reconciliation and approval controls.
- No automatic merge, release or deployment as a side effect of this roadmap.
