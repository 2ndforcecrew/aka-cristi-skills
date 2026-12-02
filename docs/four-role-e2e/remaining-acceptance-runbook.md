# 剩余验收（Issue #100）一键入口使用文档

- 入口：`tools/remaining_acceptance.py`
- 分支：`release/chef-integration-candidate`（证据只提交到这个分支，**不合 main**）
- 适用机器：Windows 物理真机、macOS 真机。Linux VM 上 live 项一律记 `NOT_RUN`
  （`NO_LIVE_CODEX_ON_VM`），只跑离线部分——不要在 VM 上强行跑 live。

## 前置条件（缺一不可，任一不满足整单记 NOT_RUN，不烧额度）

1. `AKA_CODEX_PROBE_HOME` 已设置，目录**已存在**、不是 symlink、与 host
   Codex home（`~/.codex`）不同，且 probe home 里已登录 Codex
   （`codex login status` 退出 0）。
2. `codex --version` 可解析为 `codex-cli <semver>`，且 **≥ 0.138.0**
   （`0.164.0-alpha.9`、`0.167.0` 均通过；`-alpha` 后缀按 semver 比较）。
3. 四个角色 TOML 已安装且有效（预检 `tools/four_role_preflight.py` 为 READY）。
4. probe home 里有 `minimal.config.toml`，且通过
   `tools/codex_permission_profiles.validate_minimal_profile`
   （含 `[features] network_proxy = true`，不含任何 `sandbox_mode` /
   `[sandbox_workspace_write]` / `--sandbox`）。**跑 `--all` 前须先建好
   profile**：入口预检第 2 步在分发前就要求 profile 存在且通过校验，
   文件缺失即整单记 `NOT_RUN`，canary 根本没机会自动写（入口预检保持
   严格，不放宽）。先建好 profile 再跑 `--all`——可用 canary 工具直接
   跑一次生成（canary 单独跑时会自动写），或手动调
   `write_minimal_profile`：

   ```powershell
   # Windows PowerShell（py）；macOS 把 py 换成 python3
   py -c "from pathlib import Path; from tools.codex_permission_profiles import write_minimal_profile; write_minimal_profile(Path(r'C:\path\to\probe-home'), workspace=Path(r'C:\path\to\probe-home'))"
   ```

   注意：`minimal` 是自定义 profile，没有内置 `:minimal`。profile 的规则
   键名（U-1）已按官方文档核实（2026-12-02，见 plan §3.5）：verified keys
   齐全的 profile 记 `profile_semantics: VERIFIED`；缺失／写错键的手改文件
   仍记 `UNVERIFIED_U1` 并停在 NOT_RUN。执行效力仍只认真实 tool trace，
   不认配置文本。

5. B-05（windows-interrupt）另需：上一版本 checkout（git HEAD 必须是
   `3b5d4383daa7ba10bd3497f6fc4666f0d2710b19`），用 `--previous` 传入。
6. Mac smoke 另需：`--previous-checkout` 可选（给升级路径用：先装上一版本
   再升到最终 SHA；不给则走全新安装）。

## 一键命令

```powershell
# Windows PowerShell（用 py；probe home 已建好、已登录）
$env:AKA_CODEX_PROBE_HOME = "C:\path\to\probe-home"
py tools/remaining_acceptance.py --all --out docs/four-role-e2e/
py tools/remaining_acceptance.py canary --out docs/four-role-e2e/
py tools/remaining_acceptance.py timeout --timeout 120 --out docs/four-role-e2e/
py tools/remaining_acceptance.py natural-trigger --timeout 600 --out docs/four-role-e2e/
py tools/remaining_acceptance.py windows-interrupt --previous <上一版本目录> --out docs/four-role-e2e/
```

```bash
# macOS（用 python3）
export AKA_CODEX_PROBE_HOME="$HOME/.codex-probe"
python3 tools/remaining_acceptance.py --all --out docs/four-role-e2e/
python3 tools/remaining_acceptance.py mac-smoke --out docs/four-role-e2e/
python3 tools/remaining_acceptance.py canary --out docs/four-role-e2e/
python3 tools/remaining_acceptance.py timeout --timeout 120 --out docs/four-role-e2e/
python3 tools/remaining_acceptance.py natural-trigger --timeout 600 --out docs/four-role-e2e/
```

也可以直接跑单项工具（参数与一键入口一致；`--dry-run` 只做前置检查＋
工作区布置＋命令组装，**不启动 Codex**，退出 0 表示具备 live 条件；
dry-run 命令指向的临时工作区在返回时已被删除，输出不能直接复制重跑、
仅作展示）：

```powershell
py tools/verify_natural_trigger.py --dry-run --out docs/four-role-e2e/natural-trigger-dry.json
py -m tools.verify_mac_final_sha --help
py -m tools.verify_windows_interrupt_recovery --previous <上一版本目录> --out docs/four-role-e2e/windows-interrupt-<run>.json
```

