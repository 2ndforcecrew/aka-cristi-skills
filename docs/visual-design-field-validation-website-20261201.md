# Visual Design Skill — Website Field Validation: Homepage Rewrite (2026-12-01)

> **Audit correction — 2026-12-02:** This bundle is classified `PARTIAL_EVIDENCE / NOT_FIELD_VALIDATED`, not a strict website field-validation pass. It records a reviewer PASS for the README documentation redesign only. The control is historical rather than a same-brief no-skill reproduction; reviewer independence is partial; the deliverable is static Markdown rather than a running website; GitHub live focus styling, LCP/CLS and real-visitor A/B checks are NOT_RUN; and no Visual Design Skill runtime invocation is evidenced. Overall strict field-validation status remains 0/3. See [the full evidence audit](visual-design-skill/reviews/2026-12-02-field-validation-evidence-audit.md).


Evidence bundle for the 2026-12-01 website/README documentation redesign brief. This is a static-documentation evidence pack, not a running website build or a strict Visual Design Skill field-validation pass. The original implementation notes below are preserved as historical execution records.

Current status after the 2026-12-02 audit: **PARTIAL_EVIDENCE / NOT_FIELD_VALIDATED**. The reviewer PASS is limited to the README redesign. Strict overall field-validation remains 0/3; the historical control, partial reviewer independence, NOT_RUN checks and lack of a Skill runtime invocation trace prevent this bundle from satisfying Issue #93. See [the full evidence audit](visual-design-skill/reviews/2026-12-02-field-validation-evidence-audit.md).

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

### Scores — complete (reviewer, 2026-12-01)

> Scored by the independent reviewer (2026-12-01) from the
> screenshots in §3 plus the README text. Scale 1–5 per dimension
> (1 = broken, 3 = adequate, 5 = exemplary). Each cell gives the
> score, one reason, and the evidence (screenshot filename +
> section/line). "B vs A" is the verdict per dimension; a pass
> requires B ≥ A on every dimension.

