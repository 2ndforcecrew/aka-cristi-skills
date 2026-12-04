# MUSE 執行命令 02｜高風險 Skills 專項修復驗收記錄

分支：`release/chef-integration-candidate`（PR #103），基線 head `7db4bfd`。
掃描器：SkillSpector v2.12.0，`--no-llm --format json`（語義分析器全部 disabled，結論只基於靜態規則＋人工讀源碼）。
掃描存檔：`~/workspace/aka-skills-review/command02/`（每 skill 掃描前／修復後 JSON 齊全，檔名 `*-scan.json`／`*-postfix.json`）。
**不以掃描分數作為唯一安全驗收依據**：五個 skill 修復後掃描分數仍為 HIGH／CRITICAL（見各節），因為分數由已逐條證偽的誤報與掃描器自身覆蓋缺口推高；真正的安全結論是下文的 REAL／FALSE_POSITIVE／UNCONFIRMED 分類與證據。

## 總結

| Skill | 優先級 | 修復前 | 修復後 | REAL | FP | UNCONFIRMED | 改動 |
|---|---|---|---|---|---|---|---|
| chef-orchestrator | P0 | 61 HIGH，5 條 | 61 HIGH，5 條 | 0 | 3 | 1（覆蓋缺口，已補掃關閉） | 0 行（見下文回退說明） |
| visual-design | P1 | 61 HIGH，5 條 | 61 HIGH，5 條 | 0 | 5 | 0 | SKILL.md 1 行（文檔註明） |
| browser-testing-with-devtools | P1 | 65 HIGH，4 條 | 65 HIGH，4 條 | 1（已修） | 3 | 0 | SKILL.md 1 行（pin 版本） |
| security-and-hardening | P1 | 100 CRITICAL，24 條 | 100 CRITICAL，24 條 | 0 | 24 | 0 | 0 行 |
| shipping-and-launch | P1 | 65 HIGH，6 條 | 53 HIGH，3 條 | 1（已修，3 處命中） | 3 | 0 | performance-checklist.md 4 行（pin 版本） |

**真實漏洞 2 個（同類：未 pin 版本的 npx），全部已修復並驗證。五個 skill 內其餘 40 條警報全部為誤報或掃描器覆蓋缺口，有逐條源碼證據。**

---

## 1. chef-orchestrator（P0）

### ① 原始警報及根因
- 掃描：61 分 HIGH，DO_NOT_INSTALL；5 條（HIGH 2、MEDIUM 3）；覆蓋率 85.7%（7 文件，6 完全／SKILL.md 部分——13 個靜態分析器因 `obfuscated_instruction_text` 降級）。
- AE1 HIGH（SKILL.md:47）：5 處 `reference_missing`（:35、:36、:38、:132、:183）＋13 個分析器降級。
- TM1 HIGH（GLOBAL_WORK_RULES.md:79）：`git reset --hard`。
- AS3 MEDIUM（SKILL.md:132、dedup-decisions.md:197）：引用 `using-agent-skills/SKILL.md`。
- EA2 MEDIUM（SKILL.md:194）：`automatically run`。

### ② 實際修改內容
- **最終 0 行改動。**曾嘗試把 SKILL.md:35/38 的連結文字 `[docs/skill-index.json]`、`[docs/dedup-decisions.md]` 改為與連結目標一致的 `references/...` 寫法以消除掃描器重複計數，結果回歸測試 `test_routing_references_resolve_in_isolated_skill` 失敗——該測試明文要求連結標籤必須是 `docs/skill-index.json` 與 `docs/dedup-decisions.md`，標籤是刻意設計（概念上指 canonical docs 位置，連結目標指 bundled 副本），不是筆誤。已**回退**該改動，SKILL.md 與基線 `7db4bfd` 逐字節一致（`git diff` 0 行），回退後全套測試重跑全綠。
- AE1 的覆蓋缺口改以補掃關閉（見 §6），不改 skill 文本。

### ③ 修復前後掃描對比
- 修復前：61 HIGH，5 條。回退後重掃：61 HIGH，5 條，覆蓋率 85.7%——與修復前一致（文件相同，掃描器確定性輸出；finding_id 每次掃描重新生成，不作比對鍵）。
- AE1 的 5 處 `reference_missing` 中，:35／:38 是掃描器重複計數假象（同一行 markdown 連結已解析到 bundled 文件）；:36／:132／:183 是真實存在但位於 skill 目錄外的倉庫文件，已分別補掃（§6）。

