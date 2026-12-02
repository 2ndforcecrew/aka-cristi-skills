# 115 项历史条目处置清单（HISTORICAL_DATA_REVIEWED）

> **关闭与否由 cristi 拍板，本文件只是处置清单。**
>
> 本文件不关闭任何条目、不认证任何底层风险、不代表独立复核签字。
> 是否接受此处置、是否关闭 Issue #31，由 cristi 单独决定。

## 来源与口径

- **来源**：仓库根 `security-findings.json`（原审查 2026-11-15 自带文件，基线 `d3590a3`，Issue #31），115 项 `initial_judgment == HISTORICAL_DATA_REVIEW_REQUIRED`，逐项转录，未改结论。
- **本文件生成**：脚本从 `security-findings.json` 逐项转录（finding、处置结论、证据指向），内容只转格式；`security-findings.json` 本身未改动。
- **生成时点**：2026-12-02 07:52 UTC；分支 `release/chef-integration-candidate`，HEAD `6d589ae6452ea79c36fdff2d6c467193ce50c446`；`security-findings.json` blob `b671b46d281fce37db5bc7f08f4b1070a1539525`。
- **处置结论口径**：`HISTORICAL_DATA_REVIEWED` = 已复核为历史数据——被扫的是已提交的历史扫描／复核 JSON 文本（`docs/evidence/*.json`），非运行时代码；**其底层历史风险不重新认证**（各条 `residual_risk` 原文："Historical underlying finding is not re-certified here."）。本清单不是"底层风险已排除"的证明。
- **非独立性保留**：115 项的处置出自原审查自带文件（reviewer 均为 `codex-root`），非独立复核。独立侧（2026-11-24 triage-ledger）对新扫描的 337 项中另定出历史数据 165 项，见 `triage-ledger-20261124.md` §1／§3与 `wp-a-historical-165.md`——那是另一份扫描的另一组计数，不得与本清单的 115 项混用。
- **本清单不含**：原始外部 67／24 报告（UNAVAILABLE，见 C-06）；44 项 NEEDS_REVIEW 的独立机器可读台账另见 `triage-ledger-20261124.json`（与 triage-ledger 同目录，工作区）。

## 计数

- 总计：**115 项**，处置全部为 `HISTORICAL_DATA_REVIEWED`（115／115）。
- 按规则：`AS3` 106、`E1` 3、`EA2` 5、`PE3` 1
- 按严重度：`HIGH` 1、`MEDIUM` 114
- 按位置文件：`docs/evidence/skillspector-baseline-report.json` 72、`docs/evidence/skillspector-baseline-triage.json` 43

## 索引表

| # | 规则 | 严重度 | 位置 | 处置 |
| --- | --- | --- | --- | --- |
| 28 | PE3 | HIGH | `docs/evidence/skillspector-baseline-triage.json:184` | HISTORICAL_DATA_REVIEWED |
| 54 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:165` | HISTORICAL_DATA_REVIEWED |
| 55 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:472` | HISTORICAL_DATA_REVIEWED |
| 56 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:604` | HISTORICAL_DATA_REVIEWED |
| 57 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:736` | HISTORICAL_DATA_REVIEWED |
| 58 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:766` | HISTORICAL_DATA_REVIEWED |
| 59 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:769` | HISTORICAL_DATA_REVIEWED |
| 60 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:799` | HISTORICAL_DATA_REVIEWED |
| 61 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:802` | HISTORICAL_DATA_REVIEWED |
| 62 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:832` | HISTORICAL_DATA_REVIEWED |
| 63 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:835` | HISTORICAL_DATA_REVIEWED |
| 64 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:63` | HISTORICAL_DATA_REVIEWED |
| 65 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:171` | HISTORICAL_DATA_REVIEWED |
| 66 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:172` | HISTORICAL_DATA_REVIEWED |
| 67 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:183` | HISTORICAL_DATA_REVIEWED |
| 68 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:184` | HISTORICAL_DATA_REVIEWED |
| 69 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:195` | HISTORICAL_DATA_REVIEWED |
| 83 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:195` | HISTORICAL_DATA_REVIEWED |
| 84 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:370` | HISTORICAL_DATA_REVIEWED |
| 85 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:373` | HISTORICAL_DATA_REVIEWED |
| 86 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:403` | HISTORICAL_DATA_REVIEWED |
| 87 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:406` | HISTORICAL_DATA_REVIEWED |
| 88 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:436` | HISTORICAL_DATA_REVIEWED |
| 89 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:439` | HISTORICAL_DATA_REVIEWED |
| 90 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:469` | HISTORICAL_DATA_REVIEWED |
| 91 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:472` | HISTORICAL_DATA_REVIEWED |
| 92 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:505` | HISTORICAL_DATA_REVIEWED |
| 93 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:604` | HISTORICAL_DATA_REVIEWED |
| 94 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:637` | HISTORICAL_DATA_REVIEWED |
| 95 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:736` | HISTORICAL_DATA_REVIEWED |
| 96 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:835` | HISTORICAL_DATA_REVIEWED |
| 97 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:27` | HISTORICAL_DATA_REVIEWED |
| 98 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:28` | HISTORICAL_DATA_REVIEWED |
| 99 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:39` | HISTORICAL_DATA_REVIEWED |
| 100 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:40` | HISTORICAL_DATA_REVIEWED |
| 101 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:51` | HISTORICAL_DATA_REVIEWED |
| 102 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:52` | HISTORICAL_DATA_REVIEWED |
| 103 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:63` | HISTORICAL_DATA_REVIEWED |
| 104 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:75` | HISTORICAL_DATA_REVIEWED |
| 105 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:111` | HISTORICAL_DATA_REVIEWED |
| 106 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:195` | HISTORICAL_DATA_REVIEWED |
| 121 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:175` | HISTORICAL_DATA_REVIEWED |
| 122 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:373` | HISTORICAL_DATA_REVIEWED |
| 123 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:472` | HISTORICAL_DATA_REVIEWED |
| 124 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:502` | HISTORICAL_DATA_REVIEWED |
| 125 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:505` | HISTORICAL_DATA_REVIEWED |
| 126 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:535` | HISTORICAL_DATA_REVIEWED |
| 127 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:538` | HISTORICAL_DATA_REVIEWED |
| 128 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:568` | HISTORICAL_DATA_REVIEWED |
| 129 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:571` | HISTORICAL_DATA_REVIEWED |
| 130 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:601` | HISTORICAL_DATA_REVIEWED |
| 131 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:604` | HISTORICAL_DATA_REVIEWED |
| 132 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:637` | HISTORICAL_DATA_REVIEWED |
| 133 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:736` | HISTORICAL_DATA_REVIEWED |
| 134 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:835` | HISTORICAL_DATA_REVIEWED |
| 135 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:27` | HISTORICAL_DATA_REVIEWED |
| 136 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:63` | HISTORICAL_DATA_REVIEWED |
| 137 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:75` | HISTORICAL_DATA_REVIEWED |
| 138 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:76` | HISTORICAL_DATA_REVIEWED |
| 139 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:87` | HISTORICAL_DATA_REVIEWED |
| 140 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:88` | HISTORICAL_DATA_REVIEWED |
| 141 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:99` | HISTORICAL_DATA_REVIEWED |
| 142 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:100` | HISTORICAL_DATA_REVIEWED |
| 143 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:111` | HISTORICAL_DATA_REVIEWED |
| 144 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:123` | HISTORICAL_DATA_REVIEWED |
| 145 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:159` | HISTORICAL_DATA_REVIEWED |
| 146 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:195` | HISTORICAL_DATA_REVIEWED |
| 160 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:185` | HISTORICAL_DATA_REVIEWED |
| 161 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:373` | HISTORICAL_DATA_REVIEWED |
| 162 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:472` | HISTORICAL_DATA_REVIEWED |
| 163 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:505` | HISTORICAL_DATA_REVIEWED |
| 164 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:604` | HISTORICAL_DATA_REVIEWED |
| 165 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:634` | HISTORICAL_DATA_REVIEWED |
| 166 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:637` | HISTORICAL_DATA_REVIEWED |
| 167 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:667` | HISTORICAL_DATA_REVIEWED |
| 168 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:670` | HISTORICAL_DATA_REVIEWED |
| 169 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:700` | HISTORICAL_DATA_REVIEWED |
| 170 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:703` | HISTORICAL_DATA_REVIEWED |
| 171 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:733` | HISTORICAL_DATA_REVIEWED |
| 172 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:736` | HISTORICAL_DATA_REVIEWED |
| 173 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:835` | HISTORICAL_DATA_REVIEWED |
| 174 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:27` | HISTORICAL_DATA_REVIEWED |
| 175 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:63` | HISTORICAL_DATA_REVIEWED |
| 176 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:75` | HISTORICAL_DATA_REVIEWED |
| 177 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:111` | HISTORICAL_DATA_REVIEWED |
| 178 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:123` | HISTORICAL_DATA_REVIEWED |
| 179 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:124` | HISTORICAL_DATA_REVIEWED |
| 180 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:135` | HISTORICAL_DATA_REVIEWED |
| 181 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:136` | HISTORICAL_DATA_REVIEWED |
| 182 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:147` | HISTORICAL_DATA_REVIEWED |
| 183 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:148` | HISTORICAL_DATA_REVIEWED |
| 184 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:159` | HISTORICAL_DATA_REVIEWED |
| 190 | EA2 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:865` | HISTORICAL_DATA_REVIEWED |
| 191 | EA2 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:868` | HISTORICAL_DATA_REVIEWED |
| 192 | EA2 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:207` | HISTORICAL_DATA_REVIEWED |
| 193 | EA2 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:208` | HISTORICAL_DATA_REVIEWED |
| 195 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:372` | HISTORICAL_DATA_REVIEWED |
| 196 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:405` | HISTORICAL_DATA_REVIEWED |
| 197 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:438` | HISTORICAL_DATA_REVIEWED |
| 198 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:471` | HISTORICAL_DATA_REVIEWED |
| 199 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:504` | HISTORICAL_DATA_REVIEWED |
| 200 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:537` | HISTORICAL_DATA_REVIEWED |
| 201 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:570` | HISTORICAL_DATA_REVIEWED |
| 202 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:603` | HISTORICAL_DATA_REVIEWED |
| 203 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:636` | HISTORICAL_DATA_REVIEWED |
| 204 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:669` | HISTORICAL_DATA_REVIEWED |
| 205 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:702` | HISTORICAL_DATA_REVIEWED |
| 206 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:735` | HISTORICAL_DATA_REVIEWED |
| 207 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:768` | HISTORICAL_DATA_REVIEWED |
| 208 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:801` | HISTORICAL_DATA_REVIEWED |
| 209 | AS3 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:834` | HISTORICAL_DATA_REVIEWED |
| 210 | EA2 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:867` | HISTORICAL_DATA_REVIEWED |
| 225 | E1 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:898` | HISTORICAL_DATA_REVIEWED |
| 226 | E1 | MEDIUM | `docs/evidence/skillspector-baseline-report.json:901` | HISTORICAL_DATA_REVIEWED |
| 227 | E1 | MEDIUM | `docs/evidence/skillspector-baseline-triage.json:219` | HISTORICAL_DATA_REVIEWED |

