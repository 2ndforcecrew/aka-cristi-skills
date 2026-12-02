# QA 独立验收结论 — 四角色离线预检工具（four-role-e2e-20261201）

- 任务编号：`four-role-e2e-20261201`（issue #93 Workstream A）
- 角色任务：`R3-qa`（QA，独立线程，与 Coding R2 不同线程；未修改 Coding 的任何文件）
- 编排者：主聊天 ST
- 工作目录（隔离 worktree）：`/home/hatch/workspace/aka-skills-review/four-role-e2e`
- 分支：`feat/four-role-e2e-pilot-20261201`，基线 HEAD `f10cb2a`（审查期间未变）
- 审查对象（最终修订版，以 worktree 实际内容为准）：
  - `tools/four_role_preflight.py`（338 行）
  - `tests/test_four_role_preflight.py`（296 行，16 个单测）
  - `docs/four-role-e2e/preflight.md`（105 行）
- QA 开始（UTC+8）：2026-12-01 21:09；结束：2026-12-01 21:12
- 方法：全部结论均为 QA 自己重跑的命令 + 退出码 + 关键输出；未引用 Coding 的自测结论当证据。
  变异探针必做项已执行（见下）。

## 总体 verdict：通过

A1–A4、A6–A8 全部 PASS；A5 为 NOT_RUN（workflow 文件属 Automation 范围，本阶段尚未编写，
不存在可校验的对象）。无 FAIL，无打回理由。

> 边界声明：本结论只覆盖离线预检工具本身（单元测试级证据）。本机 Codex 仍未登录，
> 预检输出 BLOCKED / LOGIN_MISSING 是预期内的正确输出；任何「四角色已跑通」的说法
> 均不成立，live 验收仍须 `tools/verify_four_agents.py` + 已登录的 Codex CLI。

## 逐项验收表

| 项 | 结果 | 证据（QA 自跑命令 + 退出码 + 关键输出） |
|---|---|---|
| A1 本机预检 | PASS | `python3 -m tools.four_role_preflight`，退出码 2，0.71 秒（<10 秒）。stdout 为合法单份 JSON：`status: BLOCKED`，`failed_checks: ["codex_login"]`，`codex_login` 为 fail / `LOGIN_MISSING`，`codex_binary` 与 `role_tomls` 与 `skill_index` 均为 pass；`next_step.LOGIN_MISSING` 逐字为「需 owner 在本机登录 Codex 并另行授权额度。」 |
| A2 每个 reason code 单测可达 | PASS | `python3 -m unittest discover -s tests -p 'test_four_role_preflight.py' -v`，16 个全过，1.57 秒，退出码 0。逐项核对：`CODE_BINARY_MISSING`（test_codex_binary_missing）、`CODE_VERSION_UNKNOWN`（test_codex_version_unknown）、`ROLE_MISSING`（test_role_missing）、`ROLE_INVALID`（test_role_invalid）、`ROLE_MODIFIED`（test_role_modified）、`LOGIN_MISSING`（test_login_missing）、`SKILL_INDEX_INVALID`（3 个单测：缺失文件／不可解析／缺条目）、全通 `READY`（test_ready_all_pass）。各单测均断言了对应的 reason_code，非仅断言退出码 |
| A3 全量套件仍绿、无已存在文件被改 | PASS | `python3 -m unittest discover -s tests`，543 个全过（527 + 16 新），skipped=31（无新增跳过），120.1 秒，退出码 0。`git status --short` 仅 3 条 untracked：`?? docs/four-role-e2e/`、`?? tests/test_four_role_preflight.py`、`?? tools/four_role_preflight.py`；无任何 tracked 文件被修改；HEAD 仍为 `f10cb2a` |
| A4 与 4 个未合 PR 零文件重叠 | PASS | 独立重算（只读）：`gh api .../pulls/90/files` 与 `.../pulls/86/files`（paginate）+ `gh pr diff 88/84 --name-only`，四份并集去重后 615 个文件（与 Research 的 615 一致；#90 单独重算 586 个文件，一致）。试点 5 个文件 + 本 verdict 文件 + 研究报告 + 台账共 8 个路径逐一比对，交集为空，全部 free |
| A5 workflow YAML 合法 | NOT_RUN | `.github/workflows/four-role-preflight.yml` 不存在（`ls` 报 No such file）。该文件属 Automation（R4）范围，本阶段无可校验对象；不计入通过项，待 Automation 交付后由其 dry-run 验收（报告 §5.3 的 W1–W6） |
| A6 env allowlist 断言 | PASS | `test_subprocess_env_is_allowlist_only` 与 `test_scrubbed_env_unit` 在 QA 自跑的 16 个单测中均通过。前者以污染过的 environ（含 SECRET_TOKEN / GH_TOKEN / OPENAI_API_KEY sentinel）实测：传给子进程的环境键集合是 allowlist 子集，3 个 sentinel 均不在其中。另核对：工具内 `_PROBE_ENV_ALLOWLIST` 的 15 个键与 `tests/test_four_agents.py` 的 `_ALLOWED_PROBE_ENV_KEYS` 逐项一致；`tools/codex_probe_isolation.py` 的 allowlist 键集合一致 |
| A7 READY ≠ 已验证声明三处 | PASS | 三处均由 QA 亲自核对：(1) `--help` 的 epilog 含「does NOT mean the four roles have been verified; live acceptance still requires tools/verify_four_agents.py with a logged-in Codex CLI」；(2) 预检 JSON 的 `disclaimer` 字段含同一声明（QA 自跑输出已核对）；(3) `docs/four-role-e2e/preflight.md` 有「READY 的准确含义（必读）」一节，写明 READY ≠ 四角色已验证、预检从不代替探针。`test_help_states_ready_disclaimer` 与 `test_ready_all_pass` 亦断言了该声明 |
| A8 无 codex exec 带 prompt、无网络/模型客户端 import | PASS | `grep -rn "codex exec\|import requests\|import urllib\|import socket\|import openai\|import anthropic\|from openai\|from anthropic"` 扫 3 个新文件：无匹配。工具内仅有的 2 处 `subprocess.run` 为 `[exe, "--version"]` 与 `[exe, "login", "status"]`（均带 scrubbed env），无 prompt 参数。工具全文（338 行）已读：复用为 import 调用（`find_role_tomls`、`decode_output`、`verify`、`digest`、`AgentInstallError`），无复制改写 |

