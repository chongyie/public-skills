[繁體中文](README.md) | **English**

[← Back to Home](../../README.en.md)

# personal-bookkeeping

BookKeeping personal finance. It pairs an AI assistant with Google Workspace (Drive, Sheets, Gmail, plus Google Keep on Gemini) for bookkeeping and reports. The data stays in the user's own Google account.

The skill is not tied to any personal account or spreadsheet ID. The published files keep the placeholder `{{ENV_SHEET_ID}}`; the Setup Prompt fills in the real Environment sheet ID after it is created in the user's Drive.

The Traditional Chinese overview is [README.md](README.md). The Traditional Chinese procedure is [`SKILL.md`](SKILL.md). Traditional Chinese overview cards are in [`zh-TW/`](zh-TW/).

## Why this project

Software has entered a new era. It used to be that you published source code for people to download and install. Now AI can write the code itself, so you can publish the **design** instead: the concept, the design thinking and a reference design, and let each person's AI agent build a version that fits their own setup.

Why bookkeeping: in this repo it is the only thing that counts as a system, with three data layers (staging, ledger, receipts) and an unattended nightly run; everything else is prompt sharing. The bet is that a paid LLM plus free resources is enough to build a genuinely useful app.

- **Use the reference design:** if you use Google services, install it as described under "How to use".
- **Build your own version:** give the system README and the System Design document to your AI agent and ask it to adapt them to your platform. See [`en/README_2612251436.md`](en/README_2612251436.md).

## Overview cards

![Purpose and Google Workspace](en/OG_01_Purpose_and_Google_Workspace_2612211316.jpg)

![How to log expenses](en/OG_02_How_to_Log_Expenses_2612191727.jpg)

![Daily 01:00 schedule](en/OG_03_Daily_0100_Schedule_2612190957.jpg)

![What you get](en/OG_04_What_You_Get_2612190957.jpg)

Traditional Chinese overview cards:

- [OG_01 系統目的與 Workspace 角色](zh-TW/OG_01_System_Purpose_and_Workspace_Roles_2612211316.jpg)
- [OG_02 每天怎麼記帳](zh-TW/OG_02_Daily_Bookkeeping_Workflow_2612191727.jpg)
- [OG_03 凌晨 01:00 自動排程](zh-TW/OG_03_Nightly_0100_Schedule_2612190955.jpg)
- [OG_04 使用者會獲得什麼](zh-TW/OG_04_What_You_Get_2612190955.jpg)

## What it does

- **Two-stage logging.** Daytime text or receipt entries go to a staging inbox first. A daily 01:00 schedule imports them into the annual ledger, checks Gmail, and writes reports.
- **Hot/cold parameters.** Daytime logging uses the Skill's cached Environment, Staging and ReceiptInbox IDs without rereading Environment or rules; ledgers, reports and full rules load only on cold-path operations.
- **Filename-first receipts.** A deterministic filename is chosen before the Drive upload and Keep/Sheet write run in parallel. Receipts land in one cross-year ReceiptInbox and are filed by the nightly run.
- **Public/private separation.** Design contains only placeholder-based public templates. ID-filled Skill and schedule copies, plus active rules, live in private Deployment.
- **Zero mental math.** Totals, balances, category subtotals, and remaining budgets are read from ledger formulas.
- **Environment sheet.** Every file ID lives in one Environment spreadsheet at the bookkeeping root. If an ID fails to open or has the wrong type, the run stops and reports it.
- **Fixed report templates.** Weekly, monthly, and yearly reports only replace the data block in a locked HTML template. Each report has its own focus (see Report examples), is built phone first with large text, and supports dark mode. If detail totals do not match the ledger, the report shows an error.
- **No double-booking.** Every row carries a Source ID (Gmail message ID or Staging ID), written to ledger column O `Source ID`. Each source is booked only once, even when the schedule reruns. Charges with identical content but different sources (e.g. an auto top-up and a plan upgrade on the same day) still import and are only flagged `Possible Duplicate`; nothing is deleted automatically.
- **Stays fast with lots of data.** Duplicate detection looks up a hidden `Duplicates` tab instead of comparing every row against the whole column. Tested on Google Sheets at 10k and 30k rows; the ledger still uses whole-column references, so there is no fixed row limit.
- **Never overwrite.** Output files carry a `_YYMMDDhhmm` stamp. Moving a superseded file into the same-level `phasedOut/` retires it; an `old_` prefix is added when renaming is available.