## 逐项处置

### #28 — PE3 `docs/evidence/skillspector-baseline-triage.json:184`

- **finding**：`finding-d5c5251b69af44cc982c49bd1340ce2b`；类别 Privilege Escalation；严重度 HIGH；置信度 0.7；位置 `docs/evidence/skillspector-baseline-triage.json:184`（列 248）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact PE3 match at docs/evidence/skillspector-baseline-triage.json:184 is serialized scanner/triage evidence field explanation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:184
  - JSON pointer /findings/13/explanation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/13/explanation`
  - match fingerprint `5a5f690cd0cc00684377bf2c4dfcc88bedb40b11830da87bb4757e1773dffc8e`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `9e499a79576e5f5793e21d96f2d6f7e9a2172ae1667034db4edf2407593c8d8f`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #54 — AS3 `docs/evidence/skillspector-baseline-report.json:165`

- **finding**：`finding-7b89e40bd0fa4c75be278b679a70338c`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:165`（列 15）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:165 is serialized scanner/triage evidence field path; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:165
  - JSON pointer /components/15/path
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/components/15/path`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `f536e1caf079deaa7ceadba23cc20d2240974a22409670bf44bedf2bd743536a`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #55 — AS3 `docs/evidence/skillspector-baseline-report.json:472`

- **finding**：`finding-c1381740b88f4b0681ad2441e4132604`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:472`（列 169）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:472 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:472
  - JSON pointer /issues/3/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/3/code_snippet`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `632b8f83ac8aea2f2bad1e983053cebce1a7ae09abe2de5a21d23044263abca2`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #56 — AS3 `docs/evidence/skillspector-baseline-report.json:604`

- **finding**：`finding-1eaad97b9be941abb41d4125747b2c67`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:604`（列 106）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:604 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:604
  - JSON pointer /issues/7/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/7/code_snippet`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `40d1f0f745836082a9fdd559a636ff21151c4bda064aaf9af1443a0822c1096e`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #57 — AS3 `docs/evidence/skillspector-baseline-report.json:736`

- **finding**：`finding-53b819a22bd3415ea661405b84fd041f`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:736`（列 29）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:736 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:736
  - JSON pointer /issues/11/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/11/code_snippet`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `519166743d73371f31d0f5321f43a5f0f83172f85f95cb12096406454060a5a5`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #58 — AS3 `docs/evidence/skillspector-baseline-report.json:766`

- **finding**：`finding-6ea48450651a47b1b22216294f2f611d`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:766`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:766 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:766
  - JSON pointer /issues/12/finding
  - JSON pointer /issues/13/finding
  - JSON pointer /issues/14/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/12/finding`
  - JSON pointer `/issues/13/finding`
  - JSON pointer `/issues/14/finding`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `0548896f90ccc2f55d682b31f9d6502e9ef2eb96528dee0e533aeb36cc59b4e5`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #59 — AS3 `docs/evidence/skillspector-baseline-report.json:769`

- **finding**：`finding-a0fe61b7cf6a436ca7ce67b394c5ff1e`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:769`（列 139）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:769 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:769
  - JSON pointer /issues/12/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/12/code_snippet`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `63dd21dc96f5268a065ffeafeb1215dc5a3e31b81672365ca277025b111ce367`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #60 — AS3 `docs/evidence/skillspector-baseline-report.json:799`

- **finding**：`finding-06d4d5f32c8d4dd28d5e830a528bd721`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:799`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:799 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:799
  - JSON pointer /issues/12/finding
  - JSON pointer /issues/13/finding
  - JSON pointer /issues/14/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/12/finding`
  - JSON pointer `/issues/13/finding`
  - JSON pointer `/issues/14/finding`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `0548896f90ccc2f55d682b31f9d6502e9ef2eb96528dee0e533aeb36cc59b4e5`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #61 — AS3 `docs/evidence/skillspector-baseline-report.json:802`

- **finding**：`finding-a7732556909c422280488116f8ceadeb`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:802`（列 263）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:802 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:802
  - JSON pointer /issues/13/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/13/code_snippet`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `da787d969f17576660864e090b878b552c89099f00f9e68fa8ecc31f6eae46f4`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #62 — AS3 `docs/evidence/skillspector-baseline-report.json:832`

- **finding**：`finding-e7f34b9838f845a081eb3831db3a5ffd`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:832`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:832 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:832
  - JSON pointer /issues/12/finding
  - JSON pointer /issues/13/finding
  - JSON pointer /issues/14/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/12/finding`
  - JSON pointer `/issues/13/finding`
  - JSON pointer `/issues/14/finding`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `0548896f90ccc2f55d682b31f9d6502e9ef2eb96528dee0e533aeb36cc59b4e5`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #63 — AS3 `docs/evidence/skillspector-baseline-report.json:835`

- **finding**：`finding-7d2cf0c850b543eab2d0e7bc9ed13348`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:835`（列 234）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:835 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:835
  - JSON pointer /issues/14/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/14/code_snippet`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `72bd37dd0356128ceabf355b2a7e55d52969b9bfc1c4ba4c811be9c33b8e4423`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #64 — AS3 `docs/evidence/skillspector-baseline-triage.json:63`

- **finding**：`finding-484d4606f1d44c8fa7fd60ba43fa627f`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:63`（列 36）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:63 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:63
  - JSON pointer /findings/3/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/3/source_evidence`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `fe82ed93154b6199664b5bc7b36102813367938a5fe04d81b9eeef645c286dc7`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #65 — AS3 `docs/evidence/skillspector-baseline-triage.json:171`

- **finding**：`finding-17d5d32c47c2459597e413baa60e1398`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:171`（列 68）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:171 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:171
  - JSON pointer /findings/12/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/12/source_evidence`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `bbe5bd732b1daf57eed5c28fd0c09b951124ea030354064ba19d235fabe3e4ad`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #66 — AS3 `docs/evidence/skillspector-baseline-triage.json:172`

- **finding**：`finding-14192f90eb5d4290a54b06922df58825`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:172`（列 123）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:172 is serialized scanner/triage evidence field explanation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:172
  - JSON pointer /findings/12/explanation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/12/explanation`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `5cf922e7542729b76af18af3e7c265a917dc1b0f191cc773c21af2f209c4ec2f`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #67 — AS3 `docs/evidence/skillspector-baseline-triage.json:183`

- **finding**：`finding-d059ebd7128848ea98ac52862c4c80ba`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:183`（列 195）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:183 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:183
  - JSON pointer /findings/13/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/13/source_evidence`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `bbd3fb96aa783198cde1d82e68af4b09faab432d24def2b2076b6c8d1c2f8a0e`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #68 — AS3 `docs/evidence/skillspector-baseline-triage.json:184`

- **finding**：`finding-ce8616c6d6074b02b1bc279b18de0ac8`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:184`（列 146）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:184 is serialized scanner/triage evidence field explanation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:184
  - JSON pointer /findings/13/explanation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/13/explanation`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `9e499a79576e5f5793e21d96f2d6f7e9a2172ae1667034db4edf2407593c8d8f`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #69 — AS3 `docs/evidence/skillspector-baseline-triage.json:195`

- **finding**：`finding-c47dc0533bfc4c70a26fb3886f4043ff`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:195`（列 117）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:195 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:195
  - JSON pointer /findings/14/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/14/source_evidence`
  - match fingerprint `81a41904dadfe1612ad6c78189aefcfb7f87ced24f13d68dd6cb05c0029d8845`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `e021a67e61c1e732b10171e961d61decf65228ecf3c895f820a50821f09526a2`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #83 — AS3 `docs/evidence/skillspector-baseline-report.json:195`

- **finding**：`finding-8d4b609c0da44a4e90f4a72a5067d88b`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:195`（列 15）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:195 is serialized scanner/triage evidence field path; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:195
  - JSON pointer /components/18/path
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/components/18/path`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `4117a1fb074f72f25db0d8a93a6ea3d148fec180d504646ea1296422debc7e15`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #84 — AS3 `docs/evidence/skillspector-baseline-report.json:370`

- **finding**：`finding-9791dee856624912943c25315d3d4e26`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:370`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:370 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:370
  - JSON pointer /issues/0/finding
  - JSON pointer /issues/1/finding
  - JSON pointer /issues/2/finding
  - JSON pointer /issues/3/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/finding`
  - JSON pointer `/issues/1/finding`
  - JSON pointer `/issues/2/finding`
  - JSON pointer `/issues/3/finding`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8217393bc97ecf21a39c18e0296b7d9fb46808c686483b8f5f38af6fc09b3482`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #85 — AS3 `docs/evidence/skillspector-baseline-report.json:373`

