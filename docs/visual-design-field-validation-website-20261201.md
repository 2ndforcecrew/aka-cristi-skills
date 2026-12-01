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

### Screenshot inventory — COMPLETE (verified 2026-12-01)

> All 12 files exist in `docs/visual-design-field-validation-website-20261201/`
> (verified by `ls` before writing this section): 9 screenshots plus the
> 3 locally rendered HTML files they were taken from. Scores remain
> pending the reviewer (table below).

| Width | A (old README, main 2233543) | B (new README) | B (new README.zh-CN.md) |
| --- | --- | --- | --- |
| 1440px | `a-1440.png` | `b-en-1440.png` | `b-zh-1440.png` |
| 768px | `a-768.png` | `b-en-768.png` | `b-zh-768.png` |
| 390px | `a-390.png` | `b-en-390.png` | `b-zh-390.png` |

Rendered HTML sources in the same directory: `a.html` (old README),
`b-en.html` (new README.md), `b-zh.html` (new README.zh-CN.md).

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
| `check-ui` on locally rendered README HTML (hierarchy / accessibility) | RECORDED (Verifier, 2026-12-01): A 22 BLOCKER / B-en 11 BLOCKER / B-zh 11 BLOCKER, 0 NIT on all three. Verdict: the 11 BLOCKERs are an artifact of the local rendering shell, not defects in the README prose — 11 = 7 × `scrollable-region-focusable` + 4 × `img` without `width`/`height`. Same-category issues fell from 20 (old) to 7 (new), so the reduction on the README side is real. No page-level horizontal overflow at any of the three widths. |
| Clean-venv install (`pip install` the repo, then `aka-skills --version` / `aka-skills list-skills`) | PASS — see Appendix B for the verifier's independent run record (fresh venv `/tmp/verify-clean-venv`, 2026-12-01). This is the traceable evidence behind the README's "干净 venv 安装验证通过" claim (README.md L354, L460). |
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
| 2 | LCP < 2.5s / CLS < 0.1 measurement | The README is static Markdown rendered by GitHub, not a running build; there is no page performance to measure. `check-ui` only runs on local files / local services. | `check-ui` hierarchy/accessibility check on the locally rendered HTML (§4, recorded: A 22 / B-en 11 / B-zh 11 BLOCKER, 0 NIT); thresholds recorded as NOT_RUN, not as passed. |
| 3 | Real-visitor A/B or usability testing | No online release, no visitors; this task does not publish. | Independent reviewer's structured scoring (§5) as a substitute; never presented as user-test results. |
| 4 | Fully independent reviewer (if unavailable at review time) | Requires another agent/person who did not implement. | Downgrade (only if needed): the pipeline reviewer scores per protocol and this file notes reviewer independence as "partially met" — the reviewer did not implement but belongs to the same task line. Never written as fully independent. |

## 7. Current state

- Evidence bundle: complete except for the reviewer score table (§3)
  and verdict (§5), which remain pending. Screenshots (§3: 9 PNGs +
  3 HTML sources) and the `check-ui` result (§4) are recorded; the
  Impl A DDR is in Appendix A and the clean-venv verification record
  in Appendix B.
- Skill status: `skills/visual-design/SKILL.md` `## Verification`
  records this brief as in progress and field validation as 1/3.
  Overview unchanged — it moves to 2/3 only when all three §4c
  conditions hold, including a reviewer pass.
- Test/evals status at time of writing: full suite 521 passed,
  skipped=31; both evals exit 0 (verifier re-ran independently,
  2026-12-01).

## Appendix A. Impl A design decision record (DDR) — verbatim

Impl A's web sub-pipeline record for the new README.md, reproduced
word for word as written by Implementer A (not paraphrased).

**Brief（一页表）**：交付物＝按最新仓库重写 AKA.CRISTI Skills 首页 EN 版；受众＝仓库访客（来安装的人＋来评估的人）；主力设备＝桌面 GitHub＋手机；成功标准＝PLAN §2 的 8 节结构、数字全按 NUMBERS.md、诚实状态不夸大。

**Direction — DDR**：目标——30 秒内答清「这是什么／能干什么／一行命令装上」，Visual Design 作为唯一重点 skill，信息密度不降、如实写验证状态。证据——用户默认方向是浅色 editorial、信息密集、Ink／Paper、禁极简；README 是 GitHub 渲染的 Markdown、无自定义 CSS，「靓」只能靠徽章／hero 图／表格／折叠块／层级留白；旧首页把安装埋在 counts 表后、给未验证的 CHEF RUNTIME 一整节，主次颠倒。选择——三段式（30 秒顶部→信任／功能中部→深入／参与尾部）；安装置顶、细步骤收进 `<details>`；Visual Design 02→01；功能压缩成表；CHEF RUNTIME 并入 REALITY 未验证清单；徽章只加可核实的（tests／release／MIT）。代价——页长不减（506 行 vs 旧 546 行），密度靠折叠块控制；安装细步骤需多点一次；390px 下宽表横向滚动（GitHub 原生行为，与旧版相同）。

**Components**：hero 块、counts 表、安装代码块、pipeline／交付物／QA 表、状态表、文档索引；tokens 为 Ink／Paper、H1 唯一、H2 分节、H3 分小节。

**States**：静态 Markdown 无交互状态，仅 `<details>` 开合一种；8 个锚点全部解析通过。

**Responsive**：GitHub 原生响应式；本地渲染在 1440／768／390 三宽度验证，页宽精确、无页面级横向溢出。

**Verify in running build**：不适用——README 是静态 Markdown 不是 running build，LCP < 2.5s／CLS < 0.1 记 NOT_RUN。替代证据：本地渲染＋6 张截图、check-ui（新 11 BLOCKER vs 旧 22，同类问题）、链接／锚点审计（48＋8 全过）、测试与 evals 本机实跑。

## Appendix B. Clean-venv installation verification — verifier run, 2026-12-01

Independent re-run by the verifier (not the implementer) in a fresh
virtualenv `/tmp/verify-clean-venv`:

- `pip install` the repository: exit 0.
- `aka-skills --version` → `1.0.0`.
- `aka-skills list-skills`: exit 0, skills listed normally.

This is the traceable evidence behind the README's "干净 venv 安装验证通过" claim (README.md L354, L460; README.zh-CN.md L354, L461).
