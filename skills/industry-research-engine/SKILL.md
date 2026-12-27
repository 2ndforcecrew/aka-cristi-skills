---
name: industry-research-engine
description: Produces source-grounded industry and market intelligence with claim-level citations, independent corroboration, confidence, freshness and decision analysis. Use when the user requests an industry deep dive, market sizing, competitor landscape, value-chain analysis, technology shifts, business opportunities or recurring industry intelligence.
---

# Industry Research Engine

## Overview

Turn an open-ended research request into a reproducible decision brief. The engine separates what sources say from what the analyst infers, links material claims to evidence, and makes uncertainty visible. It supports industry research across geographies and time windows; it does not invent market figures, citations or certainty.

## When to Use

Use when the user asks for an industry deep dive, market or competitor analysis, value-chain mapping, market sizing, technology or regulatory trends, customer pain analysis, opportunity assessment, or recurring industry intelligence. Route broad multi-industry programs through CHEF, then run one bounded research brief per industry or decision question.

Do not use this workflow as a substitute for legal, medical, financial or investment advice. Escalate domain-specific high-stakes decisions to the appropriate qualified reviewer.

## Process

1. **Frame the decision.** Start from `assets/industry-research-brief.json` when no brief exists. Record the research question, industry, geography, time window, audience, decision context and as-of date. If a missing detail changes the answer materially, ask one focused question; otherwise state a bounded assumption.
2. **Build the source plan.** Prefer primary evidence: regulators, official statistics, filings, company disclosures, standards bodies, peer-reviewed research and original datasets. Use trade publications and reputable reporting for context. Search for contradictory evidence, not only confirmation.
3. **Capture provenance.** Every source gets a stable ID, title, publisher, URL, source type, publication date when available, access date and an independence group. A publisher/domain is not automatically independent from its subsidiaries or syndicated copies.
4. **Extract claims.** Give every material statement a claim ID and map it to source IDs. Label each claim as fact, estimate, forecast, assumption or recommendation. Record materiality, confidence and evidence status separately.
5. **Cross-check.** High-materiality claims need at least two genuinely independent source groups. Reconcile differences in geography, definition, period, currency and methodology. Mark unresolved conflicts as partial or unverified.
6. **Analyze the industry.** Where relevant, cover market structure, value chain, buyers, suppliers, customer pain, business models, unit economics, regulation, competitors, technology shifts, barriers, risks and emerging opportunities. Do not force a section when evidence is absent.
7. **Validate the evidence package.** Run `python skills/industry-research-engine/scripts/research_evidence.py validate <brief.json>`. Fix schema errors and resolve or disclose warnings before synthesis.
8. **Write the decision brief.** Separate sourced facts, estimates, forecasts, assumptions and recommendations. Include source-linked citations, confidence, date coverage, counter-evidence, unknowns and next validation steps.
9. **Archive reproducibly.** Preserve the validated JSON brief, rendered report, source register and version/as-of metadata. Do not overwrite prior research snapshots; create a new version.

## Common Rationalizations

| Rationalization | Correction |
|---|---|
| "The market report says the TAM is $X, so use it." | Inspect its scope, date, definition and methodology; corroborate or label it as a third-party estimate. |
| "Three articles repeat the same number, so it is confirmed." | Syndicated copies or articles citing one report are one evidence lineage, not three independent sources. |
| "The source is reputable, so the claim is current." | Record publication and access dates; old evidence may not support a current trend. |
| "The user wants an answer, not uncertainty." | A useful decision brief states what is known, what is estimated and what remains unknown. |
| "The validator passed, so the research is true." | The validator checks structure and citation discipline, not URL reachability, source authenticity or claim truth. Human source inspection remains required. |

## Red Flags

- Market size, CAGR, share, pricing or adoption claims without source IDs and period/definition.
- High-materiality claims supported by one publisher, copied articles or an opaque source.
- Forecasts presented as historical facts, estimates presented as audited data, or recommendations presented as evidence.
- Missing geography, date, currency, denominator or methodology in a numerical comparison.
- Conflicting sources silently averaged or omitted.
- A validator status described as independent factual verification.
- Secrets, private customer data or access tokens stored in research files or citations.

## Verification

A research package is ready for human review only when all applicable checks pass.

- [ ] Research question, geography, time window, audience and as-of date are explicit.
- [ ] Every material claim has source IDs; every source has publisher, URL, access date and provenance.
- [ ] High-materiality claims have at least two independent source groups or are clearly downgraded to partial/unverified.
- [ ] Facts, estimates, forecasts, assumptions and recommendations are visibly distinguished.
- [ ] Numerical claims include units, period, geography, definitions and methodology where relevant.
- [ ] Contradictory evidence, limitations and missing data are disclosed.
- [ ] The evidence validator passes; source authenticity and claim truth were separately inspected.
- [ ] The archive preserves the source register and version; no unsupported claim is marked VERIFIED.
