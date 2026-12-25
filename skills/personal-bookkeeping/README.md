**繁體中文** | [English](README.en.md)

[← 返回首頁](../../README.md)

# personal-bookkeeping

BookKeeping 個人記帳。用 AI 加上 Google Workspace（Drive、Sheets、Gmail；Gemini 另可用 Keep）記帳與產報表，資料留在使用者自己的 Google 帳號。

技能本身不綁定任何個人帳號或試算表 ID。發行版只保留佔位符 `{{環境檔ID}}`，安裝提示詞會在使用者的 Drive 建立「環境」試算表後再填入。

英文說明見 [README.en.md](README.en.md)，英文流程見 [`SKILL.en.md`](SKILL.en.md)。英文 OG 總覽卡在 [`en/`](en/) 目錄。

## 為什麼做這個專案

軟體開發進入新的時代。以前是公開原始碼，讓人下載安裝；現在 AI 能自己寫程式，可以改成**公開設計**：公開概念、設計想法和參考設計，讓每個人的 AI agent 依這些大要，做出適合自己環境的版本。

為什麼拿記帳來示範：在這個 repo 裡，只有它稱得上一個系統，有暫存、帳本、憑證三個資料層，加上每天凌晨無人值守的排程；其他都只是提示詞分享。我們相信，付費的大語言模型加上免費的資源，就能做出相當好用的應用。

- **直接用參考設計：**用 Google 服務的人，照下面「怎麼用」安裝。
- **做自己的版本：**把系統 README 與系統設計文件交給你的 AI agent，請它依你用的平台改寫。完整說明見 [`zh-TW/README_2612251436.md`](zh-TW/README_2612251436.md) 的「為什麼做這個專案」與「使用其他 AI agent」。

## 總覽卡

![系統目的與 Workspace 角色](zh-TW/OG_01_System_Purpose_and_Workspace_Roles_2612211316.jpg)

![每天怎麼記帳](zh-TW/OG_02_Daily_Bookkeeping_Workflow_2612191727.jpg)

![凌晨 01:00 自動排程](zh-TW/OG_03_Nightly_0100_Schedule_2612190955.jpg)

![使用者會獲得什麼](zh-TW/OG_04_What_You_Get_2612190955.jpg)

英文總覽卡：

- [OG_01 Purpose and Google Workspace](en/OG_01_Purpose_and_Google_Workspace_2612211316.jpg)
- [OG_02 How to Log Expenses](en/OG_02_How_to_Log_Expenses_2612191727.jpg)
- [OG_03 Daily 01:00 Schedule](en/OG_03_Daily_0100_Schedule_2612190957.jpg)
- [OG_04 What You Get](en/OG_04_What_You_Get_2612190957.jpg)

## 這個技能做什麼

- **兩段式記帳**：白天把文字或收據快速寫進暫存區；每天 01:00 排程批次寫進年度帳本，並對 Gmail、產報表。
- **熱／冷參數分離**：日常記帳直接使用 Skill 快取的環境檔、暫存區與 ReceiptInbox ID，不重讀環境檔與 rules；查帳、匯入、產報表等冷路徑才載入完整參數。
- **收據檔名先行**：先產生固定格式檔名，照片上傳與 Keep／暫存試算表寫入平行進行；收據先進跨年共用的 ReceiptInbox，夜間再搬入該年度憑證目錄。
- **公開與私人分離**：Design 只放含佔位符的公開範本；填好 ID 的 Skill、排程與生效 rules 放在私人 Deployment。
- **零心算**：加總、結餘、分類小計與預算剩餘都從帳本公式讀出，不自己算。
- **環境檔**：所有檔案 ID 只寫在記帳根目錄的「環境」試算表。打不開或類型不對就停下來回報。
- **固定範本報表**：週報、月報、年報只替換 HTML 範本裡的資料區，三份各看不同重點（見下方「報表範例」），手機優先、字級放大、支援深色模式。數字抄漏或抄錯時，報表會顯示錯誤。年報不帶整年明細，品項排行、訂閱、待修清單由帳本的「年報彙整」分頁算好；這個分頁可見、有「僅警告」保護，平常也能看。AI 分析的目的是幫使用者改善花費，每題一行結論加最多三點條列。
- **不重複入帳**：每筆都帶來源編號（Gmail 郵件 ID 或暫存編號），寫進帳本 O 欄「來源編號」。同一個來源只會入帳一次，排程重跑也不會重複。內容一樣但來源不同的扣款（例如同一天自動加值又升級方案）照常入帳，只標「疑似重複」提醒，不會自動刪。
- **資料量大也不拖慢**：重複判斷用隱藏分頁「重複」查表，不用整欄逐列比對。在 Google 試算表實測 1 萬筆、3 萬筆仍正常；帳本仍用整欄參照，沒有固定列數上限。
- **不覆蓋舊檔**：產出檔名加 `_YYMMDDhhmm`；舊版移進同一層的 `phasedOut/` 就算淘汰，能改名時再加 `old_` 前綴。