## Report examples

Phone screenshots (390 pt wide) made with sample data: the first screen and the AI analysis of each report. All three reports put the AI analysis at the top. Its job is not to audit your entries but to show where the money went and how to spend better next time. Red ▲ means more spending, green ▼ less.

- **Weekly: where the money went.** Category share and amount vs. the 4-week average, top items per category, daily spending and the last 5 weeks. No income or balance.
- **Monthly: biggest spending, three months side by side.** Top 10 single expenses, items with the highest total, categories vs. the prior two months, subscriptions; no budget; details collapsed by category.
- **Yearly: the year vs. last year.** Category totals vs. last year, each month vs. the same month last year (single items of 10,000+ marked), the 10 biggest single expenses, yearly subscription totals.

| | First screen | AI analysis |
| --- | --- | --- |
| Weekly | <img src="en/Report_Weekly_1_Overview_2612210100.png" width="260"> | <img src="en/Report_Weekly_2_AI_Analysis_2612210100.png" width="260"> |
| Monthly | <img src="en/Report_Monthly_1_Overview_2612210100.png" width="260"> | <img src="en/Report_Monthly_2_AI_Analysis_2612210100.png" width="260"> |
| Yearly | <img src="en/Report_Yearly_1_Overview_2612210100.png" width="260"> | <img src="en/Report_Yearly_2_AI_Analysis_2612210100.png" width="260"> |

Traditional Chinese screenshots are in [README.md](README.md). What each report shows and where earlier periods come from: see "Report Examples & What Each Report Shows" in the system README [`en/README_2612251436.md`](en/README_2612251436.md).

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

For a first install, start with the English system README [`en/README_2612251436.md`](./en/README_2612251436.md), then paste [`en/Setup_Prompt_2612251436.md`](./en/Setup_Prompt_2612251436.md) to the assistant. The Traditional Chinese install path is [`zh-TW/README_2612251436.md`](./zh-TW/README_2612251436.md) and [`zh-TW/Setup_Prompt_2612251436.md`](./zh-TW/Setup_Prompt_2612251436.md).

If you install with Gemini, use **Gemini Web** for initial system setup. Different Gemini clients implement mounted tools differently: Gemini on Android cannot automatically create scheduled tasks after reading the design documents, so you have to enter the schedules yourself; Gemini Web can create them automatically.

### Upgrading from an older version

This release changes the reports: the three report templates, the report filler and the ledger template's `AnnualRollup` are all new.

1. Put the new files into Design and rerun [`Setup_Prompt_2612251436.md`](./en/Setup_Prompt_2612251436.md). This year's ledger gets the one new `AnnualRollup` formula (`N:Q`, the 10 largest single expenses); this is add-only, so no new ledger is created. Environment is pointed at the new report templates and filler.
2. Replace the Skill and the daily schedule with the new copies in Deployment, as the Setup Prompt says. The new payload is `bk-report-2`; old templates and the new script do not mix.
3. Keep last year's ledger: the early-January weekly comparison, the January/February monthly comparison and the yearly comparison read it. Without it the reports still work, just without those comparisons.

## Moving to another AI

The reference design runs on Google services, but the design itself is not tied to a platform. The system is an LLM plus three data layers (staging, ledger, receipts). To switch platforms, swap only the matching layer; the nightly run, formulas and reports stay the same.

**Premise:** pay for the LLM; keep every other layer on free resources where possible.

**What each layer needs:**

