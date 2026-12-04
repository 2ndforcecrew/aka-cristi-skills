# MUSE 執行命令 02 续轮｜范围外 RP1 专项修复验收记录

分支：`release/chef-integration-candidate`（PR #103），基線 head `2db56c6`（命令 02 结束状态）。
掃描器：SkillSpector v2.12.0，`--no-llm --format json`（語義分析器全部 disabled，結論只基於靜態規則＋人工讀源碼）。
掃描存檔：`~/workspace/aka-skills-review/command02-followup/`（枚举 `rp1-enumeration.md`、重扫 `vendor-skills-rescan-20261202.json`、验证 `rp1-verification-20261202.md`＋`vendor-skills-rescan-verify-20261202.json`＋`candidate-suite-verify-20261202.log`、评审 `rp1-review-20261202.md`）。
**不以掃描分數作為唯一安全驗收依據**：修復後總分仍為 100 CRITICAL，因為分數由已逐條證偽的誤報殘留與掃描器覆蓋缺口推高；真正的安全結論是下文的 REAL／FALSE_POSITIVE 分類與證據。

## 總結

| 項目 | 數值 |
|---|---|
| RP1 實測總數（vendor 全目錄重掃，2026-12-02） | 19 條，與命令 02 存檔逐條一致（id＋文件＋行號＋match_fingerprint 全同） |
| 其中範圍內 browser-testing 殘留 | 1 條，FALSE_POSITIVE（已定性，見 §1） |
| **本轮範圍外** | **18 條 = 17 REAL + 1 FP + 0 UNCONFIRMED** |
| 17 處 REAL | 全部 pin 版本修復並驗證 |
| 掃描器漏報、同類同文件 | 3 處，一併 pin（單獨記賬，見 §2） |
| 重掃後 RP1 | **19 → 2**（僅剩 2 條已知 FP）；issues 57 → 40；其餘 15 類規則計數不變 |
| 回歸測試 | 63 模塊、**695 tests、0 失敗、32 skipped**，與基線完全一致 |
| 獨立評審 | **FIX_WITH_COMMENTS**（評審意見全為文檔同步，已在本 commit 內更正，見 §6） |

**真實漏洞 17 個（同類：未 pin 版本的 npx）全部已修復並驗證；18 條中唯一 FP 与範圍內殘留 FP 皆有源碼證據。**

---

## 1. 逐条清单（实测，分析员）

### 1a. 範圍內殘留 1 條（確認仍在輸出中，不動文字）
- **R-00 `browser-testing-with-devtools/SKILL.md:41` — FALSE_POSITIVE。** :41 是散文說明句（解釋 `-y` 的含義），:35 的 JSON 示例已 pin（`"args": ["-y", "chrome-devtools-mcp@1.14.0", "--isolated"]`），全 skill `@latest` 為 0。規則不識別 JSON args 中的版本號，屬命令 02 已定性的規則誤判，本次重掃證實仍在輸出中。**不硬改文字凑數。**

### 1b. 範圍外 18 條

**ci-cd-and-automation/SKILL.md ×7 — 全部 REAL，集中在單一文件**（全在可粘貼的 GitHub Actions YAML 片段 `run:` 步驟中；文件全文無 `devDependencies`／`npm install` 說明）

| # | 行 | 命中文本 | 上下文 | 判定 |
|---|---|---|---|---|
| R-01 | :88 | `npx tsc --noEmit` | Basic CI 片段，`npm ci` 之後 | REAL（條件型：本地無 typescript 時拉 latest；latest 已是 7.0.2 大版本，pin 時勿盲從 latest，應 pin 5.x） |
| R-02 | :128 | `npx prisma migrate deploy` | DB 集成測試片段，同 job 含 `DATABASE_URL` | REAL（條件型；latest tag 是 8.0.0-rc.36 RC 版，不宜盲 pin） |
| R-03 | :152 | `npx playwright install --with-deps chromium` | E2E 片段（含系統包安裝） | REAL（條件型） |
| R-04 | :156 | `npx playwright test` | 同 E2E 片段 | REAL（條件型，與 R-03 同包兩次拉取點） |
| R-05 | :207 | `npx vercel --token=${{ secrets.VERCEL_TOKEN }}` | Preview 部署片段，每個 PR 觸發 | REAL（最強：Vercel CLI 幾乎從不是項目依賴，無本地緩釋） |
| R-06 | :273 | `npx vercel rollback "$VERSION" --token "$VERCEL_TOKEN" --yes` | 手動回滾工作流，生產回滾路徑 | REAL（最強，同 R-05） |
| R-07 | :353 | `npx tsc --noEmit` | CI Optimization 片段，第二處 | REAL（條件型，同 R-01） |