| Dimension | A evidence (screenshot + section) | B evidence (screenshot + section) | B vs A |
| --- | --- | --- | --- |
| Hierarchy / 主次 | **A 3/5** — 安装埋在 counts 表后，01 INSTALL 全文展开约 100 行才到 Visual Design 02；SHARED TRAINING 出现两次（无编号节＋05 节）；未验证的 CHEF RUNTIME 占一整节。证据：a-1440-00~02.png，旧 README L42/99/215/392/408/429。 | **B 4/5** — START HERE 先给一行装完命令，细步骤收进 1 个 `<details>`；Visual Design 02→01；8 节连续编号 01–06；CHEF RUNTIME 并入 05 REALITY 未验证清单；导航行与节一一对应。证据：b-en-1440-00~02.png，README.md L21/42/105/226/308/450。 | **B > A** — 主次分明是本次 brief 的首要目标，B 达成。代价：02 节很长（9 个子表）、细安装步骤需多点一次（DDR 已披露）。 |
| Typography / 排版 | **A 3/5** — 单 H1，H2/H3 大体不跳级；但代码块内有 7 处行首 `#` 注释（L188/193/438/442/461/463/465），视觉上像散落的标题；两节 SHARED TRAINING 标题重复。证据：a-1440-01/02.png，旧 README 标题清单。 | **B 4/5** — 单 H1（L5），H2/H3 无跳级，行首 `#` 仅 H1 一处；01 节新增中文排版与 mobile-first 硬规则（全角标点、行高 1.6–1.8、字体回退、点击目标 ≥44px）。证据：b-en-1440-01/02.png，README.md L5/42/226，§01「中文排版与 mobile-first 硬规则」段。 | **B > A** — 渲染字阶相同（同为 GitHub Markdown），提升来自结构而非字阶。 |
| Mobile-first | **A 2/5** — 390px 下 4 列 counts 表第 4 列被裁出视口外（AGENT ROLES / 04 不可见）；代码块横向截断（与 B 相同，GitHub 原生滚动行为）。证据：a-390-00.png。 | **B 4/5** — counts 表拆为 4 列＋3 列，两表在 390px 内完整显示；check-ui 证实三宽度均无页面级横向溢出（证据包 §4）；窄列个别处逐字换行（如 CLI 子命令列），可读但局促。证据：b-en-390-00/03.png。 | **B > A** — 说明：GitHub 真实渲染中宽表自带横向滚动，本地渲染的裁切不等于线上缺失；即便如此，B 不用滚动即完整呈现仍优于 A。 |
| Visual consistency | **A 3/5** — 同一 hero 图、同一徽章行；但 counts 表把训练规则／全局规范／skills／角色四类数字拼在一行，类别混杂；SHARED TRAINING 两节重复破坏版式节奏。证据：a-1440-00/04.png。 | **B 4/5** — counts 表拆为两张、每数标明含义；02 节全用「功能／做什么／状态」同一表型；徽章行、hero 图、`<details>`、页脚署名（AKA.CRISTI＋motto＋返回链接）通篇一致。证据：b-en-1440-00/03/05.png。注：本地渲染中 A 只显示 1 枚徽章、B 显示 3 枚，是 shields.io 联网波动所致，两份 README 徽章 URL 相同，不计入评分。 | **B > A** |
| Information density | **A 3/5** — 546 行，含 wheel 1,122 KB、vendor 273 文件＋1 symlink 等 provenance 细节；但含已过期数字（23 个效果）与一整节未验证内容。证据：a-1440-01/04.png，旧 README L85/295/510/513。 | **B 4/5** — 505 行，核心事实全保留＋新增 web sub-pipeline、QA 矩阵、13 风格表、诚实 1/3 状态＋证据包链接；删两处琐细 provenance（wheel 1,122 KB、vendor 273 文件／280 项排除 6 个），均不在数字对照表内。证据：b-en-1440-01~03.png，README.md L254/272/282/321/464。 | **B > A** — 净信息增加；两处删节已披露，不构成用户可见事实缺失。 |
| Links / numbers accuracy | **A 2/5** — counts 表头 22/12/35/04 把四类数字混排，与副行「9 原生＋26 vendored，34 可安装＋1 参考」自相矛盾；「23 个效果」已过期（motion-lib 实为 36）；链接本身可用（同款锚点机制）。证据：a-1440-00.png，旧 README L21/85。 | **B 5/5** — 35／34（9 原生＋25 vendored，另 1 参考不安装）／CLI 7／MCP 7／521（31 跳过）／47／13／36／24／v1.0.0 2026-11-28 全部与 NUMBERS.md 一致；自查：75 链接、仓内目标 0 缺失、13 个锚点均有显式 `<a id>` 对应；站外 8 条抽查返回 200（verifier 已审计 48＋8 全过）。证据：b-en-1440-00/03/05.png，README.md L21/93/282/321/327/464–466。 | **B > A** |

## 4. Quantitative checks

| Check | Result |
| --- | --- |
| `check-ui` on locally rendered README HTML (hierarchy / accessibility) | RECORDED (Verifier, 2026-12-01): A 22 BLOCKER / B-en 11 BLOCKER / B-zh 11 BLOCKER, 0 NIT on all three. Verdict: the 11 BLOCKERs are an artifact of the local rendering shell, not defects in the README prose — 11 = 7 × `scrollable-region-focusable` + 4 × `img` without `width`/`height`. Same-category issues fell from 20 (old) to 7 (new), so the reduction on the README side is real. No page-level horizontal overflow at any of the three widths. |
| Clean-venv install (`pip install` the repo, then `aka-skills --version` / `aka-skills list-skills`) | PASS — see Appendix B for the verifier's independent run record (fresh venv `/tmp/verify-clean-venv`, 2026-12-01). This is the traceable evidence behind the README's "干净 venv 安装验证通过" claim (README.md L354, L460). |
| LCP < 2.5s, CLS < 0.1 | NOT_RUN — see §6. These thresholds apply only to a running build; a GitHub-rendered static Markdown page has nothing to measure. |

## 5. Reviewer verdict — PASS (2026-12-01)

