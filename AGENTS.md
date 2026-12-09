# 记忆摘要

## Overview

流、研究引擎和品牌网站。你希望把创意方向与重大决策掌握在自己手中，同时让执行尽量自动化，并以可验证的结果、测试和证据为准。

## 协作与执行方式

与重大决定，CHEF 负责选择工具、调度 Codex 或其他 Agent、复核结果、修复问题并记录经验。你偏好直接执行、自动化优先和“完成为主”，除权限、风险、付费、不可逆操作或登录授权等阻塞外，希望减少反复确认。不要在未验证时宣称已完成；涉及 MUSE 的工作要按 AGENTS 规则复核。你希望规则采用增量追加方式，保留既有 AGENTS.md 内容，并整理到 GitHub Markdown、Codex 全局 AGENTS.md 和共享训练规则中；同步偏好是启动 Codex Desktop App 时自动同步并在本地自动修复，而非只报告状态。

## AKA.CRISTI Agent OS

你的 AKA.CRISTI Agent Collaboration OS / Skills 产品包含 CHEF Control Center、Research、Coding、QA、Automation 角色、SQLite Task Engine、Agent Registry 与 Handoff schema，以及在同一成功重复两次、重复错误修复或复杂多 Agent 任务后触发的 Skill Evolution Engine。你希望技能采用类似 addy-osmani/agent-skills 的结构，以 SKILL.md 为核心，可配 references、scripts 和 assets，并能自动激活，而不是要求手动输入 `/spec-driven-development`。共享规则仓库想名为 `aka-cristi-agent-rules`；此前设想给朋友安装时默认使用 `my-agent-workspace`，同步方式为手动。

## Skills 仓库与安装

你正在维护 `https://github.com/2ndforcecrew/aka-cristi-skills`，并要求后续变更以最新 main 为基础，避免与已合并的 PR #83 冲突。近期上下文记录了四角色 Research→Coding→QA→Automation 在 VM FODEX 中完成验证：预检工具 338 行、16 个单测、全量 543 项通过；QA 变异探针曾显示 5/16 失败后已恢复，Automation 本地 dry-run 通过，受控失败后重跑成功。PR #96 当时为 Draft、OPEN、MERGEABLE，分支 `feat/four-role-e2e-pilot-20261201-part1`，提交 `7643684`；真实授权验收仍受 Codex 登录授权限制。你的 Windows 安装目标是 `C:\Users\RICHRICHEVERYDAY\aka-cristi-skills`，而不是旧的 D 盘路径。近期 quick installer 的结果为 `FILES_VERIFIED`、`applied: true`，规则、四个角色和已列出的技能均为 PASS，但 `agent_activation: NOT_RUN`；你希望一键安装不仅验证本地文件，也能证明 Codex 实际读取规则并运行 Agent，并检查 `DO_NOT_INSTALL` 标签。你经常需要可直接复制的 Windows PowerShell 步骤；代码块不要带 `PS ...>` 提示符，也不要依赖旧版 PowerShell 不支持的 `&&`。

## 品牌与视觉设计

你的正式品牌名称是 AKA.CRISTI，不采用 AKTION 或 JiaJia 标签；A 字母标志的笔画结构要保留，标准版本希望有黑白配色且不加齿轮。作品集网址为 `https://2ndforcecrew.github.io/aka-cristi-portfolio/index.html`。你偏好克制、有编辑质感的设计：Less Is More、通常不超过三种颜色、浅色时使用 Apple 式白与高级灰，深色界面搭配浅色字幕；避免通用 AI 模板、过度装饰和过多文字。你认可 Swiss Typography × Industrial Editorial × Technical Data Visualization 的方向，可用网格、条码、准星和大数字，但强调参考而非照搬；也考虑过绿色变体和 Awwwards 风格动效。你希望有可自动触发、保护私人素材的 AKA.CRISTI Visual Design Skill，曾规划约 72 份风格文档，并希望能把图片转成独立风格或案例 Markdown。官方站点方向是高端动画与 3D，技术构想包括 Rust 全栈与管理后台，以及 GSAP/ScrollTrigger、Lenis、Three.js/R3F、Motion、Lottie、React、TypeScript、Tailwind、Vite 和 Playwright；Cloudflare Pages 与 `akacristi.dpdns.org` 也曾列入部署构想。

## 行业研究与 AI 学习

你规划了“全球行业深度解剖 AI 研究引擎”，希望每天 09:00 开始研究一个行业，并覆盖 20 个研究模块。行业范围包括食品加工、医疗器械、物流与仓储、工业自动化与机器人、能源与电力服务、企业软件与 AI 系统集成、宠物经济、跨境电商供应链、商业清洁与设施服务、二手与循环经济、银发经济。对应页面为 `https://aka-cristi-global-industry-intelligence-akacristis-projects.vercel.app/`；你要求在 2K 屏幕上增大字号，并希望页面便于从侧边栏访问和置顶。你也希望循序渐进地学习 AI、掌握 Agent-Skills 标准并用 Notion 记录；商业方向包括企业知识库与钉钉、企业微信、ERP 的集成。

## 网站与产品方向

你希望把 AKA.CRISTI 作品集升级成更完整的品牌体验，包括调整四组轮播、导航和视频叠层，并让首屏视频右侧不出现标题。你还设想名为“AKA.CRISTI 项目管理”的仪表板，使用“已完成、进行中、待验证、阻塞”状态，并关联链接、证据、截图和日志。开发流程上，你倾向自动完成、自动测试和自动验收；涉及仓库变更时，重视基于最新 main、保持现有内容并提供可核实的测试与交付证据。

## 技术环境与工具

`C:\Users\RICHRICHEVERYDAY\aka-cristi-skills`；较早的环境记录包括 `D:\AI\aka-cristi-skills-v02`、Python 3.13.11 和 Codex CLI 0.169.0。你曾从 PowerShell 7.7.0 继续处理命令兼容问题，并希望命令按实际终端版本编写。你也使用 MUSE 与 WORKBUDDY 作为工作流中的名称；Mac 环境的登录授权曾是开展真实 Codex 验收的前置条件。

## 深入探索

- Trace how your CHEF role split connects to the Agent Collaboration OS and skill-evolution rules.
- Compare your AKA.CRISTI visual principles with the official-site and Visual Design Skill plans.
- Map your industry research schedule to its sector list and AI learning goals.
