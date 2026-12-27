# AKA.CRISTI AI OS 2027 — Product and Engineering Roadmap

**North star:** build AKA.CRISTI from a collection of portable Skills into a coherent AI operating system: CHEF coordinates goals, plans, agents, permissions, memory and QA; specialist engines perform real work; every result is traceable to evidence.

This roadmap is a delivery plan, not a statement that the listed capabilities already exist. Use only these task states: `PLANNED`, `IN_PROGRESS`, `BLOCKED`, `NOT_RUN`, `VERIFIED`. A file, mock, roadmap entry or agent self-report is not runtime acceptance.

## Product modules

### 1. CHEF Command Center and Task Engine

**Purpose:** one place to see what work exists, which role owns it, the actual stage, attempt history, blockers, approvals, elapsed time and evidence.

**Required capabilities**
- Durable task IDs, objectives, owner/role, priority, source revision and explicit status transitions.
- Factory / Studio / Hybrid routing and capability-aware Agent Registry.
- Structured handoffs, isolated workspaces, bounded timeouts/retries, resumable checkpoints and conflict prevention.
- Append-only event/audit journal; status views must read real runtime records, not invented progress.
- Approval records for consequential actions; approval is distinct from execution.
- Read-only status and evidence views that do not leak prompts, secrets, customer data or private paths.

**Acceptance**
- A real task can be created, routed, resumed after interruption and independently verified.
- Two workers cannot corrupt the same workspace or duplicate a task.
- Failed attempts remain visible; retries require a changed hypothesis or an authorized recovery strategy.
- The Control Center's summary matches the source database and links to inspectable evidence.
- Native child-agent identity is verified from host/thread evidence; sequential CLI sessions are not mislabeled as native subagents.

**Current evidence:** Dual-Engine runtime and four Codex role configurations exist with isolated execution and offline regression coverage. The Control Center read-only Dual-Engine inspector is under review in PR #189. Real cross-host and native subagent acceptance remain separate gates.

### 2. Autonomous Agent Collaboration

**Purpose:** Research, Coding, QA and Automation work as a coordinated team without conflating sequential host sessions, mock tests and native subagents.

**Required capabilities**
- Capability Registry and host-specific adapters with explicit support matrices.
- Role contracts, scoped tools, isolated working copies and structured handoffs.
- Independent QA with actual diff inspection, tests, screenshots or domain-specific evidence.
- Failure diagnosis, bounded retries, recovery checkpoints and escalation only for missing authority or unavailable prerequisites.

**Acceptance**
- Demonstrate a representative task from Research through Coding, QA and Automation on each supported host.
- Verify actual invocation IDs, parent/child relationships where native subagents are claimed, role identity, output and completion.
- Keep unsupported hosts `BLOCKED` or `NOT_RUN`; never infer activation from installed files.

### 3. ST Web Design

**Purpose:** deliver premium commercial websites rather than generic templates.

**Required capabilities**
- Commercial brief, audience and conversion goals, reference evidence, independent art direction and content hierarchy before implementation.
- Real photography/video with source and commercial-use rights checks; no placeholder SVG illustrations in place of real imagery.
- Purposeful GSAP/ScrollTrigger, parallax, spatial storytelling and 3D only where they serve the concept.
- Responsive re-composition, keyboard/touch support, reduced-motion behavior and performance budgets.
- Browser screenshots, console/network inspection, functional journey tests and a clear delivery package.

**Acceptance**
- Body text at least 16 CSS px; auxiliary labels at least 14 px; 12 px tags only for secondary category metadata.
- Every page section has real content and a clear purpose; no fake demo counters or placeholder blocks.
- Representative projects pass real-browser checks at desktop and mobile breakpoints.
- Asset provenance, unresolved issues and NOT_RUN checks are disclosed.

**Current evidence:** Premium Commercial Web Design Skill was merged in PR #187 after full cross-platform CI. Live host activation and multiple independent commercial-site outcome tests remain `NOT_RUN`.

### 4. Research / Industry Intelligence Engine

**Purpose:** turn research into a repeatable, source-grounded decision system for industries, markets, competitors, technology and opportunities.

**Initial industry coverage**
- Food processing
- Medical devices
- Logistics and warehousing
- Industrial robotics
- Energy services
- Enterprise software and AI integration
- Pet economy
- Cross-border supply chain
- Facilities cleaning
- Circular economy
- Senior economy

**Required capabilities**
- Research question, geography, time window, audience and decision context captured before collection.
- Source register with publisher, author, publication/access dates, URL, source type, jurisdiction and provenance.
- Claim-to-source mapping, independent corroboration, confidence and freshness indicators.
- Separate facts, estimates, assumptions, forecasts and recommendations.
- Industry profiles, value chains, market structure, customer pains, business models, regulation, competitors, technology shifts, unit economics and opportunity risks.
- Versioned research archive and change detection; no invented market sizes, citations or unsupported certainty.

**Acceptance**
- Every material claim links to an inspectable source; high-impact claims require independent corroboration.
- Conflicting sources and missing evidence are surfaced, not averaged away.
- A reviewer can reproduce the brief from its source register and data snapshot.
- Research output ends with decision implications, uncertainties and next validation steps.

### 5. Business Automation Engine

**Purpose:** automate repeatable operations while keeping financial, customer, legal and production actions under explicit authority.

