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
