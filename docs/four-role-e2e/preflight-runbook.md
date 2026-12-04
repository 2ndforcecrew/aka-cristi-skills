# 四角色预检运行手册（preflight runbook）

- 任务编号：`four-role-e2e-20261201`（issue #93 Workstream A）
- 工具：`tools/four_role_preflight.py`（用法与 reason code 全表见
  `docs/four-role-e2e/preflight.md`）
- Workflow：`.github/workflows/four-role-preflight.yml`

## 这是什么、不是什么

预检在 10 秒内、离线、只读地回答一个问题：「本机是否具备尝试真实
四角色运行的前提？」（Codex 二进制、4 个角色 TOML 完整性、Codex
登录、`docs/skill-index.json` 可解析）。它只输出一份 JSON verdict，
不发起任何模型调用。

**READY ≠ 四角色已验证。** READY 仅表示具备尝试真实探针的前提；
四角色是否真的跑通过，仍以 `tools/verify_four_agents.py` 的 live
探针为准（它要跑真实的多角色会话并配对 spawn 证据）。预检从不代替
探针；把 READY 写成「已验证」是误读。

## 本地运行

```bash
# 预检（本机预期：BLOCKED / LOGIN_MISSING，退出码 2，见下）
python3 -m tools.four_role_preflight

# 只跑预检单测
python3 -m unittest discover -s tests -p 'test_four_role_preflight.py'

# 预检写到文件（stdout 仍打印同一份 JSON）
python3 -m tools.four_role_preflight --out /tmp/preflight.json
```

退出码：`0` = READY；`2` = BLOCKED；`1` = 工具自身错误
（例如 `--role-source` 不存在、`--out` 写不出去；此时 stdout 是
`status: ERROR` 的单份 JSON）。

本机（Linux VM，2026-12-01 实测）的预期输出：`codex_binary`、
`role_tomls`、`skill_index` 均为 pass，`codex_login` 为 fail /
`LOGIN_MISSING`，总 `status: BLOCKED`，退出码 2。**这是预期内的
正确输出，不是失败**——本机 Codex 尚未登录（见排障表）。

## CI 运行

Workflow `.github/workflows/four-role-preflight.yml`：

- **触发路径（仅限）**：`tools/four_role_preflight.py`、
  `tests/test_four_role_preflight.py`、`agents/*.toml`、本 workflow
  文件本身。push 到 `main` 与 pull_request 均受同一 paths 过滤；
  不跑全量套件。
- **矩阵**：`ubuntu-latest` / `windows-latest` / `macos-latest`，
  Python 3.12，`timeout-minutes: 10`。
- **步骤**：checkout → setup-python 3.12 → 跑预检单测 →
  跑预检并断言 verdict 结构。
- **CI 断言什么**：stdout 为合法 JSON；`status` 在 `READY` /
  `BLOCKED` 内；退出码与 `status` 一致（READY↔0，BLOCKED↔2）；
  出现的 reason code 属于文档列出的集合（见排障表）。
- **CI 不断言什么**：不预设具体 reason code。Runner 上是否有
  Codex CLI、是否登录，均不可预设——GitHub 托管 runner 默认无
  Codex CLI，因此 CI 上最常见的 verdict 是 `BLOCKED` /
  `CODE_BINARY_MISSING`，这是预期结果，job 仍为绿色。
- **权限**：`contents: read`；workflow 内无 secret。
- **最小化**：job 只跑新单测 + 预检，不跑全量套件。背景见
  Research 报告 F-5：macOS test job 曾两次在 15m01s 超时
  （#88、#84）；本 job 设 `timeout-minutes: 10` 且步骤极少，
  残余风险为 runner 侧波动。

本地 dry-run（与 workflow 步骤逐条对应，退出码与预期一致）：
见本任务交付说明——checkout 与 setup-python 在本机无对应操作
（已是检出状态、本地 Python 3.12.3），其余两步逐条跑过。

## 排障表：reason code → 原因 → 下一步

`next_step` 字段即工具给出的下一步；下表与工具源码
`tools/four_role_preflight.py` 的 `_NEXT_STEPS` 一致。

