<div align="center">

![AKA.CRISTI — AI Agent Collaboration & Capability System](docs/assets/aka-cristi-skills-hero.png)

# AKA.CRISTI / AI AGENT COLLABORATION SYSTEM

**FROM EXPERIENCE TO CAPABILITY.**

把人与 AI 的成功协作，沉淀为可安装、可复用、可验证、可持续扩展的工作能力。

`DESIGN` × `CODE` × `AI` × `AUTOMATION` × `BUSINESS`

[![Public Skill Installer Tests](https://github.com/2ndforcecrew/aka-cristi-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/2ndforcecrew/aka-cristi-skills/actions/workflows/tests.yml) [![Release v1.2.0](https://img.shields.io/github/v/release/2ndforcecrew/aka-cristi-skills)](https://github.com/2ndforcecrew/aka-cristi-skills/releases) [![License: MIT](https://img.shields.io/github/license/2ndforcecrew/aka-cristi-skills)](LICENSE)

[最新更新](#latest) · [安装](#install) · [Visual Design](#visual-design) · [全部功能](#features) · [系统架构](#system) · [兼容平台](#hosts) · [真实状态](#status) · [文档](#resources)

---

| SKILLS | 可安装 | CLI 子命令 | MCP 工具 |
| :---: | :---: | :---: | :---: |
| **39** | **39**（全部原生） | **7** | **7** |
| 工作方法总数 | 全部可安装，无参考项 | 安装、验证、状态、列出、预检、服务、更新 | 列出、读取、设计案例、安装预览、验证、状态 |

| 共享训练规则 | 全局工作规范 | 专业角色 |
| :---: | :---: | :---: |
| **22** | **12** | **4** |
| CHEF 调度、审美、设计流程、交付验收 | 沟通、工程、AI 自动化、摄影、电商、安全、测试 | Research、Coding、QA、Automation |

</div>

> **THINK. ACT. SOLVE. VERIFY. LEARN.**
>
> 不只是让 AI 回答问题，而是让它理解目标、主动解决问题、验证结果，并将成功经验沉淀为下一次可以复用的能力。
>
> **一个协作系统，多种专业能力。** 通过共享规则、Skills、角色配置、CLI、MCP 与宿主适配，把任务理解、规划、执行、验证、恢复和经验沉淀连接起来。实际调用能力仍取决于宿主、权限与真实验收。

---

<a id="latest"></a>

## 最新更新 — 2026-12-12

- **Motion Library 动效站上线**：独立静态站 [`apps/motion-library/`](apps/motion-library/) 已部署到 https://cristi.kz.ci ，15 个动效原型（`app.js` 11 个 + `premium.js` 4 个 premium 交互研究）、47 个研究来源注册表（43 `NOT_RUN` + 4 `LIMITED`，如实标注、未冒充已验证）、0 个可复用组件。push main 改该目录自动部署（`.github/workflows/motion-library-pages.yml`）。
- **Visual Design 新增 Scrolltide 动效研究**（PR #140 已合并）：滚动动效研究并入 Visual Design Skill。
- **CHEF repair-until-resolved 规则**（PR #132 已合并）：问题修到解决为止，不把未解决的问题交回用户。
- **CI 全绿**：PR #128 修好 Windows / macOS CI，main 三平台测试通过。
- **稳定版仍为 v1.2.0**（2026-12-06）；main 此后合入 #122、#123、#124、#125、#126、#128、#132、#133、#135、#136、#137、#138、#139、#140，下一版待发布。
- 进行中：PR #141 动效站浅色卡片版 + 全站最小 16px 字号；PR #129 Visual Design Engine；PR #127 落地页设计拆解。

---

<a id="install"></a>
<a id="one-command-install"></a>

## START HERE — 一键安装

**一个公开仓库，一套可安装的 CHEF 工作能力与共享训练规则。** 无需申请额外训练仓库权限。

新用户先确认：Git、Python 3.11+ 已装好，目标 Agent（Codex）已安装并登录。审查源码后，在空闲目录复制下面的一行命令；若同名目录已经存在，clone 会失败而不是覆盖。

**一行安装（Windows、macOS、Linux 通用；首次建议先预览）：**

~~~bash
git clone --depth 1 https://github.com/2ndforcecrew/aka-cristi-skills.git; cd aka-cristi-skills; python3 -m tools.quick_install --apply
~~~

> 一条命令，适用于 Windows PowerShell 5.1+、macOS / Linux Terminal（Bash / Zsh）；`;` 在 PowerShell 与 Bash / Zsh 中都是语句分隔符。Windows CMD（命令提示符）不支持 `;`，请改用 PowerShell。Windows 上如果提示 `python3` 未被识别（经典 python.org 安装器不创建 `python3.exe`），把命令中的 `python3` 改为 `py -3` 即可（`py` 仅 python.org 安装时提供；Microsoft Store 版没有 `py`，用 `python3`）。

安装完成后自动运行运行时验证（真实调用 Codex，会消耗少量额度，约 2–15 分钟）；看到 `runtime_status: PASS` 即表示 Codex 已能读到规则、skill 和角色。

一行命令会一次完成当前 Codex 支持的本地核心配置：全局规则、4 个角色定义及全部 39 个可安装 Skills，并自动执行文件完整性检查；装完默认自动运行运行时验证，不需要你手动运行验证命令。验证会调用模型、消耗少量额度，如需跳过请加 `--no-verify-runtime`（CI 场景）。完成后会报告文件安装状态、运行时验证结果及 Codex CLI 登录状态；首次使用请重新打开 Codex 会话，让宿主加载新规则与 Skills。**MCP Server、私人 Workspace 和真实多角色模型调用属于独立可选能力**，涉及额外依赖、宿主配置或云端／模型授权，不会偷偷改动或冒充已启用。想要先预览再确认，改用 `python3 -m tools.quick_install --interactive`（预览后输入 `INSTALL`，一次确认覆盖安装 + 验证）。

> **Codex 用户注意 — `--skills-root`：** 上述命令默认把 skill 装进 Codex 的共享目录 `~/.agents/skills`（与该用户其他 Codex 配置共用一处；卸载／升级会影响同一目录下的其他内容）。要把本次安装隔离到单独目录，请给安装命令加 `--skills-root <目录>`，例如 `python3 -m tools.quick_install --apply --skills-root ~/.agents/skills-aka-cristi`；`aka-skills install` / `verify` / `status` / `update` 同样接受 `--skills-root`，传了它就改用 directory 安装目标、不再走共享 Codex 目标。只想用共享目录时不用传。

上述命令启动 Codex 核心一键安装，默认完成本地核心功能安装、文件完整性检查与运行时自动验证（真实调用 Codex 模型，会消耗少量额度，约 2–15 分钟）。其他宿主及可选个人 Workspace、MCP Server、四角色加严复测请使用 [跨宿主安装与完整向导](#quick-start)，这些扩展能力按需启用并遵循独立授权。

**更新 / Update（本地旧版本也适用）**

**Windows · PowerShell 7（推荐：自动取得最新更新程序）**

在本地仓库目录执行以下命令。无需先安装 `aka_skills` Python 模块：

~~~powershell
$repo = (Get-Location).Path
git fetch --no-tags origin main
if ($LASTEXITCODE -ne 0) { throw 'Git fetch failed; no working-tree files were changed.' }
$updater = git show origin/main:update.ps1
if ($LASTEXITCODE -ne 0 -or -not $updater) { throw 'Could not read update.ps1 from origin/main.' }
$temp = Join-Path $env:TEMP "aka-cristi-update-$PID.ps1"
try {
    Set-Content -LiteralPath $temp -Value $updater -Encoding utf8
    & pwsh -NoProfile -File $temp -RepoRoot $repo
    if ($LASTEXITCODE -ne 0) { throw "Updater stopped with exit code $LASTEXITCODE." }
}
finally {
    Remove-Item -LiteralPath $temp -Force -ErrorAction SilentlyContinue
}
~~~

**Windows · 已有最新版更新脚本**

~~~powershell
pwsh -NoProfile -File .\update.ps1
~~~

**macOS / Linux**

~~~bash
sh ./update.sh
~~~

更新程序会检查仓库来源、当前分支和本地修改；拒绝脏工作区及非快进更新，先显示变更摘要，再要求确认。随后启动现有交互安装器，预览并单独确认规则、Skills 与角色配置变更。若只更新 Git 源码、不安装到宿主，可在 Windows 脚本后加 `-SkipSetup`。

**注意：** 不要在旧版本直接运行 `py -3 -m aka_skills update --apply`；本地尚无 `aka_skills` 模块时会报 `No module named aka_skills`。更新完成后重新开启宿主会话；WorkBuddy 需重启整个应用。源码更新／文件完整性检查不等于 Agent 已真实激活。

**网页设计动效 / Web Motion**

做网站先定方向再实现：视觉方向走 `visual-design`，实现走 `frontend-ui-engineering`。动效服务内容、引导注意力，不为动而动；移动端必测，`prefers-reduced-motion` 必须降级。

- **滚动动效**：视差滚动 Parallax、滚动触发 Scroll-Triggered、滚动驱动 Scroll-Driven、水平滚动、滚动定位 Scroll Snapping、无限滚动、黏性定位 Sticky——先用中英对照表对齐名词再谈实现。
- **动效选型**：本地 Motion Library 106 个原型按目标速查——标题出现用淡入／分裂文字／打字机，展示产品用水平滚动／视差，讲故事用钉住／ScrollTrigger，按钮交互用悬停／按钮动画。
- **视频遮罩**：视频透过自定义形状、字体或分层显示，成为页面构图的一部分（CSS clip-path、mask-image、SVG clipPath、background-clip: text）。
- **加载转场**：只用一套——全屏 ink 面板从底部 wipe 上来，白色品牌 Logo 中央闪现，面板向上 wipe 出，总时长 500–700ms，冷冽 editorial，无 glow 无 spin 无 3D。

动效完整选型手册见网页设计 skill（待更新）。

**直接交给你的 Agent（需本地终端权限）：**

> 请阅读 https://github.com/2ndforcecrew/aka-cristi-skills 的 Main 首页及共享训练规则，识别你的宿主和操作系统，检查 Git、Python、既有配置与冲突；使用仓库提供的相应安装命令，先展示变更计划并取得我的确认。安装后验证受管理文件及 CHEF Skill 内共享训练参考文件，重新开启会话并验证实际加载。禁止覆盖私人规则或伪造验收；没有终端权限时只提供指导。

---

<a id="quick-start"></a>

<details>
<summary><strong>安装方法：写明每一步（MCP / CLI / full_setup）</strong></summary>

### MCP Server 一行装（想让 AI 直接调用，先装这个）

~~~bash
git clone --depth 1 https://github.com/2ndforcecrew/aka-cristi-skills.git && cd aka-cristi-skills && pip install '.[mcp]' && aka-skills serve
~~~

客户端配置（Claude、Cursor、Muse 等支持 MCP 的宿主通用）：

~~~json
{"mcpServers": {"aka-skills": {"command": "aka-skills", "args": ["serve"]}}}
~~~

**注意**：MCP 已合入 main（PR #62，2026-11-25），按上面命令装即可。`serve` 报错说缺 MCP SDK，就是你只装了 `pip install .`、没装 `.[mcp]`，跑 `pip install '.[mcp]'` 就好。`serve` 是 stdio 服务，没有网络端口、不设认证，跑起来不打印东西是正常的，要透过 MCP 客户端调用才看到回应。

### A. 命令行工具 `aka-skills`（推荐，最安全）

**第 1 步：拿到源码**

~~~bash
git clone --depth 1 https://github.com/2ndforcecrew/aka-cristi-skills.git && cd aka-cristi-skills
~~~

**第 2 步：安装**

~~~bash
pip install .           # 只装命令行工具
pip install '.[mcp]'    # 再加 MCP Server（想让别的 AI 调用才需要）
~~~

**第 3 步：先预览，再安装**

~~~bash
aka-skills --help                 # 看全部 7 个子命令
aka-skills status                 # 环境预检 + 安装预览，不写文件
aka-skills install                # 只预览，不写文件
aka-skills install --interactive  # 预览后输入 YES 才真正安装
~~~

**安全规则（写死在工具里，不是口头承诺）**：默认只预览、不写文件；输入 `YES` 才写；有冲突的个人配置不会被覆盖；装完会校验文件完整性，并自动做运行时验证（`runtime_status`）。`--workspace` 云端配置不在 CLI 中提供，仍需 `python3 -m tools.full_setup --workspace`。

**第 4 步：看看装了什么**

~~~bash
aka-skills list-skills             # 列出全部 39 个可安装 Skills
aka-skills validate visual-design  # 只读预检单个 Skill，不写文件
aka-skills verify                  # 校验已安装的文件
~~~

**第 5 步：仓更新后，同步已装的宿主**

~~~bash
aka-skills update                # 只预览：哪些宿主会更新、哪些冲突，不写文件
aka-skills update --apply        # 拉最新 main + 同步全部已发现宿主
aka-skills update --host workbuddy --apply   # 只更新 WorkBuddy
aka-skills update --no-pull --apply          # 不拉仓，只从本地树同步
~~~

`update` 默认只预览；`--interactive` 预览后输入 `YES` 才执行。更新 WorkBuddy 后要**重启整个 WorkBuddy 应用**（新开会话不够，skill 列表缓存要靠应用重启刷新）。旧的 `.codebuddy` 安装只会被报告，不会自动删除。

### B. MCP Server：让任何支持 MCP 的 AI 都能调用

~~~bash
pip install '.[mcp]'   # 只装 MCP 依赖
aka-skills serve        # stdio 方式运行，没有网络监听、不设认证
~~~

客户端配置示例（Claude、Cursor、Muse 等支持 MCP 的宿主通用）：

~~~json
{"mcpServers": {"aka-skills": {"command": "aka-skills", "args": ["serve"]}}}
~~~

| 工具 | 作用 |
| :--- | :--- |
| `list_skills` | 列出全部 Skills |
| `read_skill` | 读取单个 Skill |
| `list_design_cases` | 列出设计案例 |
| `read_design_case` | 读取单个设计案例 |
| `install_preview` | 安装预览（纯 dry-run，不写文件、不提问） |
| `validate_skill` | 验证单个 Skill |
| `check_status` | 环境与安装状态 |

没有装 MCP 依赖时，`serve` 会以非零退出码退出，并明确提示需要安装 `.[mcp]`；其他子命令不需要 MCP 依赖。

### C. 经典安装：`full_setup`（Codex）

~~~bash
  # macOS / Linux
git clone --depth 1 https://github.com/2ndforcecrew/aka-cristi-skills.git && cd aka-cristi-skills && python3 -m tools.full_setup --interactive
~~~

~~~powershell
  # Windows · PowerShell
git clone --depth 1 https://github.com/2ndforcecrew/aka-cristi-skills.git; if ($LASTEXITCODE -ne 0) { throw "Git clone failed" }; Set-Location aka-cristi-skills; py -3 -m tools.full_setup --interactive
~~~

两种安装结果相同。`pip install .` 只从本地源码安装，尚未发布到 PyPI（`pip install aka-cristi-skills` 目前不可用）。

Codex 核心安装现在默认走 `quick_install`（见上）；`full_setup --apply` 同样会在核心装好后自动跑运行时验证。`full_setup` 是“完整功能安装（含 Workspace / 跨宿主）”的入口。

### 安装前提与装完之后

- **前提**：Git、Python 3.11+、新目录，以及与目标宿主匹配的运行环境。先审查源码；安装器预览变更并要求同意，不覆盖有冲突的个人配置。已有仓库请先检查 Git 状态及更新内容，再从干净的可信版本运行安装器。
- **装完之后**：新开一个 Agent 会话，验证规则和 Skill 是不是真的加载了。可选私人 Workspace、真实模型测试分别授权；基础安装不需要额外 GitHub 账号授权。
- **不熟悉终端？** 将本仓库链接发给具备终端权限的 Agent，请它检查环境、预览安装并在获批后执行对应宿主命令。没有终端权限的 Agent 只能提供指导。

</details>

[完整安装说明](PRODUCT_REFERENCE.md#quick-start) · [安装器源码](tools/full_setup.py) · [CLI 源码](aka_skills/cli.py) · [MCP Server 源码](aka_skills/mcp_server.py) · [历史 Beta 下载](https://github.com/2ndforcecrew/aka-cristi-skills/releases)

> **Runtime V0.4 开发候选（暂未发布）：** 已加入 WorkBuddy/CodeBuddy、Claude、Gemini、OpenCode、Hermes 的**真实 CLI 调用适配器**，并允许在 Dual-Engine 的独立 Git 克隆中，用 Codex 执行 Factory、指定其他宿主执行 Studio / QA。默认不调用模型；只有明确 `--allow-live` 才会尝试真实调用，WorkBuddy / Hermes 还需额外权限确认。**目前仅有合成 CLI 输出与本地 Git/SQLite 测试，不等于真实外部宿主已完成验收，也不是原生父子 Agent 自动调度的全部实现。**

[Runtime V0.4 开发与真实验证说明](docs/HOST_RUNTIME_V04.md) · [跨宿主真实 CLI 适配代码](tools/host_runtime.py) · [开发任务 #44](https://github.com/2ndforcecrew/aka-cristi-skills/issues/44)

---

<a id="visual-design"></a>

## 01 / VISUAL DESIGN — 视觉设计 Skill（重点）

**一句话：把一句 brief，变成一件可以交付的作品。** 设计决定有据可查，QA 证据老实写，不把没做过的事写成做过。

这个 Skill 是 **brand-neutral**：不把 AKA.CRISTI 的颜色、Logo 或审美强加给别人的品牌。用客户自己的参考图先行，从参考里提炼原则，不照抄别人的版式和图片。

[Visual Design Skill 全文](skills/visual-design/SKILL.md) · [设计案例索引](skills/visual-design/references/cases/INDEX.md) · [风格索引](skills/visual-design/references/styles/INDEX.md)

### 工作流程：Brief → Perceive → Reason → Execute → Verify

| 步骤 | 做什么 |
| :--- | :--- |
| **Brief** | 定清楚：做什么、给谁看、在哪个平台、传达什么、品牌是什么、有哪些素材和限制、怎样算成功。只问真正缺的信息。 |
| **Perceive** | 看已有的成品和参考图，记录观察到的东西，不猜。看构图、字阶、颜色、间距、图片、对比度、交互、响应式。看不到的就写「未验证」。 |
| **Reason** | 最多提三个方向，选一个：比清晰度、原创性、品牌契合度、可行性、无障碍。写一份 Design Decision Record（目标 → 证据 → 选择 → 代价）。 |
| **Execute** | 在原生媒介里做出来。写代码就改最少的文件，照顾 reduced-motion、键盘操作、响应式断点和性能。做静态图就写清尺寸、字体、颜色、导出标准。概念稿不能代替能用的成品。 |
| **Verify** | 先跑硬检查，再做美学点评。严重问题修好再验，最多两轮自动改。主观的最终决定一定要人来拍板。 |

### 网站专线：6 步 Web Sub-Pipeline

网站 brief 在通用流程之上，再走六步专线；每步都有明确产物，不跳步、不谎报产物。

| 步骤 | 做什么 | 产物 |
| :--- | :--- | :--- |
| **1. Brief** | 定交付物、受众、主力设备与视口、性能预算、成功标准 | 一页 web brief 表 |
| **2. Direction** | 最多三个方向，按清晰度、原创性、品牌契合度、可行性、无障碍选一个 | Design Decision Record（目标 → 证据 → 选择 → 代价） |
| **3. Components** | 把选定的层级翻成组件清单＋设计 tokens（字阶、间距、色彩角色） | 带角色的组件清单，无名组件不入表 |
| **4. States** | 每个组件的状态（默认、悬停、焦点、激活、禁用、加载、报错）与键盘路径 | 每组件状态矩阵＋每交互元素键盘路径 |
| **5. Responsive** | Mobile-first：390px 先设计先验证，再放大到 768 / 1024 / 1440 | 断点计划（360 / 768 / 1024 / 1440），每档写清变什么 |
| **6. Verify in running build** | 在真实运行的 build 里跑硬检查矩阵、走一遍主旅程、截图 | 带实测值的硬检查矩阵、390px 与 1440px 截图、已修问题清单 |

**中文排版与 mobile-first 硬规则**：中文用全角标点与弯引号；中文正文行高 1.6–1.8；字体回退 PingFang SC、Hiragino Sans GB、Microsoft YaHei、Noto Sans SC、sans-serif；点击目标 ≥ 44px；Web 阈值 LCP < 2.5s、CLS < 0.1——只适用于 running build，静态 Markdown 不测（见 [§05](#status)）。

### 八种交付物，八套做法

| 交付物 | 关键决定 | 验什么 |
| :--- | :--- | :--- |
| 叙事、时装、编辑插画 | 故事瞬间、视角、剪影、姿态、笔触、颜色 | 缩略图里剪影清不清楚、手的细节、焦点对不对 |
| 角色、IP 与场景 | 比例、面孔、服装、道具定型；地平线、比例、光线 | 不同角度身份一不一致、透视和接触阴影 |
| 品牌识别与视觉系统 | 标志几何、字标间距、字阶、色彩分工 | 小尺寸和单色下清不清楚、标志间距一不一致 |
| 包装与周边 | 按刀模和印刷区排版，先排正面、侧面、接缝和折线 | 实物尺寸、折线、文案可读性、出血 |
| 编辑、campaign、电商 | 阅读顺序、网格、字体、产品突出程度；按比例重排 | 最终裁切、最小文字、关键文案、产品比例 |
| 时装摄影与图片指导 | 取景、镜头、主光补光、造型、调色 | 皮肤和面料细节、光的方向、整组颜色一不一致 |
| 网站、UI 与交互 | 视觉层级变成组件、响应式、状态、键盘路径 | 窄屏、可视焦点、真实交互、reduced motion |
| 动态图形与分镜 | 关键姿势、图层、时间、缓动、镜头、循环接缝 | 按目标速度播放、首尾帧、遮挡、身份连续性 |

### QA：硬检查 + 美学点评 + 证据合同

**硬检查（过 / 不过 / 未跑）**：内容齐全、响应式无溢出、文字对比度（WCAG AA）、键盘导航、焦点可见、图片 alt 文字、reduced-motion、build / lint / typecheck、没有坏掉的图片和链接、身份和品牌资产无损。

**美学点评（每项 1–5 分，写理由）**：层级、一致性、编辑节奏、原创性、品牌契合度、构图、图片、工艺。分数是编辑判断，不是客观真理，不会平均成一个「美」的总分。

**证据合同**：每一项都记录状态、方法、证据、局限，分开写 `VERIFIED`、`FAILED`、`NOT_RUN`、`SUBJECTIVE_REVIEW`。没有工具就写未跑，不会把没验过的写成过了。

### 设计参考库（真的在仓库里）

**47 个设计案例**（`skills/visual-design/references/cases/`）＋ **13 个风格模块**（`skills/visual-design/references/styles/`），另有 16 条用户自选网页研究链接；其中 5 个来源已在 2026-12-01 实查并写成 [web 原则样本](skills/visual-design/references/web-principles-sample.md)，其余仍是未实查的研究线索。

| 风格 | 内容 |
| :--- | :--- |
| [Glassmorphism](skills/visual-design/references/styles/glassmorphism.md) | 雾面玻璃 UI，四个子变体 |
| [Flat Information Graphics](skills/visual-design/references/styles/flat-information-graphics.md) | 扁平信息图、仪表板、HUD 单色 |
| [Giant-Type Posters](skills/visual-design/references/styles/giant-type-posters.md) | 巨字海报，时装 / 音乐活动 / 酸性科技 |
| [Experimental Posters](skills/visual-design/references/styles/experimental-posters.md) | 实验海报，六个子变体 |
| [Colorful Commercial Posters](skills/visual-design/references/styles/colorful-commercial-posters.md) | 彩色商业海报与广告 |
| [Giant-Type Web Design](skills/visual-design/references/styles/giant-type-web-design.md) | 巨字网页设计，六个子变体 |
| [Beauty Class 案例](skills/visual-design/references/cases/beauty-class-poster.md) | 美妆海报单案例 |

另外有 [Phase 1 视觉研究](skills/visual-design/references/phase-1-visual-research.md) 和 [视觉语言批次 01–02](skills/visual-design/references/visual-language-batches-01-02.md)。

### Visual Design Skill：提供方法，无需验收

Visual Design Skill 提供视觉设计全流程方法、QA 与设计参考案例，按 SKILL.md 的方法做即可，无需实战验收。

**Creative Web Toolkit 是候选计划，还没建成**：滚动动画、爆炸视图、电影转场、Shader、动态字体；按需选用 GSAP、Three.js 等。不要把它当成已经交付的工具箱。

---

<a id="features"></a>

## 02 / WHAT YOU GET — 全部功能总览

一张表列全量能力；细目链到各 skill 目录与文档，不在首页展开。

### 核心方法

| 功能 | 做什么 | 状态 |
| :--- | :--- | :--- |
| **[CHEF Orchestrator](skills/chef-orchestrator/SKILL.md)** | 总指挥：理解目标、规划、调度、恢复、验证 | 已有规则及 Skill |
| **[CHEF Control Center](skills/chef-control-center/SKILL.md)** | 追踪 Agent 实际工作：进度、失败、重试与验证证据 | 已有本地安装实现 |
| **[Dual-Engine Routing](skills/dual-engine-routing/SKILL.md)** | Factory 工程与 Studio 体验双引擎路由与独立评审 | 已有本地安装实现 |
| **[Verified Change Loop](skills/verified-change-loop/SKILL.md)** | 复现 → 修复 → 回归 → 复核，改完一定要验 | 已有本地安装实现 |
| **[Feature Journey Map](skills/feature-journey-map/SKILL.md)** | 从用户入口验证完整实际路径 | 已有本地安装实现 |
| **[Skill Evaluation Gate](skills/skill-evaluation-gate/SKILL.md)** | 评估风险、质量、兼容性及发布证据 | 已有本地安装实现 |
| **[Visual Design](skills/visual-design/SKILL.md)** | 视觉设计全流程 + QA + 设计参考案例 | V0.1 已实现；提供方法与流程，无需验收，见 [§01](#visual-design) |
| **[Awwwards Web Design](skills/awwwards-web-design/SKILL.md)** | Awwwards 风格网页方向 + 模式库 + 24 个 SOTD 案例 | V0.1 已实现，未实战验证 |
| **[Premium Commercial Web Design](skills/premium-commercial-web-design/SKILL.md)** | 商业简报、真实素材、独立艺术指导、动效、响应式实现与浏览器验收 | 已合并 PR #187；宿主加载和多项目浏览器验收 NOT_RUN |
| **[ST Web Design](skills/st-web-design/SKILL.md)** | 网站创作统一入口，协调视觉方向、动效、前端实现与质量门禁 | 已合并 PR #187；真实项目验收 NOT_RUN |
| **[Industry Research Engine](skills/industry-research-engine/SKILL.md)** | 行业深度研究、claim-to-source 证据链、独立来源核对与决策简报 | 技能与本地证据校验器开发中；外部数据采集/报告验收 NOT_RUN |
| **[Business Automation Engine](skills/business-automation-engine/SKILL.md)** | 业务流程自动化契约、幂等写入、最小权限、审批、补偿、重试与审计 | 工作流校验器与单仓订单库存模板已实现；真实店铺连接/生产执行 NOT_RUN |
| **[interview-me](skills/interview-me/SKILL.md)** | 一次一问、每问附推荐答案，榨需求到 ~95% 信心再开工 | 已实现（PR #63 新增） |
| **[工程 skills × 25](skills/)** | spec、TDD、code-review、ship 等 25 个工程 skill，补齐原生 9 个之外的生命周期覆盖（2026-12-10 已全部转为原生） | 已合併（PR #66，2026-11-26）；同一安装器、CHEF 路由 + 渐进式载入；真机加载 NOT_RUN，见下 |

### Hybrid Agent System（PR #66，已合併）

39 个原生 skill 走同一安装器、同一 CHEF 路由表、同一渐进式载入索引（`docs/skill-index.json`，脚本生成）。没有参考 skill；hooks 不存在、不接线。文件级验证已过：全量测试结果以当前 main 对应的 GitHub Actions 为准；evals skills 39/39 + 路由 68/68 + index ok、隔离安装演练 39 个 skill 落盘。但**没有一个真机宿主加载过**——7 宿主加载 / 调用一律 NOT_RUN，六道门禁仍 BLOCKED。详见 [去重裁决](docs/dedup-decisions.md) · [载入索引](docs/skill-index.json) · [跨宿主适配](docs/host-adaptation.md)。

### 训练、标准与验收框架

| 能力 | 做什么 | 状态 |
| :--- | :--- | :--- |
| **22 项共享训练规则 + 12 章全局工作规范** | CHEF 调度、审美、设计流程、交付验收；沟通、工程、AI 自动化、摄影、电商、安全、测试 | 随 CHEF Skill 分发；入口见 [共享训练规则](skills/chef-orchestrator/references/shared-training) |
| **[Evals 框架](evals/run_evals.py)** | 结构 + 路由 68 条（格式标准 42 + 转换 26）+ index 覆盖，确定性检查、无 LLM、无联网 | 已实现，exit 0 |
| **[Skill 格式标准](docs/skill-format.md)** | 10 节固定顺序 + SKILL.md / references / scripts / assets 目录结构 | 已实现；evals 强制执行 6 个核心节标题 |

共享训练只讲工作方法，不含私人记忆、固定模板或模型权重。两份训练文档有部分主题重叠，不表示 39 项独立可执行功能。[22 项规则全文](shared-training/rules/TRAINING.md) · [12 章全局规范](shared-training/rules/GLOBAL_WORK_RULES.md) · [Agent 入口](shared-training/AGENTS.md) · [单向同步协议](shared-training/docs/SYNC_PROTOCOL.md)

### 四个专业角色（Codex 原生 TOML）

| 角色 | 做什么 |
| :--- | :--- |
| Research | 研究、查资料、核对事实 |
| Coding | 写代码、改代码、修 bug |
| QA | 独立验证、跑测试、审结果 |
| Automation | 自动化流程、定时任务、批量操作 |

角色是配置文件；真实调用看宿主支不支持，四角色验收目前 BLOCKED。

### 工具：命令行、MCP、安装器

| 工具 | 做什么 | 状态 |
| :--- | :--- | :--- |
| **`aka-skills` CLI** | 安装、验证、状态、列出、预检、MCP 服务、更新，7 个子命令 | 已实现；干净 venv 安装验证通过 |
| **MCP Server** | stdio 服务，7 个工具，任何支持 MCP 的 AI 都能调用 | 已实现；protocol smoke 通过 |
| **安装器 `full_setup`** | 交互安装向导：预览、YES 确认、写文件、校验 | 已实现；行为未变 |
| **快速安装 `quick_install`** | 不交互的安装路径 | 已实现 |
| **安装事务与回滚** | 安装失败回滚、文件安全检查 | 已实现 |
| **Skill 工具箱** | 创建、验证、安装、生命周期管理、证据记录 | 已实现 |
| **验收门禁** | 六道发布门禁、扫描报告门禁 | 已实现；历史门禁状态见 [SIX_GATE_STATUS](docs/SIX_GATE_STATUS.md) |

### 跨宿主与双引擎

| 工具 | 做什么 | 状态 |
| :--- | :--- | :--- |
| **Multi-Host Adapters** | 把规则和 Skill 文件适配到 Codex、Claude Code、Gemini CLI、OpenCode、WorkBuddy、Hermes | 部分实现；跨厂商运行时待验收 |
| **Dual-Engine** | Factory（工程、稳定性）× Studio（创意、体验），结构化交接 + 独立 QA | 实验性 Codex CLI 运行时 |
| **Agent 交接** | 结构化交接、子代理编排、探针隔离 | 已实现 |

### 私人工作空间与 Windows

| 工具 | 做什么 | 状态 |
| :--- | :--- | :--- |
| **Personal AI Workspace** | 一键初始化私人配置、差异检查、同步与恢复 | 实验性；OAuth 实测待完成 |
| **工作空间同步** | GitHub 同步、锁、GUI | 已实现 |
| **Windows 支持** | Job Object 运行器、GUI 安装器、安装包、EXE 构建 | 已实现；Windows 真机验收待完成 |

### 证据与恢复

| 工具 | 做什么 | 状态 |
| :--- | :--- | :--- |
| **Evidence & Recovery** | 安装校验、日志、超时、备份及回滚 | 按模块验证 |
| **发布验证** | 版本来源验证、发布包校验 | 已实现 |

<a id="dual-engine"></a>

### Dual-Engine / Factory × Studio

Factory 负责工程、稳定性、代码与测试；Studio 负责视觉语言、产品体验、用户旅程与创意判断。两者通过结构化交接与独立 QA 合作。现有实验性运行时不自动启动为后台服务。

[完整功能目录](docs/FEATURE_CATALOG.md) · [双引擎运行说明](docs/CHEF_DUAL_ENGINE_V03_RUNTIME.md) · [四角色配置](docs/CODEX_NATIVE_SUBAGENTS_V02.md) · [私人工作空间](docs/PERSONAL_AI_WORKSPACE.md)

---

<a id="system"></a>

## 03 / SYSTEM — 工作能力架构

~~~text
                        USER / 目标与创意
                                │
                                ▼
                        CHEF / 总指挥
                 理解 · 调度 · 恢复 · 验证
                                │
             ┌──────────────────┼──────────────────┐
             ▼                  ▼                  ▼
      SHARED TRAINING         SKILLS          AGENT ROLES
       训练方法与规则         工作流程          专业角色配置
             └──────────────────┼──────────────────┘
                                ▼
                    FACTORY  ×  STUDIO
                     工程质量 × 创意体验
                                │
                                ▼
                     VERIFY → DELIVER → LEARN
~~~

这是产品架构方向。当前 CHEF 与 39 个原生 Skills 已有安装实现，双引擎为实验性运行时，不代表全部厂商 Agent 已自动在线协作。

---

<a id="hosts"></a>

## 04 / COMPATIBILITY — 不限定一个厂牌

**文件装到了，不等于 Agent 真的在用。** 下表按实测状态写，不把「装了文件」写成「已经激活」。

| Agent / Host | 安装范围 | 实测状态 |
| :--- | :--- | :--- |
| Codex | 用户级规则、Skills、四个原生 TOML 角色 | 真实安装；四角色验收 BLOCKED |
| Claude Code | 项目级 Skill 文件适配 | 仅文件适配；加载 / 调用 NOT_RUN |
| WorkBuddy / CodeBuddy | 用户级 `~/.workbuddy/skills`（实测读取）+ 规则/角色同步（加载 NOT_RUN）；项目级 `.codebuddy/` 未验证 | 仅文件适配；规则/角色加载 NOT_RUN，更新后需重启整个应用 |
| Gemini CLI | 项目级规则、Skills、Markdown 角色 | 仅文件适配；未验证 |
| OpenCode | 项目级规则、Skills、Markdown 角色 | 仅文件适配；未验证 |
| Hermes | 项目规则、角色交接模板 | 不支持（BLOCKED） |
| ChatGPT | 无兼容本地宿主 | 不支持（BLOCKED） |

例如 WorkBuddy 全局安装：将对应系统的安装命令最后一段改为 `py -3 -m tools.full_setup --host workbuddy --scope user --interactive`，macOS / Linux 使用 `python3`。更新已装的 WorkBuddy：`aka-skills update --host workbuddy --apply`（先预览用 `aka-skills update --host workbuddy`）；更新完重启整个 WorkBuddy 应用再验证。

其他平台的参数、目录及加载方式参阅 [跨宿主安装指南](docs/UNIVERSAL_CHEF_SETUP.md)。**MCP 是另一条路**：任何支持 MCP 的宿主都可以用 `aka-skills serve` 直接调用，不用逐个平台适配，见 [MCP Server](#install)。

---

<a id="status"></a>
<a id="verify"></a>

## 05 / REALITY — 真实状态与验收

**不把愿景写成已实现，不把文件安装写成真实 Agent 已激活。**

### 已验证

| 项目 | 状态 |
| :--- | :--- |
| 共享训练规则公开至 Skills 源码 | 已完成，PR #55 已合并 |
| 训练 MD 随 CHEF Skill 分发 | 本次源码集成；安装回归见 PR #57 |
| 核心安装器、39 个原生可安装 Skills、角色文件、CLI、MCP server | 已有本地实现；干净 venv 安装验证通过 |
| PR #63：4 项核心机制 | 已合并（Rationalizations + Red Flags、interview-me、evals 框架） |
| PR #64：Skill 格式统一 | 已合并（10 节固定顺序、字面标题、格式标准 docs/skill-format.md） |
| PR #66：26 个工程 skill 全量引入 + Hybrid Agent System | 已合并（merge 97e4a25，2026-11-26；2026-12-10 已全部转为原生）；全树扫描 235 项（180 误报、55 真问题为未 pin 版本 npx，低风险）；六道门禁仍 BLOCKED；真机加载 NOT_RUN |
| 全量测试 | 以对应 main 的最新 GitHub Actions 结果为准；evals：skills 39/39、路由 68/68、index ok；0 软建议 |
| 稳定版 | v1.2.0 已发布（2026-12-06，Latest）；独立用户 UAT 与 Windows 代码签名尚未完成；main 此后又合入 #122、#123、#124、#125、#126、#128、#132、#133、#135、#136、#137、#138、#139、#140，未发新版（下一版待发布） |
| 历史 Beta 安装包 | v1.0.0-beta.3／beta.2／beta.1（均为 2026-11-16，Pre-release）已被 v1.2.0 稳定版取代 |

### 未验证 / 待完成

| 项目 | 状态 |
| :--- | :--- |
| Visual Design 完整技术 Toolkit | 开发中（候选计划，未建成） |
| 真实跨宿主端到端验收 | 尚未全部完成；7 宿主加载 / 调用一律 NOT_RUN |
| 四角色真实调用验收 | BLOCKED |
| CHEF RUNTIME V0.4 | 实验性运行，未验证：仅有合成 CLI 输出与本地 Git/SQLite 测试；不是已验证的原生子 Agent 自动调度；WorkBuddy / Hermes 的安全非交互任务接口尚未验收；模型调用须单独授权额度 |
| 后台自动更新与跨厂商自动调度 | 尚未完成 |
| Windows 真机验收 | 待完成 |
| Personal AI Workspace OAuth 实测 | 待完成 |

验证报告应区分 `FILES_VERIFIED`、`PASS`、`FAIL`、`BLOCKED`、`NOT_RUN` 和 `INCONCLUSIVE`。真实模型调用需要宿主、登录、额度及另外授权。

### 安装后自动验证会证明什么

一键安装（`quick_install --apply`；`full_setup --apply` 的 Codex 分支同样）装完文件后默认自动运行运行时验证，真实调用 Codex 模型（约 2–15 分钟，消耗少量额度），不需要你手动运行验证命令：

- **全局规则**：Codex 在真实回合中逐字复述全局 `AGENTS.md` 里的 3 句话，且轨迹里没有任何工具／读文件事件；
- **39 个 skill**：39 个 skill 文件齐全，并抽查其中 5 个（`visual-design`、`verified-change-loop`、`chef-orchestrator`、`test-driven-development`、`security-and-hardening`）能被 Codex 列出，其中 1 个（`verified-change-loop`）实际调起来做微型任务并回显随机 nonce；
- **4 个角色**：Codex 真实派活给 `aka_research` / `aka_coding` / `aka_qa` / `aka_automation` 四个子 agent，rollout 里有 4 个子 thread、parent 精确匹配根 thread。

看到 `runtime_status: PASS` 即表示 Codex 已能读到规则、skill 和角色。`FILES_VERIFIED` 只代表文件装好，不代表真能用。

#### If automatic verification did not run (`runtime_status: NOT_RUN`)

If you see `runtime_status: NOT_RUN` after installation, it usually means Codex is not logged in — the prerequisite check reports `login: NOT_LOGGED_IN`. The files are already installed (`FILES_VERIFIED`); no reinstall is needed, just log in and re-run verification once:

1. Log in to Codex: run `codex login` (browser OAuth); without a browser / on a remote machine, use `codex login --device-auth`; check with `codex login status` (exit code 0 means logged in).
2. After logging in, re-run verification on its own (see below; on Windows use `py -3` instead of `python3`).

单独重跑验证（安装后补验／排障用，正常安装不需要跑）：

~~~bash
python3 -m tools.verify_runtime_install --out runtime-report.json
~~~

跳过验证（仅 CI 或不想消耗额度时）：

~~~bash
python3 -m tools.quick_install --apply --no-verify-runtime
~~~

[安装及验收完整说明](PRODUCT_REFERENCE.md#verify) · [真实 Agent 验证标准](docs/AGENT_ACTIVATION_VERIFICATION.md) · [版本来源验证](docs/RELEASE_VERIFICATION.md)

---

<a id="resources"></a>

## 06 / DOCUMENTATION — 深入了解

[完整产品参考](PRODUCT_REFERENCE.md) · [全部功能手册](docs/FEATURE_CATALOG.md) · [项目路线图](ROADMAP.md) · [外部用户验收](docs/EXTERNAL_UAT.md) · [Agent 工作记忆](AGENTS.md) · [反馈问题](https://github.com/2ndforcecrew/aka-cristi-skills/issues)

根 AGENTS.md 是 Agent 的工作记忆摘要：协作方式、AKA.CRISTI Agent OS、Skills 仓库与安装、品牌与视觉设计、行业研究与产品方向。规范性规则仍在共享训练规则中。

欢迎分享脱敏的复现步骤与验证证据。不要上传 API Key、Token、私人会话或客户数据。

<div align="center">

---

**AKA.CRISTI**

*CREATE BEAUTIFULLY. BUILD INTELLIGENTLY. AUTOMATE EVERYTHING REASONABLE.*

[返回安装](#install) · [Visual Design](#visual-design) · [完整功能手册](docs/FEATURE_CATALOG.md) · [GitHub Releases](https://github.com/2ndforcecrew/aka-cristi-skills/releases) · [反馈问题](https://github.com/2ndforcecrew/aka-cristi-skills/issues)

</div>