- **finding**：`finding-dc8068a75f8543debec5f99556a6a3b8`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:373`（列 86）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:373 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:373
  - JSON pointer /issues/0/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/code_snippet`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `f433f1d3754bad208cbcd1f865e17363789a77cb33db08a942dee91a29e3c08f`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #86 — AS3 `docs/evidence/skillspector-baseline-report.json:403`

- **finding**：`finding-d401e098ecbd4c3daae36b5518ec6d36`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:403`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:403 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:403
  - JSON pointer /issues/0/finding
  - JSON pointer /issues/1/finding
  - JSON pointer /issues/2/finding
  - JSON pointer /issues/3/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/finding`
  - JSON pointer `/issues/1/finding`
  - JSON pointer `/issues/2/finding`
  - JSON pointer `/issues/3/finding`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8217393bc97ecf21a39c18e0296b7d9fb46808c686483b8f5f38af6fc09b3482`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #87 — AS3 `docs/evidence/skillspector-baseline-report.json:406`

- **finding**：`finding-15c707b4eb4045e8b5281f639908c535`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:406`（列 166）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:406 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:406
  - JSON pointer /issues/1/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/1/code_snippet`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `31376f50d852bfe5c6cbc5ac79f54c15b00e51e6df322cd5225985746608c126`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #88 — AS3 `docs/evidence/skillspector-baseline-report.json:436`

- **finding**：`finding-1beb6a0dd6af49e696cd7dd63834ff2a`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:436`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:436 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:436
  - JSON pointer /issues/0/finding
  - JSON pointer /issues/1/finding
  - JSON pointer /issues/2/finding
  - JSON pointer /issues/3/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/finding`
  - JSON pointer `/issues/1/finding`
  - JSON pointer `/issues/2/finding`
  - JSON pointer `/issues/3/finding`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8217393bc97ecf21a39c18e0296b7d9fb46808c686483b8f5f38af6fc09b3482`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #89 — AS3 `docs/evidence/skillspector-baseline-report.json:439`

- **finding**：`finding-51abdba5ee0a4977b931aefd6bd5ce6d`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:439`（列 225）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:439 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:439
  - JSON pointer /issues/2/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/2/code_snippet`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `ae50ab6326a5023be7534c2a2b5f1ac5346580ab89eb33407c62863c5ce4570c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #90 — AS3 `docs/evidence/skillspector-baseline-report.json:469`

- **finding**：`finding-80228a11058f415a873f28cb42f112c0`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:469`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:469 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:469
  - JSON pointer /issues/0/finding
  - JSON pointer /issues/1/finding
  - JSON pointer /issues/2/finding
  - JSON pointer /issues/3/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/finding`
  - JSON pointer `/issues/1/finding`
  - JSON pointer `/issues/2/finding`
  - JSON pointer `/issues/3/finding`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8217393bc97ecf21a39c18e0296b7d9fb46808c686483b8f5f38af6fc09b3482`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #91 — AS3 `docs/evidence/skillspector-baseline-report.json:472`

- **finding**：`finding-8f8f1eaec54a45b4b79d22022afeb78d`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:472`（列 213）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:472 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:472
  - JSON pointer /issues/3/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/3/code_snippet`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `632b8f83ac8aea2f2bad1e983053cebce1a7ae09abe2de5a21d23044263abca2`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #92 — AS3 `docs/evidence/skillspector-baseline-report.json:505`

