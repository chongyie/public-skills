[繁體中文](README.md) | **English**

[← Back to Home](../../README.en.md)

# personal-bookkeeping

BookKeeping personal finance. It pairs an AI assistant with Google Workspace (Drive, Sheets, Gmail, plus Google Keep on Gemini) for bookkeeping and reports. The data stays in the user's own Google account.

The skill is not tied to any personal account or spreadsheet ID. The published files keep the placeholder `{{ENV_SHEET_ID}}`; the Setup Prompt fills in the real Environment sheet ID after it is created in the user's Drive.

The Traditional Chinese overview is [README.md](README.md). The Traditional Chinese procedure is [`SKILL.md`](SKILL.md). Traditional Chinese overview cards are in [`zh-TW/`](zh-TW/).

## Overview cards

![Purpose and Google Workspace](en/OG_01_Purpose_and_Google_Workspace_2612190957.jpg)

![How to log expenses](en/OG_02_How_to_Log_Expenses_2612191727.jpg)

![Daily 01:00 schedule](en/OG_03_Daily_0100_Schedule_2612190957.jpg)

![What you get](en/OG_04_What_You_Get_2612190957.jpg)

Traditional Chinese overview cards:

- [OG_01 系統目的與 Workspace 角色](zh-TW/OG_01_系統目的與Workspace角色_2612190955.jpg)
- [OG_02 每天怎麼記帳](zh-TW/OG_02_每天怎麼記帳_2612191727.jpg)
- [OG_03 凌晨 01:00 自動排程](zh-TW/OG_03_凌晨0100自動排程_2612190955.jpg)
- [OG_04 使用者會獲得什麼](zh-TW/OG_04_使用者會獲得什麼_2612190955.jpg)

## What it does

- **Two-stage logging.** Daytime text or receipt entries go to a staging inbox first. A daily 01:00 schedule imports them into the annual ledger, checks Gmail, and writes reports.
- **Zero mental math.** Totals, balances, category subtotals, and remaining budgets are read from ledger formulas.
- **Environment sheet.** Every file ID lives in one Environment spreadsheet at the bookkeeping root. If an ID fails to open or has the wrong type, the run stops and reports it.
- **Fixed report templates.** Weekly, monthly, and yearly reports only replace the data block in a locked HTML template. If detail totals do not match the ledger, the report shows an error.
- **No double-booking.** Every row carries a Source ID (Gmail message ID or Staging ID), written to ledger column O `Source ID`. Each source is booked only once, even when the schedule reruns. Charges with identical content but different sources (e.g. an auto top-up and a plan upgrade on the same day) still import and are only flagged `Possible Duplicate`; nothing is deleted automatically.
- **Stays fast with lots of data.** Duplicate detection looks up a hidden `Duplicates` tab instead of comparing every row against the whole column. Tested on Google Sheets at 10k and 30k rows; the ledger still uses whole-column references, so there is no fixed row limit.
- **Never overwrite.** Output files carry a `_YYMMDDhhmm` stamp. Superseded files are renamed with an `old_` prefix and moved into the same-level `phasedOut/` folder.

## Prerequisites

- A Google account, with the assistant connected to Google Drive, Docs, Sheets, and Gmail.
- Google Keep is optional and used on Gemini. Other models write to the staging spreadsheet in the bookkeeping root.
- Copy this directory's `en/` (or `zh-TW/`) files into `BookKeeping/Design/` on Google Drive, then run the Setup Prompt to create the Environment sheet, the Skill, and the daily schedule.

## How to use

Hand [`SKILL.en.md`](./SKILL.en.md) to your assistant to read and install as a skill.

- **Daily bookkeeping tip**: Whenever you start a new chat, explicitly invoke `@personal-bookkeeping`, then type your entry (e.g., `Costco 500`, `Lunch 120`) or upload a receipt photo.