## 变异探针（必做项）

- **变异**：将 `tools/four_role_preflight.py` 中 `_check_login` 的
  `if proc.returncode == 0:` 改为 `if proc.returncode != 0:`（登录判定取反），
  其余文件不动。
- **结果**：`python3 -m unittest discover -s tests -p 'test_four_role_preflight.py'`，
  16 个单测中 **5 个变红**（FAILED，failures=5），含 `test_login_missing` 与
  `test_ready_all_pass`。证明单测真实守住了登录校验逻辑，非摆设。
- **还原**：变异后立即用备份恢复，`diff -q` 确认与变异前 byte-identical；
  `git status --short` 仍只显示 3 条预期 untracked；重跑新单测 16 个全过（OK，1.17 秒）。
  变异期间未产生任何残留改动。

## 重叠复核结果（§2.1 结论复核）

- QA 独立重算：4 个未合 PR 文件并集 **615** 个；main tracked 文件 **600** 个；
  #90 单独 **586** 个文件。数字与 Research 报告 §2.1 完全一致。
- 试点 5 个文件（工具、单测、文档、workflow、runbook）+ 研究报告 + 本 verdict 文件
  + 运行台账共 8 个路径，与并集比对交集为空。零重叠结论成立。
- 另确认：`README.md` 等已存在文件未被改动，F-2/F-7 的文案跟进项未混入本试点
  （与报告 §4.3 的排除清单一致）。

## Nit（不构成打回，仅记录）

- **Nit：** `test_role_modified` 用 `str.replace("tightly scoped", "loosely scoped")`
  篡改 `agents/coding.toml` 的措辞来构造 ROLE_MODIFIED。若日后有人改了该 TOML 的
  措辞（"tightly scoped" 不再出现），replace 将是 no-op，文件内容不变，单测会以
  令人困惑的方式失败（期望 ROLE_MODIFIED，实际 pass）。建议后续改为直接写一段
  与源不同的合法 TOML 内容，不依赖措辞。——不影响本次 verdict。

## 打回理由清单

无。

— QA（R3-qa），2026-12-01