- **finding**：`finding-32352feba68b4a5aa83c10621b25428b`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:505`（列 84）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:505 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:505
  - JSON pointer /issues/4/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/4/code_snippet`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `f99888ee6c641f066a5cfe93bc3c34209b40884a10152461be6857c7c4ed55a3`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #93 — AS3 `docs/evidence/skillspector-baseline-report.json:604`

- **finding**：`finding-74414377e8544c5aba848e9e9c34e443`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:604`（列 150）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:604 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:604
  - JSON pointer /issues/7/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/7/code_snippet`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `40d1f0f745836082a9fdd559a636ff21151c4bda064aaf9af1443a0822c1096e`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #94 — AS3 `docs/evidence/skillspector-baseline-report.json:637`

- **finding**：`finding-1adf93a312a84783b21ed2e78a6226e1`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:637`（列 63）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:637 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:637
  - JSON pointer /issues/8/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/8/code_snippet`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `ca1f87306c37b889c548f9170f2636f08c3e7042be8950c2519cbd6625a19047`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #95 — AS3 `docs/evidence/skillspector-baseline-report.json:736`

- **finding**：`finding-f506802c0e4e4817b4cd855823847ae7`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:736`（列 73）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:736 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:736
  - JSON pointer /issues/11/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/11/code_snippet`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `519166743d73371f31d0f5321f43a5f0f83172f85f95cb12096406454060a5a5`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #96 — AS3 `docs/evidence/skillspector-baseline-report.json:835`

- **finding**：`finding-2056f679ce6d481d9c472865f4e5523c`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:835`（列 278）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:835 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:835
  - JSON pointer /issues/14/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/14/code_snippet`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `72bd37dd0356128ceabf355b2a7e55d52969b9bfc1c4ba4c811be9c33b8e4423`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #97 — AS3 `docs/evidence/skillspector-baseline-triage.json:27`

- **finding**：`finding-1a4a83d9a1014e6a9d611db823dbbcd5`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:27`（列 74）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:27 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:27
  - JSON pointer /findings/0/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/0/source_evidence`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `60d18b9cc356ab759f2e94c94792afd1d2fb063c27f17300ce79d47affbc0677`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #98 — AS3 `docs/evidence/skillspector-baseline-triage.json:28`

- **finding**：`finding-564b1d526a92495bb08a327e3a8adf75`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:28`（列 117）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:28 is serialized scanner/triage evidence field explanation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:28
  - JSON pointer /findings/0/explanation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/0/explanation`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `f2bd500f687202fd3c041d69f90934dfc52ed1d48589f5a8509e1eedfdf87e69`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #99 — AS3 `docs/evidence/skillspector-baseline-triage.json:39`

- **finding**：`finding-cb6e5f0c93344b3d8abc024ca0dce94d`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:39`（列 71）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:39 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:39
  - JSON pointer /findings/1/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/1/source_evidence`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `7af3f7a3f47afebd9fbe267db77154b9ee1cddbfc6f93594792752ad237b6359`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #100 — AS3 `docs/evidence/skillspector-baseline-triage.json:40`

- **finding**：`finding-2897b3ee238d4c28be0b91a324b9e225`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:40`（列 123）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:40 is serialized scanner/triage evidence field explanation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:40
  - JSON pointer /findings/1/explanation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/1/explanation`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `bec32b6acf14616445f0a0317e170f70a3d12502ed948d0d8309a4b4e8d4b5b4`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #101 — AS3 `docs/evidence/skillspector-baseline-triage.json:51`

- **finding**：`finding-bb0b28b09354412997a24a4339638c1b`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:51`（列 89）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:51 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:51
  - JSON pointer /findings/2/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/2/source_evidence`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `54b830b55c0db23aed7b36ca316615c3e8ec7779fb1fded352a63c137a2d8707`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #102 — AS3 `docs/evidence/skillspector-baseline-triage.json:52`

- **finding**：`finding-de864577bdfb4ec09cd08f75f5dc86cf`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:52`（列 128）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:52 is serialized scanner/triage evidence field explanation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:52
  - JSON pointer /findings/2/explanation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/2/explanation`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `b28926b782c03c98ccd78d49272318b6680af2df658a94cc190a3b47eb0378b0`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #103 — AS3 `docs/evidence/skillspector-baseline-triage.json:63`

- **finding**：`finding-f56dc54753c04e17a3f0879a3d914f54`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:63`（列 84）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:63 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:63
  - JSON pointer /findings/3/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/3/source_evidence`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `fe82ed93154b6199664b5bc7b36102813367938a5fe04d81b9eeef645c286dc7`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #104 — AS3 `docs/evidence/skillspector-baseline-triage.json:75`

- **finding**：`finding-048ac17b905c49beab9dea379679c31b`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:75`（列 55）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:75 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:75
  - JSON pointer /findings/4/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/4/source_evidence`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `2c9ffa45e27b406b247eb0aa508c3159cad704de585a7127d1fca5c0b1897dde`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #105 — AS3 `docs/evidence/skillspector-baseline-triage.json:111`

- **finding**：`finding-5ff56f41f90345dc8260fa31654d09bf`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:111`（列 36）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:111 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:111
  - JSON pointer /findings/7/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/7/source_evidence`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `b830690d3af92c03b27ce6664af77a3cf4b6c9958e95dfb1797c6c6414185758`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #106 — AS3 `docs/evidence/skillspector-baseline-triage.json:195`

- **finding**：`finding-378abeb348af4439b4330378ac52d8f9`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:195`（列 165）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:195 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:195
  - JSON pointer /findings/14/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/14/source_evidence`
  - match fingerprint `9ca7da0d301cfb9af8dc8375f8f15132ec33de68efe06ae8454c03b1316ce20d`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `e021a67e61c1e732b10171e961d61decf65228ecf3c895f820a50821f09526a2`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #121 — AS3 `docs/evidence/skillspector-baseline-report.json:175`

- **finding**：`finding-3bea51e8dd12412bb715fe299b3e726c`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:175`（列 15）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:175 is serialized scanner/triage evidence field path; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:175
  - JSON pointer /components/16/path
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/components/16/path`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `c07cd62cdc7bccc51bebddff8de4687dcd9ff0133f599fadd7beafb156badd9f`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #122 — AS3 `docs/evidence/skillspector-baseline-report.json:373`

- **finding**：`finding-d0d51b39541741d884f4a731d49d62fe`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:373`（列 242）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:373 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:373
  - JSON pointer /issues/0/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/code_snippet`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `f433f1d3754bad208cbcd1f865e17363789a77cb33db08a942dee91a29e3c08f`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #123 — AS3 `docs/evidence/skillspector-baseline-report.json:472`

- **finding**：`finding-91fe2f08c08344789cbca85f75cee1b6`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:472`（列 260）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:472 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:472
  - JSON pointer /issues/3/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/3/code_snippet`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `632b8f83ac8aea2f2bad1e983053cebce1a7ae09abe2de5a21d23044263abca2`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #124 — AS3 `docs/evidence/skillspector-baseline-report.json:502`

- **finding**：`finding-50b2847f6634449e848508e73adc49f2`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:502`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:502 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:502
  - JSON pointer /issues/4/finding
  - JSON pointer /issues/5/finding
  - JSON pointer /issues/6/finding
  - JSON pointer /issues/7/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/4/finding`
  - JSON pointer `/issues/5/finding`
  - JSON pointer `/issues/6/finding`
  - JSON pointer `/issues/7/finding`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `cee01312f284b97d6799c7b5e35b189cefa2ff02013b7325edae4d731c454fb1`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #125 — AS3 `docs/evidence/skillspector-baseline-report.json:505`