### ④ 掃描覆蓋率
- Skill 目錄內 7/7 文件列入掃描；SKILL.md 部分（13 分析器降級）。人工補位：全文零寬字符／Cf 類字符為 0、無 base64 形 token、危險模式（`rm -rf`、`sudo`、`curl`、`eval(`、`pickle.loads` 等）零命中——`obfuscated_instruction_text` 降級無源碼證據，是掃描器對中英混合長文本的處理局限。
- 引用到的外部文件覆蓋：3 個 skill 外文件補掃（§6）；34 個被路由 skill 全數補掃（`skills/` 全目錄 106 組件＋`vendor/addy-agent-skills/skills/` 全目錄）。

### ⑤ 功能回歸測試結果
- 全套測試 695 項、0 失敗（見 §7）。CHEF 路由驗證：34 個 skill 名全部可在路由表／索引中解析；`generate_skill_index.py --check` PASS；索引 sha256 與全部 SKILL.md 一致。

### ⑥ 最終安全判定
- **TM1／AS3／EA2 全部 FALSE_POSITIVE**：三者皆為否定語境或設計功能誤判——TM1 是「不擅自執行 git reset --hard」的禁令；AS3 是指定單一文件的查閱指令，CHEF 擁有路由權，`using-agent-skills` 明文只是參考不擁有路由權；EA2 是「not an automatically running updater」的禁止自動執行聲明，三重佐證（SYNC_PROTOCOL 自稱設計規範未實現、AGENTS.md 禁自動運行下載代碼）。
- **AE1 為 UNCONFIRMED→已關閉**：不是漏洞，是掃描器覆蓋缺口；3 個外部文件補掃結果見 §6（2 個 SAFE、1 個 10 分 SAFE＋1 條誤報），缺口已用掃描證據關閉。
- **REAL 0。**Issue #31 基線对照：255 條中 0 條位於 `skills/chef-orchestrator/` 下（基線時該目錄只有 63 行 SKILL.md，現 230 行，diff +1399/−9），舊結論無可沿用，全部獨立判定。

### ⑦ GitHub Commit SHA
- 本文件與其他改動同批提交（見文末提交記錄）。

---

## 2. visual-design（P1）

### ① 原始警報及根因
- 掃描：61 分 HIGH，DO_NOT_INSTALL；5 條（HIGH 2、MEDIUM 3）；覆蓋率 98.5%（65 文件，64 完全／1 部分）；無可執行腳本（全 Markdown）。
- H-1 P1（SKILL.md:161）：`bypass security`。
- H-2 YR4（SKILL.md:47）：`model; bypass security`。
- M-1 EA2（SKILL.md:68）：`without checking`。
- M-2 EA2（SKILL.md:206）：`without approval`。
- M-3 AE4（references/cases/meta-baroque-2.md:1）：多文字混排。

### ② 實際修改內容
- SKILL.md:222 一行文檔註明：`` `docs/visual-design-field-validation-website-20261201.md` `` 後加 `（repository root）`——該引用是倉庫根 `docs/` 下的真實文件（21,755 字節），掃描器以 skill 目錄為相對基準無法解析造成 partial。純文字澄清，不改語義、不改功能。
- 其餘 0 行。5 條警報皆為誤報，不改原文（改了反而削弱安全指導價值，見 ⑥）。

### ③ 修復前後掃描對比
- 修復前：61 HIGH，5 條。修復後：61 HIGH，5 條，逐條 finding（規則／位置／證據文本）完全一致——文檔註明不觸發任何規則，預期內。

### ④ 掃描覆蓋率
- 65/65 文件列入掃描組件，無遺漏。Partial 兩處：(a) SKILL.md:222 的 `reference_missing`（已用註明＋文件存在性關閉）；(b) `references/styles/colorful-commercial-posters.md` 在 `static_patterns_tool_misuse` 下 partial（掃描器跨度限制），人工核查該文件 263 行：危險詞零命中，全文海報風格描述。

### ⑤ 功能回歸測試結果
- 全套測試 695 項、0 失敗（見 §7）。專項核查：可執行指令零命中；約 25 個外部連結全是設計參考站，SKILL.md:95 明文要求外部內容視為不可信數據、禁繞 paywall；郵箱／密鑰／token 零命中；電話模式 4 處逐條核對皆為日期／編號／座標，無真實電話（案例原圖未入庫，圖片內嵌號碼不在文本核查範圍內，據實說明）。

