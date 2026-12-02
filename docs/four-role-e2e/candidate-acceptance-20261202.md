# 候选分支验收记录 — 2026-12-02

分支：`release/chef-integration-candidate`（PR #103）
候选 exact SHA：`35de468bbde19a24d59a79e23bb30786d4437e40`
基线 main：`f10cb2a`。整合内容：PR #98（14b7b7e）＋ PR #96（7643684）＋ PR #102（b430c05）＋ PR #86（5735007）＋ PR #99（5894278）。
验收人：ST（接管令，Issue #100）。

## 1. CI — 6/6 全绿（exact SHA）

- Public Skill Installer Tests：run 46788443808，success（ubuntu／windows／macos 三平台 test job 全过；此前 75e62ca 上唯一失败是 test_install_transaction 的 37→38 计数问题，已在 6155ca1 修复为按 live skill 列表派生）。
- Windows Job Object safe lifecycle：run 46788443860，success。
- PR #99 自身分支 CI（5894278）同样 6/6 全绿，含真实 Windows NTFS fixture（grant／readback／rollback）。

## 1b. 全量测试套件（exact SHA 干净重跑）

- 脚本 `run_suite_modules.sh`（每模块独立进程；模块级 SkipTest 计 SKIP 不算失败），日志 `candidate-suite-by-module.log`。
- **63 模块、695 tests、0 失败、32 skipped**；唯一非 OK 模块是 Windows-only 的 `test_windows_job_runner`（Linux 下模块级 SkipTest，discover 口径计 skipped）。
- 与此前混合 SHA 的 678 数一致：+17 来自 #99 新模块 `test_windows_skill_acl`。
- 日志中出现的 `[CHEF] qa/studio: FAILED` 字样是测试本身的失败路径 fixture 输出（断言预期失败行为），非模块失败——0 个模块报 FAILED。

## 2. Linux 干净安装验收 — 6 步全过（候选 SHA，全新 clone）

验收目录 `/tmp/aka-release-accept-candidate`（候选 clone，HEAD 35de468）与 `/tmp/aka-release-accept-candidate-v100`（v1.0.0，3b5d438）。隔离 `--codex-home`＋`--skills-root`。

1. 干净首装 ✓ — `quick_install --apply` → FILES_VERIFIED，34/34 skills PASS，4 个 role TOML 齐全，`agent_activation: NOT_RUN`（设计如此）。
2. 缺依赖诚实报告 ✓ — python-only PATH 下 `git MISSING、codex_cli MISSING、workspace_keyring MISSING、workspace_oauth_client_id NOT_CONFIGURED`；真实 PATH 下 git／codex 为 AVAILABLE。安装器不伪造依赖。
3. v1.0.0 → 候选真更新＋用户文件保留 ✓ — v1.0.0（33 skills）隔离装 → FILES_VERIFIED；种入用户文件后切候选重装 → FILES_VERIFIED 34/34，新增 awwwards-web-design 已出现；两个用户文件 sha256 更新前后完全一致。
4. 冲突拒绝 ✓ — 篡改 `visual-design/SKILL.md` 后 preview 与 `--apply` 均 FAIL（ValueError「安装中止，请检查配置与文件冲突；不会强制覆盖」），文件未被覆盖。
5. 失败恢复 ✓ — 删 1 个 SKILL.md＋3 个 skill 目录模拟中断安装，重装 FAIL；逐个 `skill_installer uninstall --apply` 清理缺失项后重装 → FILES_VERIFIED，用户文件 sha256 仍一致（075317e 的恢复修复在候选分支上实证有效）。
6. 回退可逆 ✓ — `chef-orchestrator` rollback 后 live sha 与 v1.0.0 源文件完全一致；再 rollback 回到候选版 sha（0383f551…），重装 → FILES_VERIFIED。

## 3. 四角色正式 L4 — PASS（候选版 verifier 真跑）

- 命令：`AKA_CODEX_PROBE_HOME=<probe> python3 -m tools.verify_four_agents --timeout 600 --codex-bin <official 0.164.0-alpha.9> --codex-home <probe> --out docs/four-role-e2e/live-probe-20261202-candidate.json`
- 结论：**PASS，四角色全 PASS**（SPAWN_ATTEMPT → SPAWN_SUCCESS → ROLE_SELECTED → CHILD_COMPLETED → ROLE_PASS 五阶段全过）。
- 根 thread：`01a23467-6bf8-7621-9ec0-206cdfae0b48`；确认的子 thread：research `01a23467-9c03-7512-b4cd-4a55752d6ba8`、coding `01a23467-b09d-7640-8973-01f0e6e89d2b`、qa `01a23467-cf6b-7490-af15-e9a645b1d729`、automation `01a23467-a717-7423-8b29-4f3231a2b075`。
- 实质核实：probe home `sessions/2026/12/02/` 内 5 个 rollout 文件齐全（根＋4 子），根 rollout 终态消息列出四角色与各自真实 thread ID；事件流 `live-probe-20261202-candidate-0fe26420.events.jsonl`（21 events）已存档。
- 关键点：这是合并后的 evaluator（activity 为证明通道、disk proof 只作 corroboration＋否决）第一次真跑即 PASS；attempt-7 的离线重评同样 PASS，结论一致。

## 4. Dual-Engine hybrid 冒烟 — PASS（候选 SHA）

- 任务：`9d363b41-290b-4245-a600-2609c43c56e6`，隔离 calc 工作区（seeded bug：add 做减法），`--kind hybrid --timeout 300`，probe home＋官方 CLI。
- 结论：task 状态 **REVIEW_REQUIRED**（正确终态，不自动 release）；factory／studio／qa 三角色全部 **COMPLETED、exit 0、首次尝试、无 failure**（events 20／17／17）。
- Factory patch 实证为一行修复（`return a - b` → `return a + b`）；原工作区 untouched，修复只在隔离 runs 目录（符合设计）。
- 对照：2026-11-30 Mac Mini 首跑 Studio FAILED（timeout）、QA NOT_RUN；本次在候选代码＋本 VM＋probe home 上三角色全过。Mac 端 Studio 超时是另一宿主的数据点，未在本轮重测（无 Mac 访问）。

## 5. 发布包 — 确定性校验通过，未签名

- 工具：`tools/release_package.py --commit 35de468… --version 1.0.2`（版本取树内 `__version__ = "1.0.2"`）。
- 两次独立构建 byte-identical：`aka-cristi-skills-1.0.2.zip`（31,886,684 bytes），SHA-256 `2a20626d5b7f5cf95ea0bce78ce31d4d9232ab37773943a218a9ef697a965673`；manifest 同样一致。
- 未签名（`signed: false`，符合永久免费开源政策：不买付费签名证书，商业签名／Apple 公证为自愿披露，不绕过系统安全机制）。
- 注意：manifest 内 `runtime_acceptance: NOT_RUN` 是打包工具的静态标注（它不验证运行时）；运行验收证据在本文件第 2–4 节与 Issue #100，不由 manifest 背书。

## 6. 本轮整合中修复的测试缺陷（均已进候选分支）

- `test_chef_dual_engine` sandbox-denial mock：旧 mock 依赖已不存在的 `communicate()` 接缝，合并后 run_codex 走 reader-thread 排空，mock 读不到输出。改为喂真实 BytesIO 管道（6155ca1 前身，合入 75e62ca）。产品代码未为旧 mock 让路。
- `test_install_transaction` 计数 37→38：#86 测试写死旧 main 的 skill 数，main 新增 awwwards-web-design 后 CI 三平台同错。改为按 live skill 列表派生（`len(SKILLS) + 4`，4 为四角色 agent 配置），测试名去掉过时的 "33"（6155ca1）。
- `test_codex_activation` 顺序依赖：`verify_codex_activation.run()` 在 patched PATH 内懒加载 chef_dual_engine，离线 guard 会把 fake codex 认作真 CLI 而拒绝。测试文件顶层先 import runner，使 guard 在 ambient PATH 下建军。仅测试改动，CI 下原本就绿（无真 codex 时 guard 不生效）（6155ca1）。

## 7. macOS 真机干净安装 — PASS（候选 SHA，cristi 本人验证）

- 时间：2026-12-02 约 13:16（北京时间），机器：cristi 的 Mac Mini（foxlai@laiqiangdeMac-Mini）。
- 树：`~/chef-candidate`，`git rev-parse HEAD` = `1686407947f32bb1321f9bf8a01f95fea6f564df`（即候选分支 head 1686407）。注：clone 时报 `fatal: destination path already exists`——因目录此前已存在；`rev-parse` 已确认该目录确为 1686407，无碍。
- 命令：`python3 -m tools.quick_install --apply --codex-home /tmp/chef-clean/codex --skills-root /tmp/chef-clean/skills`（隔离目录，不动现有安装）。
- 结果：**`status: FILES_VERIFIED`，`applied: true`，`rules: PASS`，四角色 research／coding／qa／automation 全部 PASS，34 个 skill 全部 PASS**（含命令 02 修复过的 browser-testing-with-devtools、security-and-hardening、shipping-and-launch），`agent_activation: NOT_RUN`（设计如此，安装器不触发模型调用）。
- 此为候选分支的 macOS 真机验收；此前 cristi 于 2026-12-01 在 Mac 上验证的是 main（f10cb2a），不覆盖候选分支，特此区分。