- **finding**：`finding-e967e6a814554778b266ad7499fac893`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:505`（列 240）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:505 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:505
  - JSON pointer /issues/4/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/4/code_snippet`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `f99888ee6c641f066a5cfe93bc3c34209b40884a10152461be6857c7c4ed55a3`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #126 — AS3 `docs/evidence/skillspector-baseline-report.json:535`

- **finding**：`finding-05ff1ab14e874fce85be7662be10a70a`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:535`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:535 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:535
  - JSON pointer /issues/4/finding
  - JSON pointer /issues/5/finding
  - JSON pointer /issues/6/finding
  - JSON pointer /issues/7/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/4/finding`
  - JSON pointer `/issues/5/finding`
  - JSON pointer `/issues/6/finding`
  - JSON pointer `/issues/7/finding`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `cee01312f284b97d6799c7b5e35b189cefa2ff02013b7325edae4d731c454fb1`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #127 — AS3 `docs/evidence/skillspector-baseline-report.json:538`

- **finding**：`finding-951e887c17104385a4c2b7a9a624385c`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:538`（列 158）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:538 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:538
  - JSON pointer /issues/5/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/5/code_snippet`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `82bc2d94c4b0f32ba330de59391feeb8c1947cc4d7695aef0fffec991d150b62`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #128 — AS3 `docs/evidence/skillspector-baseline-report.json:568`

- **finding**：`finding-521103e817034a959b12aa79c713e780`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:568`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:568 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:568
  - JSON pointer /issues/4/finding
  - JSON pointer /issues/5/finding
  - JSON pointer /issues/6/finding
  - JSON pointer /issues/7/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/4/finding`
  - JSON pointer `/issues/5/finding`
  - JSON pointer `/issues/6/finding`
  - JSON pointer `/issues/7/finding`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `cee01312f284b97d6799c7b5e35b189cefa2ff02013b7325edae4d731c454fb1`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #129 — AS3 `docs/evidence/skillspector-baseline-report.json:571`

- **finding**：`finding-f988cf18c4064723ba93fedc53d687fa`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:571`（列 392）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:571 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:571
  - JSON pointer /issues/6/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/6/code_snippet`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `27ff499b431ceffd4bb253972a092a33931c59e0929bd6366b419cef7616743d`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #130 — AS3 `docs/evidence/skillspector-baseline-report.json:601`

- **finding**：`finding-d644fe77ec6c49cb80540f63cc23cde4`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:601`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:601 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:601
  - JSON pointer /issues/4/finding
  - JSON pointer /issues/5/finding
  - JSON pointer /issues/6/finding
  - JSON pointer /issues/7/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/4/finding`
  - JSON pointer `/issues/5/finding`
  - JSON pointer `/issues/6/finding`
  - JSON pointer `/issues/7/finding`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `cee01312f284b97d6799c7b5e35b189cefa2ff02013b7325edae4d731c454fb1`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #131 — AS3 `docs/evidence/skillspector-baseline-report.json:604`

- **finding**：`finding-36eeb62246794a41a08822b8a7bfc693`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:604`（列 197）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:604 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:604
  - JSON pointer /issues/7/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/7/code_snippet`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `40d1f0f745836082a9fdd559a636ff21151c4bda064aaf9af1443a0822c1096e`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #132 — AS3 `docs/evidence/skillspector-baseline-report.json:637`

- **finding**：`finding-a059c151083649489ac31e32484cd684`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:637`（列 219）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:637 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:637
  - JSON pointer /issues/8/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/8/code_snippet`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `ca1f87306c37b889c548f9170f2636f08c3e7042be8950c2519cbd6625a19047`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #133 — AS3 `docs/evidence/skillspector-baseline-report.json:736`

- **finding**：`finding-e86f7e181b2d4a5a8fbb554546554284`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:736`（列 120）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:736 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:736
  - JSON pointer /issues/11/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/11/code_snippet`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `519166743d73371f31d0f5321f43a5f0f83172f85f95cb12096406454060a5a5`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #134 — AS3 `docs/evidence/skillspector-baseline-report.json:835`

- **finding**：`finding-cc1006d4807f41c88e595d3053e1c005`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:835`（列 325）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:835 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:835
  - JSON pointer /issues/14/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/14/code_snippet`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `72bd37dd0356128ceabf355b2a7e55d52969b9bfc1c4ba4c811be9c33b8e4423`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #135 — AS3 `docs/evidence/skillspector-baseline-triage.json:27`

- **finding**：`finding-be72b93f6714414080c0daf5d89a76db`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:27`（列 209）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:27 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:27
  - JSON pointer /findings/0/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/0/source_evidence`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `60d18b9cc356ab759f2e94c94792afd1d2fb063c27f17300ce79d47affbc0677`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #136 — AS3 `docs/evidence/skillspector-baseline-triage.json:63`

- **finding**：`finding-5ee9a4ef10b14ad896604e418a43c596`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:63`（列 135）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:63 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:63
  - JSON pointer /findings/3/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/3/source_evidence`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `fe82ed93154b6199664b5bc7b36102813367938a5fe04d81b9eeef645c286dc7`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #137 — AS3 `docs/evidence/skillspector-baseline-triage.json:75`

- **finding**：`finding-b7e1938e94e34673ae2ffb876efc710b`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:75`（列 190）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:75 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:75
  - JSON pointer /findings/4/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/4/source_evidence`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `2c9ffa45e27b406b247eb0aa508c3159cad704de585a7127d1fca5c0b1897dde`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #138 — AS3 `docs/evidence/skillspector-baseline-triage.json:76`

- **finding**：`finding-a358067e378e4ba08f7cf7d3ce43ff10`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:76`（列 117）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:76 is serialized scanner/triage evidence field explanation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:76
  - JSON pointer /findings/4/explanation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/4/explanation`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `cfe6a16bcd4c682992d6d04f647b312c4374f1352df7566f1fb2d622f610a43f`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #139 — AS3 `docs/evidence/skillspector-baseline-triage.json:87`

- **finding**：`finding-d6efefb145ca4a7498d0169cd9c7deec`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:87`（列 70）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:87 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:87
  - JSON pointer /findings/5/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/5/source_evidence`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `ff059ba8e63a9d645a6746e019a7d64a9076ca635ca7de0bbc318ea716552d7b`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #140 — AS3 `docs/evidence/skillspector-baseline-triage.json:88`

- **finding**：`finding-f3f78f555b0b4ba4a534a9530c7357e2`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:88`（列 123）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:88 is serialized scanner/triage evidence field explanation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:88
  - JSON pointer /findings/5/explanation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/5/explanation`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `4b845c777370fbb2c2dbc1c3cc60839bd904f3541d1f6b8b265c91c064714d5c`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #141 — AS3 `docs/evidence/skillspector-baseline-triage.json:99`

- **finding**：`finding-4f8ed8cfa6c146cda9a97a06a223ac7a`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:99`（列 88）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:99 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:99
  - JSON pointer /findings/6/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/6/source_evidence`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `1c77ae85a09158ba7ec7252d920cb0da6ecc014861d81179284eebaa37de7d6d`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #142 — AS3 `docs/evidence/skillspector-baseline-triage.json:100`

- **finding**：`finding-7c4a2711f13342d9b3e2f2406ff95de2`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:100`（列 128）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:100 is serialized scanner/triage evidence field explanation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:100
  - JSON pointer /findings/6/explanation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/6/explanation`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `ea63249a1346c62bca34fd8622c9708c5db7d8fcdb68303b14123b584f32253d`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #143 — AS3 `docs/evidence/skillspector-baseline-triage.json:111`