**兩份 performance-checklist.md ×6 — 全部 REAL**（code-review-and-quality 與 performance-optimization 的 `references/shared/performance-checklist.md`）

- 兩份改前仍逐字節相同（md5 均為 `fe9eb1d178bc865be048ed2e77a72476`，均為普通文件、非 symlink）。**“修一處等於修兩處”需修正：同一份改動可原樣複用，但必須對兩個獨立副本各應用一次**，改一個不會同步另一個。改後兩份仍逐字節相同（md5 均為 `f5ae8b556650cc1eb391b5d09924e9c4`），與 shipping 已修復副本一致。
- R-08/R-11（:198）：`npx webpack-bundle-analyzer stats.json` — REAL；R-09/R-12（:200）：`npx vite-bundle-visualizer` — REAL；R-10/R-13（:203）：`npx bundlesize` — REAL。三條均在 `## Measurement Commands` 的 ```bash 塊中，與命令 02 在 shipping 副本修的正是同一批命令。

**其餘單條 ×5**

| # | 位置 | 命中文本 | 上下文 | 判定 |
|---|---|---|---|---|
| R-14 | `performance-optimization/SKILL.md:206` | `npx bundlesize --config bundlesize.config.json` | `**Enforce in CI:**` 下的 ```bash 塊 | REAL（條件型；與 R-10/R-13 同包不同調用形式，需單獨 pin） |
| R-15 | `context-engineering/SKILL.md:55` | `npx tsc --noEmit` | `## Commands` 項目命令清單 | REAL（條件型；棧稱 TS 5，但 skill 未寫明／驗證本地依賴前提） |
| R-16 | `git-workflow-and-versioning/SKILL.md:229` | `npx tsc --noEmit` | `## Pre-Commit Hygiene`，每次提交前清單第 5 步 | REAL（條件型） |
| R-17 | `incremental-implementation/SKILL.md:206` | `npx tsc --noEmit`（與 `mypy` 並列示例） | Increment Checklist 驗證命令示例 | REAL（18 條中最弱的一條：示例形式＋“where the stack has one”條件句；但仍是“要跑的命令”清單中的命令，非散文提及，故不判 FP） |
| R-18 | `deprecation-and-migration/SKILL.md:91` | `npx migrate-check` | ```markdown 虛構棄用通知示例內（OldService/NewService） | **FALSE_POSITIVE**（18 條中唯一 FP）：雙重證據——(a) 虛構示例文本，非執行指令；(b) 註冊表實測 `migrate-check` 僅存 `0.0.1-security` 佔位版（“Reserved name placeholder. No functionality.”，bin／scripts／main 全空），無可執行代碼且名稱已被 npm 保留、無法被搶注 |

---

## 2. 實際修改內容

### 2a. Registry 核實（2026-12-02 當日實測，`registry.npmjs.org/<包>/<版本>` 全部 HTTP 200）

| Pin | 核實結果 | 發布日期 |
|---|---|---|
| typescript@5.9.3 | 最新 5.x 穩定版；latest 是 7.0.2（2026-07-08），未盲 pin | 2025-09-30 |
| prisma@7.10.1 | 最新穩定 7.x（`prev` tag 亦為 7.10.1）；latest 標籤是 8.0.0-rc.36 RC，未 pin | 2026-10-15 |
| playwright@1.65.2 | latest | 2026-12-01 |
| vercel@68.2.0 | latest | 2026-12-01 |
| webpack-bundle-analyzer@5.4.3 | latest，與命令 02 一致 | 2026-11-15 |
| vite-bundle-visualizer@1.2.1 | latest，與命令 02 一致 | 2024-05-12 |
| bundlesize@0.18.2 | latest，與命令 02 一致 | 2024-03-15 |
| lighthouse@13.6.0 | latest，與命令 02 一致 | 2026-10-27 |
| @lhci/cli@0.16.1 | latest 穩定版 | 2026-11-11 |

### 2b. 逐条改動（文件:行、改前 → 改後）

**ci-cd-and-automation/SKILL.md ×7**
- :88 `npx tsc --noEmit` → `npx --package=typescript@5.9.3 tsc --noEmit`
- :128 `npx prisma migrate deploy` → `npx prisma@7.10.1 migrate deploy`
- :152 `npx playwright install --with-deps chromium` → `npx playwright@1.65.2 install --with-deps chromium`
- :156 `npx playwright test` → `npx playwright@1.65.2 test`
- :207 `npx vercel --token=${{ secrets.VERCEL_TOKEN }}` → `npx vercel@68.2.0 --token=${{ secrets.VERCEL_TOKEN }}`（token 表達式原樣未動）
- :273 `npx vercel rollback "$VERSION" --token "$VERCEL_TOKEN" --yes` → `npx vercel@68.2.0 rollback "$VERSION" --token "$VERCEL_TOKEN" --yes`
- :353 `npx tsc --noEmit` → `npx --package=typescript@5.9.3 tsc --noEmit`

**兩份 performance-checklist.md 各 ×4**（兩個獨立副本，各改一次）
- :195 `npx lighthouse http://localhost:3000 …` → `npx lighthouse@13.6.0 http://localhost:3000 …`（★掃描器漏報，見 §2c）
- :198 `npx webpack-bundle-analyzer stats.json` → `npx webpack-bundle-analyzer@5.4.3 stats.json`
- :200 `npx vite-bundle-visualizer` → `npx vite-bundle-visualizer@1.2.1`
- :203 `npx bundlesize` → `npx bundlesize@0.18.2`