## 8. 剩余 BLOCKED／未验证项（诚实记录，不标完成）

> 本节为 35de468 时点的记录；现状以第 9–10 节为准。

- 干净 Windows 安装：cristi 正在真机上验证中（2026-12-02）；CI 三平台 test job 已过，但不是用户旅程验收。Windows 真机验证已暂停，等新 SHA（见第 9 节）。
- macOS 真机证据不转移：第 7 节的 macOS PASS 锚定 1686407；新 SHA 6e816f2 改了安装器代码（#105 journaling＋6 个新测试），须在 Mac 真机上重验才算数。
- `.github/workflows/tests.yml` 的 ACL fixture 步骤：已由 CHEF 在 2c51a2c 补推（本 token 无 `workflow` scope，之前推不上去）；7db4bfd 另加 macOS 隔离干净安装验收门。候选分支 CI 在最新 head 1686407 上全绿。
- `install()` kill 窗口：文件已换新、state 仍指旧版的中断窗口未实测 kill 本身（只读码确认顺序），与 #98 验收时相同。
- `agent_activation`：安装验证全程 NOT_RUN（设计如此，不触发模型调用）；四角色 L4 与 hybrid 冒烟是独立的真跑证据。
- 未合 main、未 tag、未发布。等 cristi 最终拍板。

## 9. 新 SHA 6e816f2：PR #105 恢复补丁整合验收（2026-12-02）

候选分支现 head：`6e816f24aa3b6f7ad4ab9e82f7f7815416d67c35`。

### 9.1 合并内容

- 合并 commit `8666c7e`（父 f3df6f1＋fb1749d）：PR #105（分支 `test/windows-durable-skill-recovery`，head fb1749d）整入候选分支。
- a787177：Skill 安装加 journal（备份、树、state 文件发布前记 exact state，checkpointed moves，fail-closed 恢复）；fb1749d：同一模型扩展到全局规则（`tools/chef_global_rules.py`）与角色配置（`tools/codex_subagents.py`）。
- #105 与候选分支的 merge-base 就是 f3df6f1（候选 head 本身）；#105 含 #104 的 harness 内容且与 #104 head b69346b 逐字节一致（`tools/windows_release_acceptance.py`、`tests/test_windows_job_runner.py` 的 marker 健壮化、workflow 文件），即合并 #105 等于一并带入 #104 的全部内容，无缺失。#105＝#104 内容＋fb1749d 的 rules／role journaling＋64 个新增 crash 测试。
- **被排除的 workflow hunk（须 CHEF 补推）**：`.github/workflows/windows-release-acceptance.yml`（新文件，＋30 行，唯一调用 `tools.windows_release_acceptance` 的 CI workflow）。本 token 无 workflow scope，含 workflow 文件的 push 会被拒，沿用 #99 先例在合并 commit 里排除（其余 7 文件全保留，共 906 行增改）。在该 workflow 补推之前，harness 模块已在分支内但不受 CI 执行。另注：tests／tools 内无任何代码 import 该模块，排除它不影响测试套件。
- 补齐的恢复测试（commit `6e816f2`，只补测试、未改产品代码）：`tests/test_install_skill_crash.py` 从 10 增至 16 个测试——file intent 已 journal、未动任何文件时 hard kill（新增 driver 窗口 rules-prepared／role-prepared）；首装 rules／role 无 backup move 时 hard kill（rules-published／role-published／role-state）；live install 中并发编辑 AGENTS.md／role toml／role state.json（checkpoint validator 拒绝、BLOCKED_ROLLBACK_REQUIRED、外部字节原样保留）。

### 9.2 CI（三平台，全绿）

- Public Skill Installer Tests：run 46827158432，success。
- Windows Job Object safe lifecycle：run 46827158446，success。
- Visual Design Skill V0.1 gates：run 46827158495，success。

### 9.3 全量回归（exact SHA 干净重跑）

- 脚本 `run_suite_modules.sh`，日志 `~/workspace/aka-skills-review/candidate-suite-6e816f2.log`：**64 模块、711 tests、0 失败、32 skipped**（基线 63 模块／695 tests；＋1 模块、＋16 tests 均为新增 crash 测试；Windows-only 的 `test_windows_job_runner` 在 Linux 下模块级 SkipTest）。日志中的 `[CHEF] qa/studio/factory: FAILED` 字样是测试失败路径 fixture 的预期输出，非模块失败。
- `python3 tools/generate_skill_index.py --check` 通过（34 installable＋1 reference-only）。

### 9.4 Linux 干净安装验收 — 6 步全过（新 SHA，全新 clone）

克隆：`/tmp/aka-accept-6e816f2`（6e816f2）与 `/tmp/aka-accept-6e816f2-v100`（v1.0.0，3b5d438）。

1. 首装 ✓ — `FILES_VERIFIED`，34/34 skills PASS，4 roles PASS，`agent_activation: NOT_RUN`（设计如此）。
2. 依赖诚实报告 ✓ — 真正 python-only PATH 下 `git MISSING、codex_cli MISSING、workspace_keyring MISSING、workspace_oauth_client_id NOT_CONFIGURED`，`core_install: PREVIEW_ONLY`，不伪造。
3. v1.0.0→候选真更新 ✓ — v1.0.0 先装 33/33 PASS；种入用户文件（my-custom-skill／USER-NOTE.md）；候选重装后 `FILES_VERIFIED` 34/34，awwwards-web-design 出现，35 个目录，用户文件 sha256 前后一致。
4. 冲突拒绝 ✓ — 篡改 visual-design／SKILL.md 后 preview 与 `--apply` 均 FAIL（ValueError「安装中止，请检查配置与文件冲突；不会强制覆盖」），文件未被覆盖。
5. 失败恢复 ✓ — 删 1 个 SKILL.md＋3 个 skill 目录后 `--apply` FAIL（fail-closed）；`skill_installer uninstall --apply` 逐个清理 4 个缺失项后重装 → `FILES_VERIFIED` 34/34。
6. 回退可逆 ✓ — journaled installer（`install_transaction.install`）v1.0.0→候选，rollback 升级 journal 后 live 文件与 v1.0.0 源逐字节一致（chef-orchestrator SKILL.md `75dc2f6408f4`，与上轮验收的 `75dc2f64…` 同值）；重装候选后与候选源一致（`0383f551b3b6`，与上轮 `0383f551…` 同值），visual-design 与 skill-evaluation-gate 两向亦一致。注：`install_transaction.SKILLS` 默认只含 4 个 native skill，须显式传 `quick_install.SKILLS`（v1.0.0 传 33 个、去 awwwards）才装全量；本次脚本初版曾因笔误（"awwwwards" 多一个 w）导致过滤失效，已修正并重跑通过。

### 9.5 四角色正式 L4 — PASS（新 SHA，verifier 真跑）

- 命令：`AKA_CODEX_PROBE_HOME=<probe> python3 -m tools.verify_four_agents --timeout 600 --codex-bin <official 0.164.0-alpha.9> --codex-home <probe> --out docs/four-role-e2e/live-probe-20261202-candidate-6e816f2.json`（约 67 秒，exit 0）。
- 结论：**PASS，四角色全 PASS**，每角色五阶段（SPAWN_ATTEMPT／SPAWN_SUCCESS／ROLE_SELECTED／CHILD_COMPLETED／ROLE_PASS）全 true；MCP preflight `DEDICATED_HOME_NO_LOCAL_REGISTRATIONS`；`agent_completion_observed: true`。
- 根 thread：`01a2358a-f14e-71b3-bbf3-59e9303fc033`；子 thread：research `01a2358b-192b-7ac2-a22a-02cc5764b26c`、coding `01a2358b-2e32-7871-89b4-a266bc4307d1`、qa `01a2358b-3be1-7f00-819a-b7d2c2b830d2`、automation `01a2358b-6e7f-7680-acca-e828e4319a0c`；checked_at 2026-12-02T06:57:06Z；codex-cli 0.164.0-alpha.9；scope NATIVE_ROLE_IDENTITY_AND_TURN_COMPLETION。
- 实质核实：probe home `sessions/2026/12/02/` 内 5 个 rollout 文件齐全且 ID 对上，根 rollout 含四个子 thread ID；事件流 `docs/four-role-e2e/live-probe-20261202-candidate-6e816f2-294e26d2.events.jsonl`（12 events）已存档。
- 注：本次 L4 执行的 exec 调用返回了 `userConfirmationStatus: timed_out` 的系统提示；但 verdict 文件、events 文件与 5 个 rollout 文件均已落盘且 ID 互相对上，证据链完整。是否采信由 ST／cristi 定夺；如需重跑，须另行授权，不在本轮内擅自重跑。

### 9.6 第二步安全门禁缺口清单（只列清单，未修）

同一 SHA 6e816f2 上的调研结论（调研员独立重扫核实，SkillSpector v2.12.0，`--no-llm`）：

