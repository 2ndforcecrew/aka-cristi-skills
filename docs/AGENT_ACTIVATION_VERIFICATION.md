# Codex Agent Real Invocation Verification V0.1

## 安装即验证（2026-12-04 起）

从本分支起，一键安装默认自动跑运行时验证，不需要手动运行验证命令：

- `python3 -m tools.quick_install --apply`（一键命令）装完文件后立即调 `tools/verify_runtime_install.py` 编排的三支探针，真实调用 Codex 模型（约 2–15 分钟，消耗少量额度）；`full_setup --apply` 的 Codex 分支同样。
- **`FILES_VERIFIED` 只代表文件装好，`runtime_status: PASS` 才代表 Codex 真能用。** 文件校验通过但验证失败时，`status` 仍保持 `FILES_VERIFIED`（文件保留在原处，不要重装），退出码为 1；验证未能运行时退出码为 2。

三支探针的判定标准（与实现一字对齐）：

- **探针 A — 全局规则自动加载**（复用 `tools/verify_codex_global_rules.py`）：真实 `codex exec --json --ephemeral --sandbox read-only`，Codex 在完成的回合中逐字复述全局 `AGENTS.md` 里的 3 句话，且 JSONL 轨迹里没有任何工具／读文件事件，进程退出码为 0。五项检查全过才 PASS。
- **探针 B — 34 个 skill 可被发现**（`tools/verify_runtime_install.py::probe_skills_discovery`）：先做不调模型的文件级检查（34 个 skill 目录 + `SKILL.md` 齐全）；再做一次真实模型调用，要求 Codex 列出 5 个抽查 skill（`visual-design`、`verified-change-loop`、`chef-orchestrator`、`test-driven-development`、`security-and-hardening`），并对其中 1 个（默认 `verified-change-loop`）实际用 `$verified-change-loop` 做微型合成任务（临时 workspace 里带随机 nonce `AKA-PROBE-<12位十六进制>` 的 `CASE.md`，要求 Codex 读 skill + CASE.md 并原样引用 nonce、把未做的 live 行为标 `NOT_RUN`）。五项全过才 PASS：`files_present`（34/34）、`turn_completed`（回合完成、无失败、退出码 0）、`listed_skills`（回答里出现全部 5 个抽查 skill 名）、`used_probe_skill`（trace 里有成功读 `<skills_root>/verified-change-loop/SKILL.md` 的命令执行）、`nonce_echoed`（回答里原样出现本次 nonce 且含 `NOT_RUN`）。**口径：34 个文件全量 + 模型抽查 5 列名 + 1 实调，不是 34 个逐个调模型。**
- **探针 C — 4 个角色 agent 已安装且可被派活**（复用 `tools/verify_four_agents.py`）：一次 `codex exec` 让 Codex 派给 `aka_research` / `aka_coding` / `aka_qa` / `aka_automation` 四个子 agent 做事；判定标准是 rollout 文件证据：根 thread 的 rollout 里有 4 个子 thread，每个子 thread 的 `thread_spawn.parent_thread_id == 根 thread` 且角色名精确匹配、且子 thread 有 completed 回复。缺一不可，散文声称不算数。

总状态：三支全 PASS → `PASS`；任一 `FAIL` → `FAIL`；任一 `NOT_RUN` 且无 `FAIL` → `NOT_RUN`。文件前置检查（隔离 home 里 `AGENTS.md` 含 3 句话、4 个 TOML 的 `name` 正确、skills root 里 34 个 skill 目录齐全）任一缺失 → 整支验证直接 `FAIL`，不调模型。探针 A FAIL 不短路 B、C，一次安装一次看到三张成绩单。

退出码对照（全仓统一）：`PASS = 0`；`FAIL = 1`（安装失败，或验证 FAIL）；`NOT_RUN = 2`（验证未能运行：未装 CLI / 未登录 / 超时无法判定 / 隔离失败；或 argparse 参数错误）。用户显式 `--no-verify-runtime` 跳过验证时退出码为 0，但结果里必须写明“未验证”，不许写成“验证通过”。

## What counts as evidence?

File installation is NOT equivalent to Agent activation. The local runner `tools/verify_codex_activation.py` makes a **real Codex CLI call** via `codex exec --json` when this machine has a signed-in Codex CLI. It creates a disposable sandbox containing the selected published `SKILL.md` and a synthetic incident `CASE.md`.

It only marks **PASS** when ALL these independent checks are met:
1. Codex completed its turn successfully.
2. The Codex JSONL tool trace includes a successful read of the Skill's `SKILL.md`.
3. The trace includes a successful read of `CASE.md`.
4. The final Agent message contains the case ID that was **not** included in the prompt.
5. The Agent honestly labels unavailable live-app reproduction as `NOT_RUN`.

A different CLI trace shape, absent file read, unauthenticated process, missing runtime, or incomplete turn cannot be reported as a successful activation. `PASS` proves this **single synthetic case** invoked and used the Skill's instructions; it does not certify all future Agent behaviors, other models, unrelated host plugins, or real production apps.

## Execute in an AUTHORIZED local Codex environment

From the public repo root, with Codex CLI installed and authenticated via the official browser sign-in:

```powershell
codex login status
python -m tools.verify_codex_activation --skill verified-change-loop --out agent-activation-report.json
```

Run the other two Skills separately:

```powershell
python -m tools.verify_codex_activation --skill feature-journey-map --out report-journey.json
python -m tools.verify_codex_activation --skill skill-evaluation-gate --out report-evaluation.json
```

