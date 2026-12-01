# 四角色协作 E2E 试点 — 证据报告（issue #93 Workstream A）

- 任务编号：`four-role-e2e-20261201`
- 分支：`feat/four-role-e2e-pilot-20261201`，基线 HEAD `f10cb2a`（PR #92 merge commit，2026-12-01 21:16 核实仍为最新 main）
- 工作目录（隔离 worktree）：`/home/hatch/workspace/aka-skills-review/four-role-e2e`
- 编排者：主聊天 ST（parent）。四角色均为独立 subagent 线程；QA 与 Coding 不同线程。
- 时间（UTC+8）：2026-12-01 20:47–21:16
- 状态：Draft PR 提案，**未合并、未发布**；是否合入由 owner 拍板。

## 结论（一句话）

四角色协作流程真实跑通了（Research → Coding → QA → Automation，编排者每步独立复核），
产出一个离线预检工具 + CI 门禁，全量 543 个测试全绿，零文件重叠；
**但这只是模式验证（pattern validation），不是 Codex 原生四角色验收**——
本机 Codex 仍未登录，live 探针仍 BLOCKED，须 owner 亲自登录 + 另行授权额度后才能跑。

## 边界声明（先读）

- 本试点在 Muse subagent 线程上跑四角色，验证的是「编排流程 + 工具 + 证据链」；
  不是 Codex 原生 subagent 调用。任何「Codex 四角色已跑通」的说法均不成立。
- 预检工具的 `READY` ≠ 四角色已验证；live 验收仍以 `tools/verify_four_agents.py` 为准。
- 新 workflow 只做了本地 dry-run，**CI 未跑过**（须推分支后观察）。
- 本报告所有数字均为编排者亲自重跑的结果，不只引用角色自测。

## 1. Research 审计发现（R1，20:51–20:57，报告见 `research-audit-20261201.md`）

| 编号 | 发现 | 编排者复核 |
|---|---|---|
| F-1 | 「无 Codex」的前提不成立：Codex CLI 0.164.0-alpha.9 已装，4 个角色 TOML 完整性 PASS，真正阻塞是 `codex login status` → Not logged in（无 `~/.codex/auth.json`） | 实测一致：二进制、TOML、登录状态三项均复核过 |
| F-2 | Visual Design 验收状态三处矛盾：SKILL.md:10/:222 与证据正文 §5/§7 写 2/3 PASS；README.md:300/:472 与证据文件头部 L8–9 仍写 1/3「verdict 待出」（提交 `4df4def` 漏改头部） | 实测一致（README 用的是 `1 / 3` 写法） |
| F-3 | 重叠墙：4 个未合 PR 文件并集 615 个，main 仅 600 个 tracked 文件，只剩 14 个自由文件（全是 #91/#92 新增） | 独立重算一致：并集 615、#90 单独 586、自由文件 14 个 |
| F-4 | PR #90 的 diff 主要由陈旧 base 构成（base `2233543`，main 已超前 10 个提交；+84/−88,348、586 文件、无 CI checks），合入前须先 rebase 重跑 CI | 记录，不碰 |
| F-5 | macOS CI test job 两次在 15m1s 超时（#88、#84），#86 则通过；属 flaky/超时倾向 | 新 workflow 已按此最小化 |
| F-6 | README「521 个全过」已过期，实跑 527（skipped=31）；tests/ 内无测试数断言，新增测试文件安全 | 实测一致 |
| F-7 | hardening 文档 L13「Current candidate: PR #87」已过期，实际落地是 #92（已合） | 记录，跟进项 |

## 2. 试点任务（从审计推导，非预设）

新增四角色离线预检工具 `tools/four_role_preflight.py`（+ 单测 + 文档 + CI workflow），
10 秒内离线判定本机是否具备真实四角色运行的前提（Codex 二进制、4 个角色 TOML 完整性、
Codex 登录、skill-index 可解析），只输出 JSON verdict，不做任何模型调用。
选址理由：缺口真实（此前无 10 秒级只读 readiness 答案）、范围小、零重叠（全部新建文件）、
QA 可独立复现、Automation 可重复跑。

## 3. 四角色执行证据（编排者亲自复核）