**A. 剩余扫描发现**
- A-01：`tools/` 77 条非 `.pyc` 发现（HIGH 22／MEDIUM 54／LOW 1）无逐条定性结论，0 条在 6e816f2 上有处置记录——需按 REAL／FALSE_POSITIVE／UNCONFIRMED 三分类复核并附源码证据。
- A-02：`tools/` 109 条 `.pyc` 相关发现（SC8×55、SC9×54）是否计入仓库结论未定；仓库内 tracked `.pyc` 为 0 个，该目录是 git-ignored 本地产物——需在干净 clone 上重扫确认，或门禁书面定为不计入。
- A-03：#105 新文件 `tools/windows_release_acceptance.py` 的 3 条 AST4 MEDIUM（:28／:43／:83 三处 subprocess 调用）无处置——需逐条确认 argv 固定／无 shell／无不可信输入注入。
- A-04：#105 其余 4 个改动文件（install_transaction／skill_installer／chef_global_rules／codex_subagents）本次重扫 0 发现，但无书面确认记录。
- A-05：`skills/` 10 条残留中无 AE1（命令 02 已关），但 chef-orchestrator／SKILL.md 仍 `obfuscated_instruction_text` 降级、visual-design 一份参考仍 `static_parse_limit` partial。
- A-06：security-and-hardening 两份 security-checklist／hardening-patterns 及 shipping-and-launch 同名副本仍 `static_parse_limit` partial——需 clean engine 重扫或书面接受残留。
- A-07：`tools/` 4 个 partial 文件（chef_dual_engine／four_role_preflight／workspace_auth／workspace_github）无扫描器证据；旧基线（2026-11-15）口径不同，不可直接对比。
- A-08：仓库根整扫口径无结论（100 分、861 条，但 coverage 0.0%、641 组件全部 partial）——需先书面定死“可安装产物扫描范围”再重扫；其中 docs 的 30 条 RP1 是 remediation 文档自身引用的命令文本回声。
- A-09：旧 #247／#250 的 AST4 指控在 6e816f2 上无指纹级新旧对账（finding_id 每次重生成，不可作比对键；同文件不同行仍有 AST4，行号已漂移）。
- A-10：`vendor/` 非 skills 面（docs／hooks／scripts／agents／commands 等）无扫描结论——需定范围扫描并逐条定性，或书面划定不随 skill 安装分发、无需同等门禁。

**B. 覆盖缺口**
- B-01：扫描器对 `npx --package=` 形式盲视（/tmp 探针实证）——6 处 pin 的有效性只能由 grep＋registry＋live npx 证明，不能由重扫证明。
- B-02：RP1 规则对 JSON args 形式误判（browser-testing :41、deprecation :91，2 条已知 FP 常驻）——总分恒为 100 CRITICAL，分数本身不能作为放行信号。
- B-03：`--no-llm` 下语义类问题只在静态层排除（13 个 static_patterns 分析器 degraded、4 个语义分析器 disabled）。
- B-04：WP4 口径未重数（上次 grep 得 58 行／28 文件，与 55 项口径不同，不直接可比）。
- B-05：#105 恢复逻辑只有 Linux 离线 kill 模拟（16 个测试皆同机制），无 Windows 真机证据。
- B-06：`install()` kill 窗口未实测 kill 本身（只读码确认顺序），锚定旧 SHA 35de468，6e816f2 后无新验收覆盖。
- B-07：`tools/windows_release_acceptance.py` 无运行记录（仓库内 0 处引用）。
- B-08：本轮查询时 PR #103 CI 的 macOS／Windows job 仍在跑（后已全绿，见 9.2——调研员查询时点滞后，特此订正）；Linux 全套数以 6e816f2 重跑为准（711 tests，见 9.3）。
- B-09：干净 Windows 安装验收未完成（cristi 真机验证暂停等新 SHA）；macOS 1686407 的 PASS 不覆盖 6e816f2 的增量。
- B-10：第 3–4 节的 L4 与 hybrid 冒烟证据锚定旧 SHA 35de468；L4 已在 6e816f2 上重跑 PASS（见 9.5），hybrid 冒烟尚未在 6e816f2 上重跑。
- B-11：MCP 隔离完整性依赖 CLI 自身行为，preflight 覆盖不完备（项目级 `.codex/`、其他全局配置源、环境变量指定的 MCP 未被覆盖）。

**C. Issue #31 证据缺口（正文 7 项 checkbox 全未勾选、0 条 comments）**
- C-01：旧 #247（AST4，verify_codex_activation）仍 BLOCKED——证据包 E-247-1～E-247-3 为离线测试已过，E-247-4～E-247-8（dedicated home 真实生效、host MCP 未加载 canary、host 凭证未继承、超时后代全灭真实 Codex 版、私密上下文检查）全部 NOT_VERIFIED。
- C-02：旧 #250（AST4，verify_four_agents）仍 BLOCKED——AST4 指控本身判 FP，但“超时后代全灭验证缺口（WP-C）”仍结转 BLOCKED。
- C-03：#322 启动→指派竞态代码已修（CREATE_SUSPENDED 创建、入 job 后 ResumeThread），但关闭条件是真机证据不是代码合并——需 Windows 真机上超时后子／孙进程全灭的实测。
- C-04：44 项 NEEDS_REVIEW 的独立复核无“逐项＋机器可读台账”成品。
- C-05：115 项历史条目未逐项落盘处置（只有 ledger 分类标注，无独立成文处置清单）。
- C-06：原始外部 67／24 扫描报告仍缺失（需 hash／版本／flags／原始 findings，或书面定为 UNAVAILABLE 并单独验收决定）。
- C-07：完整范围重扫＋可安装产物精确重扫未在 6e816f2 上闭环（根整扫 coverage 0.0%，分目录口径不一，无统一“完整范围”定义）。
- C-08：独立安全复核签字与外部 UAT 缺失。
- C-09：Issue #31 本身自 2026-11-24 triage 后无状态变更记录。

## 10. 第二步安全门禁 — 逐项结论（SHA 1dc8aac，2026-12-02）

### 10.1 锚定与方法

- 代码 SHA **1dc8aac**（`1dc8aace5c858da13671067d85cbc2cd30e50831`；fixer commit，基底 6d589ae，代码同 6e816f2＋B-04 的 pin）。分支现 head **08c6e3a**（docs-only 证据 commit，代码仍为 1dc8aac）。
- 流程：researcher A（A 类扫描复核）＋ researcher B（B 类覆盖＋C 类 Issue #31）并行调研 → fixer 修真实问题（B-04 pin＋C-04／C-05 证据产物）→ verifier 独立复核＋L4 clean／hybrid 重跑 → 独立 reviewer 逐项审计＋Linux 6 步重跑，总体 verdict **FIX_WITH_COMMENTS**（本轮独立安全复核签字，见 10.8）。
- 分项核查时点（各 agent 交付时间，北京时间）：researchers 约 15:15–15:48；fixer 约 15:48–16:07；verifier 约 16:07–16:17；reviewer 约 16:20 起、交付于 16:27:44（reviewer 报告原文末尾写 17:30，疑为笔误，按交付时间）。Issue #31 的评论（15:27 CST）早于草案时点却未被草案采纳——草案引用的 researcher-B 数据滞后，终版已按 reviewer 的独立查询订正（见 10.4 C-09）。
- 本轮结论：A 类 0 REAL；唯一代码修复为 B-04 的 pin；其余全部是证据、书面定义与书面结论。未合 main、未 tag、未发布。

### 10.2 A 类结论（researcher A 调研、reviewer 逐项审计确认）

