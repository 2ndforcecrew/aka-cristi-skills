# 四角色协作试点（issue #93 Workstream A）— Research 审计报告

- 任务编号：`four-role-e2e-20261201`
- 角色任务：`R1-research`（Research，审计先行，不改代码）
- 编排者：主聊天 ST；本报告作者为独立 Research 线程
- 仓库：`2ndforcecrew/aka-cristi-skills` 本地 clone
- 工作目录（隔离 worktree）：`/home/hatch/workspace/aka-skills-review/four-role-e2e`
- 分支：`feat/four-role-e2e-pilot-20261201`，HEAD `f10cb2a`（PR #92 merge commit，即最新 main）
- 开始时间（UTC+8）：2026-12-01 20:51:47
- 结束时间（UTC+8）：2026-12-01 20:57
- 状态：本文件为 Research 角色唯一产出；未 commit，未动 main，未合并，未发布

## 0. 方法与权限边界（本角色实际做的事）

只读审计，未改任何代码。实际执行的核查：

- 读文件：`README.md`、`AGENTS.md`、`skills/chef-orchestrator/SKILL.md`、
  `skills/dual-engine-routing/SKILL.md`、`tools/codex_subagents.py`、
  `tools/verify_four_agents.py`、`tools/diagnose_four_agents.py`、
  `agents/*.toml`、`~/.codex/AGENTS.md`、`docs/visual-design-field-validation-website-20261201.md`、
  `skills/visual-design/SKILL.md`（相关段落）、`.github/workflows/tests.yml`（job 清单）、
  `tests/test_four_agents.py`（头 60 行 + 用例数）。
- 只读命令：`git rev-parse / status / log / show / merge-base / ls-files`、
  `gh pr view / gh pr checks / gh pr diff --name-only / gh api …/pulls/N/files`（4 个未合 PR）、
  `codex --version`、`codex login status`（只读鉴权检查，非模型调用）、
  `python3 -m tools.codex_subagents verify --role all`（只读校验）、`grep`。
- 未做的事：未发起任何模型调用（无 `codex exec` 带 prompt、无联网模型请求）、
  未碰任何凭证（未读、未打印任何 token/密码；`codex login status` 只取了 "Not logged in" 这一行结论）、
  未发起付费操作、未写 main 检出（`~/workspace/aka-skills-main` 未动）。

> 术语：下文 `PASS / FAIL / BLOCKED / NOT_RUN / INCONCLUSIVE` 沿用仓库自身的验收词汇。
> 「文件已安装」≠「Agent 已激活」——本报告全程区分这两者。

## 1. 四角色协作能力盘点：有真实证据 vs 只是文件/声称

