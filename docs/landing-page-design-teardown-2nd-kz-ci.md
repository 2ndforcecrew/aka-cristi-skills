# 2nd.kz.ci — Claude Code 落地页网页设计拆解

- 来源：https://2nd.kz.ci/ ，Claude Code 做的 AKA.CRISTI Skills 落地页
- 抓取时间：2026-12-11 04:34，实测 200，单文件 35,910 bytes
- 注意：Claude Code 当时还在更新网站，本拆解以 04:34 上线版本为准，更新部署后再补拆

## 技术栈（全部 CDN，无构建）

| 库 | 版本 | 用途 |
|---|---|---|
| Lenis | 1.1.13（jsdelivr） | 平滑滚动惯性 |
| GSAP | 3.12.5（cdnjs） | 全部动效 |
| ScrollTrigger | 3.12.5（cdnjs） | 滚动触发 |
| Three.js | r128（cdnjs） | Hero WebGL 画布 |

## 字体

- Space Grotesk 300 / 500 / 700（英文标题、数字）
- JetBrains Mono 400 / 600（代码、终端、标签）
- Noto Sans TC 300 / 400 / 700（中文正文）

## 配色（深色主题）

- `--bg: #06060a`（近黑底）、`--ink: #f2f2f7`（近白字）、`--mute: #8b8b9e`（灰）
- 三原色强调：`--a1: #7c5cff` 紫、`--a2: #00e5ff` 青、`--a3: #ff3df2` 品红
- 状态色：`--ok: #35f0a0`、`--warn: #ffb020`、`--bad: #ff5470`

## 页面结构

`loader` → `hero`（#heroTitle "AKA.CRISTI"）→ `marquee` 跑马灯 → `manifesto` → `stats`（计数器 34 / 12 / 22 / 4 / 7）→ `skills`（#skillGrid 技能墙）→ `system` → `flow`（#flowProg 进度）→ `reality` → `install`（#copyBtn 一键复制、#termOut 终端）→ `track` 横向滚动

中文大标题示例：「一個協作系統」「把一句 brief」「34 個原生 Skills」「理解 · 調度 · 恢復」「一行命令」「不把願景寫成已實現。」

## 动效拆解（9 个，全部有实测参数）

1. **Hero 逐字上升**：`heroChars` yPercent 0，1.3s，`expo.out`，stagger 逐字
2. **滚动揭示** `[data-in]`：y:0、opacity:1，1s，`power3.out`，ScrollTrigger 触发
3. **跑马灯**：xPercent -50，40s linear 无限循环，速度跟随滚动 velocity（`timeScale` 联动）
4. **横向滚动轨道**：`track` x 位移 scrub，跟随滚动进度
5. **数字计数器**：1.8s，`power3.out`，ScrollTrigger 触发
6. **终端打字机**：命令逐字打出，2.6s（`#termOut`）
7. **磁吸悬停**：跟随鼠标 x/y，`elastic.out(1,.5)` 回弹
8. **3D 倾斜卡片**：rotateX / rotateY 跟随鼠标，松开 `elastic.out` 回正
9. **Three.js Hero 画布**（#gl）：`IcosahedronGeometry` + `MeshBasicMaterial` + `AdditiveBlending`，`BufferGeometry` 粒子，`CanvasTexture`，`Clock` 驱动

## 为什么看起来炫

- 深色底 + 三色霓虹强调，巨字排版，信息密度高（不极简）
- Lenis 惯性滚动 + 速度联动的跑马灯，滚动手感顺滑
- 3D 倾斜卡片 + WebGL Hero，鼠标有回应
- 终端打字机 + 一键复制，程序员味道对味
- 全部 35.9KB 单文件，无构建，打开快

## 与动效库的对照

- 已有对应：跑马灯（`marquee` 06）、分裂文字揭示（`split-text-reveal` 13）、打字机（`typewriter` 15）、横向滚动画廊（`horizontal-gallery` 04）
- 本站新增、库里没有的：速度联动跑马灯、磁吸 elastic 悬停、3D 倾斜卡片、Three.js 二十面体粒子 Hero、带进度条的 flow 流程
- 下一步：有空时把这 5 个做成 demo，加进动效库 CATALOG.md 做 37–41 号

## 复用提醒

- 做新站直接抄这套组合：Lenis + GSAP + ScrollTrigger + 三色霓虹 + 巨字 + 终端
- CDN 版本锁死：GSAP 3.12.5、Lenis 1.1.13、Three.js r128，别用 latest