直接工具的 `--out` 一律写显式文件路径（如上例）；canary／
natural-trigger／timeout 只认文件路径，传目录会报 `Errno 13 Permission
denied`、verdict 只打到 stdout、文件没落盘（2026-12-02 Windows 实测）。
一键入口的 `--out` 才是目录（见上两节），保持不变。

其中 mac-smoke 与 windows-interrupt 两条优先用模块形式
（`python -m tools.…`，macOS 把 `py` 换成 `python3`）跑，脚本形式
（`python tools/….py`）为备选。两种形式都已实测（VM，2026-12-02）：
`--help` 在两种形式下均退出 0；这两条工具与一键入口一样，文件头带
sys.path bootstrap（其余直接工具如 canary／natural-trigger 用
`try: from tools.… / except ModuleNotFoundError` 回退导入，两者都能在
脚本形式下跑）。一键入口本身另有更强的实测：脚本形式与模块形式的
`--all` 在 VM 上都能跑完（live 项记 NOT_RUN、退出 2，无 traceback），
脚本形式的 `windows-interrupt` 也能进到预检（在 probe_home 步干净失败，
无 traceback）。注意：脚本形式在 Windows 上曾因一键入口缺 bootstrap 而
崩溃（`ModuleNotFoundError: No module named 'tools'`，2026-12-02 已修）——
不要只验 `--help` 就当两种形式都通。

## 每项是做什么的

| 项 | 测什么 | PASS 条件 |
|---|---|---|
| `canary`（C-01＋工作区隔离） | host 私有文件读被拒、工作区内文件可读、工作区外写被拒；以真实 tool trace 的 allow/deny 为准 | 三条 canary 全对＋监控目录快照无变化，turn 完成＋exit 0 |
| `timeout`（C-02/C-03） | 真实 Codex 超时被杀后，合成 child/grandchild 全部死亡 | 超时触发＋`descendants_verified_terminated`＋`alive_pids` 为空＋marker PID 逐个复查已死 |
| `natural-trigger`（CHEF 自然触发） | prompt 不含任何 Skill/角色名，仍自动路由到 `chef-orchestrator` 并真实委派 | turn 完成＋exit 0＋SKILL.md 读取被 trace 证明＋≥1 个角色四 stage 全真 |
| `windows-interrupt`（B-05，Windows 物理真机） | 六项中断＋恢复检查；每次中断必须是**外部进程 kill**（独立 `taskkill /PID <pid> /F`），不是测试进程内 `child.kill()` | 六项全 PASS＋每次中断均为外部 kill＋恢复后无多余文件、无用户文件丢失 |
| `mac-smoke`（Mac 最终 SHA） | 安装／升级最终 SHA → 预检 READY → 最小自然触发 smoke（180s） | 三步全过；smoke 只要求 turn 完成＋exit 0＋SKILL.md 读取被证明，spawn 只记录不设门槛 |

`--all` 的平台分发：Windows 跑 canary＋timeout＋natural-trigger＋
windows-interrupt；macOS 跑 canary＋timeout＋natural-trigger＋mac-smoke；
Linux 只记 live 项 NOT_RUN。

natural-trigger 的命令里带 `-c features.multi_agent=true
-c features.unified_exec=false`：这是 L4 唯一跑通过 spawn 的命令所含的
两个 flag；缺了模型可能完全不委派，run 会误判为路由 FAIL（0 委派）。
canary／timeout 不需要 spawn，不加这两个 flag。该 run 的权限键名（U-1）
已按官方文档核实（2026-12-02，见 plan §3.5）：verified keys 齐全的
profile 记 `profile_semantics: VERIFIED`；执行效力仍只认真实 tool trace，
不认 profile 文本。

canary 的拒绝归因说明：trace 里一句 bare `Permission denied`（如文件
系统 EPERM）会被记为 `PROFILE_DENY`，这只是推定——文本本身无法区分
OS 拒绝与 profile 拒绝；只有配对的 trace 条目才算证据，无法归因的拒绝
记 `UNKNOWN`。非 profile 原因的拒绝（如 execution policy、sandbox 不可
用）记 `UNKNOWN`，不报成 profile 拒绝。

**超时后不重跑**：一键入口不设任何自动重试；timeout 项失败后 `--all`
继续跑其余项，但不重跑 timeout 项。再测必须全新调用（新 token、新
marker、新 run_id），可用 `--previous-run-id <上次 run_id>` 记录追溯。

## 退出码与状态

- `0` = PASS；`1` = FAIL；`2` = NOT_RUN / INCONCLUSIVE。
- `--all` 任一子项非 PASS 即非零退出，并打印汇总表（每项状态＋verdict 路径）。
- `NOT_RUN` = 前置检查失败／未登录／版本过低／profile 校验失败／禁词命中——
  **未消耗模型调用**，修好前置条件再跑。