- **LLM (paid):** can connect to each layer's service, can create schedules, and the schedule runs unattended without stopping for approval.
- **Staging (free, fast, append-only):** daytime entries are only appended, so it must be quick.
- **Ledger (free, spreadsheet):** a live spreadsheet that recalculates its own formulas. Do not let the AI generate and maintain a year-long xlsx. The connector must be able to write cell ranges.
- **Receipts (free storage):** somewhere to keep receipt photos.

| AI | Staging | Ledger | Receipts | Status |
| --- | --- | --- | --- | --- |
| Gemini | Google Keep (reference design); Baserow as an option | Google Sheets | Google Drive | Keep version in daily use; Baserow needs a custom MCP added via Connected Apps on the web |
| Grok, GPT | Baserow | Google Sheets on a free Google account | Google Drive on a free Google account | Grok tested writing Google Sheet cells directly; GPT cell writes not tested |
| Claude | Staging sheet (reference design); Baserow without Google | Google Sheets; Claude Sheets without Google | Google Drive; Dropbox or a free Google account without Google | Reference design runs as is; the non-Google setup is untested |

**Notes:**

- The Grok/GPT fallback is Zoho Sheet plus Dropbox. Zoho Sheet has no QUERY function, so 5 ledger-template formulas need rewriting.
- Claude Sheets as the ledger also lacks QUERY (same 5 formulas), and heavy formulas may time out (#TIMEOUT!). It is not recommended for staging: it has no append, so every entry is a read then a write, which slows daytime logging.
- For untested setups, adjust based on your own tests.

The full write-up is in the system README, section ["Using Other AI Agents"](en/README_2612251436.md#using-other-ai-agents) (Traditional Chinese: [「使用其他 AI agent」](zh-TW/README_2612251436.md#使用其他-ai-agent)).

## Use cases

![UC1 Initial setup](en/UC1_Initial_Setup_2612202100.png)

![UC2 Text entry](en/UC2_Text_Entry_2612202100.png)

![UC3 Photo entry](en/UC3_Photo_Entry_2612202100.png)

![UC4 Nightly run](en/UC4_Nightly_Run_2612202100.png)

![UC5 Dashboards](en/UC5_Dashboards_2612202100.png)

The English Mermaid source is [`en/UC_Diagrams_2612211335.md`](en/UC_Diagrams_2612211335.md). Traditional Chinese diagrams and Mermaid source live in [`zh-TW/`](zh-TW/).

## File index

### Skill entry points

| File | What it is |
| --- | --- |
| [`SKILL.md`](SKILL.md) | Traditional Chinese skill |
| [`SKILL.en.md`](SKILL.en.md) | English skill |
| [`LICENSE`](LICENSE) | MIT + NO CLAUDE License (MITNC-1.0), author Chang, Chong Yie (https://github.com/chongyie) |

**Maintenance:** the body of `SKILL.md` and `SKILL.en.md` is generated from the two Skill Definitions, so don't edit it directly. Edit the newest Skill Definition, then run `python3 tools/sync_skill.py` from the repo root; add `--check` to only check. The name/description frontmatter already in SKILL.md is kept. Definitions must keep `{{ENV_SHEET_ID}}`, `{{STAGING_SHEET_ID}}`, `{{RECEIPT_INBOX_ID}}` and the Traditional Chinese equivalents; the script stops if a placeholder is missing.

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

Filenames keep the `_YYMMDDhhmm` stamps because Setup Prompt prefix matching, the nightly schedule, and the HTML `bk-template` meta tags depend on them.

### Traditional Chinese (`zh-TW/`)

| File | What it is |
| --- | --- |
| [`README_2612251436.md`](zh-TW/README_2612251436.md) | System README: install, layout, file roles, report examples |
| [`BookKeeping_System_Design_2612211316.md`](zh-TW/BookKeeping_System_Design_2612211316.md) | System design |
| [`BookKeeping_Skill_Definition_2612211256.md`](zh-TW/BookKeeping_Skill_Definition_2612211256.md) | Skill definition; IDs remain `{{環境檔ID}}` placeholders |
| [`Setup_Prompt_2612251436.md`](zh-TW/Setup_Prompt_2612251436.md) | Setup prompt |
| [`Daily_0100_Schedule_Instructions_2612211256.md`](zh-TW/Daily_0100_Schedule_Instructions_2612211256.md) | Daily schedule instructions |
| [`rules_2612211256.md`](zh-TW/rules_2612211256.md) | Tone and custom rules |
| [`history_2612251436.md`](zh-TW/history_2612251436.md) | Change log |
| [`LICENSE_2612211256.md`](zh-TW/LICENSE_2612211256.md) | MIT + NO CLAUDE License text (MITNC-1.0) |
| [`fill_report_2612210100.py`](zh-TW/fill_report_2612210100.py) | Report filler script (bk-report-2) |
| [`UC_Diagrams_2612211256.md`](zh-TW/UC_Diagrams_2612211256.md) | Traditional Chinese UC1–UC5 Mermaid source |
| [`UC1_Initial_Setup_2612202002.png`](zh-TW/UC1_Initial_Setup_2612202002.png) | Traditional Chinese UC1 |
| [`UC2_Text_Entry_2612202002.png`](zh-TW/UC2_Text_Entry_2612202002.png) | Traditional Chinese UC2 |
| [`UC3_Photo_Entry_2612202002.png`](zh-TW/UC3_Photo_Entry_2612202002.png) | Traditional Chinese UC3 |
| [`UC4_Nightly_Run_2612202002.png`](zh-TW/UC4_Nightly_Run_2612202002.png) | Traditional Chinese UC4 |
| [`UC5_Dashboards_2612202002.png`](zh-TW/UC5_Dashboards_2612202002.png) | Traditional Chinese UC5 |
| [`Template_Annual_Ledger_2612210100.xlsx`](zh-TW/Template_Annual_Ledger_2612210100.xlsx) | Annual ledger template |
| [`Template_Weekly_Report_2612210100.html`](zh-TW/Template_Weekly_Report_2612210100.html) | Weekly HTML template |
| [`Template_Monthly_Report_2612210100.html`](zh-TW/Template_Monthly_Report_2612210100.html) | Monthly HTML template |
| [`Template_Yearly_Report_2612210100.html`](zh-TW/Template_Yearly_Report_2612210100.html) | Yearly HTML template |
| [`Report_Weekly_1_Overview_2612210100.png`](zh-TW/Report_Weekly_1_Overview_2612210100.png) | Weekly report, first screen (sample data) |
| [`Report_Weekly_2_AI_Analysis_2612210100.png`](zh-TW/Report_Weekly_2_AI_Analysis_2612210100.png) | Weekly report, AI analysis (sample data) |
| [`Report_Monthly_1_Overview_2612210100.png`](zh-TW/Report_Monthly_1_Overview_2612210100.png) | Monthly report, first screen (sample data) |
| [`Report_Monthly_2_AI_Analysis_2612210100.png`](zh-TW/Report_Monthly_2_AI_Analysis_2612210100.png) | Monthly report, AI analysis (sample data) |
| [`Report_Yearly_1_Overview_2612210100.png`](zh-TW/Report_Yearly_1_Overview_2612210100.png) | Yearly report, first screen (sample data) |
| [`Report_Yearly_2_AI_Analysis_2612210100.png`](zh-TW/Report_Yearly_2_AI_Analysis_2612210100.png) | Yearly report, AI analysis (sample data) |
| [`OG_01_System_Purpose_and_Workspace_Roles_2612211316.jpg`](zh-TW/OG_01_System_Purpose_and_Workspace_Roles_2612211316.jpg) | Overview card 1 |
| [`OG_02_Daily_Bookkeeping_Workflow_2612191727.jpg`](zh-TW/OG_02_Daily_Bookkeeping_Workflow_2612191727.jpg) | Overview card 2 |
| [`OG_03_Nightly_0100_Schedule_2612190955.jpg`](zh-TW/OG_03_Nightly_0100_Schedule_2612190955.jpg) | Overview card 3 |
| [`OG_04_What_You_Get_2612190955.jpg`](zh-TW/OG_04_What_You_Get_2612190955.jpg) | Overview card 4 |

## Changelog

### v2612211256 (2026-12-21)

- License changed to MIT + NO CLAUDE License (MITNC-1.0); the wording is now "public design" throughout, including the OG_01 overview cards (zh and en), which used to say "OPEN SOURCE" (2612211316).
- All Traditional Chinese documents in `zh-TW/` are now plain .md files (README 2612211309, System Design and history 2612211316, the rest 2612211256). `rules` becomes versioned `rules_YYMMDDhhmm.md`, and the Skill adds section 5A for editing or deleting an entry. See [README.md](README.md) for details.
- The English documents in `en/` are not updated yet and stay at 2612210100.

### v2612210100 (2026-12-21)

- Weekly, monthly and yearly reports rebuilt, each with its own focus: weekly shows category share and amount vs. the 4-week average; monthly shows the top 10 single expenses, highest-total items and the prior two months, with budgets removed and details collapsed by category; yearly compares categories and each month with last year and lists big single expenses and yearly subscription totals. Phone first: 17px body text, 15px minimum, charts redraw at the screen width, dark mode. English and Traditional Chinese templates in sync.
- AI analysis aims to help the user spend better: three questions per report, each report with at least one doable suggestion.
- Payload is now `bk-report-2`; `fill_report_2612210100.py` adds the prior 4 weeks, the prior two months (January/February from last year's ledger), big single expenses and last year's Summary; always pass `--prev` when last year's ledger exists.
- Ledger templates add `AnnualRollup!N:Q`, the 10 largest single expenses (`template_annual_ledger_2612210100.xlsx` / `Template_Annual_Ledger_2612210100.xlsx`); the Setup Prompt adds the formula to existing ledgers.
- Traditional Chinese files now use the same English file names as Google Drive (e.g. `BookKeeping_Skill_Definition_`, `Template_Weekly_Report_`, OG cards); `tools/sync_skill.py` accepts both old and new names.
- New phone screenshots `Report_*_2612210100.png` (6 per language) and a Report examples section in the READMEs.

### v2612202100 (2026-12-20)

- The Skill now caches year-invariant Environment, Staging and ReceiptInbox IDs plus a tone summary as hot parameters. Annual ledgers, reports and full rules are lazy-loaded cold parameters, so daytime logging no longer rereads Environment and rules.
- Receipt filenames are determined first, then Drive upload and staging writes run in parallel through one root ReceiptInbox. Daytime entries leave Staging IDs and foreign FX rates blank; the nightly run fills IDs, official rates and custom categories before filing receipts and importing.
- Public Design templates are separated from private, ID-filled Deployment copies. Active rules stay in Deployment, and chat-added custom rules never enter the public template.
- The nightly workflow adds cross-source Staging IDs, a three-day Gmail lookback, missed-period report regeneration and RunLog. Retirement is determined by position under `phasedOut/`, not an `old_` filename prefix.
- English documents, rules and the report filler move to 2612202100. Traditional Chinese Skill/Setup/Schedule move to 2612202040; README/System Design/history to 2612202011; rules and report filler to 2612201939/2612201925.
- UC1–UC5 now have language-specific Mermaid sources and PNGs. Ledger template 2612200345, HTML report templates 2612200310 and OG cards remain unchanged.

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

- Bilingual OG_02 overview cards are now `OG_02_Daily_Bookkeeping_Workflow_2612191727.jpg` and `OG_02_How_to_Log_Expenses_2612191727.jpg`. The Gemini Keep tip now uses `用 Keep` / `use Keep`, matching the directory README invocation.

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