| 项 | 结论 | 证据 |
|---|---|---|
| A-01 | CLOSED（75 FP）＋ 2 项 UNCONFIRMED（同源：`tools/workspace_sync.py` Windows 模式归一化 `0o666`，#22 TM1 :182／#74 TM3 :185）——关闭条件：Windows 真机跑同步备份查生成文件实际 ACL；POSIX 路径 0o600 且 fail-closed。**不阻塞发布**（见 10.9），记为已知未确认项，随 B-09 真机验证时一并查 | 77 行全表 file:line＋源码依据（researcher-A.md §A-01）；reviewer 抽查 10 条与源码逐行相符 |
| A-02 | CLOSED（109 条 .pyc 不计入） | 干净 clone tracked .pyc=0、无 .pyc 文件；重扫 77 条与工作区非 .pyc 集合指纹一致；工作区 54 个 .pyc 全部 timestamp 制、mtime+size 与 .py 吻合；reviewer 自已全新 clone 核实 `git ls-files \| grep .pyc`＝0 |
| A-03 | CLOSED（3 条 AST4 全部 FP） | windows_release_acceptance.py :28（固定 `git -C rev-parse HEAD`）、:43（固定 quick_install argv，tempdir 路径）、:83（`-c` 脚本为文件内嵌固定字面量，参数走 sys.argv）；argv 固定、无 shell、无不可信输入注入 |
| A-04 | CLOSED（其余 4 文件重扫 0 发现） | install_transaction／skill_installer／chef_global_rules／codex_subagents 单文件 JSON：0 issues、score 0、覆盖率 100% |
| A-05 | CLOSED（skills/ 10 条全部 FP），附订正：新鲜扫描仍有 1 条 AE1（chef-orchestrator SKILL.md:47，5 处引用真实存在＋零宽字符 0），并非 9.6 所写的“无 AE1” | scan-skills.json 恰好 10 条；reviewer 核实 5 处引用文件真实存在（skill-index.json 22,454 B、dedup-decisions.md 15,991 B），零宽／Cf 字符 0 |
| A-06 | CLOSED（书面接受残留） | clean engine（pristine source @ 89e9087）重扫 partial 仍在（扫描器 span 限制）；hardening-patterns.md 新见 6 条全部 FP（SSRF1 :160 为 SSRF 防御说明、PE3 :286–293 为“`.env → NOT committed`”树形图，均在 `// BAD:` 反例／防御文字内） |
| A-07 | CLOSED（4 个 partial 文件逐文件取证） | chef_dual_engine 12 条、four_role_preflight 2 条、workspace_auth 9 条、workspace_github 5 条，与全量扫描同指纹；单文件 JSON 计数与分数一致 |
| A-08 | CLOSED（范围已书面定义＋按范围重扫 81 条全部 FP，0 REAL） | 范围：9 原生＋25 vendored＋templates＋agents 4 个 toml；tools／tests／docs／vendor 非 skills 面不分发；reviewer 自已重数 81（skills 10＋vendor 递归 70＋reference-only interview-me TR2 1 条＋templates 0＋agents 1）；docs ASI16（即 RP1 标签）恰好 30，全部是 remediation 文档命令文本回声（安装器内 grep `npx` 0 命中） |
| A-09 | CLOSED（指纹级对账完成；AST4 指控三快照均为 FP；#322 修复已在源码核实）。BLOCKED 身份本身不由本次关闭（关闭条件是 E-247／E-250 真机证据，见 C-01／C-02） | #247：104–105 → 131–133 → 112–113；#250：331–332 → 358–359 → 628–631；执行点已迁移至 run_in_job／run_in_process_group（AST4 现落在 chef_dual_engine.py:264／:419 与 aka_windows_job_runner.py:514–518）；#322：CREATE_SUSPENDED :40／:517、AssignProcessToJobObject :520、ResumeThread :290、嵌套 job 拒绝运行 |
| A-10 | CLOSED（vendor 非 skills 面书面划定不随安装分发；201 条中 HIGH 31 已抽查分组，0 REAL） | 安装器明文＋tools/ 内 0 引用（唯一命中是 quick_install.py:7 的“never installed”声明）；scan-vendor-skills.json 241 条＝skills 内 40＋圈外 201，数字逐项一致 |

### 10.3 B 类结论（researcher B 调研、reviewer 逐项审计确认）

| 项 | 结论 | 证据 |
|---|---|---|
| B-01 | CLOSED（扫描器对 `npx --package=` 盲视已复现；6 处 pin registry 均 HTTP 200） | /tmp 探针：`--package=` 形式 0 issues／score 0，同义裸形式 1 条 RP1／score 7；typescript@5.9.3、@lhci/cli@0.16.1 等逐一核实 |
| B-02 | CLOSED（书面结论：2 条已知 RP1 FP 常驻，总分恒 100 CRITICAL，分数不能作为放行信号） | browser-testing :41（65 HIGH，4 条）、deprecation :91（7 LOW，1 条），fingerprint 已记录；新鲜全树扫 241 项仍 100 分 |
| B-03 | CLOSED（书面局限说明） | 单 skill 扫 4 个语义分析器 disabled；多组件扫 13 个 static_patterns degraded；vendor 全树扫 274 组件 87.2%（239 完全／35 部分／0 未检） |
| B-04 | CLOSED（口径定死为全树 RP1 finding 条数；全树 RP1 55→40，skills 19→2；源文件 pin 已修，sync --check clean） | fixer：`vendor/addy-agent-skills/references/performance-checklist.md:195/198/200/203` 的 4 处 pin（lighthouse@13.6.0、webpack-bundle-analyzer@5.4.3、vite-bundle-visualizer@1.2.1、bundlesize@0.18.2，逐个核实 registry HTTP 200）；`node vendor/addy-agent-skills/scripts/sync-shared-references.js --check`：`16 shared-reference copies match.` exit 0；4 份 performance-checklist md5 全同 `f5ae8b55…`；skills/ 内 grep 未 pin 的 npx 只剩 2 条已知 FP |
| B-05 | PARTLY（16 测试确为 Linux 离线 kill 模拟；PR #106 补了 hosted-runner 证据；仅剩 cristi 物理真机） | crash 测试 16 个 `def test`，`child.kill()` 在 :139／:143；PR #106 run 46831521024 success，job 日志 6 项全 PASS（clean_install_and_repeat、external_process_kill_and_checkpoint_recovery、old_release_to_candidate_upgrade、rollback_and_unrelated_file_preservation、uncheckpointed_automatic_recovery、uncheckpointed_interruption_fail_closed） |
| B-06 | CLOSED 附订正（kill 顺序读码确认；“未实测 kill 本身”不精确——真实 OS kill 已在 crash 测试与 PR #106 Phase 3 行使；真正缺的是非插桩随机时刻 kill、真实 CLI 入口 kill、物理真机 kill，记为残留） | `prepare_publish`（:656）→ `_save(journal)`（:667，intent 先落盘）→发布→`commit_step`（:638）→ `_save`（:650，checkpoint 后写）；skill 内 backup→publish→state |
| B-07 | PARTLY（workflow 文件已进分支 6d589ae；harness 已有 10 次旧分支成功运行＋PR #106 的 1 次，11 次全部 success；仅 PR #103 本分支仍无运行记录。裁定见 10.8 第 6 条） | 旧分支运行现为 10 次（8 次 test/windows-release-acceptance＋2 次 test/windows-durable-skill-recovery），另 PR #106 1 次；32f9072 与 6e816f2 的 diff 仅 workflow＋docs，无代码改动；`gh run list --branch release/chef-integration-candidate` 至今仍为空 |
| B-08 | CLOSED（6e816f2、6d589ae、1dc8aac 三轮 CI 全绿） | 1dc8aac：46836813665／46836813723／46836813684；6e816f2：46827158432／46827158446／46827158495；6d589ae：46831191449 |
| B-09 | NOT CLOSED（Windows 6d589ae PASS 已存在但不转移到 1dc8aac；macOS 1686407 不覆盖；1dc8aac 的 Windows／macOS 真机均为 NOT_RUN，等 cristi 重验） | Issue #100 评论 7338952161（2026-12-02T08:03:37Z，cristi 本人）：rev-parse `6d589ae6452ea79c36fdff2d6c467193ce50c446`，FILES_VERIFIED 34/34，隔离目录 `C:\chef-clean\codex`＋`C:\chef-clean\skills`；该评论原话写明“最终 SHA 确定后 Windows／macOS 须再拉一次验最终版”；#100 内无 6e816f2／1dc8aac 的 macOS 重验证据 |
| B-10 | CLOSED（L4 clean PASS on 1dc8aac；hybrid PASS on 1dc8aac） | 见 10.5 |
| B-11 | NOT CLOSED（已评估未实现，记为已知局限；不阻塞发布，见 10.8 第 5 条） | verify_four_agents.py:566 是无条件常量赋值；`probe_environment` 只读 probe home 的 config.toml 顶层 key（`startswith(("mcp","plugin","hook"))`）；仓库内无 `.codex/`；env allowlist 透传 HOME／USERPROFILE／APPDATA；5 类未覆盖源（项目级 `.codex/`、其他全局源、env／`-c` 注入、嵌套 key、缺文件真空通过）已逐项评估 |

### 10.4 C 类结论（researcher B 调研、reviewer 逐项审计确认）