| # | 能力 | 仓库声称的状态 | 审计核实的实际证据 | 结论 |
|---|---|---|---|---|
| 1.1 | Codex 原生 subagent 角色定义（`aka_research / aka_coding / aka_qa / aka_automation`） | `agents/*.toml` 已存在；README §02 称「角色是配置文件；真实调用看宿主支不支持，四角色验收目前 BLOCKED」 | 4 个 TOML 均在，字段仅 `name / description / developer_instructions`，无模型、工具、沙箱配置。`python3 -m tools.codex_subagents verify`：4/4 `ALREADY_INSTALLED`，`integrity: PASS`，sha256 与 `~/.codex/.aka-chef-subagents/state.json` 记录一致；`agent_spawn: NOT_RUN` | **文件真实，调用未验证** |
| 1.2 | 本宿主（Linux VM）能否跑 Codex 原生 subagent | 任务前提称「无 Codex」 | **前提不准确。** 实测：`codex` 二进制存在，`/opt/hatch-image/bin/codex`，`codex-cli 0.164.0-alpha.9`；`~/.codex/agents/` 4 个 TOML 已装（2026-11-28）；`~/.codex/skills/` 为空，skill 实际装在 `~/.agents/skills/`（34 个）。但 `codex login status` → `Not logged in`，且无 `~/.codex/auth.json`。`codex exec --help` 存在，`features.multi_agent` 须显式开启 | **BLOCKED，阻塞点是登录，不是二进制缺失** |
| 1.3 | 四角色真实调用验收探针 `tools/verify_four_agents.py` | README §05：`四角色真实调用验收 BLOCKED` | 探针本身是严谨的：先查二进制版本 → 校验 4 个 TOML → 查 `codex login status`（非 0 即停，理由 `Codex CLI not logged in on this machine`）→ 再跑真实 `codex exec --json --sandbox read-only -c features.multi_agent=true`，从 session JSONL 中配对 `spawn_agent` 调用与子线程 `agent_id`、再校验子会话元数据（parent thread、role、completion）。拒绝用文字声称当证据；用隔离 probe env（allowlist，不传 secret）。**但在本机从未跑通过 live：登录关即挡住。** | **工具真实，live 验收 NOT_RUN** |
| 1.4 | 离线诊断 `tools/diagnose_four_agents.py` | 配套工具 | 只读解析已有 session JSONL（`--root-thread`），输出 spawn 调用统计与角色配对情况，明确标注「非新跑的 live 测试」。无 live 能力，依赖已有 rollout 文件 | **工具真实，能力仅限事后诊断** |
| 1.5 | `tools/codex_subagents.py` 安装器 | preview-first 安装器 | 只创建 `CODEX_HOME/agents` 下的新文件，sha256 登记，拒绝覆盖非自有/被改过的角色；`install` 返回 `activation: NOT_RUN`，`verify` 返回 `agent_spawn: NOT_RUN`。诚实，无激活夸大 | **已实现，证据为本地文件校验** |
| 1.6 | `chef-orchestrator` / `dual-engine-routing` Skills | 协调方法论 | 两份 SKILL.md 均明确定性为 workflow、不是 autonomous runtime；多处写明「安装的 TOML 不是已生成的 agent」「只有观测到的生成线程加证据才算」。路由表覆盖 34 个 skill；handoff 合同模板含 task_id、scope、acceptance、retry、evidence | **方法论真实，执行层未验证** |
| 1.7 | Dual-Engine 运行时（`tools/chef_dual_engine.py`、`chef_handoff.py`、`chef_runtime_dispatch.py` 等） | README：「实验性 Codex CLI 运行时」「结构化交接、子代理编排、探针隔离 已实现」 | 本次审计未逐行审实现；`tests/test_four_agents.py`（31 个用例）用 **mock CLI** 测探针逻辑，文件头明确写「synthetic traces are NOT counted as real Codex invocations」。本地单元证据存在，live 四角色运行证据不存在。2026-11-30 Mac Mini 首跑记录（任务 `2dde74e4…`）：Factory COMPLETED，Studio FAILED（timeout，零输出），整体 BLOCKED——该记录不在本仓库 main 的 `docs/evidence/`（见 §3） | **本地测试真实；live 运行 BLOCKED（有案可查的一次失败）** |
| 1.8 | 跨宿主加载/调用 | README §05：「7 宿主加载/调用一律 NOT_RUN」；Multi-Host Adapters「部分实现；跨厂商运行时待验收」 | 与声称一致。Mac + Codex 侧 3 个 skill 安装即启动验收 3/3 PASS（2026-11-30，owner 在 Mac 上实测，本角色未复核原始记录，仅引述） | **NOT_RUN（仓库自认）** |
| 1.9 | 全量测试与 evals | README：「521 个全过（31 跳过）；evals skills 9/9、路由 18/18」 | 2026-12-01 在 PR #92 head `f648ef2` 上实跑：**527 个全过，skipped=31**（多了 #92 的 6 个新 evidence 测试）。README 的 "521" 已过期（见发现 F-6） | **实跑通过；README 数字过期** |

### 1.10 小结

- **真实且有证据的**：角色 TOML 定义与安装完整性校验、探针/诊断工具本身、本地单元测试、方法论 Skill 文档、README §05 REALITY 的诚实标注。
- **只有文件、没有 live 证据的**：任何「四角色已跑通」的说法。唯一一次有记录的 live 尝试（2026-11-30 Mac Mini）结果是 BLOCKED（Studio timeout）。
- **本宿主当前精确的阻塞点**：`codex login status` = Not logged in。解开它需要 owner 在本 VM 上登录 Codex（涉及其 ChatGPT/Codex 账号）并另行授权模型调用额度——**不在本试点授权内，本试点不得代做**。

## 2. 四个未合 PR 实时状态（2026-12-01 20:52–20:54 UTC+8，`gh` 只读查询）