**Required capabilities**
- Workflow catalog, trigger/action contracts, input validation and idempotency.
- Connectors and permission scopes for commerce, orders, inventory, CRM, email and operations.
- Human approval gates, audit trail, retries, exception queues and rollback/compensation.
- Business metrics: cycle time, error rate, cost per operation, inventory accuracy and conversion impact.

**Acceptance**
- Each automation has a tested happy path, failure path, duplicate-event protection and recovery procedure.
- External writes, payments, refunds, customer messages and production changes require explicit authorization.
- No secrets in logs; connector permissions are least-privilege and revocable.

### 6. Character & Film Studio

**Purpose:** create consistent characters and cinematic media using controlled identity references, repeatable production steps and versioned assets.

**Required capabilities**
- Master identity records for face, body proportions, expressions, makeup, hair, wardrobe and accessories.
- Reference sets, prompts, pose/scene instructions, qualified outputs and version/source records.
- Separate identity consistency from styling, lighting, pose and scene variation.
- Archive approved masters and rejected variants without silently replacing the source identity.

**Execution boundary:** MUSE is the primary computer-operation agent for character identity work; ChatGPT provides creative specifications and image-editing direction. The user supplies reference photos and approves identity-critical changes.

**Acceptance**
- Identity, face geometry, body proportions and defining styling remain within the approved reference constraints.
- Each output can be traced to its source references, prompt/version and production settings.
- No unapproved identity-changing master replacement.

### 7. Memory and Knowledge System

**Purpose:** preserve durable rules and project knowledge without mixing private project data into shared training material.

**Required capabilities**
- Versioned personal rules, project context, architecture decisions, Skills, successful workflows, known failures and repair records.
- Provenance, owner, scope, version, compatibility, review date and retirement status.
- One-way shared-training distribution where explicitly configured; personal/private context remains isolated.
- Search and retrieval with citations to original evidence.

**Acceptance**
- A memory item can be traced to its source, updated without destroying history and removed through the authorized lifecycle.
- Private project details never enter public/shared knowledge by default.
- Retrieved guidance is checked for version and project compatibility before execution.

### 8. Security, Permissions and Cost Control

**Purpose:** make autonomy bounded, observable and reversible.

**Required capabilities**
- Permission tiers for read, local write, external write, publish, spend and destructive operations.
- Secret storage outside source control and logs; least-privilege connectors.
- Per-task and per-project model/API budgets, cost estimates and actual usage capture where providers expose it.
- Append-only audit records, backup, rollback and recovery.
- Explicit human approval for high-risk or irreversible actions.

**Acceptance**
- Denied actions fail closed and leave a useful audit event.
- Cost limits stop or pause work before unapproved spend.
- Rollback is tested on representative changes.
- No tool or agent can self-approve its own consequential action.

### 9. Skill Evolution Engine

**Purpose:** convert independently proven experience into better Skills without promoting noise or self-reported success.

**Required lifecycle**
1. Capture trigger, task, source revision, actual action, result and evidence.
2. Reproduce failures and distinguish root cause from symptoms.
3. Detect repeated patterns and deduplicate candidate improvements.
4. Create a versioned candidate Skill with provenance and compatibility.
5. Run independent behavior, quality, security and regression evaluation.
6. Promote only after the required approval; monitor for regressions and retire with a rollback path.

**Acceptance**
- A candidate is replayable from evidence and passes an evaluation independent of its authoring run.
- Repeated success is demonstrated, not inferred from one successful prompt.
- Promotion, version changes and retirement are auditable and reversible.
- Existing Skills and user rules are preserved unless a reviewed additive change is approved.

## Quarterly delivery sequence

| Quarter | Delivery focus | Exit evidence |
|---|---|---|
| **Q1 — Foundation** | Agent Registry, Task Engine, Skills/routing, logs, permission tiers, acceptance gates and the first premium ST Web Design case. | Reproducible task lifecycle, safe recovery, verified skill routing, first real website project with browser evidence. |
| **Q2 — Production** | Four-agent representative projects, Visual Quality Gate, research database, character asset library and commerce backend integration. | Independent role evidence, source-grounded industry brief, identity-controlled asset set, tested commerce workflow. |
| **Q3 — Commercialization** | Real AI product, standardized web service, ecommerce automation, opportunity assessment and studio portfolio. | Customer-ready workflows, measured outcomes, operational support and commercial-use rights. |
| **Q4 — Integration** | Unified logs, success/error/cost analysis, Skill promotion/retirement, cross-engine orchestration and AKA.CRISTI AI OS 1.0 candidate. | End-to-end demo, independent security/quality review, rollback rehearsal, documented limitations and release acceptance. |

## Implementation order

1. Premium Web Design integration and representative runtime proof.
2. CHEF / Task Engine reliability and Control Center observability.
3. Research / Industry Intelligence Engine.
4. Business Automation Engine.
5. Character & Film Studio.
6. Skill Evolution Engine.
7. Cross-engine integration, security/cost review and AI OS 1.0 acceptance.

## Release discipline

- Work is delivered through reviewable branches and pull requests with reproducible CI.
- CI success is necessary but does not replace real host, browser, customer or physical-device acceptance.
- Never convert `NOT_RUN`, `BLOCKED`, mock, scripted or self-reported outcomes into `VERIFIED`.
- Do not publish, spend, change credentials, access private customer data, send external messages or alter production systems without the required explicit authority.
- Each milestone report links commits/PRs, tests actually run, observed results, remaining blockers, limitations and rollback.