| reason code | 原因 | 下一步 |
| --- | --- | --- |
| `CODE_BINARY_MISSING` | `codex` 不在 PATH 上 | 安装 Codex CLI 并确认 `codex` 在 PATH 上，再跑一次预检。CI runner 上出现此码是预期结果（见上）。 |
| `CODE_VERSION_UNKNOWN` | 二进制存在，但 `codex --version` 无法运行，或输出不匹配 `codex-cli <版本>` | 跑 `codex --version` 确认它打印 `codex-cli <版本>`；否则重装或修复 Codex CLI。 |
| `ROLE_MISSING` | 角色文件缺失（`detail` 列出角色名） | 用 `python3 -m tools.codex_subagents install --role all --apply` 安装缺失的角色，再跑一次预检。 |
| `ROLE_INVALID` | 已安装文件损坏、字段缺失，或安装器拒绝校验 | 删除损坏的已安装文件，再用 `python3 -m tools.codex_subagents install --role all --apply` 重装，再跑一次预检。 |
| `ROLE_MODIFIED` | 已安装内容与仓库 `agents/*.toml` 不一致 | 用 `python3 -m tools.codex_subagents install --role all --apply` 重装被改的角色（安装器拒绝时先删掉被编辑的文件），再跑一次预检。 |
| `LOGIN_MISSING` | 未登录，或登录状态无法确认（`codex login status` 退出码非 0） | **需 owner 在本机登录 Codex 并另行授权额度。** Coding / Automation 不能代做；本机现阶段出现此码是预期内的正确输出。 |
| `SKILL_INDEX_INVALID` | `docs/skill-index.json` 缺失、不可解析，或缺少 `chef-orchestrator` / `dual-engine-routing` 条目 | 用 `python3 tools/generate_skill_index.py` 重新生成索引并确认可解析，再跑一次预检。 |

同一检查内多个角色失败时，`reason_code` 取最严重者
（`ROLE_MISSING` > `ROLE_INVALID` > `ROLE_MODIFIED`），
`detail` 列出每个失败角色；`next_step` 会为每个 distinct
reason code 各给一句。

## 常见问题

- **预检报 BLOCKED，CI 是红是绿？** 绿。只要 verdict 结构合法、
  退出码与 status 一致，job 就通过。BLOCKED 是 verdict 内容，
  不是 job 失败——除非 verdict 本身不合法（status 不在
  READY/BLOCKED 内、退出码与 status 不符、出现未知 reason
  code），那时 job 才红。
- **本机预检报 LOGIN_MISSING，怎么修？** 不修。这是预期输出。
  解开它需要 owner 亲自在本机登录 Codex 并另行授权模型调用额度，
  不在本试点授权内。登录后预检翻为 READY，但仍须跑
  `tools/verify_four_agents.py` 的 live 探针才算四角色验收。
- **改了 `agents/*.toml` 后 CI 没跑？** 正常：workflow 只在上述
  4 类路径变化时触发；改 skill 或其他工具文件不会触发它。
  想手动验证，本地跑 `python3 -m tools.four_role_preflight`。
- **workflow 文件本身改了，如何验证？** 本地跑 YAML 校验：
  `python3 -c "import yaml,sys; yaml.safe_load(open('.github/workflows/four-role-preflight.yml'))"`；
  再按「本地运行」一节逐条 dry-run workflow 的两个执行步骤。
  真实 GitHub Actions 只能在推分支后观察，本机无法跑。
- **macOS job 超时怎么办？** 先看是不是 runner 侧波动（F-5
  的两次 15m01s 超时均属此类，本 job 已最小化且设 10 分钟上限）；
  若同一 job 反复超时且日志停在 setup-python 或 checkout，
  按 runner 侧问题处理，不要往 job 里加全量套件。

## 限制

- 预检不校验角色 TOML 之外的 Codex 配置（如 MCP 注册）。
- `skill_index` 检查只确认两个编排 skill 条目存在，不校验整个
  索引的 sha256。
- `codex_login` 只看 `codex login status` 的退出码，不校验登录
  的具体账号。