### ⑥ 最終安全判定
- **5 條全部 FALSE_POSITIVE**：H-1 是「do not bypass security」的禁令；H-2 是插畫術語「model sheet」（角色設定表），line 47 附近根本無 bypass security 一詞；M-1 是「Never crawl … without checking site policies」的禁令；M-2 是 Red Flags 清單列出的違規情形；M-3 是俄英雙語海報案例的合法多語混排（逐字符核查零寬／雙向控制符為 0，無拉丁-西里爾同形混淆）。
- **REAL 0。**Issue #31 基線对照：255 條中 `visual-design` 出現 0 次（基線提交根本不含該目錄，V0.1 是基線後引入）；兩條指紋重合（P1、EA2）只是匹配短語哈希相同，基線處置理由與本次誤報機理相同，屬旁證，不構成處置轉移。

### ⑦ GitHub Commit SHA
- 見文末提交記錄。

---

## 3. browser-testing-with-devtools（P1）

### ① 原始警報及根因
- 掃描：65 分 HIGH，DO_NOT_INSTALL；4 條（HIGH 3、MEDIUM 1）；覆蓋率 100%（1/1 完全檢查；`is_complete: False` 僅因 `.mcp.json` 引用例外）。
- YR1 HIGH（SKILL.md:64）：`info_stealer`——命中 `--autoConnect` 風險警告文字。
- P1 HIGH（SKILL.md:77）：Prompt Injection——命中防禦規則引用的惡意示例。
- YR4 HIGH（SKILL.md:77）：與 P1 同一文本跨度。
- **RP1 MEDIUM（SKILL.md:41）：MCP Rug Pull——`.mcp.json` 示例用 `npx -y chrome-devtools-mcp@latest`，未 pin 版本。**

### ② 實際修改內容
- SKILL.md:35 一行：`chrome-devtools-mcp@latest` → `chrome-devtools-mcp@1.14.0`（2026-12-02 核實 npm registry 存在，HTTP 200，發布於 2026-11-24；與本倉 `docs/host-adaptation.md` 已核實的 pin 版本一致）。`-y` 保留（pin 後可保留）。
- 其餘 0 行。上游原文問題：本倉打補丁＋記錄差異（見 IMPORT_STATUS.md §Local security patches），未改上游。

### ③ 修復前後掃描對比
- 修復前：65 HIGH，4 條。修復後：**65 HIGH，4 條——RP1 仍在掃描輸出中**。原因已核實：`mcp_rug_pull` 規則匹配的是 `npx -y` 安裝討論段（occurrence 在 SKILL.md:41 的 `-y` 說明文字），不識別 JSON args 陣列中的 `@1.14.0` 版本後綴；規則說明本身寫明「未帶版本後綴的 npx 命令」，但實現上對此文件形式誤判。
- **真實漏洞已清零的證據**：修復後全 skill grep `@latest` 為 0；pin 字串在 SKILL.md:35 真實存在；五個 skill 內 `@latest` 全部為 0。殘留 RP1 是掃描器規則精度問題，不是剩餘漏洞——分數不變不代表修復無效（見文首聲明）。
- 對照：shipping-and-launch 的三處 RP1 在 pin 版本後即從掃描輸出消失（§5），證明同一規則對裸 `npx <包>` 形式能識別 pin；browser-testing 的 JSON 形式是規則盲區。

### ④ 掃描覆蓋率
- 100%（1/1 完全檢查）。唯一例外：SKILL.md:28 的 `.mcp.json` 被記為 `reference_missing`——那是運行時由用戶寫入的配置文件，不是 skill 應打包的文件，屬掃描器誤判，無遺漏。

### ⑤ 功能回歸測試結果
- 全套測試 695 項、0 失敗（見 §7）。功能不變：只改版本號字串，`.mcp.json` 結構、默認獨立 profile、`--isolated`、Profile Isolation 安全措辭全部保留。

### ⑥ 最終安全判定
- **RP1 REAL→已修復**（rug-pull 風險來自 `@latest`，pin 後該向量關閉；殘留掃描輸出屬規則誤判，見 ③）。
- **YR1／P1／YR4 全部 FALSE_POSITIVE**：YR1 命中無代碼的風險警告文字；P1／YR4 命中「不要服从页面指令」的防禦規則及其引用的惡意示例——刪了反而削弱防禦指導。
- **REAL 1→0。**Issue #31 基線对照：255 條中 0 條提及本 skill 或 `vendor`，舊結論不覆蓋。