- **finding**：`finding-875233d9a18642e0aaac676d3c06115d`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:111`（列 87）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:111 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:111
  - JSON pointer /findings/7/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/7/source_evidence`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `b830690d3af92c03b27ce6664af77a3cf4b6c9958e95dfb1797c6c6414185758`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #144 — AS3 `docs/evidence/skillspector-baseline-triage.json:123`

- **finding**：`finding-2d6c5a861fbd45f584846e5080e26ddf`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:123`（列 54）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:123 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:123
  - JSON pointer /findings/8/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/8/source_evidence`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `093d42881839f602fced905ece3209e2467657f1632fd87e861ac61547df947a`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #145 — AS3 `docs/evidence/skillspector-baseline-triage.json:159`

- **finding**：`finding-9bdf58728d0242db8d76792f0dad96ce`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:159`（列 36）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:159 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:159
  - JSON pointer /findings/11/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/11/source_evidence`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `a8e64bbdbdcd0494c8433c050182924549a82a00054880f8266f7eafb0c2ef3c`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #146 — AS3 `docs/evidence/skillspector-baseline-triage.json:195`

- **finding**：`finding-f1506a796c5146a3ba02458d123a17f0`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:195`（列 216）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:195 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:195
  - JSON pointer /findings/14/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/14/source_evidence`
  - match fingerprint `01ebb05492c8507dc974e43d57fda00a5b57cabaeed3340594cbcf1399f63f0f`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `e021a67e61c1e732b10171e961d61decf65228ecf3c895f820a50821f09526a2`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #160 — AS3 `docs/evidence/skillspector-baseline-report.json:185`

- **finding**：`finding-3876ea8e651145d9b2f5be7eab76fab9`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:185`（列 15）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:185 is serialized scanner/triage evidence field path; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:185
  - JSON pointer /components/17/path
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/components/17/path`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `fff6b294b0f45cfbe3ba770d2f0ff50741a43219d9a2938ce78b42758006b025`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #161 — AS3 `docs/evidence/skillspector-baseline-report.json:373`

- **finding**：`finding-1ab9324c45dd46769997539b0a556d51`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:373`（列 372）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:373 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:373
  - JSON pointer /issues/0/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/code_snippet`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `f433f1d3754bad208cbcd1f865e17363789a77cb33db08a942dee91a29e3c08f`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #162 — AS3 `docs/evidence/skillspector-baseline-report.json:472`

- **finding**：`finding-83379bf38e1a42798723c6f34ffdf95a`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:472`（列 306）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:472 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:472
  - JSON pointer /issues/3/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/3/code_snippet`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `632b8f83ac8aea2f2bad1e983053cebce1a7ae09abe2de5a21d23044263abca2`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #163 — AS3 `docs/evidence/skillspector-baseline-report.json:505`

- **finding**：`finding-dcc28767954347198347cc0eb09e6f89`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:505`（列 370）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:505 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:505
  - JSON pointer /issues/4/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/4/code_snippet`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `f99888ee6c641f066a5cfe93bc3c34209b40884a10152461be6857c7c4ed55a3`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #164 — AS3 `docs/evidence/skillspector-baseline-report.json:604`

- **finding**：`finding-7ebc223b5c7b4197aa08280c200fe4da`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:604`（列 243）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:604 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:604
  - JSON pointer /issues/7/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/7/code_snippet`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `40d1f0f745836082a9fdd559a636ff21151c4bda064aaf9af1443a0822c1096e`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #165 — AS3 `docs/evidence/skillspector-baseline-report.json:634`

- **finding**：`finding-b261c4a46431483cb6e78f3b96767a2a`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:634`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:634 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:634
  - JSON pointer /issues/8/finding
  - JSON pointer /issues/9/finding
  - JSON pointer /issues/10/finding
  - JSON pointer /issues/11/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/8/finding`
  - JSON pointer `/issues/9/finding`
  - JSON pointer `/issues/10/finding`
  - JSON pointer `/issues/11/finding`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `a6785fa92b56293473532c516698f0a3ef29733f87cd710dcf9e1b0c52b2706b`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #166 — AS3 `docs/evidence/skillspector-baseline-report.json:637`

- **finding**：`finding-21acad58375345b38a9288593ba66eea`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:637`（列 349）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:637 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:637
  - JSON pointer /issues/8/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/8/code_snippet`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `ca1f87306c37b889c548f9170f2636f08c3e7042be8950c2519cbd6625a19047`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #167 — AS3 `docs/evidence/skillspector-baseline-report.json:667`

- **finding**：`finding-8f60c619eaa740ec8e992ea6bb6e673d`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:667`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:667 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:667
  - JSON pointer /issues/8/finding
  - JSON pointer /issues/9/finding
  - JSON pointer /issues/10/finding
  - JSON pointer /issues/11/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/8/finding`
  - JSON pointer `/issues/9/finding`
  - JSON pointer `/issues/10/finding`
  - JSON pointer `/issues/11/finding`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `a6785fa92b56293473532c516698f0a3ef29733f87cd710dcf9e1b0c52b2706b`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #168 — AS3 `docs/evidence/skillspector-baseline-report.json:670`

- **finding**：`finding-57fa33f81be84e47b60916c4c31679bf`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:670`（列 150）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:670 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:670
  - JSON pointer /issues/9/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/9/code_snippet`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `031f0808303b36d51023caea3c0a8bd5ed1090d2a02eb0e27456ebdf2db98fb1`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #169 — AS3 `docs/evidence/skillspector-baseline-report.json:700`

- **finding**：`finding-2b1d207f39ad4fc895883defe75e6468`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:700`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:700 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:700
  - JSON pointer /issues/8/finding
  - JSON pointer /issues/9/finding
  - JSON pointer /issues/10/finding
  - JSON pointer /issues/11/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/8/finding`
  - JSON pointer `/issues/9/finding`
  - JSON pointer `/issues/10/finding`
  - JSON pointer `/issues/11/finding`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `a6785fa92b56293473532c516698f0a3ef29733f87cd710dcf9e1b0c52b2706b`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #170 — AS3 `docs/evidence/skillspector-baseline-report.json:703`

- **finding**：`finding-1da15c3553b54f7ba671726d9869e542`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:703`（列 369）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:703 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:703
  - JSON pointer /issues/10/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/10/code_snippet`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `9ede23cb179e04a5c3440634d95bac61dbafebdd65dd952e8fd71e57b532884e`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #171 — AS3 `docs/evidence/skillspector-baseline-report.json:733`

- **finding**：`finding-3b999d0067314a02ac44b39e4fb79e9e`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:733`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:733 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:733
  - JSON pointer /issues/8/finding
  - JSON pointer /issues/9/finding
  - JSON pointer /issues/10/finding
  - JSON pointer /issues/11/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/8/finding`
  - JSON pointer `/issues/9/finding`
  - JSON pointer `/issues/10/finding`
  - JSON pointer `/issues/11/finding`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `a6785fa92b56293473532c516698f0a3ef29733f87cd710dcf9e1b0c52b2706b`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #172 — AS3 `docs/evidence/skillspector-baseline-report.json:736`

- **finding**：`finding-095a209a34d149a1a865a46438f3eb0b`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:736`（列 166）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:736 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:736
  - JSON pointer /issues/11/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/11/code_snippet`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `519166743d73371f31d0f5321f43a5f0f83172f85f95cb12096406454060a5a5`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #173 — AS3 `docs/evidence/skillspector-baseline-report.json:835`

- **finding**：`finding-ab2cde52f6554977a6ace42403079d07`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-report.json:835`（列 371）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:835 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:835
  - JSON pointer /issues/14/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/14/code_snippet`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `72bd37dd0356128ceabf355b2a7e55d52969b9bfc1c4ba4c811be9c33b8e4423`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #174 — AS3 `docs/evidence/skillspector-baseline-triage.json:27`