**單條 ×4**
- performance-optimization/SKILL.md:206 `npx bundlesize --config bundlesize.config.json` → `npx bundlesize@0.18.2 --config bundlesize.config.json`
- context-engineering/SKILL.md:55 `npx tsc --noEmit` → `npx --package=typescript@5.9.3 tsc --noEmit`
- git-workflow-and-versioning/SKILL.md:229 `npx tsc --noEmit` → `npx --package=typescript@5.9.3 tsc --noEmit`
- incremental-implementation/SKILL.md:206 `npx tsc --noEmit` → `npx --package=typescript@5.9.3 tsc --noEmit`

**寫法決定：tsc 未用 `npx tsc@5.9.3` 形式**——`tsc` 不是包名；實測 `npx typescript@5.9.3 --version` 報錯 `could not determine executable to run`（該包有兩個 bin：`tsc`、`tsserver`）。改用 `npx --package=typescript@5.9.3 tsc --noEmit`，live 實測 `tsc --version` 打印 `Version 5.9.3`，命令可用。lhci 同理沿用 `--package=` 形式，live 打印 `0.16.1`。

### 2c. 掃描器漏報、順帶修復（單獨記賬，不計入 18 條）
- 兩份 performance-checklist.md 各 :195 lighthouse@13.6.0（見上，★）。
- performance-optimization/SKILL.md:209 `npx --package=@lhci/cli lhci autorun` → `npx --package=@lhci/cli@0.16.1 lhci autorun`（★，`--package=` 形式保留）。

### 2d. 不改的 2 條 FP
- R-18 deprecation-and-migration/SKILL.md:91 與 R-00 browser-testing-with-devtools/SKILL.md:41 均未動文字（`git diff` 確認兩文件無修改）。