| PR | 标题 | 状态 | CI | 文件 | 与试点相关性 |
|---|---|---|---|---|---|
| #90 | `fix(chef): isolate bounded resume timeout recovery`（分支 `fix/chef-resume-timeout-focused-20261201`） | DRAFT，MERGEABLE 未知，`+84 / −88,348`，**586 个文件**，**无 CI checks 上报** | 无 | 275 个 `vendor/addy-agent-skills`、64 个 `skills/visual-design`、26 个 `skills/awwwards-web-design`、9 个 `docs/evidence`、7 个 `skills/chef-orchestrator`、全部 7 个 workflow、3 个 `skills/chef-control-center`、`update.sh/.ps1`、`tools/workspace_{sync,oneclick,lock}.py` 等 | 覆盖面最大；base 为 `2233543`（PR #89 merge），main 已领先它 10 个提交、它领先 main 3 个提交。diff 以陈旧 base 造成的删除为主（−88k 行），不是一次「focused」修复应有的规模。合入前须先 rebase，否则冲突解决量极大 |
| #88 | `docs(visual-design): optimize web design section`（分支 `feat/visual-design-web-optimization-20261201`） | DRAFT，`+148 / −7`，4 个文件 | 6/7 通过；**macOS test FAIL（15m1s，超时）** | `docs/skill-index.json`、`skills/chef-orchestrator/references/skill-index.json`、`skills/visual-design/SKILL.md`、`skills/visual-design/references/web-principles-sample.md` | 占住 visual-design SKILL.md；其内容（web 优化）已由 PR #91 的首页重写部分覆盖，PR 本身未动 |
| #86 | `Fix CHEF resume timeout configuration and diagnostics`（分支 `fix/chef-resume-diagnostics`） | DRAFT，`+4,011 / −156`，48 个文件 | **6/6 全过**（macOS 1m15s 通过） | 4 个 workflow（`release-candidate / tests / windows-gui-candidate / windows-job-lifecycle`）、`AGENTS.md`、CHEF 安装器（`.sh/.ps1/.command` 等）、`docs/CODEX-RELEASE-HANDOFF.md`、`docs/CODEX_V1_RELEASE_ACCEPTANCE.md`、`tests/test_chef_dual_engine.py`、`tests/test_four_agents.py` 等 | 占住 CHEF 运行时与四角色测试文件；正式发布仍未达标（干净 Windows 11 验收、runtime acceptance NOT_RUN，见主聊天记录） |
| #84 | `docs: unify AI Agent collaboration system positioning`（分支 `docs/unified-product-positioning-20261130`） | OPEN（ready，非草稿），`+23 / −20`，6 个文件 | 5/7 通过；**macOS test FAIL（15m1s，超时）** | 5 个本地化 README（fr/ja/ko/zh-CN/zh-TW）+ `docs/FEATURE_CATALOG.md` | 内容已在 main（PR #91 重写后），PR 本身过时，应关闭而非合并 |

补充：PR #87 已于 2026-12-01 20:44 由 owner 下令关闭（被已合的 #92 取代），不在未合之列。

### 2.1 重叠墙（overlap wall）——对试点任务选址的决定性约束

4 个未合 PR 的文件并集共 **615 个文件**；仓库 main 共 **600 个 tracked 文件**。
两者相减后，**main 上未被任何未合 PR 触碰的文件只剩 14 个**，全部是 PR #91/#92 合入的新增文件：

- `docs/visual-design-field-validation-website-20261201.md` 及其目录下 12 个文件（9 PNG + 3 HTML）
- `docs/visual-design-skill/reviews/2026-12-01-evidence-ledger-hardening.md`

**推论：试点任务若改任何一个已存在的文件（除上述 14 个外），必然与至少一个未合 PR 重叠。**
因此试点任务只能是以下两种形态之一：(a) 全新文件（新工具/新测试/新文档/新 workflow）；
(b) 只改上述 14 个自由文件。本报告选 (a)，见 §4。

## 3. 重要发现（按重要性排序）

### F-1（最重要 · 阻塞点定性错误）——「无 Codex」的前提不成立，真正阻塞是登录

任务前提称本宿主「无 Codex」。实测：Codex CLI 0.164.0-alpha.9 已装，
4 个角色 TOML 已装且完整性 PASS，`codex exec` 可用。唯一缺的是登录。
后果有二：(1) 任何「在 Codex 原生角色上跑通四角色」的验收在本机目前不可执行，
探针 `verify_four_agents.py` 会在登录关返回 NOT_RUN；(2) 本试点在 Muse subagent
线程上跑四角色，是**模式验证（pattern validation），不是 Codex 原生验收**——
报告与交付必须这样写，不得写成「Codex 四角色已跑通」。解开登录需要 owner
亲自操作 + 另行授权模型额度，本试点不得代做、不得代登录。

