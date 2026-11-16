# CHEF Host Runtime V0.4 — 宿主会话执行（实验性）

> **区别于 `Universal CHEF Beta.3`：** Beta.3 安装规则、Skills 与角色定义；V0.4 增加真正启动已登录宿主 CLI 的能力，按 Factory → Studio → QA 顺序交接。**独立 CLI 会话不等于原生父子 Agent 派发。**

> **状态：已实现实验性 CLI 运行适配器与隔离式 Dual-Engine 接线；CI 仅使用虚构 JSON 事件和 Git 沙盒，不等于在 WorkBuddy / Claude / Gemini / OpenCode / Hermes 的真实账号上通过验证。** 目前不作为稳定版功能宣传，也不自动升级已发布的 `v1.0.0-beta.3`。

## 从文件安装走向真实执行

之前 `tools.universal_chef` 安装 CHEF 规则、四角色和四 Skills，但并不运行模型。V0.4 增加 `tools.host_runtime`：基于宿主公开 CLI，以独立进程提交**真实的、需要用户明确授权**的只读研究/审阅任务，并严格解析结构化会话结果。

## 官方 Headless CLI 对照

| 宿主 | 最小权限调用 | 可观测结果 | 子 Agent 调用 |
| --- | --- | --- | --- |
| Claude Code | `claude -p ... --permission-mode plan --output-format json` | 返回 `result/session_id` | NOT_VERIFIED |
| Gemini CLI | `gemini -p ... --approval-mode plan --output-format stream-json` | `init.session_id` 与最终 `result` | NOT_VERIFIED |
| OpenCode | `opencode run --agent plan --format json ...` | JSONL `sessionID/step_finish` | NOT_VERIFIED |
| WorkBuddy / CodeBuddy CLI | `codebuddy --print ... --output-format json` | JSON 结果须含独立 `session_id` | NOT_VERIFIED |
| Hermes Agent | `hermes chat --oneshot --query-file - --format stream-json` | JSONL `result.session_id`、`exit_code=0` 与非空结果 | NOT_VERIFIED |

启动任何模型请求之前，用户必须在自己电脑完成目标宿主安装与登录、确认其权限及额度。Plan 模式只是在宿主内部限制写入，不是操作系统级沙盒；宿主自带 MCP 或其他插件权限必须另外审查。禁止将本模块直接用在含私人客户资料的生产项目。

WorkBuddy / Hermes 默认拒绝启动：官方 Headless 对受权限控制的工具操作要求 `-y`（WorkBuddy），Hermes 可能继承用户配置的 terminal/web 工具和 Gateway 会话；须额外显式 `--allow-host-permissions`。**任何 `COMPLETED` 仅代表该次有结构化结果、可归属到一个宿主会话，不代表创建了原生父子 Agent 线程。** 程序永远输出 `native_subagent: NOT_VERIFIED`，不会把 JSON 模拟数据或 Agent 口头陈述当作真实验收。