### 2e. Vendor 例外登記與索引
- `vendor/addy-agent-skills/IMPORT_STATUS.md`：在 §Local security patches 之後新增小節「Local security patches — follow-up (Command 02 continued, 2026-12-02, Issue #100)」，含 20 行對照表（★ 標注 3 處漏報）、9 個 pin 版本的核實方式與發布日期、tsc `--package=` 形式的說明，註明“上游若 pin 相同版本可撤銷”。累計口徑同步更新：今後全樹 `diff -r` 應預期 **9 個文件不同（25 行）**（Command 02 的 2 文件 5 行＋本輪 7 文件 20 行），其餘差異仍為漂移信號。
- `docs/host-adaptation.md` 同步（評審意見，見 §6）：例外句由“2 個文件／5 處”更新為“9 個文件／25 處”；指導表 vercel@68.0.0→68.2.0、playwright@1.65.1→1.65.2、prisma@6.19.0→7.10.1（“最後穩定版 6.x”附注改為“最新穩定版 7.x”）；`migrate-check` 段改寫（舊文稱“不是 npm 包”已證偽：同名包確為 npm 上的官方佔位包，見 §1b R-18）。
- 索引：`python3 tools/generate_skill_index.py` 重生（`docs/skill-index.json`，35 skills、34 installable、1 reference-only），`--check` 通過；bundled 副本同步；diff 恰好 5 處 sha256 變更（ci-cd、context-engineering、git-workflow、incremental、performance-optimization 五個 SKILL.md 入口）；checklist 是 reference 文件，不在索引錨定範圍內，無 hash 條目，符合預期。

---

## 3. 修復前後掃描對比

- 修復前（本輪重掃基線，2026-12-02）：vendor 全目錄 100 CRITICAL、57 條、RP1 19 條、覆蓋率 76.5%（39/51）。
- 修復後（驗證員獨立重掃）：vendor 全目錄 100 CRITICAL、**40 條、RP1 2 條**；消失的 17 條按文件＋行號＋match_fingerprint 與 R-01–R-17 逐條對應；仍在的 2 條均為已知 FP（browser-testing :41、deprecation :91），兩文件 `git diff` 為空；其餘 15 類規則計數逐項相同。
- **總分仍為 100 CRITICAL**：剩餘 40 條中 RP1 僅 2 條 FP，其餘為命令 02 已定性的同類誤報／覆蓋缺口（非本輪範圍）；分數不變不代表修復無效（見文首聲明）。
- 7 個改動文件內 grep `npx` 共 20 行，全部帶版本，0 行無版本。

---

## 4. 掃描覆蓋率與掃描器盲區（誠實記錄）

- 覆蓋率與基線相同：76.5%（39/51 組件），partial 文件 12 個、entirely uninspected 0。
- **掃描器對 `--package=` 形式的盲區（/tmp 探針實證，驗證員與評審員各自獨立復現）**：探針 skill 含未 pin 的 `npx --package=@lhci/cli lhci autorun` 與 `npx --package=typescript tsc --noEmit` 時掃描 0 issues（mcp_rug_pull analyzer completed、覆蓋率 100%）；同一文件加一行未 pin 的 `npx tsc --noEmit` 後恰好報 1 條 RP1。結論：掃描器只識別 `npx <包>` 形式，**完全看不到 `--package=` 形式**——6 處 `--package=` pin（5× tsc＋1× lhci）的有效性由 grep＋registry＋live npx 證明，不由重掃證明；14 處 `npx <包>@<版本>` 形式的 pin 由 RP1 消失證明。**未來重掃無法獨立驗證這 6 處，需以 grep＋registry 作為復核手段。**

---

## 5. 功能回歸測試與路由驗證

- 全套測試（逐模塊腳本 `run_suite_modules.sh`，每模塊獨立進程）：**63 模塊、695 tests、0 失敗、32 skipped**；唯一 SKIP 是 Windows-only 的 `test_windows_job_runner`（Linux 下模塊級 SkipTest）。驗證員的回歸日誌經路徑／耗時／臨時哈希歸一化後與基線日誌 diff 為空；26 處 "FAILED" 字樣是測試內模擬失敗路徑的 `[CHEF] qa/studio: FAILED` 輸出行，兩份日誌各 26 處相同，非測試失敗。
- 評審員獨立重跑 3 個模塊：validator 5/5、installer 17/17、chef_runtime 14/14，全部 OK，與基線逐模塊計數一致。
- `tools/generate_skill_index.py --check` 通過（34 installable，1 reference-only）；兩份索引內容相同；35 條目／34 個 skill 名，按 source 分別核對 sha256 與實際 SKILL.md 全部一致（含 5 個改動 skill 的新 sha；interview-me 有 native＋vendor 兩條目，各自對應，未錯配）；改動 SKILL.md 內唯一文件引用 `references/optimization-patterns.md` 存在，路由未失效。
- Skill 自動觸發：無觸發詞／路由表改動（只加版本後綴），觸發面未變；全套測試中的路由／安裝／預檢模塊全部通過。

---

## 6. 獨立評審

- 判定：**FIX_WITH_COMMENTS**（修復本身全部屬實、無實質缺陷；須更正處均為 `docs/host-adaptation.md` 的文檔同步問題，不阻塞合併）。
- 評審親自核查：完整 `git diff`（10 文件、101+/30−，20 處 pin 逐項核對）；FP 判定抽查（R-18、R-00 均成立）；9 個 pin 版本 registry 抽查（HTTP 200，latest 核實，發布日期與 IMPORT_STATUS 逐項一致；5.9.3 為最新穩定 5.x、7.10.1 為最新穩定 7.x，semver 排序核實；live 驗證 `--package=` 形式合理）；獨立重掃（57→40、RP1 19→2，剩餘 2 條與基線指紋完全相同；其餘 38 條非 RP1 以四元組集合比對與基線完全相同）；數字逐項驗算（18 條分布、20 處 pin、9 個版本、695 基線、"9 文件／25 行"累計口徑、索引 35 條目與 5 個新 sha、IMPORT_STATUS 表 20 行）全部正確；範圍核查（diff grep 247/250 為 0，無 Issue #31 BLOCKED 項、無新增功能、無 Windows 配置改動、無掃描繞過）。
- 評審意見（§7）已全部在本 commit 內更正：host-adaptation.md 例外句與三行版本已同步；:138 `migrate-check` 段已改寫（舊文“不是 npm 包”證偽）；IMPORT_STATUS:111 表行在渲染中看似截斷，實為 `${{ secrets… }}` 表達式被遮蓋所致，字節級核實（104 字符、4 個 `|`、6 個反引號、3 單元格齊全）證明該行完整無缺——不是缺陷，記錄於此供後人復核以字符計數為準。

---

## 7. 剩餘未驗證／暫緩項（誠實記錄，不標完成）

- **2 條 RP1 殘留**（browser-testing :41、deprecation :91）：皆為已定性的誤報，掃描器規則精度問題；修復方法是上游掃描器規則改進，不在本輪範圍。文件未動。
- **WP4 口徑未重數**：命令 02 的 55 項口徑未在本輪重數；本輪以 SkillSpector 全目錄重掃的 RP1 計數（19→2）為準。
- **Issue #31 的 BLOCKED 項未動**：#247／#250 等，與本輪無直接關聯，仍 BLOCKED。
- **上游同步**：本次 7 個 vendor 文件改動已在 IMPORT_STATUS.md 登記為有記錄的差異；若上游日後 pin 相同版本，可撤銷補丁恢復逐字節一致。
- 未合 main、未 tag、未發布。等 CHEF 獨立覆核與 cristi 拍板。

## 提交記錄

- 分支：`release/chef-integration-candidate`（PR #103）
- 本次改動文件（12 個）：7 個 vendor skill 文件（ci-cd-and-automation/SKILL.md、code-review-and-quality/references/shared/performance-checklist.md、performance-optimization/references/shared/performance-checklist.md、performance-optimization/SKILL.md、context-engineering/SKILL.md、git-workflow-and-versioning/SKILL.md、incremental-implementation/SKILL.md）、`vendor/addy-agent-skills/IMPORT_STATUS.md`、`docs/skill-index.json`、`skills/chef-orchestrator/references/skill-index.json`（bundled 副本，生成器同步）、`docs/host-adaptation.md`、本文件 `docs/command02-followup-rp1-remediation.md`。
- Commit SHA：見 Issue #100 評論（本文件隨改動同批提交）。