> [!TIP]
> **⚡ Speed up with Google Keep (recommended)**
> If your environment supports Google Keep (e.g., Gemini), **include `use Keep` right when invoking the skill (e.g., `@personal-bookkeeping use Keep`)** so Keep staging activates immediately on Turn 1—**significantly faster than the Staging Sheet**.

For a first install, start with the English system README [`en/README_2612200345.md`](./en/README_2612200345.md), then paste [`en/Setup_Prompt_2612200345.md`](./en/Setup_Prompt_2612200345.md) to the assistant. The Traditional Chinese install path is [`zh-TW/README_2612200345.md`](./zh-TW/README_2612200345.md) and [`zh-TW/初始化安裝提示詞_2612200345.md`](./zh-TW/初始化安裝提示詞_2612200345.md).

### Upgrading from an older version

If you already use an older version, do two things when the ledger format differs:

1. Put the new files into Design and rerun the new [`Setup_Prompt_2612200345.md`](./en/Setup_Prompt_2612200345.md). It compares this year's ledger with the new template; if they differ, it switches to the new template and migrates your data. It switches over only when the totals match, and keeps the old ledger with an `old_` prefix.
2. Replace the Skill with the new version, or the old Skill won't write column O `Source ID`.

## Use cases

![UC1 Initial setup](assets/UC1_Initial_Setup_2612190100.png)

![UC2 Text entry](assets/UC2_Text_Entry_2612190100.png)

![UC3 Photo entry](assets/UC3_Photo_Entry_2612190100.png)

![UC4 Nightly run](assets/UC4_Nightly_Run_2612190100.png)

![UC5 Dashboards](assets/UC5_Dashboards_2612190100.png)

The UC sequence diagrams are shared by both languages and live in [`assets/`](assets/).

## File index

### Skill entry points