> **Reviewer:** the pipeline reviewer (independent reviewer
> subagent — did not implement, did not verify; received only the
> brief, the protocol, and the A/B renderings).
>
> **Verdict: PASS** — B is not worse than A on any of the six
> protocol dimensions (5 better, 1 equal — none worse), with no
> regression found. See the §3 score table above.
>
> **Reviewer name / date:** pipeline reviewer (independent reviewer
> subagent), 2026-12-01.
>
> **Regressions found (if any):** none. Observations that are NOT
> regressions, recorded for the record: (1) two minor provenance
> details present in A are absent in B — wheel size "1,122 KB"
> (A ×2) and vendor "273 文件 + 1 symlink / 280 项，排除 6 个"
> (A ×1); neither is in the numbers table (NUMBERS.md) nor in
> PLAN §2's keep list, and B adds more facts than it drops
> (§3 Information density). (2) At 390px some of B's narrow table
> columns wrap character-per-line — readable but cramped.
> (3) The detailed install steps now require one click on a
> `<details>` block — the trade-off the brief asked for (install
> one-liner first), already disclosed in Impl A's DDR.
>
> **Limitations (read with this verdict):** (1) Control A is a real
> historical artifact (main `2233543`), not a purpose-built
> no-skill reproduction of this brief — see §3 and NOT_RUN §6 item
> 1. (2) The reviewer was not blind: filenames identify which
> rendering is A and which is B, so blind review was impossible.
> (3) Screenshots are local pandoc renders, not GitHub live
> rendering; GitHub gives wide tables a horizontal scroll, so the
> 390px clipping seen in A locally is "cut off in this render",
> not "unreachable on GitHub". (4) Badge render differences
> (A 1/3, B 3/3 in local renders) are shields.io network
> fluctuation, not a README difference — not scored. (5) LCP <
> 2.5s / CLS < 0.1 remain NOT_RUN (static Markdown, §6 item 2)
> and were neither a pass nor a fail here. (6) Reviewer
> independence is partial: the reviewer did not implement or
> verify, but belongs to the same task line — per §6 item 4,
> never presented as fully independent.

### Hard-check matrix (skill Verification list, applied to the new README)

| Check | Result | Method + evidence |
| --- | --- | --- |
| 内容齐全 | PASS | B 505 行 vs A 546 行；核心事实全保留（见 §3 信息密度行），新增 web 能力内容；README.md 全文核对。 |
| 响应式溢出 | PASS | check-ui（§4）：三宽度无页面级横向溢出；b-en-390-00/03.png 表格完整显示；A 的 counts 表在 390px 本地渲染中裁列，B 已修。 |
| 文字对比度（WCAG AA） | PASS | check-ui 0 对比度 BLOCKER（§4：11 BLOCKER = 7 × scrollable-region-focusable + 4 × img 无 width/height）；截图中正文／引用／表头均为深色字配白底，目视清晰。 |
| 键盘导航 | PASS（方法受限） | 静态 HTML 检查：无 JS、无 tabindex=-1、无焦点陷阱；链接与 `<details>` 均为原生可聚焦元素；未用真实键盘在 GitHub live 页实测（见局限）。 |
| 焦点可见 | NOT_RUN | 取决于 GitHub live 渲染的 focus 样式；本地 pandoc 渲染壳不复现 GitHub 的 :focus-visible 样式，本 subagent 无 live browser。 |
| 图片 alt 文字 | PASS | hero 图 alt「AKA.CRISTI — AI Agent Collaboration & Capability System」；3 枚徽章均有 alt（Tests／Release v1.0.0／License: MIT）；README.md L3/13。 |
| reduced-motion | PASS | README 本身无动画内容，仅 `<details>` 开合（GitHub 渲染无 CSS 动画）；正文已写明 prefers-reduced-motion 降级要求（README.md §01 硬规则段）。 |
| build / lint / typecheck | NOT_RUN（不适用） | 静态 Markdown 无可构建物；仓库测试＋evals 属 verifier 域（§7：521 通过、两套 evals exit 0）。 |
| 无坏链／坏图 | PASS | 自查：75 链接（EN 与 ZH 各 75）、仓内目标 0 缺失、13 个锚点全有显式 `<a id>` 对应；站外抽查返回 200；verifier 审计 48＋8 全过（附录 A）。 |
| 身份与品牌资产无损 | PASS | hero 图同一文件 docs/assets/aka-cristi-skills-hero.png；同一 H1、同一标语、同一 AKA.CRISTI 页脚署名；无 Logo／品牌色改动。 |