| 角色 | 任务 | 产出 | 编排者复核（自跑命令 + 退出码） |
|---|---|---|---|
| Research（R1） | 审计 main + 4 个未合 PR + runtime 代码 | `docs/four-role-e2e/research-audit-20261201.md`（354 行） | 报告是 worktree 唯一新增文件；F-1/F-2/F-3 三项全部独立复核属实；HEAD `f10cb2a`，未动 main |
| Coding（R2） | 实现文件 1–3 | `tools/four_role_preflight.py`（338 行）、`tests/test_four_role_preflight.py`（296 行，16 单测）、`docs/four-role-e2e/preflight.md`（105 行） | 工具全文已读：复用为 import 调用，无复制改写；env allowlist 与 `codex_probe_isolation.py` 一致；自跑预检退出码 2、0.17 秒、JSON `BLOCKED` / `LOGIN_MISSING`；自跑新单测 16 个全过；grep 无 `codex exec`、无网络/模型 import；`--help` 与 JSON 均含 READY ≠ 已验证声明 |
| QA（R3） | 独立验收 A1–A8 + 变异探针 + 重叠复核 | `docs/four-role-e2e/qa-verdict-20261201.md` | verdict 全文已读：A1–A4、A6–A8 PASS，A5 NOT_RUN（workflow 属 Automation，分类正确）；变异探针（登录判定取反）5/16 变红后还原；`git diff` 为空，变异无残留；nit 一项已核实属实（见 §5） |
| Automation（R4） | 实现文件 4–5 + 本地 dry-run | `.github/workflows/four-role-preflight.yml`（112 行）、`docs/four-role-e2e/preflight-runbook.md`（120 行） | workflow 全文已读：触发路径恰为 4 类，矩阵 3 系统、Python 3.12、`timeout-minutes: 10`，action 均 pin SHA，`contents: read`，无 secret、无全量套件、不断言具体 reason code；YAML 自跑解析通过；逐字 dry-run：单测 16 个全过，断言步退出码 0（`preflight verdict OK: status=BLOCKED, exit=2`） |

## 4. 受控失败与恢复（编排者执行，仅 /tmp 副本，未动仓库）

- **失败**：将断言步副本改成只接受 READY → 退出码 1，打印 `unexpected status: 'BLOCKED'`。
  证明 CI 断言步真实设防，不是摆设。
- **恢复**：原版断言步重跑 → 退出码 0，`preflight verdict OK: status=BLOCKED, exit=2`。
- **最终回归**：全量套件重跑 543 个全过（527 + 16 新，skipped=31），退出码 0，116.8 秒。

## 5. 已知限制与跟进项（均不在本 PR 内）

- **Codex 登录仍缺失**：预检输出 `BLOCKED` / `LOGIN_MISSING` 是预期内的正确输出。
  解开须 owner 在本机登录 Codex 并另行授权额度，试点不代做；登录后仍须跑
  `tools/verify_four_agents.py` live 探针才算四角色验收。
- **CI 未验证**：新 workflow 只做了本地 dry-run；真实 GitHub Actions 须推分支后观察，
  不得声称「CI 已通过」。
- **README 两处 1/3→2/3**（F-2）：`README.md` 在 #90 文件清单内，待 #90 处理后再修。
- **证据文件头部一行**（F-2）与 **hardening 文档的 PR #87 链接**（F-7）：两处均为自由文件，
  建议各改一行作独立 one-line 跟进，不混入本试点。
- **Nit**：`test_role_modified` 用 `str.replace("tightly scoped", "loosely scoped")`
  构造篡改；若日后 `agents/coding.toml` 措辞改变，replace 将是 no-op，单测会以令人困惑的
  方式失败。建议后续改为直接写一段与源不同的合法 TOML 内容。
- **#90 合并冲击**：#90 若 rebase 后合入，可能改动本试点复用的源文件
  （如 `verify_four_agents.py`、`codex_subagents.py`）；届时预检工具须回归验证。
- **本地 dry-run 与 CI 的一处环境差异**：本机只有 `python3`，没有 `python`；
  workflow 沿用仓库 `tests.yml` 的惯例写 `python`（setup-python 会在 runner 上提供），
  已写入 runbook 的 dry-run 说明。

## 6. 本 PR 内容（9 个文件，全部新建，零重叠）

| # | 路径 | 负责人 |
|---|---|---|
| 1 | `tools/four_role_preflight.py` | Coding |
| 2 | `tests/test_four_role_preflight.py` | Coding |
| 3 | `docs/four-role-e2e/preflight.md` | Coding |
| 4 | `.github/workflows/four-role-preflight.yml` | Automation |
| 5 | `docs/four-role-e2e/preflight-runbook.md` | Automation |
| 6 | `docs/four-role-e2e/research-audit-20261201.md` | Research |
| 7 | `docs/four-role-e2e/qa-verdict-20261201.md` | QA |
| 8 | `docs/four-role-e2e/run-ledger-20261201.md` | 编排者（ST） |
| 9 | `docs/four-role-e2e/evidence-report-20261201.md` | 编排者（ST） |

与 4 个未合 PR（#90/#88/#86/#84）的文件并集（615 个）比对，交集为空；
无任何已存在文件被修改。运行台账见 `run-ledger-20261201.md`
（含各角色任务编号、起止时间、编排者验核记录）。

— 编排者 ST，2026-12-01