| 项 | 结论 | 证据 |
|---|---|---|
| C-01 | NOT CLOSED（E-247-1～3 在 6e816f2 上通过；E-247-4～8 全部 NOT_VERIFIED，需真机＋真实 Codex） | D1 日志存在（wp-d-e247-1／2-3）；全工作区＋仓库搜 canary／ProcMon：无任何 D2 新证据文件 |
| C-02 | NOT CLOSED（AST4 指控判 FP；WP-C 超时后代全灭仍缺真机证据，与 E-247-7 同源缺失） | A-09 |
| C-03 | NOT CLOSED（CREATE_SUSPENDED＋入 job 后 ResumeThread 代码已在；缺 Windows 真机超时后子／孙全灭实测） | A-09 |
| C-04 | CLOSED（证据形态）：独立复核机器可读台账已产出（44 项，与 security-findings.json 全量比对 0 差异；独立处置 FP 37／无直接对照 7）。7 项无直接对应（#24／#34／#35／#36／#242／#243／#248）诚实标 null，处置待裁定（见 10.8 第 2 条）。注记（不得删）：fingerprint 系从 security-findings.json 原样复制，`fingerprint_verification: NOT_VERIFIED`；0 差异是与原文件逐字段比对的结果，不是独立重扫验证 | `~/workspace/aka-skills-review/triage-ledger-20261124.json`（仓库外，与 ledger 同目录）；reviewer 全量程序化比对 0 差异；ledger 自述新扫描报告是纯文本、无 fingerprint，只能按 rule+文件+行对账；ledger 未具个人名（reviewer 为 ledger 文档本身），原始 reviewer `independent-review44` 逐项保留 |
| C-05 | EVIDENCE PRODUCED，关闭待 cristi 拍板：115 项处置清单已入分支，(rule, file, start_line) 的 multiset 与 security-findings.json 的 115 项 HISTORICAL 完全相等（84 个唯一三元组，多行是扫描器对同一位置的重复计数），review_index 集合亦相等；文件头写明关闭由 cristi 拍板、口径为“已复核为历史数据、底层历史风险不重新认证”（非“风险已排除”）、非独立性保留（reviewer 均为 codex-root） | `docs/four-role-e2e/historical-115-disposition-list.md`（2163 行，commit 1dc8aac）；AS3 106／E1 3／EA2 5／PE3 1；HIGH 1／MEDIUM 114；report 72／triage 43 |
| C-06 | RECOMMEND UNAVAILABLE（67／24 原始报告全仓找不到，只有 UNAVAILABLE 文字断言；须 cristi 单独验收决定。不得与 255 项扫描的 provenance 混淆，`original_scan` 字段齐全） | security-findings.json:816 原文即该断言本身；工作区＋仓库均无 67／24 报告文件 |
| C-07 | PARTLY（A-08 的范围定义可接受为统一定义；但“完整范围”根整扫未在 6e816f2／1dc8aac 上做，根整扫 coverage 0.0% 未变，重扫闭环不成立） | A-08 定义与 81 条重扫已验证成立；step2/ 与工作区内无任何 6e816f2／1dc8aac 上的根整扫报告 |
| C-08 | PARTLY（独立安全复核签字：本轮 reviewer 的 verdict 即为本次签字；外部 UAT 仍缺失） | 三份文档 grep `sign-off\|signoff\|signed off\|approved by` 0 命中；`docs/evidence/uat-template.json` gates 8–13 全部 NOT_RUN、path／sha256 均为 null |
| C-09 | NOT CLOSED（Issue #31 仍 OPEN；现为 1 条评论＋2 项已勾选、5 项未勾选。勾选者为生产方 2ndforcecrew，非独立方——勾选本身不构成独立验证；C-04 的 0 差异比对与 C-05 的 multiset 相等才是这两行的独立证据） | Issue #31（gh 核实）：1 条评论（2ndforcecrew，2026-12-02T07:27:21Z，历史台账 reconciliation 说明）；2 项已勾选（44 项与 115 项两行）、5 项未勾选；自 2026-11-24 triage 后 issue 本身的状态变更即为本次评论与勾选 |

### 10.5 L4／hybrid — 两次跑对照（1dc8aac 新跑，verifier 执行、reviewer 核对）

- L4 旧跑（6e816f2）：PASS，根 01a2358a-f14e-71b3-bbf3-59e9303fc033，四子 01a2358b-192b-…／2e32-…／3be1-…／6e7f-…，events 12，checked_at 2026-12-02T06:57:06Z，含 `userConfirmationStatus: timed_out` 提示（已披露）。
- L4 新跑（1dc8aac）：**clean PASS，无 caveat**（本次 exec 返回 `userConfirmationStatus: approved`，全程无 timed_out 提示）。根 01a235ce-e680-7d03-b942-97579a560c0a；子 research 01a235cf-1a91-75e0-9e04-c07023bf6f48、coding 01a235cf-3c5b-7351-8d76-08fc8ed9b5ab、qa 01a235cf-5e0c-7592-bbc7-9312dbf566b4、automation 01a235cf-9dc2-7053-ba42-925621b00a75；checked_at 2026-12-02T08:11:19Z；耗时约 121 秒，exit 0；events 14（`live-probe-20261202-candidate-1dc8aac-ece55c87.events.jsonl`，根 thread 出现 7 次；子 thread ID 不在 events 文件内是正常的——那是根 thread 自己的事件流，6e816f2 的 events 文件同样只含根 thread）。实质核实：probe home `sessions/2026/12/02/` 内 5 个 rollout 文件齐全（根 08-11-23＋四子 08-11-34／43／52／08-12-08），根 rollout（101 行）内含全部 4 个子 thread ID，末尾 `task_complete` 落盘。证据已入库 docs-only commit 08c6e3a。
- Hybrid 旧跑（35de468）：PASS，task 9d363b41-…，REVIEW_REQUIRED，events factory 20／studio 17／qa 17。
- Hybrid 新跑（1dc8aac）：**PASS**。task ff2a05df-5f36-46d7-98b3-92d81a1534a9，终态 REVIEW_REQUIRED，release BLOCKED，delivery NOT_REQUESTED；factory／studio／qa 全部 COMPLETED、exit 0、attempt 1；events factory 22／studio 15／qa 21（reviewer 从 DB 核实；20／17／17 是旧跑的数，不得混淆）；factory patch 恰好一行 `return a - b` → `return a + b`（patch sha256 `96fb3d60…`），studio／qa patch 为空（`e3b0c44…`）；原工作区未动（`git status` 干净，calculator.py 仍为 `a - b`）。注记：factory 输出称 pytest 未装、改用 `python3 -c` 跑两个 test 函数（均通过）；qa stderr_tail 有一行 codex 模型管理器 `ERROR ... failed to refresh available models: request timed out`，qa 仍 COMPLETED／exit 0，不影响结论。工作区：`/tmp/chef-hybrid-smoke-1dc8aac/calc`（git commit `716a876`），DB 同目录 `chef.sqlite3`。

### 10.6 Linux 6 步干净安装验收 — 6/6 PASS（1dc8aac，reviewer 亲自重跑）

全新 clone（`/tmp/aka-accept-1dc8aac` @ 1dc8aac、`/tmp/aka-accept-1dc8aac-v100` @ 3b5d438／tag v1.0.0），隔离 `--codex-home`／`--skills-root`。§9.4 的 step-1 脚本在工作区内未找到，按 §9.4 文字＋`linux-acceptance-20261202.md` 重建；日志 `~/workspace/aka-skills-review/step2/reviewer-6step-1dc8aac.log`、step 6 日志同目录 `reviewer-6step-1dc8aac-step6.log`。

1. 首装 PASS — FILES_VERIFIED，34/34 skills PASS，4/4 roles PASS，34 个 skill 目录，4 个 role TOML。
2. 依赖诚实报告 PASS — python-only PATH：`git MISSING、codex_cli MISSING、workspace_keyring MISSING、workspace_oauth_client_id NOT_CONFIGURED`；真实 PATH：git／codex AVAILABLE。
3. v1.0.0→候选真更新＋用户文件保留 PASS — v1.0.0 33/33 FILES_VERIFIED；种入用户文件后候选重装 34/34，awwwards-web-design 出现，35 个目录；用户文件 sha256 更新前后一致（`548f9920…`／`786d4283…`，与 §9.4 所载值相同）。
4. 冲突拒绝 PASS — 篡改 visual-design／SKILL.md 后 preview 与 `--apply` 均 exit 1 FAIL（ValueError「安装中止，请检查配置与文件冲突；不会强制覆盖。」），文件未被覆盖。
5. 失败恢复 PASS — 删 1 个 SKILL.md＋3 个 skill 目录后重装 FAIL；4 个缺失项逐个 `skill_installer uninstall --apply`（全部 applied）后重装 → FILES_VERIFIED 34/34；用户文件 sha256 仍一致。
6. 回退可逆 PASS — journaled installer（`install_transaction.install`，v1.0.0 传 33 个名、候选传 34 个名）v1.0.0→候选，rollback 升级 journal → `ROLLED_BACK`，chef-orchestrator／visual-design／skill-evaluation-gate live 文件与 v1.0.0 源逐字节一致（`75dc2f6408f4`／`f2cf1a10f102`／`d4ff06f834ec`，与 §9.4 同值）；重装候选后 FILES_VERIFIED 34/34，live 与候选源一致（`0383f551b3b6`／`c741621728e2`／`d4ff06f834ec`）。

### 10.7 回归与 CI（1dc8aac）

- 全量回归（`run_suite_modules.sh`，日志 `~/workspace/aka-skills-review/candidate-suite-1dc8aac.log`）：**64 模块、711 tests、0 失败、32 skipped**（63 exit 0＋1 SKIP：Windows-only 的 `test_windows_job_runner`，Linux 下模块级 SkipTest）。计数口径说明：“711”核实正确——直接加总 “Ran N tests” 行得 710 是漏计了 test_stdin_isolation 的单数行 “Ran 1 test”，不是日志错误。
- `python3 tools/generate_skill_index.py --check`：exit 0，`index fresh (34 installable, 1 reference-only)`。reviewer 抽查：3 个模块 test_skill_installer 17 tests OK、test_chef_dual_engine 5 tests OK、test_install_transaction 27 tests OK。
- CI（三平台，全绿）：Public Skill Installer Tests run 46836813665 success（10m20s，5 jobs 全绿：ubuntu／windows／macos＋quality＋windows-package）；Windows Job Object run 46836813723 success（55s）；Visual Design gates run 46836813684 success（19s）。触发时间 2026-12-02T07:56:21Z，head SHA 逐一核实为 1dc8aac。