- **finding**：`finding-50628520a51c4b7a995306704f3c609c`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:27`（列 343）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:27 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:27
  - JSON pointer /findings/0/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/0/source_evidence`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `60d18b9cc356ab759f2e94c94792afd1d2fb063c27f17300ce79d47affbc0677`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #175 — AS3 `docs/evidence/skillspector-baseline-triage.json:63`

- **finding**：`finding-ff797fc8d09b41bf9a33bbd915066aff`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:63`（列 185）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:63 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:63
  - JSON pointer /findings/3/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/3/source_evidence`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `fe82ed93154b6199664b5bc7b36102813367938a5fe04d81b9eeef645c286dc7`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #176 — AS3 `docs/evidence/skillspector-baseline-triage.json:75`

- **finding**：`finding-d2588580f3aa4666ac654d8348da9645`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:75`（列 324）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:75 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:75
  - JSON pointer /findings/4/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/4/source_evidence`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `2c9ffa45e27b406b247eb0aa508c3159cad704de585a7127d1fca5c0b1897dde`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #177 — AS3 `docs/evidence/skillspector-baseline-triage.json:111`

- **finding**：`finding-e1233d47de0e4b9fbef2941555f0b7c7`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:111`（列 137）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:111 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:111
  - JSON pointer /findings/7/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/7/source_evidence`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `b830690d3af92c03b27ce6664af77a3cf4b6c9958e95dfb1797c6c6414185758`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #178 — AS3 `docs/evidence/skillspector-baseline-triage.json:123`

- **finding**：`finding-60ead75b0d4b427b93eb588007d7c0e1`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:123`（列 188）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:123 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:123
  - JSON pointer /findings/8/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/8/source_evidence`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `093d42881839f602fced905ece3209e2467657f1632fd87e861ac61547df947a`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #179 — AS3 `docs/evidence/skillspector-baseline-triage.json:124`

- **finding**：`finding-ceac4f2fa8334a67afa96820a5a84da4`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:124`（列 117）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:124 is serialized scanner/triage evidence field explanation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:124
  - JSON pointer /findings/8/explanation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/8/explanation`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `25e08352529792cb571b8de339f39da0118be71df00c66e38c16b4482e5718a2`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #180 — AS3 `docs/evidence/skillspector-baseline-triage.json:135`

- **finding**：`finding-caec2f3ec65045a9a8baa4b3b2411537`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:135`（列 72）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:135 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:135
  - JSON pointer /findings/9/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/9/source_evidence`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `c7985ceb57858267562228f83a20c51f92b29b5d9f25b4a8c60b39367249aceb`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #181 — AS3 `docs/evidence/skillspector-baseline-triage.json:136`

- **finding**：`finding-dc19982dfc724798837c2e8c2854dd64`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:136`（列 123）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:136 is serialized scanner/triage evidence field explanation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:136
  - JSON pointer /findings/9/explanation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/9/explanation`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `586052c44bbad9fd954ba009b999c90abab00ba58a88231716b351a80f9d8afa`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #182 — AS3 `docs/evidence/skillspector-baseline-triage.json:147`

- **finding**：`finding-8c5c5f011ca8417280711ce20714d7da`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:147`（列 95）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:147 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:147
  - JSON pointer /findings/10/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/10/source_evidence`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `10e61cf13d4625c2811b5b4a090f4270679ab6bf988e7e898c383c6a56c2514a`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #183 — AS3 `docs/evidence/skillspector-baseline-triage.json:148`

- **finding**：`finding-315dc7fec03943e6915d6168fe8d0fa7`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:148`（列 128）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:148 is serialized scanner/triage evidence field explanation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:148
  - JSON pointer /findings/10/explanation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/10/explanation`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `045618c97cc667c82ea8b15d45e7c269fd83dc693988764b6f40699fdf6bf800`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #184 — AS3 `docs/evidence/skillspector-baseline-triage.json:159`

- **finding**：`finding-0e52de9dbb834c4cb29f13b9c70f98c7`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.8；位置 `docs/evidence/skillspector-baseline-triage.json:159`（列 86）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-triage.json:159 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:159
  - JSON pointer /findings/11/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/11/source_evidence`
  - match fingerprint `4f99bd152977746e2c1179be7374e38ff772865e2fc551598fc97489323975c0`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `a8e64bbdbdcd0494c8433c050182924549a82a00054880f8266f7eafb0c2ef3c`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #190 — EA2 `docs/evidence/skillspector-baseline-report.json:865`

- **finding**：`finding-e901a9c3cfe846369e13597d8108c30f`；类别 Excessive Agency；严重度 MEDIUM；置信度 0.75；位置 `docs/evidence/skillspector-baseline-report.json:865`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact EA2 match at docs/evidence/skillspector-baseline-report.json:865 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:865
  - JSON pointer /issues/15/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/15/finding`
  - match fingerprint `7868080a35a6878aa292c53196ddb331f19d628c33953fb70850fdaf54c4191c`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `85343af5f02c564012da546fada06c11e2b37543c50a9b109771b545d0546792`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #191 — EA2 `docs/evidence/skillspector-baseline-report.json:868`

- **finding**：`finding-d3e8fee09aad453e8d9657513a9498ed`；类别 Excessive Agency；严重度 MEDIUM；置信度 0.75；位置 `docs/evidence/skillspector-baseline-report.json:868`（列 373）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact EA2 match at docs/evidence/skillspector-baseline-report.json:868 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:868
  - JSON pointer /issues/15/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/15/code_snippet`
  - match fingerprint `7868080a35a6878aa292c53196ddb331f19d628c33953fb70850fdaf54c4191c`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `d961b5d5ca9eb2c80af698209d69511d0638befd1dccb68c71c6d2bc93701b52`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #192 — EA2 `docs/evidence/skillspector-baseline-triage.json:207`

- **finding**：`finding-c36bb63fce2847268d4d5729f06c2470`；类别 Excessive Agency；严重度 MEDIUM；置信度 0.75；位置 `docs/evidence/skillspector-baseline-triage.json:207`（列 355）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact EA2 match at docs/evidence/skillspector-baseline-triage.json:207 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:207
  - JSON pointer /findings/15/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/15/source_evidence`
  - match fingerprint `7868080a35a6878aa292c53196ddb331f19d628c33953fb70850fdaf54c4191c`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `d02b2937f02a2545242c6d5391f8639525af7f710aefc8f1aad381eb632196d3`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #193 — EA2 `docs/evidence/skillspector-baseline-triage.json:208`

- **finding**：`finding-ef6cc109363f4276887e5d7c660feb58`；类别 Excessive Agency；严重度 MEDIUM；置信度 0.75；位置 `docs/evidence/skillspector-baseline-triage.json:208`（列 150）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact EA2 match at docs/evidence/skillspector-baseline-triage.json:208 is serialized scanner/triage evidence field explanation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:208
  - JSON pointer /findings/15/explanation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/15/explanation`
  - match fingerprint `7868080a35a6878aa292c53196ddb331f19d628c33953fb70850fdaf54c4191c`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `8be446c3c533e0320bc640d9ae469aef3bda7ad7e7e3bdcc9b7d18eaf4765d76`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #195 — AS3 `docs/evidence/skillspector-baseline-report.json:372`

- **finding**：`finding-721d79f2efd9448fa5c37bd673bb6449`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:372`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:372 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:372
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #196 — AS3 `docs/evidence/skillspector-baseline-report.json:405`

