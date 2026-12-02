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

- 干净 Windows 安装：cristi 正在真机上验证中（2026-12-02）；CI 三平台 test job 已过，但不是用户旅程验收。
- `.github/workflows/tests.yml` 的 ACL fixture 步骤：已由 CHEF 在 2c51a2c 补推（本 token 无 `workflow` scope，之前推不上去）；7db4bfd 另加 macOS 隔离干净安装验收门。候选分支 CI 在最新 head 1686407 上全绿。
- `install()` kill 窗口：文件已换新、state 仍指旧版的中断窗口未实测 kill 本身（只读码确认顺序），与 #98 验收时相同。
- `agent_activation`：安装验证全程 NOT_RUN（设计如此，不触发模型调用）；四角色 L4 与 hybrid 冒烟是独立的真跑证据。
- 未合 main、未 tag、未发布。等 cristi 最终拍板。