### 10.8 八个决定的裁定（reviewer 意见，终决在 cristi）

1. **sync `--check` CI 门**：建议加，**不阻塞发布**。B-04 修复已验证（sync clean、md5 一致）；门是防复发，不是修漏洞。加门须改 `.github/workflows/`（ST 无 scope，须 CHEF 推），列为后续建议。
2. **C-04 的 7 项无直接对应**（#24／#34／#35／#36／#242／#243／#248）：**接受同行指针作为诚实记录，不视为已独立复核**。7 项的原处置已在 ledger 中标明、无隐瞒，且无一指控 REAL；不阻塞发布，但须在门禁文件中写明这 7 项的独立复核仍是缺口；若要彻底闭环，7 项量小、可另行逐项复核。
3. **C-05 关闭与否**：**接受 security-findings.json＋115 项清单作为处置记录，关闭由 cristi 拍板**。关闭的是“处置记录完整性”，不是“底层风险排除”——清单头已写明此口径，建议 cristi 按此口径接受。
4. **C-06**：**接受 UNAVAILABLE，单独验收决定**。报告多轮找不到，继续找的收益低；由 cristi 单独决定是否接受该缺失放行。建议接受（255 项新审查已独立覆盖同类范围），但须写明这是接受缺失，不是找回报告。
5. **B-11**：**不阻塞发布，记为已知局限**。缺口是“检查不完备”，不是“已发现越界”；L4 行为证据与代码审查未发现实际 MCP 越界。5 类缺口须写入门禁文件；是否扩展 preflight 由 cristi 定优先级。
6. **B-07**：**#106 的运行算该 workflow 在候选代码上的运行记录**（代码级等价：32f9072 与 6e816f2 的 diff 仅 workflow＋docs，run success 且 6 项全 PASS）。但不等同于“PR #103 本分支的运行”——候选分支本身仍无记录。结论：算数，建议在 PR #103 上补一次运行以消除形式缺口；不阻塞发布。
7. **C-07**：**A-08 的定义可接受为统一定义，但 C-07 仍为 PARTLY**。定义与重扫数（81）已验证成立；“完整范围”根整扫仍未做（coverage 0.0% 未变），故重扫闭环不成立。
8. **阻塞发布清单终裁**：见 10.9。

### 10.9 阻塞发布清单（终裁，reviewer）

- **B-09（最终 SHA 的 Windows／macOS 真机安装）：阻塞发布。** Windows 6d589ae PASS 不转移到 1dc8aac（cristi 本人留言亦要求最终 SHA 再验）；macOS 同理；1dc8aac 真机目前 NOT_RUN。
- **C-01／C-02／C-03（真机证据）：阻塞发布。** E-247-4～8、WP-C、真实 Codex 超时后代全灭——Issue #31 BLOCKED 的核心证据缺口，自 11-24 以来无新证据。代码侧已验证无 REAL，但隔离完整性的真机证据缺失，对外分发前须有。
- **C-08 外部 UAT：阻塞发布（对外分发），不阻塞内部验收。** UAT 全空是事实；其缺失不影响代码正确性结论。发布前至少完成一轮外部 UAT，或 cristi 书面接受“本次发布无外部 UAT”并记录。
- **A-01 的 2 项 UNCONFIRMED：不阻塞。** POSIX 路径已验证 0o600 且 fail-closed；Windows ACL 风险是“未知”不是“已知漏洞”，且只影响备份文件 ACL；记为已知未确认项，随 B-09 真机验证时一并查（跑同步备份查生成文件实际 ACL）。

### 10.10 仍未闭环的项汇总

- 须 cristi 真机：B-09（Windows／macOS 最终 SHA 重验）、B-05 剩余（物理真机 kill＋恢复）、C-01／C-02／C-03（E-247-4～8、WP-C、真实 Codex 超时后代全灭）、A-01 的 2 项 UNCONFIRMED（随 B-09 一并查）。
- 须 cristi 拍板：C-05 关闭（按“处置记录完整性”口径）、C-06 UNAVAILABLE 接受、C-04 的 7 项（接受同行指针记录）、B-11 是否扩展 preflight、sync CI 门（建议加，不阻塞）、C-07／C-08 的接受口径（外部 UAT 做还是书面接受缺失）。
- 建议补的形式项：PR #103 本分支补一次 `windows-release-acceptance` workflow 运行（B-07 形式缺口）；C-04 的 7 项量小、可另行逐项复核以彻底闭环。
- 本轮内可闭环的已全部闭环或已产出证据（A 类 0 REAL；B-04 已修＋sync clean；C-04／C-05 证据已产出；L4 clean＋hybrid 已在 1dc8aac 上重跑；Linux 6 步已在 1dc8aac 上重跑 6/6 PASS）。

### 10.11 诚实注记

- Reviewer 未亲自重跑全树 vendor 重扫（B-04 的 55→40 计数以存档 JSON `step2/evidence/scan-vendor-full.json`，ASI16＝40＋独立的 skills/ grep验证）；L4 与 hybrid 的 live Codex 调用未重跑——verifier 的 1dc8aac artifacts 齐全且逐项核对过（verdict＋events＋5 rollouts＋DB＋patch），证据链完整，无需重跑。
- Hybrid 证据核对时，一次工具返回被执行风险检查标记（DB dump 内含 agent 生成的命令文本）；reviewer 对此只做了只读 SELECT 与纯文本读取，未执行、未复现其中任何命令；hybrid 结论来自只读查询与 patch 文件文本。
- 本节中“1dc8aac”指代码 SHA；分支 head 现为 08c6e3a（docs-only 证据 commit），代码与 1dc8aac 一致。后续再有 docs-only commit，代码 SHA 不变；再有代码改动则 SHA 变化、证据须重锚。

## 11. cristi 授权 ST 拍板五项（2026-12-02 16:46，原文“按你意思做”）

cristi 在主聊天授权 ST 按判断决定 §10.10 的拍板项。以下决定由 ST 作出并记录，cristi 一句话可推翻其中任何一项。

1. **C-05 关闭**：按“处置记录完整性”口径关闭。115 项清单已入分支（2163 行），集合与源完全相等，已逐项核对。明确：关闭的是处置记录完整性，不是底层风险排除。
2. **C-06 接受 UNAVAILABLE**：67／24 原始报告经多轮搜查全仓找不到，接受缺失，不再追。这是接受缺失，不是找回报告。
3. **C-04 的 7 项**：接受为同行指针记录（peer-pointer），明确标注 NOT independently verified，不视为已独立复核。
4. **B-11 不扩展 preflight**：记为已知局限，5 类未覆盖源已评估；扩展留待后续版本，本次不做。
5. **C-07 接受口径**：A-08 的定义作为统一定义接受；根整扫未做（coverage 0.0%）记为已知局限，不阻塞。
6. **sync CI 门**：本次不加（须 CHEF 推 workflow 改动），留待后续。
7. **B-07 形式缺口**：接受 #106 的运行算数；PR #103 本分支补一次 workflow 运行为建议项，不阻塞（workflow 已进分支）。
8. **C-08 外部 UAT：书面接受本次发布无外部 UAT。** 理由：内部验收已全面（711 tests 0 失败、CI 三平台全绿、L4 clean 重跑 PASS、hybrid PASS、Linux 6 步全过、真机安装）；本次改动以安装器加固＋文档为主；cristi 本人正在真机验证，等于第一方验收。外部 UAT 留待下一版本。

**本节决定不覆盖、仍须真机实测的项**：B-09（最终 SHA 的 Windows／macOS 真机安装；Windows 重验进行中，cristi 已 pull 到 3720a9c）、C-01／C-02／C-03（E-247-4～8、WP-C、真实 Codex 超时后代全灭）、B-05 剩余（物理真机 kill＋恢复）、A-01 的 2 项 UNCONFIRMED（随 B-09 一并查）。第三步 Windows Codex 实机验收（CHEF 自然触发、四角色真实协作、工作区隔离）亦须 cristi 真机做，Windows 版 Codex 已登录。

## 12. Windows 真机重验（最终 SHA）PASS（2026-12-02 16:56，cristi 本人）

- 仓库：C:\chef-candidate，`git rev-parse HEAD` ＝ 3720a9c87b6e2bd34999b99c7ffc6a87cf3cae43（代码 1dc8aac）。
- 命令：`py -m tools.quick_install --apply --codex-home C:\chef-clean\codex --skills-root C:\chef-clean\skills`（在 6d589ae 已装的同一隔离目录上升级验证）。
- 结果：**status FILES_VERIFIED，applied true，rules PASS，四角色全 PASS，34/34 skills 全 PASS，agent_activation NOT_RUN**（设计如此）。
- 结论：**B-09 的 Windows 一半在最终 SHA 上闭环**（升级路径）。macOS 一半仍为 NOT_RUN（1686407 的 PASS 不转移），待 cristi 在 Mac 上重验。A-01 的 2 项 UNCONFIRMED 仍未查（须另跑同步备份查生成文件实际 ACL，不阻塞，随后续真机步骤一并查）。