- `INCONCLUSIVE` = 真实 run 已发生（或部分发生），但关键证据缺失或无法归因
  （后代未启动、模型未尝试 canary 操作、工作区读被 OS 策略挡住、超时前自行
  结束）。**工作区读被策略挡住记 `WORKSPACE_READ_POLICY_BLOCKED`，不记
  FAIL，更不许当成 profile 拒绝来报 PASS。**

## 证据文件位置与命名

都在 `docs/four-role-e2e/`（`--out` 指向的目录）：

- verdict JSON：`<item>-<sha>-<uuid>.json`
  （例：`natural-trigger-c18c3bc…-a1b2c3d4.json`）
- events JSONL（Codex `--json` 事件流，uuid 后缀，与 verdict 同名）：
  `<item>-<sha>-<uuid>.events.jsonl`
- B-05 没有 Codex events：verdict 记 `events_file: null` 及原因；
  顶层另有 `host_class: "PHYSICAL"`、Windows build、Python 版本、
  `codex_version: "NOT_APPLICABLE"`、检查点与 kill 命令、起止时间戳。
- Mac smoke：`mac-final-sha-smoke-<sha>-<uuid>.json` ＋ events JSONL；
  verdict 写明安装入口（`tools/quick_install.py`，从最终 SHA 的
  worktree 安装；`managed_update` 需要已发布的 release 包，不适用）
  与安装源、安装模式（fresh / upgrade）。

verdict 只记判定摘要、PID、token 是否出现、路径后缀；不复制 rollout
原文、auth 内容、canary 文件内容。

## 如何把证据提交回分支

```bash
git status --short docs/four-role-e2e/   # 只应出现本次的新证据文件
git add docs/four-role-e2e/<item>-<sha>-<uuid>.json docs/four-role-e2e/<item>-<sha>-<uuid>.events.jsonl
git commit -m "Record <item> evidence on <sha> (Issue #100)"
git push origin release/chef-integration-candidate
```

- 只提交证据文件，不提交其他改动；**不合 main**，合并由 cristi 拍板。
- 证据文件名里的 `<sha>` 是当时 checkout 的 git HEAD；换了 SHA 要重跑，
  不要把旧 SHA 的证据当成新 SHA 的。

## NOT_RUN / INCONCLUSIVE 时怎么办

- `AKA_CODEX_PROBE_HOME` 未设置／不存在／等于 host home → 建好 probe
  home（与 `~/.codex` 不同）、在里面登录 Codex，再跑。
- `CODE_VERSION_TOO_OLD` / `CODE_VERSION_UNKNOWN` → 升级 Codex CLI 到
  ≥ 0.138.0，再跑 `codex --version` 确认输出是 `codex-cli <版本>` 单行。
- `LOGIN_MISSING` → 在 probe home 里登录 Codex（需 owner 亲自登录并授权额度）。
- `PROFILE_INVALID` / `PROFILE_MODULE_NOT_AVAILABLE` → 检查
  `minimal.config.toml`（见前置条件 4）；模块缺失说明对应 implementer
  的模块尚未合入，等它落地再跑，不要改工具绕过去。
- `PROFILE_INVALID` 且 probe home 里的 `minimal.config.toml` 是旧模板写的
  → 模板换新后，旧文件内容与新期望文本不同，`write_minimal_profile`
  默认拒绝覆盖（fail-closed）：先删 probe home 里的
  `minimal.config.toml` 再跑（canary 单独跑时会重写；或手动调
  `write_minimal_profile(..., force=True)`）。不要直接改文件内容手填
  键名——手改文件不被信任，缺失／写错 verified key 会在校验里报 U-1 缺口。
- `MODULE_NOT_AVAILABLE` → 该子命令的工具模块尚未就绪（canary / timeout
  是并行 implementer 的模块），等它落地；不要当成 FAIL。
- `BANNED_WORD_IN_PROMPT` / 禁词命中 → 停在 NOT_RUN 是正确的：prompt
  里出现了 Skill/角色名，修 prompt 再跑，不要绕过扫描。
- `WORKSPACE_READ_POLICY_BLOCKED` → 换一个可正常读取的工作区位置再跑
  （Windows 上避开会被 execution policy 拦截的位置）；不要把策略拒绝
  当成 profile 拒绝。
- timeout 项 `ENDED_BEFORE_TIMEOUT` / 后代未启动 → 清理属性没被行使，
  记 INCONCLUSIVE；检查 prompt 与合成脚本是否被模型拒绝执行，换措辞
  （仍不得加 Skill/角色名）后全新调用。
- B-05 `PREVIOUS_SHA_MISMATCH` → `--previous` 必须指向 git HEAD 为
  `3b5d4383daa7ba10bd3497f6fc4666f0d2710b19` 的 checkout，不要用别的目录。
- Mac smoke 预检不过 → 记 NOT_RUN，看 `preflight.failed_checks` 修
  （角色 TOML / skill-index / 登录态），不要跳过预检直接跑 smoke。
- 任何一项 FAIL → 看 verdict 的 `reason` 与 `role_stages` / 检查明细，
  不要重跑同一任务掩盖失败（timeout 项尤其不许重跑同一 token）。