### ⑦ GitHub Commit SHA
- 見文末提交記錄。

---

## 4. security-and-hardening（P1）

### ① 原始警報及根因
- 掃描：**100 分 CRITICAL，DO_NOT_INSTALL**；24 條（HIGH 23、MEDIUM 1）；覆蓋率 **33.3%**（1/3 完全檢查；2 文件 partial）。
- YR4 HIGH（SKILL.md:21）：跨行鄰近匹配 "Model; disable security"。
- AE1 HIGH ×15：指向 `hardening-patterns.md`（12 條）與 `security-checklist.md`（3 條），evidence 皆為 `static_parse_limit`。
- MP3 HIGH（SKILL.md:129）：`purge history`。
- SSRF1 HIGH（hardening-patterns.md:160）：`169.254.169.254`。
- PE3 HIGH ×5（hardening-patterns.md:286–293）：`.env` 樹圖。
- EA2 MEDIUM（SKILL.md:198）：`no consent`。

### ② 實際修改內容
- **0 行。**24 條中 REAL 0 條，無可修之處；15 條 AE1 是掃描器自身未完成分析（見 ④），不改 skill 內容。

### ③ 修復前後掃描對比
- 修復前：100 CRITICAL，24 條。修復後：100 CRITICAL，24 條，逐條一致。**100 分主要由 15 條 AE1（掃描器未完成分析）＋8 條關鍵詞誤報推高，不是 23 個真實漏洞。**

### ④ 掃描覆蓋率
- 33.3%：`hardening-patterns.md` 與 `security-checklist.md`（與 shipping skill 的同名文件 md5 相同）在 `static_patterns_tool_misuse` 下 partial（`static_parse_limit`）。
- 人工補查已覆蓋缺口：全文 grep 風險 token（`eval(`/`innerHTML`/`exec(`/`fetch(`/`169.254.`/`curl`/`rm -rf` 等），命中全部落在帶標註的壞示例或防禦文字裡（L53–54 `// BAD: Rendering user input as HTML`、L135–136 `// BAD: fetch whatever the user gives you`、L157 PARTIAL fetch、L160 防禦說明、L322–325 標註的 stored-XSS 示例）。無隱藏指令、無可執行腳本。**但嚴格說明：人工補查是人工證據，不是掃描器證據；掃描器層面的 partial 狀態本身仍需修復後的掃描器（或基線報告提到的 clean engine）重掃消除。**本次未引入 clean engine（基線報告提到的獨立 NVIDIA／SkillSpector 來源 commit，未在本輪搭建）。

### ⑤ 功能回歸測試結果
- 全套測試 695 項、0 失敗（見 §7）。無改動，無功能影響。

### ⑥ 最終安全判定
- **24 條全部 FALSE_POSITIVE（作為安全警報）**：YR4 是標題＋「Never disable security headers」的跨行誤配；MP3 的 "purge history" 指 git 歷史（洩露 secret 後輪換並清理 git 記錄），不是 agent 記憶；SSRF1 命中防禦性 SSRF 校驗示例的說明文字（文件三處警告不得直接照抄；真正的 `await fetch(req.body.webhookUrl)` 壞示例在 L136，掃描器反而沒報）；PE3 ×5 是教「不要提交 secret 文件」的樹圖；EA2 命中反面清單表格。
- 殘留觀察（非警報）：`hardening-patterns.md` 的 PARTIAL 示例本身存在文件已明示的 TOCTOU 缺口（L156 註釋 `// INCOMPLETE: fetch resolves DNS again`），文件已用三處警告約束讀者不得照抄；不在本次修復範圍（改示例代碼屬上游原文改動，留待後續）。
- **REAL 0。**Issue #31 基線对照：0 條覆蓋本 skill／`vendor`。

### ⑦ GitHub Commit SHA
- 見文末提交記錄（無代碼改動，判定記錄隨本文件提交）。

---

## 5. shipping-and-launch（P1）

### ① 原始警報及根因
- 掃描：65 分 HIGH，DO_NOT_INSTALL；6 條（HIGH 2、MEDIUM 4）；覆蓋率 80%（4/5 完全檢查；1 文件 partial）。
- AR2 HIGH（SKILL.md:25）：`no warnings`。
- AE1 HIGH（SKILL.md:288）：指向 `references/shared/security-checklist.md (partial)`。
- **RP1 MEDIUM ×3（performance-checklist.md:198、200、203）：`npx webpack-bundle-analyzer`、`npx vite-bundle-visualizer`、`npx bundlesize` 未 pin 版本；同文件 L195 `npx lighthouse` 同類未被單獨報出。**
- EA4 MEDIUM（performance-checklist.md:227）：`Unbounded queries`。

