# Visual Design Skill — Evidence Ledger Hardening Follow-up

Date: 2026-12-01

Status: CI_VERIFIED / PREFLIGHT_ONLY / NOT_FIELD_VALIDATED

## Scope and branch hygiene

The earlier Draft PR #81 was checked against the current repository state. Its base commit was `70b8eb8109394e0dd4ddc5ffe9203870191f3ea3`; current `main` had advanced eight commits and the branch was eight commits behind, with changes concentrated in localized READMEs, the feature catalog, and the visual-design reference case library.

To avoid asking for a stale branch to be merged, the evidence-ledger changes were reapplied to a new branch created directly from current `main` at `0f05b31e500de8f357adc4743f5c5bd21cc8e3b8`.

Current candidate: https://github.com/2ndforcecrew/aka-cristi-skills/pull/87

## Changes ported

- Include evidence-ledger tests, validator, structural validator, and review-evidence paths in the Visual Design workflow trigger.
- Compile the Skill contract test, evidence-ledger test, and evidence validator.
- Run the evidence-ledger test suite as a separate CI step.
- Report malformed JSON values as validation errors rather than unhandled type errors.
- Normalize medium and check names for case and surrounding-whitespace differences.
- Reject duplicate normalized check names.
- Require non-empty string limitations for `NOT_RUN` and `FAILED` checks.
- Require non-empty evidence strings for `VERIFIED` checks.
- Add regression tests for malformed values and normalization behavior.
- Reject symlinks before reading any files during the limited static scan, including symlinked directories.

## CI recovery and verification

The first CI run on PR #87 failed at the limited static scan because the YAML-embedded Python regex was over-escaped, producing a Python `SyntaxError`. The failure was read from the job log and corrected.

The corrected workflow was then run on the branch head containing the symlink-scan hardening:
https://github.com/2ndforcecrew/aka-cristi-skills/actions/runs/46499854827

- Python 3.12 compilation: PASS.
- Visual Design Skill contract tests: 3/3 PASS.
- Evidence-ledger tests: 11/11 PASS.
- Structural validator: PREFLIGHT_ONLY; `runtime_verified=false`, `host_compatibility_verified=false`.
- Limited private-key/token-pattern and symlink scan: PASS; not a comprehensive security audit.

The broader Public Skill Installer and Windows Job Object workflows were still running when this record was updated. Their results are tracked separately and do not substitute for field acceptance.

The synthetic evidence fixture uses the placeholder path `fixtures/site/index.html`; it is not a real website and does not constitute runtime evidence.

## Field acceptance status

| Required field task | Status | Evidence / limitation |
| --- | --- | --- |
| Real responsive website built and run by a Skill-enabled Agent | NOT_RUN | No Agent host execution or running preview attached |
| Real poster/editorial artifact produced by a Skill-enabled Agent | NOT_RUN | Prior review records a static generated concept only; no reproducible Agent run or committed artifact |
| Real brand identity system produced by a Skill-enabled Agent | NOT_RUN | Prior review records a monochrome concept only; canonical logo geometry and final approval were not verified |
| Skill-native installation and automatic activation | NOT_RUN | No host runtime transcript or invocation trace |
| Skill-enabled vs baseline blind comparison | NOT_RUN | No paired runs |
| Independent Agent/design reviewer | NOT_RUN | No separate reviewer report |

The 2026-11-24 art-direction review remains the source of the original feedback and explicitly classifies the three visuals as static concepts, not functional implementations:
https://github.com/2ndforcecrew/aka-cristi-skills/blob/main/docs/visual-design-skill/reviews/2026-11-24-less-is-more.md

## Decision

The evidence validator and CI coverage are improved, but Visual Design Skill V0.1 remains **NOT_FIELD_VALIDATED**. Do not infer visual quality, host compatibility, native Skill activation, responsive behavior or brand fidelity from CI results.

No production website, release, or existing review record was modified.