### F-2（最重要 · 内容）——Visual Design 实战验收状态三处记录互相矛盾

同一事实「网站 brief 是否通过、field validation 是 1/3 还是 2/3」，main 上三处说法不一：

- `skills/visual-design/SKILL.md:10` 与 `:222`：**2/3**，网站 brief passed，reviewer verdict PASS（2026-12-01）。
- `docs/visual-design-field-validation-website-20261201.md` **正文** §5 verdict PASS、§7「field validation as 2/3」——与 SKILL.md 一致。
- 但该证据文件**头部**（L8–9）仍写 `Status: IN PROGRESS — reviewer verdict pending. Field validation remains 1/3.`——与自身正文矛盾。提交 `4df4def`（"sync evidence package headings and status to reviewer PASS"）只改了 §3/§5/§7 的标题与状态，**漏了头部 Status 行**。
- `README.md:300` 与 `:472` 仍写 **1/3**，「网站 brief 正在进行中」「reviewer verdict 待出」——与证据正文 + SKILL.md 矛盾。

证据正文 + SKILL.md 是第一手记录，应以 2/3 为准；README 与证据文件头部是过期文案。
**但本试点不能顺手修 README**（`README.md` 在 #90 文件清单内，见 §2.1）。
跟进项：README 两处 1/3→2/3 待 #90 处理后再修；证据文件头部一行可在自由文件范围内修，
建议作为独立 one-line 跟进，不混入本试点任务（见 §4.3）。

### F-3（最重要 · 选址）——重叠墙决定试点任务只能是全新文件

见 §2.1。615 文件并集 vs 600 tracked 文件，只剩 14 个自由文件。
任何改现有工具/测试/skill/workflow 的任务都会撞上 #90（586 文件）或 #86/#88。
试点任务因此定为**新增四角色离线预检工具**（全新文件，零重叠），见 §4。

### F-4——PR #90 的 diff 主要由陈旧 base 构成，不是 fix 本身

#90 base `2233543`，main 已超前 10 个提交；其 +84/−88,348、586 文件的 diff
以 `vendor/addy-agent-skills` 删除（275 文件）为主，且**无 CI checks**。
合并它之前必须先 rebase 到最新 main 并重跑 CI；否则冲突与回归风险由合并者承担。
本试点不碰 #90，只记录。

### F-5——macOS CI test job 两次在 15m1s 超时（#88、#84），#86 的 macOS 则通过

两次失败时长均为 15m1s（job 超时上限），Windows 同 job 需 5–8 分钟。
属 flaky/超时倾向，非确定性代码失败。新 workflow 应保持 job 最小化（只跑新单测 + 预检），
避免把全量套件塞进新 job 导致同款超时。本试点的新 workflow 按此设计（见 §5.4）。

### F-6——README 的「521 个全过」已过期；但 tests/ 内无测试数断言

实跑全量套件现为 **527 个（skipped=31）**，README §05 仍写 521。
`tests/`、`tools/`、`.github/workflows/` 内无任何断言测试总数的用例，
新增测试文件不会破坏现有测试。README 数字过期是文案跟进项，随 F-2 一并处理，
不属于本试点。

### F-7——`docs/visual-design-skill/reviews/2026-12-01-evidence-ledger-hardening.md:13` 的候选链接已过期

该行写 `Current candidate: …/pull/87`，但 #87 已关闭，实际落地是 #92（已合，`f10cb2a`）。
该文件是 14 个自由文件之一，可修；建议作独立 one-line 跟进，不混入本试点（见 §4.3）。

## 4. 试点任务定义（ONE 个任务，给 Coding）

### 4.1 一句话定义

新增四角色离线预检工具 `tools/four_role_preflight.py`（+ 单元测试 + 文档 + CI workflow），
10 秒内离线判定本机是否具备真实四角色运行的前提（Codex 二进制、4 个角色 TOML 完整性、
Codex 登录、skill-index 可解析），只输出 JSON verdict，不做任何模型调用。

### 4.2 为什么是这个任务（从审计推导，非预设）

1. **缺口真实**：目前要知道「本机能不能跑真实四角色」，唯一办法是读源码或跑
   `verify_four_agents.py`（走到登录关才停，且之后还要跑 10 分钟模型会话）。
   没有一个 10 秒级、离线、只读的 readiness 答案。本工具补的正是这个缺口。
2. **对仓库有用**：它是未来每次四角色运行的统一入口检查，也是 CI 里可重复跑的门禁；
   探针的 live 验收（需登录 + 额度）与预检的离线判定从此分层，不再混淆。