来源：[Claude CLI](https://docs.anthropic.com/en/docs/claude-code/cli-usage) · [Gemini Headless](https://geminicli.com/docs/cli/headless/) · [Gemini Plan](https://geminicli.com/docs/cli/plan-mode/) · [OpenCode CLI](https://opencode.ai/docs/cli/commands) · [CodeBuddy / WorkBuddy Headless](https://www.workbuddy.ai/docs/cli/headless) · [Hermes CLI](https://hermes-agent.nousresearch.com/docs/reference/cli-commands/)

## 01 / 单次宿主调用

使用不带授权参数的命令只报告缺少调用同意，并**不会使用推理额度**：

~~~bash
python3 -m tools.host_runtime --host claude --role qa \
  --prompt "检查这个测试项目" --workspace /absolute/trusted/project
~~~

明确授权以后，增加 `--authorize-inference`：

~~~bash
python3 -m tools.host_runtime --host claude --role qa \
  --prompt "审查测试项目并说明风险" \
  --workspace /absolute/trusted/project --timeout 300 \
  --authorize-inference
~~~

Windows 使用 `py -3` 替换 `python3`。适用于已安装并登录 Claude CLI 的电脑；其他宿主可用 `--host gemini` 或 `--host opencode`。

返回 `COMPLETED` 要求**退出码正常、明确完成事件、非空输出、真实宿主 session ID**。仅文字声称「已经派发 Agent」绝不被视为有原生子 Agent 的证据。

## 02 / Dual-Engine Factory / Studio / QA 真正会话

~~~bash
python3 -m tools.chef_dual_engine \
  --host claude --kind hybrid \
  --prompt "提出修复建议并审查用户体验" \
  --workspace /absolute/trusted/clean-git-project \
  --db /absolute/private-state/chef.sqlite3 \
  --timeout 300 --authorize-inference
~~~

**代码现已接入原有 Git 隔离、SQLite、超时、显式恢复框架。**

- 每阶段在独立 Git 克隆运行，并记录来源 SHA、任务 ID、宿主 session ID、执行结果及验收证据。
- Factory 在非 Codex 宿主仅能提供**只读补丁建议**，不能自动对源码应用修复。
- 任何非 Codex 阶段出现文件修改，均视为失败并停止执行；原始项目保持不变。
- 缺少宿主 session ID、任务结束事件或有效回复时，状态保持 `BLOCKED`，不能伪造成协作成功。
- 使用 `--resume <task-id>` 仅能在版本、宿主、目标和来源提交都一致时恢复；每个角色最多三次记录的尝试。
- 最终返回 `REVIEW_REQUIRED` 仍需要独立人工审查；并不代表真实四子 Agent 激活或生产上线许可。

## 03 / 跨宿主调度：无费用只预览，明确授权后真实调用

先从已经审查的仓库进入一个**干净、独立的测试项目**：

~~~bash
python3 -m tools.host_runtime --host claude --role qa --workspace /absolute/test-project --prompt "只读审查 README 的错误处理"
~~~

这会返回命令预览并将 Prompt 隐去，**不启动 CLI、不消耗额度、不要求登录**。经明确授权后进行真实 CLI 调用，增加 `--allow-live`：

~~~bash
python3 -m tools.host_runtime --host claude --role qa --workspace /absolute/test-project --prompt "只读审查 README 的错误处理" --allow-live
~~~

仅在具备宿主有效账户、权限和额度后执行。脚本可能实际产生模型计费。对 WorkBuddy 和 Hermes，还须另加 `--allow-host-permissions`，该参数意味着**用户明确接受宿主配置可能授予的更大工具权限**；本项目无法确保它等价于操作系统只读沙盒，正式仓库和私人数据环境**不要启用**。

### 用两个不同的宿主完成 Factory → Studio → QA

可以继续复用原有 `tools.chef_dual_engine` 的 **Git 隔离克隆 + SQLite 事件与尝试记录 + 显式恢复 + 独立 QA**。Factory 仍使用 Codex 授权的隔离工作区；Studio 和 QA 可用指定的不同 CLI：

~~~bash
python3 -m tools.chef_dual_engine \
  --kind hybrid \
  --prompt "在测试项目修复小问题，然后审查用户体验" \
  --workspace /absolute/clean-committed-test-project \
  --db /absolute/private-state/chef.sqlite3 \
  --studio-host claude \
  --qa-host gemini \
  --allow-live \
  --timeout 180
~~~

**注意：** 这是需要真实 Codex + Claude + Gemini 授权及额度的实验命令。`--allow-live` 是明确的调用许可，**不代表对修改、付费、发布和高风险工具行为的一揽子许可**。既有 Codex Factory 负责修改 *隔离快照*，Studio/QA 使用宿主只读/Plan 配置审阅；实际工具权限边界依赖宿主，并非本项目提供的安全沙盒。若某个阶段的输出不可归属、没有唯一会话 ID、修改了只读工作区、格式不符或超时，整个任务将 `BLOCKED`，不会继续发版或自动合并。

不同宿主的 session ID 不证明 native parent/child 关系，所以报告中特别标注 `independent_sequential_host_sessions_NOT_native_subagents`。原有全 Codex 默认行为与断点续跑指纹保持兼容。输出的 SQLite、日志、补丁和私有工作区可能包含项目内容，请存放在原项目之外，保护好文件访问权限。

## 04 / 测试范围

- `tests/test_host_runtime.py`：真实宿主 JSON/JSONL 格式的**合成 fixture**，验证异常处理、独立 ID、预览脱敏、缺少 CLI、显式额度/权限授权。
- `tests/test_chef_cross_host.py`：真实本地 Git 创建/克隆/SQLite 记录，宿主执行部分用 Mock 代替，验证两个不同的后端、拒绝重复身份及失败时停止。
- GitHub Actions Windows/macOS/Ubuntu：运行以上单元和本地 Git 流程，不使用私人 Codex/WorkBuddy 等账户，也不执行付费模型。

## 05 / 验收边界

| 已开发 | 仍需真实环境验收 |
| --- | --- |
| 三个受支持宿主的官方 CLI 参数与事件解析 | 在用户自己的已登录宿主中真实付费调用 |
| 默认拒绝未授权模型请求 | 宿主额外 MCP/工具权限核对 |
| 超时终止、限量的可验证结果 | 原生父子 Agent 线程映射 |
| Git 隔离、SQLite 事件记录、失败后重试与 QA | WorkBuddy 和 Hermes 的安全无界面适配与高风险权限方案独立安全审查 |
| Windows / macOS / Ubuntu 的模拟协议和离线回归 | 多宿主外部用户实机 E2E |
| WorkBuddy / Claude / Gemini / OpenCode / Hermes 五宿主调度适配器与预览脱敏 | 五宿主的真实账号端到端 CLI 执行样本、版本矩阵与 native Subagent 父子事件审核 |

有关完整真实调用验收继续跟踪 [Issue #44](https://github.com/2ndforcecrew/aka-cristi-skills/issues/44)。本版本为开发中的 V0.4；**不代表已经发布下一版 Beta 或拥有真实宿主测试 PASS**。更强的真正 OS 沙盒和最小权限 Profile、跨平台完整 Agent Orchestration（登录诊断、动态任务分发、UI 状态、自动授权/权限管理和真正的并行执行）仍未完成。