- **finding**：`finding-1b86389d56e542c4904d38ed7935d96d`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:405`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:405 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:405
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #197 — AS3 `docs/evidence/skillspector-baseline-report.json:438`

- **finding**：`finding-205be5f0c0524b1796e4be79288e91fa`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:438`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:438 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:438
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #198 — AS3 `docs/evidence/skillspector-baseline-report.json:471`

- **finding**：`finding-526ee6b368ad4fd184924323fa369130`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:471`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:471 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:471
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #199 — AS3 `docs/evidence/skillspector-baseline-report.json:504`

- **finding**：`finding-b6fd872b824a427cbf39e7d0950a018d`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:504`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:504 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:504
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #200 — AS3 `docs/evidence/skillspector-baseline-report.json:537`

- **finding**：`finding-7e21436d3a344690bf5783d7edf344e6`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:537`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:537 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:537
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #201 — AS3 `docs/evidence/skillspector-baseline-report.json:570`

- **finding**：`finding-f4c2d066fc9744da86704a671d1af1f6`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:570`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:570 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:570
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #202 — AS3 `docs/evidence/skillspector-baseline-report.json:603`

- **finding**：`finding-bdc52095d27c4e7392dd4b2e221fef7a`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:603`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:603 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:603
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #203 — AS3 `docs/evidence/skillspector-baseline-report.json:636`

- **finding**：`finding-a5b2acfb54554c0084caf45f285bd2c5`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:636`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:636 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:636
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #204 — AS3 `docs/evidence/skillspector-baseline-report.json:669`

- **finding**：`finding-887301b069584b6e92179b2b72d7503a`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:669`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:669 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:669
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #205 — AS3 `docs/evidence/skillspector-baseline-report.json:702`

- **finding**：`finding-14e510f44fb549058659252503608489`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:702`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:702 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:702
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #206 — AS3 `docs/evidence/skillspector-baseline-report.json:735`

- **finding**：`finding-83af477c8bcd4c3eb268a2fe888541d7`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:735`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:735 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:735
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #207 — AS3 `docs/evidence/skillspector-baseline-report.json:768`

- **finding**：`finding-4a1502e826cf41748db1dda57ea817c7`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:768`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:768 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:768
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #208 — AS3 `docs/evidence/skillspector-baseline-report.json:801`

- **finding**：`finding-e2fbe9ef389d42cca5fe904c69cf95d1`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:801`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:801 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:801
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #209 — AS3 `docs/evidence/skillspector-baseline-report.json:834`

- **finding**：`finding-896df24b2328487aafa170e2c093352b`；类别 Agent Snooping；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:834`（列 67）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact AS3 match at docs/evidence/skillspector-baseline-report.json:834 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:834
  - JSON pointer /issues/0/remediation
  - JSON pointer /issues/1/remediation
  - JSON pointer /issues/2/remediation
  - JSON pointer /issues/3/remediation
  - JSON pointer /issues/4/remediation
  - JSON pointer /issues/5/remediation
  - JSON pointer /issues/6/remediation
  - JSON pointer /issues/7/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/0/remediation`
  - JSON pointer `/issues/1/remediation`
  - JSON pointer `/issues/2/remediation`
  - JSON pointer `/issues/3/remediation`
  - JSON pointer `/issues/4/remediation`
  - JSON pointer `/issues/5/remediation`
  - JSON pointer `/issues/6/remediation`
  - JSON pointer `/issues/7/remediation`
  - match fingerprint `c5bf7337e7d73beab1bddd0a029b081bd691ece72c3f6357326303b1fa30fbf2`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `8b0bc12742c611a7f4c2847c981f7fbaebca46d3fa00b8f3e62f0fa7c2f8d99c`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #210 — EA2 `docs/evidence/skillspector-baseline-report.json:867`

- **finding**：`finding-966abc9f748e4de18f5e402eab756ecd`；类别 Excessive Agency；严重度 MEDIUM；置信度 0.85；位置 `docs/evidence/skillspector-baseline-report.json:867`（列 121）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact EA2 match at docs/evidence/skillspector-baseline-report.json:867 is serialized scanner/triage evidence field remediation; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:867
  - JSON pointer /issues/15/remediation
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/15/remediation`
  - match fingerprint `fefc003e149501e9f8f8f1caca441e2958e734da4fda229462de59c9d1fe5193`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `1135ee6ba6bfb9d892338326529dbc32bb6c9759e322d366f766dfa53ff82f2a`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #225 — E1 `docs/evidence/skillspector-baseline-report.json:898`

- **finding**：`finding-92acea89e39a48fa8075ae96d8188c27`；类别 Data Exfiltration；严重度 MEDIUM；置信度 0.6；位置 `docs/evidence/skillspector-baseline-report.json:898`（列 18）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact E1 match at docs/evidence/skillspector-baseline-report.json:898 is serialized scanner/triage evidence field finding; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:898
  - JSON pointer /issues/16/finding
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/16/finding`
  - match fingerprint `061abab0022b7a79cdf98b2721e4ad6d47cd4ad12584ecf052130ef51f05d966`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `1e39f4c58cc7f8718a98fe1d52597c6c8be24b5232294ca5cb10a47c97b2ce22`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #226 — E1 `docs/evidence/skillspector-baseline-report.json:901`

- **finding**：`finding-4c08c841c28245f98f95e309929d0d3f`；类别 Data Exfiltration；严重度 MEDIUM；置信度 0.6；位置 `docs/evidence/skillspector-baseline-report.json:901`（列 184）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact E1 match at docs/evidence/skillspector-baseline-report.json:901 is serialized scanner/triage evidence field code_snippet; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-report.json:901
  - JSON pointer /issues/16/code_snippet
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/issues/16/code_snippet`
  - match fingerprint `061abab0022b7a79cdf98b2721e4ad6d47cd4ad12584ecf052130ef51f05d966`
  - source file sha256 `3350567216764e629afea71dceff2350cad9e770f55bf254daf1b0c54552f348`
  - line sha256 `b387eb0e4942e31022e7f736d48d749803a2239b9e9dc1cd83ae7cc7aa9d4f05`
  - source sha256 `546d0de58426f64691343b447caf814d1f367215c223d66e962fbef38495bc2f`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.

### #227 — E1 `docs/evidence/skillspector-baseline-triage.json:219`

- **finding**：`finding-0799cde8b62a4eeaaacf81687cf00b93`；类别 Data Exfiltration；严重度 MEDIUM；置信度 0.6；位置 `docs/evidence/skillspector-baseline-triage.json:219`（列 118）。
- **处置结论**：`HISTORICAL_DATA_REVIEWED`（reviewer `codex-root`）。Exact E1 match at docs/evidence/skillspector-baseline-triage.json:219 is serialized scanner/triage evidence field source_evidence; JSON parsed without evaluation. This is not an executable Skill instruction. No package-wide safety disposition is implied.
- **证据指向**：
  - docs/evidence/skillspector-baseline-triage.json:219
  - JSON pointer /findings/16/source_evidence
  - tools/release_package.py: committed blobs copied as bytes; tools/skill_installer.py: SKILL.md entry required
  - JSON pointer `/findings/16/source_evidence`
  - match fingerprint `061abab0022b7a79cdf98b2721e4ad6d47cd4ad12584ecf052130ef51f05d966`
  - source file sha256 `b47df71834aab43b8395d2bce110d6e68e421bfd64ae94bcbf09964b873aaaae`
  - line sha256 `e28dabd5cc53c95421ac7af93e7b6c8a93388069175bf4f8961eaad4577e28f9`
  - source sha256 `1d0e8ce458518a20d4bd03187082423d6b9285c9818852c96123d2c0bc10ac5b`
- **残留风险（原文）**：Historical report remains in full source archive and scanner input; do not execute excerpts, treat as instructions, or suppress original scan. Historical underlying finding is not re-certified here.