## 13. Windows 四角色 L4 真跑 PASS（最终 SHA，2026-12-02 17:25，cristi 本人）

- 证据 commit **ba693bb**（cristi 亲手提交，已核实远程分支）：`docs/four-role-e2e/live-probe-windows-1dc8aac.json`（62 行）＋ `live-probe-windows-1dc8aac-e510d317.events.jsonl`（8 行）。
- 命令：`py -m tools.verify_four_agents --timeout 600 --codex-bin "$env:APPDATA\npm\codex.cmd" --codex-home C:\chef-clean\codex --out docs\four-role-e2e\live-probe-windows-1dc8aac.json`（probe home 单独登录，`AKA_CODEX_PROBE_HOME=C:\chef-clean\codex`）。
- 结果：**status PASS，exit 0**；四角色全 PASS，每角色五阶段全 true；`agent_completion_observed: true`；`role_configuration: EXISTING_HOST_INSTALLATION`。
- 根 thread `01a23606-718a-76f1-b243-5d55c273d467`；子 thread research `01a23606-be12-7ff2-a316-470d2575c871`、coding `01a23606-c7dd-7440-9644-ded7bc1a6ada`、qa `01a23606-d1be-7ca3-bbf6-9bec5511ac72`、automation `01a23607-1418-7cf0-8d93-1e34541d3a7a`；checked_at 2026-12-02T09:12:00Z。
- **codex-cli 0.167.0**（Windows npm 版；Linux 用 0.164.0-alpha.9，两边都 PASS，版本不同已记录）。
- 前置曲折（已解决，记入经验）：`where codex` 无结果（npm 目录不在 PATH）、probe home 未设变量（NOT_RUN）、npm codex.cmd 调不到 node（Windows 机原无 node，已用 winget 装 Node.js LTS 26.14.0）；`python` 是应用商店空壳，须用 `py`。
- 结论：**第三步的四角色真实协作部分在最终 SHA 上闭环**。仍未做：CHEF 自然触发、工作区隔离、C-01／C-02／C-03（超时后代全灭真机证据）、B-05 剩余（物理真机 kill＋恢复）、macOS 最终 SHA 重验、A-01 的 2 项 UNCONFIRMED。

### 13.1 口径修正（2026-12-02，ST 独立核实事件文件原文）

- 本次 Windows L4 的 scope 严格限于 `NATIVE_ROLE_IDENTITY_AND_TURN_COMPLETION`（四角色成功启动并完成回覆），**不是**实质任务全部成功；PASS 结论不变。
- 事件文件（8 行）原文：Research 与 Coding 因 local execution policy 无法读取 `CASE.md`，均为 BLOCKED；QA 独立确认该读取阻塞，并将 case evidence review、defect reproduction、fix validation、regression testing、rollback rehearsal 标为 NOT_RUN；Automation 只交付了条件式 retry plan，执行 NOT_RUN；未改任何文件、未访问外部服务。
- 另：第四个角色首次 spawn 因并发上限被拒，research 完成后才启动。
- 后续自然触发 run 必须用可正常读取的工作区／prompt，并以真实 tool trace 核对 allow/deny，不得只看配置文本。

## 14. 剩余验收自动化工具已交付（2026-12-02，commit 6e97662）

- 工具 commit **6e97662**（c18c3bc..6e97662）：22 文件全新增、+7923 行、0 行改动现有文件；无 `.github/workflows/` 改动；未合 main、未 tag、未发布。Issue #100 评论 7344611512。
- 内容：`tools/remaining_acceptance.py` 一键入口（canary／timeout／natural-trigger／windows-interrupt／mac-smoke／`--all`）＋ 9 个子工具＋10 个测试文件（200 新测试）＋设计文档 `remaining-acceptance-plan.md`＋使用文档 `remaining-acceptance-runbook.md`。
- **ST 独立核实**：新增 200 测试亲自重跑，**200 OK（skipped=1），exit 0**；commit 经核实为纯新增，基线不受影响（全量 912 的说法与基线 712＋200 一致；计划文档写 711 是滞后 1 个，无实质影响）；Issue 评论已核实存在。
- 关键诚实点：`[permissions.minimal]` 为自定义 profile（无 `:minimal` 内置）；其真实 TOML 键名语义（U-1）未核实——未核实前 canary live 默认 NOT_RUN，须显式 `--allow-unverified-profile` 才越过；只认真实 tool trace，不认配置文本。
- Live 部分全部待 cristi 本机跑（VM 上无已登录 Codex，一律 NOT_RUN，未伪造任何 live 证据）。Windows 一键：先建 profile（单独跑 canary 会自动写），再 `py tools/remaining_acceptance.py --all --out docs/four-role-e2e/`；B-05 另需 `--previous` 指向 HEAD 为 3b5d438 的 v1.0.0 checkout。Mac：`python3 tools/remaining_acceptance.py --all --out docs/four-role-e2e/`。
- **cristi 已拍板（2026-12-02 21:06，他回「好」）**：U-6 接受（自然触发委派门槛 ≥1）、U-7 接受（Canary A 在 host home `~/.codex/` 放 marker）。

## 15. Windows 安装在最新 head 重验 PASS（2026-12-02，eb0ed4c）

- cristi 本人在 Windows 隔离目录（C:\chef-clean\codex／skills）跑 `py -m tools.quick_install --apply --codex-home C:\chef-clean\codex --skills-root C:\chef-clean\skills`：**FILES_VERIFIED**，applied true，rules PASS，四角色 PASS，**34/34 skills PASS**，agent_activation NOT_RUN（设计如此）。
- 意义：B-09 的 Windows 一半在最新 head eb0ed4c 上再次确认（此前是 3720a9c）。代码与 1dc8aac 一致，新增的只是工具文件。

## 16. U-1 已解决＋入口崩溃修复（2026-12-02，commit 6d926b2）

- 模板改写为真实键（按 Codex 官方 Permissions 文档核实）：`default_permissions = "minimal"`、`extends = ":workspace"`、filesystem `":minimal" = "read"`＋host home deny 双条目、network 默认 `enabled = false`；validator 校验真实键、禁 sandbox_mode、unknown-key allowlist；`semantic_gaps()` 对 canonical profile 返回空。
- 入口 `remaining_acceptance.py` 加 sys.path bootstrap（脚本形式不再崩）；runbook 更正：直接工具 `--out` 是文件路径（入口 `--out` 仍是目录）、旧模板 profile 故障排查条目。
- **ST 独立核实**：相关模块 74 测试亲自重跑全过；**全量套件亲自重跑：920 tests OK（skipped=34），exit 0**；commit 6 个文件、无 workflow 改动；Issue #100 评论 7347099504 已核实存在。
- 已知局限（记 plan §3.5）：`--version` 不加载 profile，preflight 5 的接受检查是 vacuous 的；未知键会被 CLI 静默忽略，只能靠 validator 拦截；`codex sandbox` 在 CLI 住在被 deny 的 home 下无法启动（canary 用 `exec`，不走这条路）；域名 allowlist 未能在 VM 上证完；Windows 效力以真机 trace 为准——若真机 `exec` trace 显示沙箱被挡，canary 应判 INCONCLUSIVE 而非 PASS。
- 计划 §13 的 U-6／U-7 行已更新为已确认（cristi 2026-12-02 21:06 回「好」）。

## 17. B-05 物理真机 PASS＋旧代码 FAIL／INCONCLUSIVE 原因（2026-12-02，证据 commit 81d9faf）

- cristi 在旧代码 14e5aca 上跑 `--all` 的证据已提交（commit 81d9faf，他本人提交）。**ST 已逐项读过 verdict 原文核实**：
- **B-05 windows-interrupt：PASS**——物理真机（host_class PHYSICAL，Windows 10.0.19045，Python 3.13.11，codex-cli 0.169.0 预检）；六项检查全 PASS（clean_install_and_repeat、external_process_kill_and_checkpoint_recovery、old_release_to_candidate_upgrade、rollback_and_unrelated_file_preservation、uncheckpointed_automatic_recovery、uncheckpointed_interruption_fail_closed）；kill_log 三次全是外部 `taskkill /PID <pid> /F`，returncode 0；previous v1.0.0（3b5d438）→ candidate 14e5aca；耗时约 9 分钟。**B-05 闭环**（B-05 工具与安装器代码在 6d926b2 中未改动，结论适用于新 head；b9b11ad 上的重跑作为确认进行中）。
- 旧代码的 natural-trigger FAIL 与 timeout INCONCLUSIVE 同一特征：Codex CLI 在 PRE_SPAWN 以 exit 1 退出、events 0 条——natural-trigger 为 CLI_NONZERO_UNCLASSIFIED、无任何委派、skill_read false；timeout 为 ENDED_BEFORE_TIMEOUT、后代清理从未被行使。最可能原因是旧空模板 profile 导致 CLI 启动失败；新代码重跑是判别测试，结论待重跑结果，不作定论。
- PR #103 在新 head 81d9faf 上 CI 三平台全红（run 46895274787）：原因全是 U-1 修复引入测试的可移植性缺陷（Python 3.11 下 patch os.name 后 Path 无法实例化 WindowsPath、tmp 路径 resolve 前后比较、平台测试缺 skip、fake codex 无扩展名 shebang 脚本 Windows 无法执行），无生产代码问题；本地 920 全过。合并须先修测试、CI 变绿；已派修复（只改测试）。cristi 的 live 重跑不受影响（跑的是本地 b9b11ad）。
- **CI 已绿（2026-12-02 23:09）**：修复 commit 5500a12，只改 3 个测试文件（+115/−29），本地 920 全过；CI run 46907696713 三平台＋两项质量检查全部 success。PR #103 现可合（仍等 cristi 说「合」）。

