# 四角色离线预检工具（four_role_preflight）

`tools/four_role_preflight.py` 在 10 秒内、离线、只读地判定本机是否具备
尝试真实四角色运行的前提：Codex 二进制、4 个角色 TOML 完整性、Codex
登录、`docs/skill-index.json` 可解析。只输出一份 JSON verdict，不发起
任何模型调用。

## 用法

```bash
python3 -m tools.four_role_preflight [--codex-home PATH] [--role-source PATH] [--out PATH]
```

| 参数 | 含义 | 默认 |
| --- | --- | --- |
| `--codex-home` | 要检查的 CODEX_HOME | `$CODEX_HOME`，未设则 `~/.codex` |
| `--role-source` | 仓库 `agents/*.toml` 所在的目录 | `<repo>/agents` |
| `--out` | 把同一份 JSON verdict 另写入文件 | 不写 |
| `--help` | 显示用法与 READY 声明 | — |

退出码：`0` = READY；`2` = BLOCKED；`1` = 工具自身错误
（例如 `--role-source` 不存在、`--out` 写不出去）。

## 输出

stdout 为单份 JSON：

```json
{
  "tool": "four_role_preflight",
  "checked_at": "2026-12-01T12:00:00+00:00",
  "codex_home": "/home/user/.codex",
  "role_source": "/path/to/repo/agents",
  "status": "BLOCKED",
  "checks": {
    "codex_binary": {"status": "pass", "reason_code": null, "detail": "codex codex-cli 0.164.0-alpha.9 at /opt/hatch-image/bin/codex"},
    "role_tomls": {"status": "pass", "reason_code": null, "detail": "4/4 roles installed, valid, and matching repo sources"},
    "codex_login": {"status": "fail", "reason_code": "LOGIN_MISSING", "detail": "codex login status exited 1"},
    "skill_index": {"status": "pass", "reason_code": null, "detail": "skill-index.json parsed; chef-orchestrator and dual-engine-routing present"}
  },
  "failed_checks": ["codex_login"],
  "next_step": {
    "LOGIN_MISSING": "需 owner 在本机登录 Codex 并另行授权额度。"
  },
  "disclaimer": "READY means this machine has the prerequisites to attempt a real four-role probe. It does NOT mean the four roles have been verified; live acceptance still requires tools/verify_four_agents.py with a logged-in Codex CLI."
}
```

- `status`：`READY`（全部通过）或 `BLOCKED`（任一失败）。
- `checks` 每项：`status`（`pass` / `fail`）、`reason_code`（通过时为
  `null`）、`detail`（一句话说明，不含凭证与原始日志）。
- `failed_checks`：未通过的检查名列表。
- `next_step`：每个失败 reason code 对应一句可操作下一步。
- `disclaimer`：READY 的准确含义（见下）。

## 检查项与 reason code

| 检查 | 通过条件 | 失败 reason code | 含义 |
| --- | --- | --- | --- |
| `codex_binary` | `codex` 在 PATH 上，且 `codex --version` 输出匹配 `codex-cli <版本>`（与 `tools/verify_four_agents.py` 同一正则语义） | `CODE_BINARY_MISSING` | 二进制不存在 |
| | | `CODE_VERSION_UNKNOWN` | 二进制存在但版本不可解析或无法运行 |
| `role_tomls` | 4 个角色 TOML 已安装、解析通过、`name` / `description` / `developer_instructions` 非空、sha256 与仓库 `agents/*.toml` 一致（复用 `tools.verify_four_agents.find_role_tomls` 与 `tools.codex_subagents.verify`，只读调用） | `ROLE_MISSING` | 角色文件缺失 |
| | | `ROLE_INVALID` | 文件损坏、字段缺失，或安装器拒绝校验 |
| | | `ROLE_MODIFIED` | 已安装内容与仓库源不一致 |
| `codex_login` | `codex login status` 退出码为 0（只读鉴权检查，不传 prompt、不触发模型调用） | `LOGIN_MISSING` | 未登录，或登录状态无法确认 |
| `skill_index` | `docs/skill-index.json` 存在、可解析为 JSON、含 `chef-orchestrator` 与 `dual-engine-routing` 条目 | `SKILL_INDEX_INVALID` | 缺失、损坏，或缺少必需条目 |

注：

- 同一检查内多个角色失败时，`reason_code` 取最严重者
  （`ROLE_MISSING` > `ROLE_INVALID` > `ROLE_MODIFIED`），`detail`
  列出每个失败角色；`next_step` 会为每个 distinct reason code 各给一句。
- 已安装但未被安装器登记（无 state 记录）的角色文件，若内容与仓库
  源 byte-identical，视为通过——判定依据是 sha256 内容，不是登记簿。

## READY 的准确含义（必读）

**READY ≠ 四角色已验证。**

READY 仅表示「具备尝试真实探针的前提」：二进制在、角色文件对、已登
录、skill 索引可读。四角色是否真的跑通过，仍以
`tools/verify_four_agents.py` 的 live 探针为准——它要跑真实的多角色
会话并配对 spawn 证据。预检从不代替探针；把 READY 写成「已验证」
是误读。

## 安全

- 子进程只运行 `codex --version` 与 `codex login status`，不发起模型调用。
- 子进程环境经过 scrub：只传 allowlist 键
  （`CODEX_HOME`、`PATH`、`HOME` 等系统必需项，沿用
  `tools/codex_probe_isolation.py` 的 allowlist 模式），不传任何
  token / secret。
- 输出不含环境变量值、凭证、session 原始内容；`--version` 与
  `login status` 的原始输出不原样进 JSON，只取结论（匹配到的版本串、
  退出码）。
- 不 import 任何网络 / 模型客户端。

## 限制

- 本工具不解决 Codex 登录问题：`LOGIN_MISSING` 的下一步是
  「需 owner 在本机登录 Codex 并另行授权额度」，Coding 不能代做。
- 预检不校验角色 TOML 之外的 Codex 配置（如 MCP 注册）；隔离探针的
  MCP 检查仍由 `tools/codex_probe_isolation.py` 负责。
- `skill_index` 检查只确认两个编排 skill 条目存在，不校验整个索引
  的 sha256；索引完整性由 `tools/generate_skill_index.py` 的测试覆盖。