| File | What it is |
| --- | --- |
| [`SKILL.md`](SKILL.md) | Traditional Chinese skill |
| [`SKILL.en.md`](SKILL.en.md) | English skill |
| [`LICENSE`](LICENSE) | MIT License, author Chang, Chong Yie (https://github.com/chongyie) |

**Maintenance:** the body of `SKILL.md` and `SKILL.en.md` is generated from the two Skill Definitions, so don't edit it directly. Edit the newest Skill Definition, then run `python3 tools/sync_skill.py` from the repo root; add `--check` to only check. The name/description frontmatter already in SKILL.md is kept. Definitions must keep `{{環境檔ID}}` / `{{ENV_SHEET_ID}}`; the script stops if it finds a real ID.

### English (`en/`)

| File | What it is |
| --- | --- |
| [`README_2612200345.md`](en/README_2612200345.md) | System README: install, layout, and file roles |
| [`BookKeeping_System_Design_2612200345.md`](en/BookKeeping_System_Design_2612200345.md) | Why the system is designed this way |
| [`BookKeeping_Skill_Definition_2612200345.md`](en/BookKeeping_Skill_Definition_2612200345.md) | Setup-time skill definition; Environment ID remains `{{ENV_SHEET_ID}}` |
| [`Setup_Prompt_2612200345.md`](en/Setup_Prompt_2612200345.md) | Install, upgrade, and verification prompt |
| [`Daily_0100_Schedule_Instructions_2612200345.md`](en/Daily_0100_Schedule_Instructions_2612200345.md) | Full daily 01:00 procedure |
| [`rules_2612191249.md`](en/rules_2612191249.md) | Tone and custom rules |
| [`history_2612200345.md`](en/history_2612200345.md) | Design change log |
| [`LICENSE_2612190005.md`](en/LICENSE_2612190005.md) | MIT License text |
| [`fill_report_2612200310.py`](en/fill_report_2612200310.py) | Fills ledger numbers into the report templates |
| [`template_annual_ledger_2612200345.xlsx`](en/template_annual_ledger_2612200345.xlsx) | Annual ledger template |
| [`template_weekly_report_2612200310.html`](en/template_weekly_report_2612200310.html) | Weekly HTML template |
| [`template_monthly_report_2612200310.html`](en/template_monthly_report_2612200310.html) | Monthly HTML template |
| [`template_yearly_report_2612200310.html`](en/template_yearly_report_2612200310.html) | Yearly HTML template |
| [`OG_01_Purpose_and_Google_Workspace_2612190957.jpg`](en/OG_01_Purpose_and_Google_Workspace_2612190957.jpg) | Overview card 1 |
| [`OG_02_How_to_Log_Expenses_2612191727.jpg`](en/OG_02_How_to_Log_Expenses_2612191727.jpg) | Overview card 2 |
| [`OG_03_Daily_0100_Schedule_2612190957.jpg`](en/OG_03_Daily_0100_Schedule_2612190957.jpg) | Overview card 3 |
| [`OG_04_What_You_Get_2612190957.jpg`](en/OG_04_What_You_Get_2612190957.jpg) | Overview card 4 |

Filenames keep the `_YYMMDDhhmm` stamps because Setup Prompt prefix matching, the nightly schedule, and the HTML `bk-template` meta tags depend on them.

### Traditional Chinese (`zh-TW/`)

| File | What it is |
| --- | --- |
| [`README_2612200345.md`](zh-TW/README_2612200345.md) | System README |
| [`BookKeeping 系統設計文件_2612200345.md`](<zh-TW/BookKeeping 系統設計文件_2612200345.md>) | System design |
| [`BookKeeping Skill 定義檔_2612200345.md`](<zh-TW/BookKeeping Skill 定義檔_2612200345.md>) | Skill definition; Environment ID remains `{{環境檔ID}}` |
| [`初始化安裝提示詞_2612200345.md`](zh-TW/初始化安裝提示詞_2612200345.md) | Setup prompt |
| [`每日0100排程指令_2612200345.md`](zh-TW/每日0100排程指令_2612200345.md) | Daily schedule instructions |
| [`rules_2612191249.md`](zh-TW/rules_2612191249.md) | Tone and custom rules |
| [`history_2612200345.md`](zh-TW/history_2612200345.md) | Change log |
| [`LICENSE_2612190005.md`](zh-TW/LICENSE_2612190005.md) | MIT License text |
| [`填報表_2612200310.py`](zh-TW/填報表_2612200310.py) | Report filler script |
| [`範本_年度帳本_2612200345.xlsx`](zh-TW/範本_年度帳本_2612200345.xlsx) | Annual ledger template |
| [`範本_週報_2612200310.html`](zh-TW/範本_週報_2612200310.html) | Weekly HTML template |
| [`範本_月報_2612200310.html`](zh-TW/範本_月報_2612200310.html) | Monthly HTML template |
| [`範本_年報_2612200310.html`](zh-TW/範本_年報_2612200310.html) | Yearly HTML template |
| [`OG_01_系統目的與Workspace角色_2612190955.jpg`](zh-TW/OG_01_系統目的與Workspace角色_2612190955.jpg) | Overview card 1 |
| [`OG_02_每天怎麼記帳_2612191727.jpg`](zh-TW/OG_02_每天怎麼記帳_2612191727.jpg) | Overview card 2 |
| [`OG_03_凌晨0100自動排程_2612190955.jpg`](zh-TW/OG_03_凌晨0100自動排程_2612190955.jpg) | Overview card 3 |
| [`OG_04_使用者會獲得什麼_2612190955.jpg`](zh-TW/OG_04_使用者會獲得什麼_2612190955.jpg) | Overview card 4 |

### Shared diagrams (`assets/`)

| File | What it is |
| --- | --- |
| [`UC1_Initial_Setup_2612190100.png`](assets/UC1_Initial_Setup_2612190100.png) | UC1 initial setup |
| [`UC2_Text_Entry_2612190100.png`](assets/UC2_Text_Entry_2612190100.png) | UC2 text entry |
| [`UC3_Photo_Entry_2612190100.png`](assets/UC3_Photo_Entry_2612190100.png) | UC3 photo entry |
| [`UC4_Nightly_Run_2612190100.png`](assets/UC4_Nightly_Run_2612190100.png) | UC4 nightly run |
| [`UC5_Dashboards_2612190100.png`](assets/UC5_Dashboards_2612190100.png) | UC5 dashboards |

## Changelog

### v2612200345 (2026-12-20)

- `AnnualRollup` is now a visible tab (row 1 frozen) with warning-only protection on the whole sheet, so the item ranking, subscriptions and pending fixes are always on view. Ledger templates are now `範本_年度帳本_2612200345.xlsx` / `template_annual_ledger_2612200345.xlsx`; formulas, report templates and fill scripts are unchanged.
- Setup Prompt: `.xlsx` conversion drops the protection, so the template check adds it back; the schema check unhides and protects `AnnualRollup` in ledgers built from the 2612200310 template. The schedule checks the same when opening a new year.
- Benchmark (Google Sheets, 10k and 30k rows): edit one cell plus read-back costs about +2.5 s at 30k rows, +1.5 s at 10k, under 1 s for a personal year; numbers in System Design 7.3.
- Skill Definition, Schedule Instructions, System Design, README, Setup Prompt and history moved to 2612200345 in both languages; `SKILL.md` and `SKILL.en.md` regenerated.

### v2612200310 (2026-12-20)

- 1000-row cap fixed: the ledger template on GitHub is an `.xlsx`; converted to a Google Sheet, its formulas stop at row 1000, so a ledger past about 1,000 rows silently undercounts (a 1,250-row test counted only the first 999 while the check still said OK). Step 4 of the Setup Prompt adds a "Template check": convert to a Google Sheet, restore open-ended ranges in 10 formula cells, and read back.
- Lighter yearly report: the ledger template gains a hidden `AnnualRollup` tab (top 10 items, subscriptions, pending fixes); the yearly report reads it instead of every transaction, so platforms without Python can produce it too. The yearly cross-check is now monthly rows vs annual totals.
- Readable AI analysis: each question is one bold verdict line plus up to three bullets; the format lives in the Skill Definition and Schedule Instructions, while `rules` still sets tone only.
- Ledger template, report templates, fill script, Skill Definition, Schedule Instructions, System Design, README, Setup Prompt and history moved to 2612200310 in both languages; `SKILL.md` and `SKILL.en.md` regenerated.
- Existing users: put the new files in Design and re-run the Setup Prompt; this year's ledger migrates to the new format (switched only when reconciliation matches).

### v2612200156 (2026-12-20)

- Source ID dedup: each staged entry carries a Staging ID and Gmail receipts use the message ID; import writes it to the new ledger column O `Source ID` and skips any ID already in the ledger. Check column N gains `Source Duplicate` (a pending fix); `Possible Duplicate` is a reminder only and nothing is deleted.
- Ledger templates are now `範本_年度帳本_2612200156.xlsx` / `template_annual_ledger_2612200156.xlsx`: column O plus a hidden `Duplicates` tab (QUERY group list with XMATCH lookup) replace whole-column COUNTIFS; tested at 10k and 30k rows. Weekly and daily summary tabs stay; the report filler script is unchanged.
- Skill Definition, Daily Schedule Instructions, System Design, README, Setup Prompt and history are now version 2612200156 in both languages; `SKILL.md` and `SKILL.en.md` are regenerated with `tools/sync_skill.py`.
- Existing users must rerun the new Setup Prompt to switch their ledger to the new format.

### v2612200045 (2026-12-20)

- Added `tools/sync_skill.py` at the repo root: regenerates `SKILL.md` and `SKILL.en.md` from the newest Skill Definitions; `--check` only checks. One sentence in Section 0 of `SKILL.en.md` now matches the English Skill Definition.

### v2612192349 (2026-12-19)

- `SKILL.md`, `SKILL.en.md` and both Skill Definitions add a plugin note in Section 0: when installed as a Claude Code plugin and the Environment ID is still a placeholder, search Google Drive for the root `Environment` sheet first. Skill Definitions are now `BookKeeping Skill 定義檔_2612192349.md` and `BookKeeping_Skill_Definition_2612192349.md`; the English Setup Prompt is now `Setup_Prompt_2612192349.md`, matching the Google Drive sources.

### v2612191727 (2026-12-19)

- Bilingual OG_02 overview cards are now `OG_02_每天怎麼記帳_2612191727.jpg` and `OG_02_How_to_Log_Expenses_2612191727.jpg`. The Gemini Keep tip now uses `用 Keep` / `use Keep`, matching the directory README invocation.

### v2612191536 (2026-12-19)

- English daily 01:00 schedule instructions are now `en/Daily_0100_Schedule_Instructions_2612191536.md`, aligning the filename and version with the fixed Google Drive source document (`Read Rules` line verified intact).

### v2612191527 (2026-12-19)

- Nightly 01:00 schedule instructions are now `每日0100排程指令_2612191527.md` and `Daily_0100_Schedule_Instructions_2612191527.md`. Every run now checks BOTH Google Keep and the Staging Sheet, merging pending rows from each source and clearing each staging source after ledger writes succeed. System design documents are now `BookKeeping 系統設計文件_2612191527.md` and `BookKeeping_System_Design_2612191527.md`; both add Section 2.2 explaining this dual-staging check design. The Environment sheet ID stays `{{環境檔ID}}` / `{{ENV_SHEET_ID}}`.

### v2612191517 (2026-12-19)

- System READMEs are now `README_2612191517.md` in both languages. The directory README How to use section now recommends invoking `@personal-bookkeeping` at the start of each new chat, and adding `use Keep` (for example `@personal-bookkeeping use Keep`) when the environment supports Google Keep. The Environment sheet ID stays `{{環境檔ID}}` / `{{ENV_SHEET_ID}}`.

### v2612191502 (2026-12-19)

- System READMEs are now `README_2612191502.md` in both languages, and they add the Gemini App tip to start a new chat with `@personal-bookkeeping use keep` so Keep activates immediately. System design documents are `BookKeeping 系統設計文件_2612191502.md` and `BookKeeping_System_Design_2612191502.md`; Section 2.1 records the same tip. Bilingual OG_02 overview cards are now `OG_02_每天怎麼記帳_2612191505.jpg` and `OG_02_How_to_Log_Expenses_2612191502.jpg`, and the Traditional Chinese card title is now 「每天怎麼記帳？」. The Environment sheet ID stays `{{環境檔ID}}` / `{{ENV_SHEET_ID}}`.

### v2612191447 (2026-12-19)

- System design documents are now `BookKeeping 系統設計文件_2612191447.md` and `BookKeeping_System_Design_2612191447.md`. Section 2.1 records that startup must actively load Google Keep and run a live read, rather than inferring Keep from the initial tool list. The Environment sheet ID stays `{{環境檔ID}}` / `{{ENV_SHEET_ID}}`.

### v2612191437 (2026-12-19)

- Startup Rules now require three steps before the first reply: read the Environment sheet, read the rules document, and, on Gemini, actively load Google Keep and actually read the note titled `Env.Keep_Staging_Note_Title`. Staging-path selection now follows that live Keep test. Definition files are `BookKeeping Skill 定義檔_2612192349.md` and `BookKeeping_Skill_Definition_2612192349.md`. The Environment sheet ID stays `{{環境檔ID}}` / `{{ENV_SHEET_ID}}`.

### v1.0 (2026-12-19)

- Initial release. Publishes the bilingual BookKeeping skill pack: Traditional Chinese and English Skill files, system docs, setup prompt, daily schedule instructions, rules, ledger and HTML report templates, filler scripts, OG overview cards, and one shared set of UC1–UC5 sequence diagrams. The Environment sheet ID stays `{{環境檔ID}}` / `{{ENV_SHEET_ID}}`. No personal account is hard-coded.