### Aesthetic critique (1–5 each, with reasons — SUBJECTIVE_REVIEW, never averaged into a single "beauty" score)

| Item | A | B | Reason |
| --- | --- | --- | --- |
| hierarchy | 3 | 4 | B：安装先行、一节一事、连续编号；A：安装被埋、训练节重复、未验证内容占整节。B 未给 5：02 节过长（9 个子表）。 |
| coherence | 3 | 4 | B：02 节通篇同一「功能／做什么／状态」表型；A：散文列表与表格混用，counts 表类别混杂。 |
| editorial rhythm | 3 | 4 | B：hero → 安装 → 重点 → 总览 → 架构 → 真实状态 → 文档；A：100 行安装块挡在重点节之前、训练节重复打断节奏。 |
| originality | 3 | 3 | 同一 hero、同一语调；一行装完先行＋`<details>` 折叠是结构手法，不是视觉创新；README 无自定义 CSS，上限在此。 |
| brand fit | 4 | 4 | 同一 hero／H1／motto／Ink-Paper；B 多一个页脚署名，同档。 |
| composition | 3 | 4 | B：counts 表拆分标注、版面均衡；A：counts 表 390px 裁列、代码块主导上半页。 |
| imagery | 4 | 4 | hero 图与徽章组完全相同；徽章渲染差异是联网波动，不计入。 |
| craft | 3 | 4 | B：显式锚点 id、无行首 `#` 注释、数字全部订正；A：23 旧数、重复节、类别混杂的 counts 表。 |

### PLAN §4c conditions (1/3 → 2/3)

1. Evidence bundle complete (brief + acceptance, side-by-side with
   screenshots, reviewer verdict): **satisfied** — §3 scores and
   this §5 verdict complete the bundle.
2. Reviewer verdict is a pass: **satisfied** — PASS above, no
   regression.
3. Full test suite and both evals pass with no skill-format
   structure regression: **satisfied per the verifier's record**
   (§7: full suite 521 passed, skipped=31; both evals exit 0;
   verifier re-ran independently, 2026-12-01). The reviewer did
   not re-run the suite — this condition is reported from the
   verifier's evidence, not from a reviewer re-run.

## 6. NOT_RUN — what was not done, and why

| # | NOT_RUN item | Why it cannot be done here | Substitute evidence used |
| --- | --- | --- | --- |
| 1 | A true "same brief, no-skill reproduction" control | The same person already knows the skill and cannot un-know it; finding a fully uninformed person to redo the brief is out of scope and out of this task's authorization. | Historical README at main `2233543` (546 lines) as the real control, with its limitation stated in §3. |
| 2 | LCP < 2.5s / CLS < 0.1 measurement | The README is static Markdown rendered by GitHub, not a running build; there is no page performance to measure. `check-ui` only runs on local files / local services. | `check-ui` hierarchy/accessibility check on the locally rendered HTML (§4, recorded: A 22 / B-en 11 / B-zh 11 BLOCKER, 0 NIT); thresholds recorded as NOT_RUN, not as passed. |
| 3 | Real-visitor A/B or usability testing | No online release, no visitors; this task does not publish. | Independent reviewer's structured scoring (§5) as a substitute; never presented as user-test results. |
| 4 | Fully independent reviewer (if unavailable at review time) | Requires another agent/person who did not implement. | Downgrade (only if needed): the pipeline reviewer scores per protocol and this file notes reviewer independence as "partially met" — the reviewer did not implement but belongs to the same task line. Never written as fully independent. |

## 7. Current state

- Evidence bundle: complete. Reviewer score table (§3) and verdict
  (§5, PASS, 2026-12-01) are recorded. Screenshots (§3: 9 PNGs +
  3 HTML sources) and the `check-ui` result (§4) are recorded; the
  Impl A DDR is in Appendix A and the clean-venv verification record
  in Appendix B.
- Skill status: `skills/visual-design/SKILL.md` `## Verification`
  records a reviewer PASS for the README redesign only. Following the 2026-12-02 audit, this bundle is PARTIAL_EVIDENCE / NOT_FIELD_VALIDATED and does not count toward the three-brief acceptance gate.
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