3. **范围小**：1 个工具（约 150 行）+ 1 个测试文件（约 120 行）+ 2 个文档/工作流文件，
   无现有文件改动。
4. **零重叠**：全部 5 个文件均为新建路径，4 个未合 PR 的文件并集（§2.1）中
   无 `four_role` / `four-role` / `preflight` 相关路径。
5. **QA 可独立复现**：单测用临时 home + 假 `codex` 可执行文件作 fixture，
   不依赖本机真实登录状态、不联网、不调模型；每个 reason code 都可达。
6. **Automation 可重复跑**：新 workflow 文件 + 本地 runbook，同一命令在 CI 三系统与本机
   得出同一 verdict 结构。

### 4.3 不属于本试点（明确排除）

- 不修 `README.md`（F-2 的两处 1/3→2/3）：在 #90 文件清单内，待 #90 处理后再修。
- 不修证据文件头部 Status 行（F-2）与 hardening doc 的 PR #87 链接（F-7）：
  两处均为 one-line 文案跟进，建议由编排者在试点外单独立项（各改一行 + 各附一行说明），
  不混入本试点以免破坏「ONE 个任务」的单一性。
- 不登录 Codex、不跑 live 四角色探针、不合并不发布、不碰 #90/#88/#86/#84。

### 4.4 涉及文件（全部新建；括号内为负责人）

| # | 路径 | 负责人 | 说明 |
|---|---|---|---|
| 1 | `tools/four_role_preflight.py` | Coding | 预检工具本体（见 §4.5 设计要求） |
| 2 | `tests/test_four_role_preflight.py` | Coding | 单元测试（见 §4.6） |
| 3 | `docs/four-role-e2e/preflight.md` | Coding | 工具用法、reason code 表、READY 的准确含义 |
| 4 | `.github/workflows/four-role-preflight.yml` | Automation | CI workflow（见 §5.4） |
| 5 | `docs/four-role-e2e/preflight-runbook.md` | Automation | 本地 + CI 运行手册、排障表 |

除以上 5 个文件外，**不得新增、修改、删除任何其他文件**。
特别禁止：`README.md`、`README.*`、`tests.yml`、任何已存在的 `tools/*.py`、
`tests/*.py`、`skills/**`、`agents/*.toml`、`docs/skill-index.json`。

### 4.5 工具设计要求（Coding 的实现约束）

- CLI：`python3 -m tools.four_role_preflight [--codex-home PATH] [--role-source PATH] [--out PATH]`，
  默认向 stdout 输出单份 JSON；`--help` 可用。参数名与 `verify_four_agents.py` 对齐。
- 检查项（每项输出 `status` + `reason_code` + `detail`，detail 不得含凭证与原始日志）：
  1. `codex_binary`：`shutil.which("codex")` 存在，且 `codex --version` 输出匹配
     `codex-cli <版本>`（沿用 `verify_four_agents.py` 的正则语义）。
     缺失 → `CODE_BINARY_MISSING`；版本不可解析 → `CODE_VERSION_UNKNOWN`。
  2. `role_tomls`：4 个角色 TOML 已安装、解析通过、`name/description/developer_instructions`
     非空、sha256 与仓库 `agents/*.toml` 一致。复用 `tools.verify_four_agents.find_role_tomls`
     与 `tools.codex_subagents.verify`（只读调用，不得复制粘贴改写）。
     缺失/损坏/被改 → `ROLE_MISSING` / `ROLE_INVALID` / `ROLE_MODIFIED`。
  3. `codex_login`：`codex login status` 退出码为 0 即通过，非 0 → `LOGIN_MISSING`。
     **只读鉴权检查，不得传入任何 prompt、不得触发模型调用。**
  4. `skill_index`：`docs/skill-index.json` 存在、可解析为 JSON、含 `chef-orchestrator`
     与 `dual-engine-routing` 条目。缺失/损坏 → `SKILL_INDEX_INVALID`。
- 总 verdict：`status` 为 `READY`（全部通过）或 `BLOCKED`（任一失败），
  附 `failed_checks` 列表与 `next_step`（每条 reason code 对应一句可操作下一步，
  登录类下一步必须写「需 owner 在本机登录 Codex 并另行授权额度」，不得写成 Coding 可代做）。