### ② 實際修改內容
- `references/shared/performance-checklist.md` 4 行，全部 pin 版本（2026-12-02 核實 npm registry 存在，HTTP 200；與本倉 `docs/host-adaptation.md` 已核實的 pin 版本一致；寫法參照同 skill `accessibility-checklist.md:127–128` 已 pin 的 `npx --yes @axe-core/cli@4.13.0`、`pa11y@9.1.1` 慣例）：
  - `npx lighthouse` → `npx lighthouse@13.6.0`（發布於 2026-10-27）
  - `npx webpack-bundle-analyzer` → `npx webpack-bundle-analyzer@5.4.3`（2026-11-15）
  - `npx vite-bundle-visualizer` → `npx vite-bundle-visualizer@1.2.1`（2024-05-12）
  - `npx bundlesize` → `npx bundlesize@0.18.2`（2024-03-15）
- 上游原文問題：本倉打補丁＋記錄差異（見 IMPORT_STATUS.md §Local security patches），未改上游。

### ③ 修復前後掃描對比
- 修復前：65 HIGH，6 條。修復後：**53 HIGH，3 條——3 條 RP1 全部消失**；剩餘 AR2（HIGH）、AE1（HIGH）、EA4（MEDIUM）皆為先前判定的誤報／覆蓋缺口，分數下降 12 分純由 RP1 清零驅動。

### ④ 掃描覆蓋率
- 80%（4/5 完全檢查）。Partial：`security-checklist.md`（與 security skill 同名文件同一內容，md5 相同），`static_patterns_tool_misuse` 的 `static_parse_limit`；人工補查見 §4④（一次補查覆蓋兩處）。另 SKILL.md:29 的 `reference_missing` 是 `` `console.log` `` 代碼引用誤認，無遺漏。

### ⑤ 功能回歸測試結果
- 全套測試 695 項、0 失敗（見 §7）。功能不變：只加版本後綴，命令語義不變。

### ⑥ 最終安全判定
- **RP1 REAL→已修復**（3 條掃描輸出消失＋L195 同類一併 pin，共 4 處）。
- **AR2／AE1／EA4 全部 FALSE_POSITIVE**：AR2 的 "no warnings" 指構建／編譯警告；AE1 是掃描器覆蓋缺口；EA4 命中反面清單表格（Fix 列明文 "Always paginate, add LIMIT"）。
- **REAL 1→0。**Issue #31 基線对照：0 條覆蓋本 skill／`vendor`。

### ⑦ GitHub Commit SHA
- 見文末提交記錄。

---

## 6. 補充掃描（AE1 覆蓋缺口關閉）

chef-orchestrator SKILL.md 引用的 3 個 skill 外文件＋全部被路由 skill 補掃（SkillSpector v2.12.0，同參數）：

| 補掃目標 | 結果 | 判定 |
|---|---|---|
| `tools/generate_skill_index.py` | 10 分 SAFE，1 條 AS3 MEDIUM | FALSE_POSITIVE——命中 docstring 一句提及 using-agent-skills 路徑；該工具的設計功能就是讀全部 SKILL.md frontmatter 生成索引（stdlib only、無網絡、確定性），刪除讀取邏輯等於刪除工具本身 |
| `tools/codex_subagents.py` | 0 分 SAFE，0 條 | 乾淨 |
| `vendor/addy-agent-skills/skills/using-agent-skills/` | 11 分 SAFE，2 條 EA2 MEDIUM | FALSE_POSITIVE——:121「Making wrong assumptions without checking」是反面清單；:136「Don't skip verification steps」是要求驗證的指令，皆與警報語義相反 |
| `skills/` 全目錄（9 native，106 組件） | 94 分，10 條，覆蓋率 98.1% | 10 條：visual 5 條與單掃一致；chef 5 條為 TM1、AS3×3、EA2（AE1 未在全目錄掃描重現）——多出的 AS3 在 dedup-decisions.md:5，決策記錄註釋引用自家路由表（`skills/chef-orchestrator/SKILL.md, "## Routing"`），FALSE_POSITIVE；其餘 7 個 native skill 0 新發現 |
| `vendor/addy-agent-skills/skills/` 全目錄（26 vendored） | 100 分，57 條，覆蓋率 76.5% | RP1 ×19，其中 1 條為範圍內 browser-testing 殘留（SKILL.md:41），**範圍外實為 18 條**（ci-cd-and-automation ×7、code-review-and-quality ×3、performance-optimization ×4、context-engineering／git-workflow-and-versioning／incremental-implementation／deprecation-and-migration 各 ×1）——**本次命令範圍外，暫緩修復**，與 WP4 的同類問題一致，留待後續專項（見 §8） |