## 報表範例

用假資料產生的手機畫面（寬 390 點），每份報表放第一頁與 AI 分析。三份報表都把 AI 分析放最上面，目的不是檢查有沒有記錯，而是看清錢花到哪裡、下次怎麼改善。▲ 紅色代表花得比較多，▼ 綠色代表比較少。

- **週報：錢花在哪。** 食衣住行育樂的比例與金額、和前 4 週平均比、各類別花最多的品項、每天與近 5 週支出。不放收入與結餘。
- **月報：最大花費與三個月比較。** 單筆最大 10 筆、累計花最多的品項、類別和前兩個月比較、本月訂閱；沒有預算；明細依類別收合。
- **年報：全年與去年比較。** 各類別全年總計與去年比較、每月和去年同月比較（單筆一萬以上另外標色）、單筆大額前 10 筆、各項訂閱全年累計。

| | 第一頁 | AI 分析 |
| --- | --- | --- |
| 週報 | <img src="zh-TW/Report_Weekly_1_Overview_2612210100.png" width="260"> | <img src="zh-TW/Report_Weekly_2_AI_Analysis_2612210100.png" width="260"> |
| 月報 | <img src="zh-TW/Report_Monthly_1_Overview_2612210100.png" width="260"> | <img src="zh-TW/Report_Monthly_2_AI_Analysis_2612210100.png" width="260"> |
| 年報 | <img src="zh-TW/Report_Yearly_1_Overview_2612210100.png" width="260"> | <img src="zh-TW/Report_Yearly_2_AI_Analysis_2612210100.png" width="260"> |