- 退出码：`0` = READY；`2` = BLOCKED；`1` = 工具自身错误（读不到 CODEX_HOME 等）。
  与 `verify_four_agents.main` 的约定（0 PASS / 2 NOT_RUN/INCONCLUSIVE / 1 FAIL）对齐。
- 安全：子进程环境必须 scrub——只传最小 allowlist（`PATH`、`HOME`/`CODEX_HOME`、
  系统必需项），沿用 `tools/codex_probe_isolation.py` 的 allowlist 模式；
  输出不得含环境变量值、凭证、session 原始内容；不得 import 任何网络/模型客户端；
  代码中不得出现 `codex exec` 带 prompt 的调用。
- 语义红线：`READY` 仅表示「具备尝试真实探针的前提」，**不等于四角色已验证**；
  文档与 `--help` 必须写明这一点；spawn 验收仍以 `tools/verify_four_agents.py` 的
  live 探针为准。

### 4.6 验收标准（QA 按此逐项判定，见 §5.3）

- A1：本机运行 `python3 -m tools.four_role_preflight`，10 秒内退出码为 `2`，
  stdout 为合法单份 JSON，`status: BLOCKED`，`failed_checks` 含 `codex_login / LOGIN_MISSING`
  （本机二进制在、角色 PASS、登录缺失——与 §1.2 实测一致），且 `codex_binary` 与 `role_tomls` 为通过。
- A2：每个 reason code 在单测中均可达：用临时 home + 假 `codex` 可执行文件作 fixture
  覆盖 `CODE_BINARY_MISSING`、`CODE_VERSION_UNKNOWN`、`ROLE_MISSING`、`ROLE_INVALID`、
  `ROLE_MODIFIED`、`LOGIN_MISSING`、`SKILL_INDEX_INVALID` 与全通 `READY`。
  单测不联网、不调模型、不依赖本机真实登录状态。
- A3：全量套件仍绿（527 + 新增用例，0 失败、0 新增跳过）；`git status` 只显示 §4.4 的 5 个新文件，
  无任何已存在文件被改。
- A4：与 4 个未合 PR 零文件重叠（按 §5.3 的并集重算命令复核）。
- A5：workflow YAML 合法；CI 语义经本地 dry-run 验证（见 §5.4 验收）。
- A6：无 secret 泄漏：单测含 env allowlist 断言（仿 `tests/test_four_agents.py` 的
  `_assert_probe_env` 模式：断言传给子进程的环境键集合是 allowlist 子集，且
  `SECRET_TOKEN / GH_TOKEN / OPENAI_API_KEY` 不在其中）。
- A7：文档写明 READY ≠ 已验证；`--help` 输出含该声明。
- A8：新代码中无 `codex exec` 带 prompt 的调用、无网络/模型客户端 import
 （QA 用 grep 复核）。

## 5. Handoff 合同（给后三个角色）

通用规则（所有角色）：工作目录固定为试点 worktree
`/home/hatch/workspace/aka-skills-review/four-role-e2e`，分支
`feat/four-role-e2e-pilot-20261201`，基线 HEAD `f10cb2a`。
每个角色开始前先 `git status` 确认干净、确认 HEAD；结束时 `git status` 只应多出
§4.4 中属于自己的文件。**不 commit、不 merge、不发布、不碰凭证、不发起付费/联网模型调用；
`gh` 只做只读查询。** 角色之间不得互相改对方的文件；有分歧先停下来报给编排者，
不得自行扩大 scope。

### 5.1 Coding（R2-coding）

- **Scope**：实现 §4.4 的文件 1–3（`tools/four_role_preflight.py`、
  `tests/test_four_role_preflight.py`、`docs/four-role-e2e/preflight.md`）。
  不碰文件 4–5（属 Automation）与任何已存在文件。
- **输入**：本报告 §4 全文；复用源 `tools/verify_four_agents.py`
  （`find_role_tomls`、版本正则、退出码约定）、`tools/codex_subagents.py`
  （`verify`）、`tools/codex_probe_isolation.py`（env allowlist 模式）、
  `tests/test_four_agents.py`（fixture 与 `_assert_probe_env` 模式）。
- **输出格式**：3 个新文件 + 一份实施说明（写在回复里，不另建文件）：
  每个文件的路径与行数、跑过的命令与退出码、未通过的项（若有）、已知的限制。
- **验收**：§4.6 的 A1、A2、A3、A6、A7、A8 中属于实现的部分
  （A4、A5 由 QA / Automation 复核；Coding 自测不得代替 QA 结论）。
