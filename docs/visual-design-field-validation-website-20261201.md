# Visual Design Skill — Website Field Validation: Homepage Rewrite (2026-12-01)

Evidence bundle for the website brief of the Visual Design Skill's
field validation (brief 2 of 3: poster/editorial done, website = this
case, brand system pending). Written by Implementer C (Skill) on the
`feat/homepage-rewrite-20261201` branch, from main `2233543`.

Status: **IN PROGRESS — reviewer verdict pending. Field validation
remains 1/3.** Nothing in this file claims a pass.

## 1. Brief (verbatim)

> 「按最新仓库重写 AKA.CRISTI Skills 首页：主次分明、更靓；同步更新
> Visual Design Skill 的 web 能力；EN／ZH 数字一致。」

Source: user request 2026-12-01, as recorded in the homepage-rewrite
PLAN (`~/workspace/aka-skills-homepage-rewrite-PLAN.md` §4b).

## 2. Acceptance criteria

The website brief passes only if **all three** conditions hold
(PLAN §4c):

1. This evidence bundle is complete: brief + acceptance criteria,
   side-by-side comparison with screenshots, and a reviewer verdict
   (§3–§5 below).
2. The reviewer verdict is a pass: the new homepage (B) is not worse
   than the old homepage (A) on any protocol dimension, with no
   regression.
3. The full test suite and both evals pass
   (`python3 -m unittest discover -s tests`,
   `python3 -m evals.run_evals`, `python3 -m evals.run_vendor_evals`),
   with no skill-format structure regression from this change.

If any condition fails, the skill's Overview status stays at 1/3 and
this bundle records the failing item and the next step instead of a
pass.

## 3. Side-by-side comparison

### Method

Both homepages are rendered locally to HTML (pandoc or an equivalent
local Markdown→HTML tool — no GitHub online rendering) and
screenshotted at 1440 / 768 / 390 px widths. Each protocol dimension
is scored per rendering; every scored item cites a screenshot
filename plus the section/line it refers to. No blanket praise: each
item states what changed in B relative to A and the evidence for it.

Scoring dimensions (from the Website field-validation protocol in
`skills/visual-design/SKILL.md` → `## Verification`):

| Dimension | What is compared |
| --- | --- |
| Hierarchy / 主次 | Section order, what a reader sees first, whether one idea owns each section |
| Typography / 排版 | Type hierarchy, heading levels (single H1, no skipped levels), readability |
| Mobile-first | 390px rendering: no horizontal overflow, no table breaking the layout, tap targets ≥ 44px where applicable |
| Visual consistency | Badges, hero image, tables, collapsible blocks used consistently, not decoratively |
| Information density | Same facts present (no content cut for looks); counts and links match the numbers table |
| Links / numbers accuracy | Every number against `~/workspace/aka-skills-homepage-rewrite-NUMBERS.md`; every link resolves to an existing in-repo path or a reachable URL |

### Control (A) — without the skill's web sub-pipeline

- File: `README.md` at main `2233543` (546 lines, verified with `wc -l`).
- This is the homepage as produced **before** the web sub-pipeline
  was written into `skills/visual-design/SKILL.md`.

**Limitation (must be read with the comparison):** A is a real
historical artifact, not a purpose-built no-skill reproduction of
this brief. It was written at a different time, in a different
authoring context, for an older repository state. It is the best
available control — re-running the same brief "without knowing the
skill" is impossible for the same person — but any difference
between A and B partly reflects time and repository drift, not the
skill alone. See NOT_RUN §6 for why a true reproduction was not done.

### Treatment (B) — with the skill's web sub-pipeline

- Files: new `README.md` + `README.zh-CN.md` on branch
  `feat/homepage-rewrite-20261201` (produced by Implementer A / B
  by running the skill's web sub-pipeline: Brief → Direction →
  Components → States → Responsive → Verify in running build).
- Screenshots: `docs/visual-design-field-validation-website-20261201/`
  (produced by Implementer A; referenced here, not modified by
  Implementer C).

### Screenshot inventory — PENDING (Implementer A)