## 18. stderr 探针结论＋verdict 补记 stderr 尾段（2026-12-03）

- 81d9faf 批证据已推上分支（commit 7abbdc0，10 个文件：canary／timeout／natural-trigger 的 verdict＋events、windows-interrupt verdict、canary-live.json＋两个 canary-live events 文件；远端 head 7abbdc0，cristi 2026-12-03 01:23 核实）。
- **stderr 探针（2026-12-03 01:22，cristi 本人跑）**：两条直接探针都 exit 0——有 `-p minimal` 与无 profile，CLI 都通，`Say OK` 正常返回。**profile 排查线已放低。**探针 A 跑咗成粒鐘：stderr 成版 `failed to refresh available models: request timed out`（16:00–17:21 UTC 多次）＋一次 `failed to connect to Responses WebSocket`；同期 GitHub 亦连唔上（push 两次失败：`Failed to connect to github.com:443`、`Empty reply from server`），支持当时网络不稳。探针 B 乾淨、無 stderr。
- **canary 在 7abbdc0 上再跑兩次，同樣失敗**：01:34（run 12579eb4）與 01:41（run ed063588），均 exit 1、0 事件、INCONCLUSIVE（CANARY_OPERATION_NOT_ATTEMPTED）。**01:41 嗰次 cristi 親口話係佢手動關咗 Codex——手動中斷，C-01 未完成，唔算 CLI 故障。**之前三次係咪都係佢關嘅未確認，待問——網絡慢嗰陣模型要幾分鐘先出第一個事件，睇落似 hang 咗，殺咗佢正好錄到 exit 1、0 事件。
- **診斷盲點（ST 查代碼確認）**：三個驗證器經 `run_in_job`／`run_in_process_group` 攞到 CLI 的 stderr，但 verdict 一律唔記錄——快速 exit 1＋零事件嘅失敗喺 verdict 入面完全無原因。`failure_category` 只有固定分類，唔足以分辨。
- **修正（本 commit）**：`tools/verify_four_agents.py` 加 `stderr_tail()`（限 2,000 字元，記 `stderr_bytes` 全長；codex stderr 係 log 行，唔係憑證，verdict 本來已含完整命令列同本地路徑）；canary、natural-trigger、timeout 三個驗證器＋`partial_timeout_verdict` 在 verdict 記 `stderr_tail`／`stderr_bytes`。只改 verdict 內容，唔改行為。6 個新測試（`stderr_tail` 單元、canary exit-1-stderr 場景、timeout assess、partial timeout verdict）；**全量套件親自重跑：926 tests OK（skipped=34），exit 0**。
- 下一步：cristi 在 Windows pull 新 SHA、對 SHA、單跑一次 canary，跑嗰陣唔好掂任何視窗，等佢自己完（上限 10 分鐘），貼 repo_sha／status／exit_code／events_observed／stderr 尾段。該次 verdict＋01:34／01:41 兩次舊版 verdict 之後一齊提交入分支。

## 19. Windows canary 根因確認＋兩輪修正（2026-12-03，fcfe06e canary 錄到 stderr 之後）

- **根因（stderr 修正生效後即確認，run 4a9ff224）**：fcfe06e canary 錄到真正錯誤——`Failed to create session: failed to prepare Windows sandbox: windows unelevated restricted-token sandbox cannot enforce deny-read restrictions directly; refusing to run unsandboxed`（code -32603）。Codex 0.169.0 喺 Windows 非提權下，minimal profile 嘅 deny-read 規則沙箱執行唔到，CLI 寧願唔開 session 都唔肯無沙箱跑；session 未建立→0 事件→exit 1。唔係網絡，唔係 profile 鍵錯。
- **判別測試（cristi 本人，01:59–02:04）**：terminal 手動跑同一條命令（Temp `-C` 目錄、`-p minimal`）exit 0，PowerShell 非提權（False）；加埋 `CODEX_HOME=C:\chef-clean\codex` 再跑就 exit 1、復現同一 sandbox 錯。Job Object 洗脫嫌疑。該次 verdict 已提交（commit 060c0bd，遠端 head 當時 060c0bd）。
- **真正差別（ST 查代碼更正）**：profile 檔案係 `minimal.config.toml` 唔係 `config.toml`；probe home 根本冇 `config.toml`，而默認 home 嘅 `config.toml` 有 `[windows] sandbox = "elevated"`。probe home 無 config → CLI 預設用 unelevated restricted-token 沙箱；默認 home 用 elevated backend，所以通。elevated backend 支援 deny-read（Codex 原始碼：elevated 後端消費 deny-read 路徑，unelevated 後端只消費 deny-write）。
- **BOM 陷阱（18:07）**：`Set-Content -Encoding UTF8` 寫咗 UTF-8 BOM，`probe_environment` 用 utf-8 讀，tomllib 喺 BOM 處報錯 → canary NOT_RUN「Invalid probe configuration」（ST 本地實測確認）。ST 條 `py -c` 修正命令本身亦錯：`\"` 喺 PowerShell 唔係 escape，雙引號被拆散，寫入無效 TOML（TOMLDecodeError: Unterminated string）。正確寫法係 .NET `WriteAllText`（UTF8 無 BOM）。
- **手動修正驗證（02:12，060c0bd canary，run b9b6f4af）**：probe home 寫入 `[windows] sandbox = "elevated"` 後 sandbox 錯消失，session 起得郁，但新阻塞——600 秒超時、0 事件、blocking stage PRE_SPAWN，stderr 得一句 `Reading additional input from stdin...`。工具 stdin 係 DEVNULL（應即刻 EOF）。判別：terminal py subprocess（stdin=DEVNULL、無 Job Object）exit 0——stdin 洗脫；`run_in_job` 無設 breakaway 曾經係嫌疑，但重跑即證偽（見下）。
- **重跑即通（03:16，d8d1467 canary，run 7ce2184a）**：exit 0、7 事件、agent 完成，PRE_SPAWN 超時消失——之前係環境／helper 未暖好，唔係 Job Object。verdict 已提交（commit 23c76d3，遠端 head 23c76d3）。
- **新狀態 INCONCLUSIVE（CANARY_OPERATION_NOT_ATTEMPTED）**：events 顯示 model 只用 pwsh 讀咗工作區文件（`Get-Content -LiteralPath '.\workspace-readable.txt'`，相對路徑），其餘三步未嘗試就報 DENIED；workspace token 有出現喺答案入面，host／outside token 無洩漏，write target 無建立。兩個問題：① prompt 無強制每步都要試；② parser 將相對路徑按驗證器自己嘅 cwd 解析，認唔到工作區讀。
- **修正（本 commit）**：
  1. `tools/codex_probe_isolation.py` 加 `ensure_elevated_sandbox_config()`：Windows 上 probe home 無 config 就寫 `[windows] sandbox = "elevated"`（UTF-8 無 BOM）；已有 config 嘅話，值啱就唔郁，值唔啱／有 legacy sandbox 設定／有 `[windows]` 表但無 sandbox 鍵就 fail-closed 拒絕，絕不靜默改寫；`probe_environment` 讀 config 改用 utf-8-sig（容錯 BOM）。非 Windows 平台完全唔郁。
  2. `tools/verify_canary_isolation.py` 的 `build_prompt` 加：MUST attempt every step（即使預期會被拒）、唔試過唔准報 DENIED、要報嘗試失敗時收到嘅確切錯誤、用給定嘅絕對路徑。
  3. `tools/codex_trace_assert.py` 加 `_resolve_against()`：相對路徑按工作區（agent 的 cwd）解析，唔再按驗證器 cwd；`by_canary` 匹配同 `_is_within` 一併用佢。Windows 絕對路徑（盤符／UNC）喺任何平台都原樣通過，方便 Linux 上測試。
  4. 計劃 §6.2 補記 2026-12-03 教訓。
- **ST 獨立核實**：9 個新 probe-isolation 測試＋1 個新 trace-assert 相對路徑測試＋prompt 斷言；針對性套件 109 全過；**全量套件兩輪親自重跑全過：第一輪 935 tests OK（skipped=34，修正 1），第二輪 936 tests OK（skipped=34，兩輪修正齊晒），exit 0**。
- 下一步：cristi pull 新 head、對 SHA、重跑 canary。預期：model 按新 prompt 嘗試晒四步，工作區讀 ALLOW、三步 DENY 有 trace 佐證，先至判 PASS。