- **证据要求**：贴出 `python3 -m tools.four_role_preflight` 在本机的完整 stdout JSON
  与退出码；贴出新单测的运行结果（用例数/通过数/耗时）；贴出 `git status --short`
  （只应有 3 个新文件）。
- **禁止事项**：见通用规则；另禁：修改任何已存在文件、为图省事复制粘贴
  `verify_four_agents.py` 的函数改写（必须 import 复用）、把登录/模型调用写进工具、
  在输出或日志里打印环境变量值与任何疑似凭证。

### 5.2 QA（R3-qa）

- **Scope**：独立审查 Coding 交付的修订版（不是中间版），不改 Coding 的代码；
  发现问题只报 FAIL + 复现步骤，由编排者决定是否打回 Coding。
  另独立复核 §4.6 全部 8 项，并复核 §2.1 的零重叠结论。
- **输入**：Coding 的 3 个文件（以 worktree 实际内容为准）、本报告 §4.6、
  并集重算命令（见下）、基线 HEAD `f10cb2a`。
- **输出格式**：新文件 `docs/four-role-e2e/qa-verdict-20261201.md`（QA 唯一可写的文件），
  内容：逐项验收表（A1–A8 各 PASS / FAIL / NOT_RUN + 证据命令与退出码）、
  变异探针结果（至少 1 个：改动一处校验条件后对应单测必须变红，改完还原并验证 worktree 干净）、
  重叠复核结果、总体 verdict（**通过 / 打回** + 打回理由清单）。
- **验收**：§4.6 A1–A8 全部 PASS 方为通过；任一 FAIL 即打回。
  变异探针是必做项（沿用 code-review-and-quality 的做法：只读代码不算验证）。
- **证据要求**：所有结论附命令 + 退出码 + 关键输出；不得引用 Coding 的自测结论当证据，
  须自己重跑。并集重算命令（只读）：
  `gh api 'repos/2ndforcecrew/aka-cristi-skills/pulls/90/files?per_page=100' --paginate -q '.[].filename'`
  （#86 同理；#88/#84 用 `gh pr diff N --name-only`），四份并集后与 5 个新文件路径比对，
  交集必须为空。另复核 `git status` 无已存在文件被改。
- **禁止事项**：见通用规则；另禁：直接改 Coding 的文件（即使是修 typo）、
  以「Coding 说通过了」当证据、把 mock/单测通过写成 live Codex 验收、
  在无登录的本机上声称跑通过真实四角色。

### 5.3 Automation（R4-automation）

- **Scope**：实现 §4.4 的文件 4–5（`.github/workflows/four-role-preflight.yml`、
  `docs/four-role-e2e/preflight-runbook.md`），并本地 dry-run 验证工作流语义。
  不碰文件 1–3（属 Coding）与任何已存在文件。
- **输入**：Coding 已交付并经 QA 通过的工具 + 单测（以 QA verdict 为准；
  若 QA 未通过，Automation 等待，不得先行）、本报告 §4.5–4.6、
  现有 workflow 的写法参考（`.github/workflows/tests.yml`，只读参考，不得修改它）。
- **输出格式**：2 个新文件 + 一份实施说明（写在回复里，不另建文件）：
  workflow 触发条件、job 矩阵、每步命令、本地 dry-run 的命令与退出码。
- **验收**：
  - W1：workflow YAML 合法（`python3 -c "import yaml,sys; yaml.safe_load(open('.github/workflows/four-role-preflight.yml'))"` 通过；
    若环境无 PyYAML，用等效解析验证并注明方法）。
  - W2：触发路径仅限 `tools/four_role_preflight.py`、`tests/test_four_role_preflight.py`、
    `agents/*.toml`、本 workflow 文件本身；不得触发全量套件。
  - W3：job 矩阵 ubuntu/macOS/windows，Python 3.12；步骤为：checkout → setup-python →
    跑新单测（`python3 -m unittest discover -s tests -p 'test_four_role_preflight.py'`）→
    跑预检并断言 stdout 为合法 JSON、`status` 在 `READY/BLOCKED` 内、
    退出码与 `status` 一致（READY↔0，BLOCKED↔2）；**不得在 CI 上断言具体 reason code**
    （runner 是否有 codex 不可预设——runner 无 codex 时应为 `CODE_BINARY_MISSING`，
    但断言只允许是「reason code 属于文档列出的集合」）。
  - W4：job 最小化（只跑新单测 + 预检，不跑全量套件），避免 F-5 的 15 分钟 macOS 超时复发；
    显式设 `timeout-minutes`（建议 10）。
  - W5：本地 dry-run：按 workflow 步骤逐条在本机跑出相同命令，退出码与预期一致；
    runbook 含排障表（每个 reason code → 原因 → 下一步）。
  - W6：`git status` 只多出文件 4–5。