> The table below is the contract for the screenshots. Filenames are
> the agreed names; rows marked ⏳ are empty until Implementer A
> produces the files. Do not fill scores until the files exist.

| Width | A (old README, main 2233543) | B (new README) | B (new README.zh-CN.md) |
| --- | --- | --- | --- |
| 1440px | ⏳ `a-1440.png` | ⏳ `b-en-1440.png` | ⏳ `b-zh-1440.png` |
| 768px | ⏳ `a-768.png` | ⏳ `b-en-768.png` | ⏳ `b-zh-768.png` |
| 390px | ⏳ `a-390.png` | ⏳ `b-en-390.png` | ⏳ `b-zh-390.png` |

### Scores — PENDING (reviewer)

> To be filled by the independent reviewer after the screenshots
> exist. The implementer does not score their own work.

| Dimension | A evidence (screenshot + section) | B evidence (screenshot + section) | B vs A |
| --- | --- | --- | --- |
| Hierarchy / 主次 | ⏳ | ⏳ | ⏳ |
| Typography / 排版 | ⏳ | ⏳ | ⏳ |
| Mobile-first | ⏳ | ⏳ | ⏳ |
| Visual consistency | ⏳ | ⏳ | ⏳ |
| Information density | ⏳ | ⏳ | ⏳ |
| Links / numbers accuracy | ⏳ | ⏳ | ⏳ |

## 4. Quantitative checks

| Check | Result |
| --- | --- |
| `check-ui` on locally rendered README HTML (hierarchy / accessibility) | ⏳ PENDING — Implementer A / Verifier to run and record here; if it cannot run, record NOT_RUN with the reason, do not invent a result. |
| LCP < 2.5s, CLS < 0.1 | NOT_RUN — see §6. These thresholds apply only to a running build; a GitHub-rendered static Markdown page has nothing to measure. |

## 5. Reviewer verdict — PENDING

> **Reviewer:** the pipeline reviewer (independent of the
> implementers and the verifier). The reviewer receives only the
> brief, the protocol, and the A/B renderings — not the
> implementation process.
>
> **Verdict:** ⏳ _[leave blank for the reviewer to fill: PASS / FAIL,
> with per-dimension scores and reasons]_
>
> **Reviewer name / date:** ⏳
>
> **Regressions found (if any):** ⏳

## 6. NOT_RUN — what was not done, and why

| # | NOT_RUN item | Why it cannot be done here | Substitute evidence used |
| --- | --- | --- | --- |
| 1 | A true "same brief, no-skill reproduction" control | The same person already knows the skill and cannot un-know it; finding a fully uninformed person to redo the brief is out of scope and out of this task's authorization. | Historical README at main `2233543` (546 lines) as the real control, with its limitation stated in §3. |
| 2 | LCP < 2.5s / CLS < 0.1 measurement | The README is static Markdown rendered by GitHub, not a running build; there is no page performance to measure. `check-ui` only runs on local files / local services. | `check-ui` hierarchy/accessibility check on the locally rendered HTML (§4, pending); thresholds recorded as NOT_RUN, not as passed. |
| 3 | Real-visitor A/B or usability testing | No online release, no visitors; this task does not publish. | Independent reviewer's structured scoring (§5) as a substitute; never presented as user-test results. |
| 4 | Fully independent reviewer (if unavailable at review time) | Requires another agent/person who did not implement. | Downgrade (only if needed): the pipeline reviewer scores per protocol and this file notes reviewer independence as "partially met" — the reviewer did not implement but belongs to the same task line. Never written as fully independent. |

## 7. Current state

- Evidence bundle: this file written; screenshots (§3) and
  `check-ui` result (§4) pending Implementer A; scores and verdict
  (§3, §5) pending the reviewer.
- Skill status: `skills/visual-design/SKILL.md` `## Verification`
  records this brief as in progress and field validation as 1/3.
  Overview unchanged.
- Test/evals status at time of writing: run by Implementer C before
  committing (see commit message); the Verifier re-runs the full
  suite independently before any Draft PR.