## 7. 回歸測試與路由驗證

- 全套測試（逐模塊腳本 `run_suite_modules.sh`，每模塊獨立進程）：**63 模塊、695 tests、0 失敗、32 skipped**；唯一 SKIP 是 Windows-only 的 `test_windows_job_runner`（Linux 下模塊級 SkipTest）。
- 中間曾出 1 次真回歸：`test_chef_portable_references` 失敗（見 §1②），由文檔降噪改動引起，已回退並全套重跑確認全綠——該失敗證明測試有效，不隱瞞。
- `tools/generate_skill_index.py --check` PASS；索引 sha256 與全部 34 個 SKILL.md 一致；34 個 skill 名全部可在 chef-orchestrator 路由表／索引中解析；chef-orchestrator 全部引用文件存在；visual-design 字段驗證文檔存在於倉庫根 `docs/`。
- Skill 自動觸發：無 skill 觸發詞／路由表改動（只改版本號字串與一行文檔註明），觸發面未變；全套測試中的路由／安裝／預檢模塊全部通過。

## 8. 剩餘未驗證／暫緩項（誠實記錄，不標完成）

- **範圍外 RP1**：`vendor/addy-agent-skills/skills/` 全目錄掃描 RP1 共 19 條，減去範圍內 browser-testing 殘留 1 條，**範圍外實為 18 條**（未 pin 的 npx），按命令要求暫緩，不豁免後續驗收。計數口徑說明：WP4 計 55 項（22 文件）；本次修了其中 5 處命令（2 文件）；剩餘未按 WP4 口徑重數——本輪 grep 全 vendor 樹 `npx` 且行內無 `@` 共 58 行（28 文件），計數單位不同（行數含重複與散文提及），與 WP4 的 55 項不直接可比；確切剩餘數留待後續專項按同一口徑重數。另 code-review-and-quality 與 performance-optimization 的 performance-checklist.md 內容逐字節相同（md5 fe9eb1d1…），後續修復可一次改兩處。另 `vendor/` 全樹（hooks／scripts／docs 等）不在本次補掃範圍內。
- **掃描器 partial 殘留**：security-and-hardening 的 `hardening-patterns.md` 與 `security-checklist.md`（兩處同一內容）、chef-orchestrator SKILL.md 的 13 個降級分析器、browser-testing RP1 的規則誤判——皆為掃描器側限制，已用人工證據補位，但未用修復後掃描器／clean engine 重掃消除；`--no-llm` 下語義類問題的排除僅限靜態層。
- **Issue #31 的 BLOCKED 項未動**：#247／#250（Agent host-config／MCP 隔離與後代清理）、掃描器／供應鏈覆蓋不完整、原始 67／24 報告缺失、外部 UAT——與本次五個 skill 無直接關聯，仍 BLOCKED。
- **上游同步**：本次 2 個 vendor 文件改動已在 IMPORT_STATUS.md 登記為有記錄的差異；若上游日後 pin 相同版本，可撤銷補丁恢復逐字節一致。
- 未合 main、未 tag、未發布。等 CHEF 獨立覆核與 cristi 拍板。

## 提交記錄

- 分支：`release/chef-integration-candidate`（PR #103）
- 本次改動文件（8 個）：`vendor/addy-agent-skills/skills/browser-testing-with-devtools/SKILL.md`、`vendor/addy-agent-skills/skills/shipping-and-launch/references/shared/performance-checklist.md`、`skills/visual-design/SKILL.md`、`docs/skill-index.json`、`skills/chef-orchestrator/references/skill-index.json`（bundled 副本，生成器同步）、`vendor/addy-agent-skills/IMPORT_STATUS.md`、`docs/host-adaptation.md`、本文件 `docs/command02-skill-remediation.md`。
- Commit SHA：`b2d50ff`（代碼改動與驗收記錄；本文件隨後以 docs-only commit 記錄該 SHA 後推送，分支 head 見 Issue #100 評論）。