- **证据要求**：workflow 文件全文路径、YAML 校验命令与结果、本地 dry-run 每步命令与退出码、
  runbook 路径。不得声称「CI 已通过」——本机无条件跑真实 GitHub Actions，
  只能写「本地 dry-run 通过，CI 待推分支后观察」。
- **禁止事项**：见通用规则；另禁：修改 `tests.yml` 或任何已有 workflow、
  在 workflow 里加 secret、把全量套件塞进新 job、断言 runner 上具体的 reason code。

## 6. 风险与权限边界

- **R-1 登录依赖**：本试点全程不解决 Codex 登录问题。预检工具的 `READY` 状态
  在本机现阶段不可达（登录缺失）；这是预期内的正确输出，不是失败。
  若 owner 日后在本机登录，预检翻为 READY，但仍须跑 `verify_four_agents.py` live 探针
  才算四角色验收——预检从不代替探针。
- **R-2 #90 合并冲击**：#90 若 rebase 后合入，可能改动本试点复用的源文件
  （如 `verify_four_agents.py`、`codex_subagents.py`）；届时预检工具须回归验证，
  不属本试点范围，记为跟进项。
- **R-3 macOS CI 超时复发**：见 F-5；新 workflow 已按 W4 最小化，残余风险为 runner 侧波动，
  由 Automation 在 runbook 中注明。
- **R-4 误读风险**：预检输出的 `READY` 易被误读为「四角色已验证」。
  缓解：工具 `--help`、JSON 内 `disclaimer` 字段、文档三处同时写明（见 A7）。
- **权限边界（重申）**：本试点四角色均不得：登录 Codex、发起模型调用、动用付费额度、
  触碰凭证、合并/发布/部署、修改 main、关闭或合并任何 PR（#84 的关闭由 owner 定）。
  所有产出留在试点 worktree/分支；是否开 Draft PR 由编排者决定，不在本试点内。

## 附录 A. 本报告引用的关键证据定位

- 角色 TOML：`agents/{research,coding,qa,automation}.toml`（main，`f10cb2a`）
- 安装校验：`python3 -m tools.codex_subagents verify --role all` → 4/4 `ALREADY_INSTALLED`，
  `integrity: PASS`，`agent_spawn: NOT_RUN`（2026-12-01 20:53 实测）
- 登录状态：`codex login status` → `Not logged in`（2026-12-01 20:53 实测）；
  Codex CLI `0.164.0-alpha.9`，路径 `/opt/hatch-image/bin/codex`
- 全量套件：527 通过 / skipped=31（2026-12-01 在 `f648ef2` 上实跑；`f10cb2a` 为其 merge，
  树内容相同，QA 应在试点分支上重跑确认）
- 状态矛盾定位：`README.md:300,472`（1/3）vs `skills/visual-design/SKILL.md:10,222`（2/3）
  vs `docs/visual-design-field-validation-website-20261201.md:8-9`（头部 1/3，与正文 §5/§7 的 PASS/2/3 矛盾）
- 过期候选链接：`docs/visual-design-skill/reviews/2026-12-01-evidence-ledger-hardening.md:13`
- PR 文件并集：`/tmp/pr-union.txt`（本角色审计时生成，615 行；后继角色按 §5.2 命令自行重算，
  不依赖 /tmp 文件）

## 附录 B. 审计时间线（UTC+8）

- 20:51:47 收到任务；确认 worktree（`feat/four-role-e2e-pilot-20261201`，HEAD `f10cb2a`，干净）。
- 20:52–20:54 `gh` 只读查询 4 个未合 PR 状态与文件清单；确认 Codex 二进制与登录状态。
- 20:53–20:55 读 AGENTS.md、两份 SKILL.md、`codex_subagents.py`、`verify_four_agents.py`、
  `diagnose_four_agents.py`、`agents/*.toml`、README 相关章节；核实角色安装完整性。
- 20:55–20:57 核实 visual-design 状态三处矛盾与 `4df4def` 的遗漏；计算重叠并集（615 文件 / 14 自由文件）。
- 20:55–20:57 撰写本报告；定出试点任务与三份 handoff 合同；定稿。

— Research（R1-research），2026-12-01