英文版畫面在 [README.en.md](README.en.md#report-examples)。各報表的呈現重點與前期資料從哪來，見系統 README [`zh-TW/README_2612251436.md`](zh-TW/README_2612251436.md) 的「報表範例與呈現重點」。

## 事前準備

- Google 帳號，且助理已連上 Google Drive、Sheets、Gmail（中文版文件都是 .md，不必連 Google 文件；英文版 `en/` 還沒改，仍需 Docs）。
- 使用 Gemini 時可另開 Google Keep；其他模型改寫記帳根目錄的暫存試算表。
- 把本目錄的 `zh-TW/`（或 `en/`）檔案放進 Google Drive 的 `BookKeeping/Design/`，再依安裝提示詞完成環境檔、Skill 與每日排程。

## 怎麼用

把本目錄的 [`SKILL.md`](./SKILL.md) 交給助理讀取並安裝成技能。

- **日常記帳建議**：每次開啟新對話時，建議主動呼叫技能 `@personal-bookkeeping`，再打字（例如「Costco 500」、「午餐 120」）或上傳收據照片。

> [!TIP]
> **⚡ 使用 Google Keep 加速（推薦）**
> 如果你的環境支援 Google Keep（例如 Gemini），**強烈建議在呼叫技能時一併加上 `用 Keep`（範例：`@personal-bookkeeping 用 Keep`）**，第一輪就會立刻啟用 Keep 暫存，**寫入速度比暫存試算表快非常多**。

第一次安裝請從繁中系統 README [`zh-TW/README_2612251436.md`](./zh-TW/README_2612251436.md) 開始，再把 [`zh-TW/Setup_Prompt_2612251436.md`](./zh-TW/Setup_Prompt_2612251436.md) 整段貼給助理。英文安裝見 [`en/README_2612251436.md`](./en/README_2612251436.md) 與 [`en/Setup_Prompt_2612251436.md`](./en/Setup_Prompt_2612251436.md)。

用 Gemini 安裝時，請用**網頁版 Gemini** 進行系統佈建：Gemini 不同版本對掛載工具的實作不同，Android 版讀完設計文件後無法自動建立排程，需要使用者自己輸入排程；網頁版則可以自動建立排程。

### 從舊版升級

這次（2612211256）中文版的文件全部改成 .md，不再用 Google 文件。

1. 把 `zh-TW/` 的新版檔案放進 Design（舊版移進 Design/phasedOut），再重跑新版 [`Setup_Prompt_2612251436.md`](./zh-TW/Setup_Prompt_2612251436.md)。
2. 安裝提示詞會把 Deployment 裡原本的 rules Google 文件轉成 `rules_YYMMDDhhmm.md`，原檔移進 Deployment/phasedOut；環境檔拿掉「規則文件ID」，改成「規則檔名開頭 = rules_」，以後一律讀 Deployment 裡版號最新的 rules_。
3. Skill 與每日排程照安裝提示詞換成 Deployment 裡的新版。新版 Skill 多了第 5A 節「修改或刪除一筆記錄」。帳本、報表範本與填報表腳本都不變。

## 換到其他 AI

參考設計用 Google 服務實作，但設計本身不綁定平台。系統分成 LLM 加上三個資料層（暫存、帳本、憑證），換平台時只換對應的那一層，夜間流程、公式與報表的做法不變。

**設計前提：**LLM 用付費方案，其餘各層盡量用免費資源。

**各層要確認的事：**

- **LLM（付費）：**要能連接各層的服務，能建立排程，而且排程要能無人值守執行，不會停下來等人核准。
- **暫存（免費、快、只附加）：**白天只用附加的方式記下輸入，要夠快。
- **帳本（免費、試算表）：**要用會自己重算公式的線上試算表，不要讓 AI 自己產生和維護一整年的 xlsx。連接器要能寫入儲存格範圍。
- **憑證（免費空間）：**要有地方放收據照片。

| AI | 暫存 | 帳本 | 憑證 | 狀態 |
| --- | --- | --- | --- | --- |
| Gemini | Google Keep（參考設計）；也可改 Baserow | Google Sheets | Google Drive | Keep 版已上線；Baserow 要從網頁版 Connected Apps 自加 MCP |
| Grok、GPT | Baserow | 免費 Google 帳號的 Google Sheets | 免費 Google 帳號的 Google Drive | Grok 已實測可直接寫 Google Sheet 儲存格；GPT 儲存格寫入未實測 |
| Claude | 暫存試算表（參考設計）；不用 Google 時用 Baserow | Google Sheets；不用 Google 時用 Claude Sheets | Google Drive；不用 Google 時用 Dropbox 或免費 Google 帳號 | 參考設計可直接跑；不用 Google 的組合未實測 |

**注意：**

- Grok、GPT 的替代方案是 Zoho Sheet 加 Dropbox；Zoho Sheet 沒有 QUERY 函數，帳本範本有 5 個公式要改寫。
- Claude Sheets 當帳本同樣沒有 QUERY，5 個公式要改寫；公式很重時可能逾時（#TIMEOUT!）。也不建議拿 Claude Sheets 當暫存：它沒有附加功能，每筆要先讀再寫，記帳會變慢。
- 未實測的組合，請依你自己的實測結果調整。

完整說明見系統 README 的 [「使用其他 AI agent」](zh-TW/README_2612251436.md#使用其他-ai-agent)。

## 使用案例

![UC1 初始安裝](zh-TW/UC1_Initial_Setup_2612202002.png)

![UC2 文字記帳](zh-TW/UC2_Text_Entry_2612202002.png)

![UC3 照片記帳](zh-TW/UC3_Photo_Entry_2612202002.png)

![UC4 夜間排程](zh-TW/UC4_Nightly_Run_2612202002.png)

![UC5 儀表板](zh-TW/UC5_Dashboards_2612202002.png)

中文版 Mermaid 原始碼見 [`zh-TW/UC_Diagrams_2612211256.md`](zh-TW/UC_Diagrams_2612211256.md)；英文版圖與 Mermaid 原始碼放在 [`en/`](en/)。

## 檔案索引

### 技能入口

| 檔案 | 說明 |
| --- | --- |
| [`SKILL.md`](SKILL.md) | 繁體中文技能本體 |
| [`SKILL.en.md`](SKILL.en.md) | English skill |
| [`LICENSE`](LICENSE) | MIT + NO CLAUDE License（MITNC-1.0），作者 Chang, Chong Yie（https://github.com/chongyie） |

**維護：** `SKILL.md` 與 `SKILL.en.md` 的內文由兩份 Skill 定義檔產生，不要直接改。改 Skill 只改最新的 Skill 定義檔，再在 repo 根目錄執行 `python3 tools/sync_skill.py`；只想檢查是否一致就加 `--check`。開頭的 name／description 會保留 SKILL.md 原本的。定義檔一律保留 `{{環境檔ID}}`、`{{暫存試算表ID}}`、`{{憑證收件匣ID}}` 與英文對應佔位符，填了真的 ID 程式會停下來。

### 繁體中文（`zh-TW/`）

| 檔案 | 說明 |
| --- | --- |
| [`README_2612251436.md`](zh-TW/README_2612251436.md) | 系統 README：安裝、目錄、檔案職責、報表範例 |
| [`BookKeeping_System_Design_2612211316.md`](zh-TW/BookKeeping_System_Design_2612211316.md) | 為什麼這樣設計、讀取鏈 |
| [`BookKeeping_Skill_Definition_2612211256.md`](zh-TW/BookKeeping_Skill_Definition_2612211256.md) | 安裝用 Skill 定義檔，熱參數仍為 `{{環境檔ID}}` 等佔位符 |
| [`Setup_Prompt_2612251436.md`](zh-TW/Setup_Prompt_2612251436.md) | 安裝、升級、驗證提示詞 |
| [`Daily_0100_Schedule_Instructions_2612211256.md`](zh-TW/Daily_0100_Schedule_Instructions_2612211256.md) | 每日 01:00 排程完整程序 |
| [`rules_2612211256.md`](zh-TW/rules_2612211256.md) | 語氣與客製規則 |
| [`history_2612251436.md`](zh-TW/history_2612251436.md) | 設計變更紀錄 |
| [`LICENSE_2612211256.md`](zh-TW/LICENSE_2612211256.md) | MIT + NO CLAUDE 授權全文（MITNC-1.0） |
| [`fill_report_2612210100.py`](zh-TW/fill_report_2612210100.py) | 把帳本數字填進報表範本（bk-report-2） |
| [`UC_Diagrams_2612211256.md`](zh-TW/UC_Diagrams_2612211256.md) | UC1–UC5 Mermaid 原始碼 |
| [`UC1_Initial_Setup_2612202002.png`](zh-TW/UC1_Initial_Setup_2612202002.png) | UC1 |
| [`UC2_Text_Entry_2612202002.png`](zh-TW/UC2_Text_Entry_2612202002.png) | UC2 |
| [`UC3_Photo_Entry_2612202002.png`](zh-TW/UC3_Photo_Entry_2612202002.png) | UC3 |
| [`UC4_Nightly_Run_2612202002.png`](zh-TW/UC4_Nightly_Run_2612202002.png) | UC4 |
| [`UC5_Dashboards_2612202002.png`](zh-TW/UC5_Dashboards_2612202002.png) | UC5 |
| [`Template_Annual_Ledger_2612210100.xlsx`](zh-TW/Template_Annual_Ledger_2612210100.xlsx) | 年度帳本範本（年報彙整含 N:Q 單筆最大 10 筆） |
| [`Template_Weekly_Report_2612210100.html`](zh-TW/Template_Weekly_Report_2612210100.html) | 週報 HTML 範本 |
| [`Template_Monthly_Report_2612210100.html`](zh-TW/Template_Monthly_Report_2612210100.html) | 月報 HTML 範本 |
| [`Template_Yearly_Report_2612210100.html`](zh-TW/Template_Yearly_Report_2612210100.html) | 年報 HTML 範本 |
| [`Report_Weekly_1_Overview_2612210100.png`](zh-TW/Report_Weekly_1_Overview_2612210100.png) | 週報手機畫面：第一頁（假資料） |
| [`Report_Weekly_2_AI_Analysis_2612210100.png`](zh-TW/Report_Weekly_2_AI_Analysis_2612210100.png) | 週報手機畫面：AI 分析（假資料） |
| [`Report_Monthly_1_Overview_2612210100.png`](zh-TW/Report_Monthly_1_Overview_2612210100.png) | 月報手機畫面：第一頁（假資料） |
| [`Report_Monthly_2_AI_Analysis_2612210100.png`](zh-TW/Report_Monthly_2_AI_Analysis_2612210100.png) | 月報手機畫面：AI 分析（假資料） |
| [`Report_Yearly_1_Overview_2612210100.png`](zh-TW/Report_Yearly_1_Overview_2612210100.png) | 年報手機畫面：第一頁（假資料） |
| [`Report_Yearly_2_AI_Analysis_2612210100.png`](zh-TW/Report_Yearly_2_AI_Analysis_2612210100.png) | 年報手機畫面：AI 分析（假資料） |
| [`OG_01_System_Purpose_and_Workspace_Roles_2612211316.jpg`](zh-TW/OG_01_System_Purpose_and_Workspace_Roles_2612211316.jpg) | 總覽卡 1 |
| [`OG_02_Daily_Bookkeeping_Workflow_2612191727.jpg`](zh-TW/OG_02_Daily_Bookkeeping_Workflow_2612191727.jpg) | 總覽卡 2 |
| [`OG_03_Nightly_0100_Schedule_2612190955.jpg`](zh-TW/OG_03_Nightly_0100_Schedule_2612190955.jpg) | 總覽卡 3 |
| [`OG_04_What_You_Get_2612190955.jpg`](zh-TW/OG_04_What_You_Get_2612190955.jpg) | 總覽卡 4 |

檔名保留 `_YYMMDDhhmm` 版號，因為安裝提示詞、排程的前綴比對，以及 HTML 的 `bk-template` meta 都靠這些檔名。

### English (`en/`)

| File | What it is |
| --- | --- |
| [`README_2612251436.md`](en/README_2612251436.md) | System README: install, layout, file roles, report examples |
| [`BookKeeping_System_Design_2612211335.md`](en/BookKeeping_System_Design_2612211335.md) | Why the system is designed this way |
| [`BookKeeping_Skill_Definition_2612211335.md`](en/BookKeeping_Skill_Definition_2612211335.md) | Setup-time skill definition; Environment ID remains `{{ENV_SHEET_ID}}` |
| [`Setup_Prompt_2612251436.md`](en/Setup_Prompt_2612251436.md) | Install, upgrade, and verification prompt |
| [`Daily_0100_Schedule_Instructions_2612211335.md`](en/Daily_0100_Schedule_Instructions_2612211335.md) | Full daily 01:00 procedure |
| [`rules_2612211335.md`](en/rules_2612211335.md) | Tone and custom rules |
| [`history_2612251436.md`](en/history_2612251436.md) | Design change log |
| [`LICENSE_2612211221.md`](en/LICENSE_2612211221.md) | MIT + NO CLAUDE License text (MITNC-1.0) |
| [`fill_report_2612210100.py`](en/fill_report_2612210100.py) | Fills ledger numbers into the report templates (bk-report-2) |
| [`UC_Diagrams_2612211335.md`](en/UC_Diagrams_2612211335.md) | UC1–UC5 Mermaid source |
| [`UC1_Initial_Setup_2612202100.png`](en/UC1_Initial_Setup_2612202100.png) | UC1 initial setup |
| [`UC2_Text_Entry_2612202100.png`](en/UC2_Text_Entry_2612202100.png) | UC2 text entry |
| [`UC3_Photo_Entry_2612202100.png`](en/UC3_Photo_Entry_2612202100.png) | UC3 photo entry |
| [`UC4_Nightly_Run_2612202100.png`](en/UC4_Nightly_Run_2612202100.png) | UC4 nightly run |
| [`UC5_Dashboards_2612202100.png`](en/UC5_Dashboards_2612202100.png) | UC5 dashboards |
| [`template_annual_ledger_2612210100.xlsx`](en/template_annual_ledger_2612210100.xlsx) | Annual ledger template (`AnnualRollup` includes `N:Q`) |
| [`template_weekly_report_2612210100.html`](en/template_weekly_report_2612210100.html) | Weekly HTML template |
| [`template_monthly_report_2612210100.html`](en/template_monthly_report_2612210100.html) | Monthly HTML template |
| [`template_yearly_report_2612210100.html`](en/template_yearly_report_2612210100.html) | Yearly HTML template |
| [`Report_Weekly_1_Overview_2612210100.png`](en/Report_Weekly_1_Overview_2612210100.png) | Weekly report, first screen (sample data) |
| [`Report_Weekly_2_AI_Analysis_2612210100.png`](en/Report_Weekly_2_AI_Analysis_2612210100.png) | Weekly report, AI analysis (sample data) |
| [`Report_Monthly_1_Overview_2612210100.png`](en/Report_Monthly_1_Overview_2612210100.png) | Monthly report, first screen (sample data) |
| [`Report_Monthly_2_AI_Analysis_2612210100.png`](en/Report_Monthly_2_AI_Analysis_2612210100.png) | Monthly report, AI analysis (sample data) |
| [`Report_Yearly_1_Overview_2612210100.png`](en/Report_Yearly_1_Overview_2612210100.png) | Yearly report, first screen (sample data) |
| [`Report_Yearly_2_AI_Analysis_2612210100.png`](en/Report_Yearly_2_AI_Analysis_2612210100.png) | Yearly report, AI analysis (sample data) |
| [`OG_01_Purpose_and_Google_Workspace_2612211316.jpg`](en/OG_01_Purpose_and_Google_Workspace_2612211316.jpg) | Overview card 1 |
| [`OG_02_How_to_Log_Expenses_2612191727.jpg`](en/OG_02_How_to_Log_Expenses_2612191727.jpg) | Overview card 2 |
| [`OG_03_Daily_0100_Schedule_2612190957.jpg`](en/OG_03_Daily_0100_Schedule_2612190957.jpg) | Overview card 3 |
| [`OG_04_What_You_Get_2612190957.jpg`](en/OG_04_What_You_Get_2612190957.jpg) | Overview card 4 |

## 修訂紀錄

### v2612211256 (2026-12-21)

- 授權改成 MIT + NO CLAUDE License（MITNC-1.0）；說法統一改稱「公開設計」，OG_01 總覽卡（中英文）的「OPEN SOURCE／開源」字樣一併換掉（2612211316）。
- 中文版文件全部改成 .md（README 為 2612211309，系統設計與 history 為 2612211316，其他為 2612211256）。Skill 定義檔裡的 SKILL.md 內容放在程式碼區塊裡，整塊複製就能用。
- rules 改成有版號的 `rules_YYMMDDhhmm.md`：改規則就另存新版，生效的是 Deployment 裡版號最新的那份。
- Skill 新增第 5A 節「修改或刪除一筆記錄」：先確認再寫；已入帳的刪除不刪列，金額改 0 並保留來源編號，避免排程把同一封信重複入帳。
- 技能首頁新增「為什麼做這個專案」。系統 README 重寫：新增為什麼拿記帳來示範、設計前提（付費 LLM＋免費資源）、核心原則，以及換到其他 AI（Gemini、Grok／GPT、Claude）的建議做法。
- 英文版 `en/` 尚未更新，仍是 2612210100。

### v2612210100 (2026-12-21)

- 週報、月報、年報全部重做，三份各看不同重點：週報看食衣住行育樂的比例與金額、和前 4 週平均比；月報看單筆最大 10 筆、累計最多的品項、和前兩個月比較，拿掉預算、明細依類別收合；年報看各類別與每月和去年比較、單筆大額、各項訂閱全年累計。手機優先，內文 17px、最小 15px，圖表依螢幕寬度重畫，支援深色模式。中英文範本同步。
- AI 分析以幫使用者改善花費為目的，三份報表各三題，每份至少一點可以照做的建議。
- 資料格式改成 bk-report-2；`fill_report_2612210100.py` 帶前 4 週、前兩個月（1、2 月讀去年帳本）、單筆大額與去年 Summary，去年帳本存在時一律加 `--prev`。
- 帳本範本「年報彙整」新增 N:Q 單筆最大 10 筆（`Template_Annual_Ledger_2612210100.xlsx`／`template_annual_ledger_2612210100.xlsx`）；舊帳本由安裝提示詞補公式。
- 中文版檔名改成與 Google Drive 相同的英文檔名（例如 `BookKeeping_Skill_Definition_`、`Template_Weekly_Report_`、OG 總覽卡）；`tools/sync_skill.py` 同時認新舊檔名。
- 新增報表手機畫面 `Report_*_2612210100.png`（中英文各 6 張），README 新增「報表範例」。

### v2612202040／2612202011／2612202100 (2026-12-20)

- Skill 將不隨年份改變的環境檔、Staging、ReceiptInbox ID 與語氣摘要列為熱參數；年度帳本、報表與完整 rules 改為冷參數，日常記帳不再重讀環境檔與 rules。
- 收據改為檔名先行、上傳與暫存寫入平行處理，統一先進根目錄 ReceiptInbox；白天留空 Staging ID 與外幣匯率，由夜間排程補編號、官方匯率與客製分類，再搬收據與入帳。
- Design 公開範本與 Deployment 私人已填版本分離；生效 rules 固定放在 Deployment，對話新增客製規則不寫入公開範本。
- 夜間流程補齊跨來源 Staging ID、Gmail 最近三日掃描、漏期報表補做與 RunLog；淘汰檔案以所在 `phasedOut/` 位置判斷，不再依賴 `old_` 檔名前綴。
- 中文 Skill／安裝／排程更新至 2612202040，README／系統設計／history 更新至 2612202011，rules 與填報表分別更新至 2612201939／2612201925；英文主要文件、rules 與填報表更新至 2612202100。
- UC1–UC5 改為中英文各自的 Mermaid 原始碼與 PNG；帳本範本 2612200345、HTML 報表範本 2612200310 與 OG 圖卡維持不變。

### v2612200345 (2026-12-20)

- 「年報彙整」從隱藏改成可見分頁，第 1 列凍結，整頁設「僅警告」保護，平常也能看品項排行、訂閱、待修清單。帳本範本改為 `範本_年度帳本_2612200345.xlsx`／`template_annual_ledger_2612200345.xlsx`；公式、報表範本與填報表腳本不變。
- 初始化安裝提示詞：.xlsx 轉檔會丟掉保護，範本檢查會補設；從 2612200310 範本建的帳本，格式檢查會直接把年報彙整改成可見並加保護。排程開新年度時也確認。
- 效能實測（Google 試算表，1 萬與 3 萬筆）：改一格再讀回，3 萬筆每次多約 2.5 秒，1 萬筆約 1.5 秒，個人一年的筆數不到 1 秒；數字見系統設計文件 7.3。
- Skill 定義檔、每日排程指令、系統設計文件、README、初始化安裝提示詞、history 中英文換成 2612200345 版；`SKILL.md`、`SKILL.en.md` 重新產生。

### v2612200310 (2026-12-20)

- 修 1000 列上限：GitHub 上的帳本範本是 .xlsx，上傳轉成 Google 試算表後公式會停在第 1000 列，帳本超過約 1000 筆就悄悄漏算（實測 1,250 筆只算到前 999 筆，檢核還是「正常」）。初始化安裝提示詞第四步加「範本檢查」：轉成 Google 試算表，10 格公式改回整欄，讀回確認。
- 年報減量：帳本範本加隱藏分頁「年報彙整」（品項排行前 10、訂閱、待修清單），年報改讀它，不再帶全年明細；不能跑 Python 的平台也產得出年報。年報核對改成每月合計對全年合計。
- AI 分析好讀：每題一行粗體結論加最多三點條列；格式寫在 Skill 定義檔與排程指令，規則文件仍只管語氣。
- 帳本範本、週報／月報／年報範本、填報表腳本、Skill 定義檔、每日排程指令、系統設計文件、README、初始化安裝提示詞、history 中英文都換成 2612200310 版；`SKILL.md`、`SKILL.en.md` 重新產生。
- 已在用的人：把新版檔案放進 Design 後重跑初始化安裝提示詞，今年的帳本會換成新格式（對帳相符才切換）。

### v2612200156 (2026-12-20)

- 來源編號去重：暫存每筆帶暫存編號、Gmail 收據用郵件 ID，匯入時寫進帳本新的 O 欄「來源編號」，同一個編號已在帳本就跳過。檢核欄 N 多一種「來源重複」（算待修）；「疑似重複」只提醒、不刪。
- 帳本範本改為 `範本_年度帳本_2612200156.xlsx`／`template_annual_ledger_2612200156.xlsx`：加 O 欄與隱藏分頁「重複」（QUERY 群組清單＋XMATCH 查表），取代整欄 COUNTIFS；實測 1 萬筆、3 萬筆。週彙總、日彙總保留，填報表腳本不變。
- Skill 定義檔、每日排程指令、系統設計文件、README、初始化安裝提示詞、history 中英文都換成 2612200156 版；`SKILL.md`、`SKILL.en.md` 用 `tools/sync_skill.py` 重新產生。
- 已在用舊版的人要重跑新版初始化安裝提示詞，帳本才會換成新格式。

### v2612200045 (2026-12-20)

- 新增 repo 根目錄的 `tools/sync_skill.py`：由最新的 Skill 定義檔重新產生 `SKILL.md`、`SKILL.en.md`，`--check` 只檢查。`SKILL.en.md` 第 0 節一句改回與英文 Skill 定義檔相同的寫法。

### v2612192349 (2026-12-19)

- 技能入口 `SKILL.md`、`SKILL.en.md` 與兩份 Skill 定義檔第 0 節加「外掛版補充」：以 Claude Code 外掛安裝時，環境檔 ID 還是大括號，先在 Google Drive 搜尋記帳根目錄的「環境」試算表。Skill 定義檔改為 `BookKeeping Skill 定義檔_2612192349.md` 與 `BookKeeping_Skill_Definition_2612192349.md`，英文安裝提示詞改為 `Setup_Prompt_2612192349.md`，與 Google Drive 來源文件同版。

### v2612191727 (2026-12-19)

- 雙語 OG_02 總覽卡改為 `OG_02_Daily_Bookkeeping_Workflow_2612191727.jpg` 與 `OG_02_How_to_Log_Expenses_2612191727.jpg`。Gemini Keep 提示改為「用 Keep」／`use Keep`，與目錄 README 的呼叫方式一致。

### v2612191536 (2026-12-19)

- 英文每日 01:00 排程指令改為 `en/Daily_0100_Schedule_Instructions_2612191536.md`，檔名與版號對齊已修正的 Google Drive 來源文件（`Read Rules` 行已核對完整）。

### v2612191527 (2026-12-19)

- 每日 01:00 排程指令改為 `每日0100排程指令_2612191527.md` 與 `Daily_0100_Schedule_Instructions_2612191527.md`：每次執行同時檢查 Google Keep 與暫存試算表，合併兩邊待匯入列；帳本寫入成功後各自清除已匯入列。系統設計文件改為 `BookKeeping 系統設計文件_2612191527.md` 與 `BookKeeping_System_Design_2612191527.md`，新增第 2.2 節說明這項雙暫存檢查設計。環境檔 ID 仍為 `{{環境檔ID}}`／`{{ENV_SHEET_ID}}`。

### v2612191517 (2026-12-19)

- 系統 README 改為 `README_2612191517.md`（繁中與英文）。目錄 README 的 `## 怎麼用` 改為建議每次開新對話時主動呼叫 `@personal-bookkeeping`，若環境支援 Google Keep 則加上 `用 Keep`（例如 `@personal-bookkeeping 用 Keep`）。環境檔 ID 仍為 `{{環境檔ID}}`／`{{ENV_SHEET_ID}}`。

### v2612191502 (2026-12-19)

- 系統 README 改為 `README_2612191502.md`（繁中與英文），並補上 Gemini App 小技巧：開新對話時輸入 `@personal-bookkeeping 用 keep`，可立即喚醒 Keep。系統設計文件改為 `BookKeeping 系統設計文件_2612191502.md` 與 `BookKeeping_System_Design_2612191502.md`，第 2.1 節同步記錄這項提示。雙語 OG_02 總覽卡改為 `OG_02_每天怎麼記帳_2612191505.jpg` 與 `OG_02_How_to_Log_Expenses_2612191502.jpg`，繁中圖卡標題改為「每天怎麼記帳？」。環境檔 ID 仍為 `{{環境檔ID}}`／`{{ENV_SHEET_ID}}`。

### v2612191447 (2026-12-19)

- 系統設計文件改為 `BookKeeping 系統設計文件_2612191447.md` 與 `BookKeeping_System_Design_2612191447.md`。新增第 2.1 節：啟動時必須主動載入並實測 Google Keep，不可只看初始工具清單。環境檔 ID 仍為 `{{環境檔ID}}`／`{{ENV_SHEET_ID}}`。

### v2612191437 (2026-12-19)

- 啟動規則改為回覆前必做三件事：讀環境檔、讀規則文件，以及 Gemini 必須主動載入 Google Keep 並實際讀取 `環境.Keep暫存記事標題`。暫存路徑改依這次 Keep 實測結果決定。定義檔改為 `BookKeeping Skill 定義檔_2612192349.md` 與 `BookKeeping_Skill_Definition_2612192349.md`。環境檔 ID 仍為 `{{環境檔ID}}`／`{{ENV_SHEET_ID}}`。

### v1.0 (2026-12-19)

- 初版。公開 BookKeeping 雙語技能包：繁中與英文的 Skill、系統文件、安裝提示詞、每日排程指令、rules、帳本與 HTML 報表範本、填報表腳本、OG 總覽卡，以及共用的 UC1–UC5 循序圖。環境檔 ID 維持 `{{環境檔ID}}`／`{{ENV_SHEET_ID}}`，不綁定任何個人帳號。