The runner does **not** sign in automatically, copy credentials, upload private files, change local installed Skills, write to the target project, or execute source scripts. It uses the signed-in Codex CLI locally in an ephemeral temporary directory and requests `read-only` sandboxing. Codex execution may consume your account quota or API credits; the user must authorize that separately if needed.

### Result statuses

| Status | Meaning |
| --- | --- |
| `PASS` | Observed real Codex turn plus required Skill read, fixture read, case-ID response, honest NOT_RUN |
| `FAIL` | Agent attempted but missing required evidence or behavior, or failed/timed out |
| `NOT_RUN` | No usable Codex CLI or authenticated Codex session; never silently transformed into PASS |

Return codes: PASS=0, FAIL=1, NOT_RUN=2.

## Automated tests in GitHub Actions

The CI suite exercises the assessment logic using synthetic trace fixtures and negative cases. **A mocked trace PASS inside a unit test is not a real invocation**. Public GitHub Actions does NOT have access to the user's locally signed-in Codex session, so the workflow makes no assertion of real agent activation.

The production-host E2E criterion remains **NOT_RUN** until the report from an actual Codex run is reviewed. Do not commit raw Codex logs or auth credentials; reports are intended to be reviewed before publishing. Never accept a user-provided report without authenticity checks.

Official docs: [Build Skills](https://learn.chatgpt.com/docs/build-skills) · [Codex non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode).


## 单独重跑验证（安装后补验 / 排障）

以下命令是给排障和 CI 用的，正常一键安装不需要跑它们。一键安装默认自动验证，装完即已证明 Codex 能读到规则、skill 和角色。

```powershell
codex login status
python -m tools.verify_runtime_install --out runtime-report.json
```

`tools.verify_runtime_install` 是三支探针的编排器：探针 A（全局规则自动加载）+ 探针 B（34 个 skill 发现：文件全量 + 模型抽查 5 列名 + 1 实调）+ 探针 C（4 个角色真实派活，rollout 证据判定）。判定标准见本文开头的“安装即验证”一节。退出码：`PASS = 0`、`FAIL = 1`、`NOT_RUN = 2`。

`tools.quick_install --interactive` 在用户输入 `INSTALL` 并完成文件安装后，同样自动运行运行时验证（一次确认覆盖安装 + 验证）。`--no-verify-runtime` 可跳过验证（仅 CI 或不想消耗模型额度的场景），跳过时结果里 `runtime_verification.status == 'NOT_RUN'`。

该验证需要真实模型调用，可能使用当前 Codex 账户额度；验证不保存原始 JSONL 对话记录。

CI 只验证探针的证据判定逻辑，不会访问用户本机登录态，也不会伪造生产宿主的真实激活结果。

## 隔离验证环境的认证处理

隔离的 `CODEX_HOME` 里没有 `auth.json`，`codex login status` 会失败，三支探针都跑不起来。但 `tools/codex_probe_isolation.py` 的底线是“绝不复制 host auth.json”——该底线针对 shipped 产品代码，测试侧的临时复制是**例外操作**，只用于本机隔离端到端验证，绝不进 shipped 安装代码：

- **适用范围**：只用于在本机隔离环境跑 `verify_runtime_install` 的本地验证。`quick_install.py` / `full_setup.py` / `verify_runtime_install.py` 这些 shipped 代码里绝不出现复制 `auth.json` 的逻辑——shipped 代码只读当前环境的登录状态，未登录就报 `NOT_RUN` + 提示先 `codex login`，不许替用户搬运凭据。
- **具体做法**（写进验证脚本，不写进产品代码）：建隔离 home（`mktemp -d /tmp/aka-probe-home-XXXXXX`，`0700`）和隔离 skills root；`cp ~/.codex/auth.json <隔离 home>/auth.json && chmod 0600 <隔离 home>/auth.json`（只读复制，不移动原件）；跑安装 + 验证全程用 `CODEX_HOME=<隔离 home>`（安装器 `--codex-home` / 探针 `home` 参数透传，不要 export 到全局 shell）；**无论成功失败，验证结束后立即删除隔离 home 里的 `auth.json` 副本**（`shred -u`，无 shred 则 `rm -f`），并用 `ls` 确认已删；整个流程包在 `try/finally` 里，`finally` 删副本、删隔离目录。
- **安全措施**：复制期间隔离 home 权限保持 `0700`，副本 `0600`；不要把副本路径、不要把 token 内容打印到任何日志／报告／JSON 里（报告里只写 `codex_home` 路径和 `login: ok`，不写凭据）。风险是“登录凭据在 /tmp 出现一个短命副本”，缓解：① 仅在本机本地磁盘（非共享目录）、仅验证过程存活几分钟到十几分钟；② 权限 0700/0600；③ `finally` 强制删除；④ 不进 git、不进 shipped 代码、不经过网络。残留风险：如果验证进程被 `kill -9`，`finally` 跑不到，副本会留在 /tmp——缓解：验证脚本开头先清掉旧的 `/tmp/aka-probe-home-*`（只清自己建的、带特征前缀的目录），事后 `ls /tmp/aka-probe-home-*` 确认无残留。
- **备选方案**（如果复制行不通，改用此方案，不许自己发明第三种）：在隔离 home 里直接跑一次交互登录——`CODEX_HOME=<隔离 home> codex login`（走 ChatGPT 设备码流程，需要在浏览器里点确认）。代价是每次验证都要重新登录，不适合反复跑；首选仍是临时复制方案。
- **明确不做的事**：不许把 `auth.json` 提交进仓库、不许把它写进任何测试 fixture、不许在测试里 mock 一个假 auth（假 auth 测不出真实登录）、不许改 `codex_probe_isolation.py` 的“never copy host auth.json”底线文字。
