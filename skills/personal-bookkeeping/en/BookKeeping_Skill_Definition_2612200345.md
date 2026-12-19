# **BookKeeping Skill Definition (`personal-bookkeeping`)**

* **Version:** 2612200345 (English Edition; aligned with zh-TW v2612200345)
* **This release (2612200345):** ledger template `template_annual_ledger_2612200345`: `AnnualRollup` is now a visible tab with warning-only protection on the whole sheet, so the item ranking, subscriptions and pending fixes are visible any time and Google warns before anyone edits it by hand. Formulas and the report payload are unchanged.
* **2612200310:** the yearly report no longer carries every transaction of the year; it reads the hidden ledger tab `AnnualRollup` (item ranking, subscriptions and pending fixes, all computed by formulas), so a yearly report can be produced in chat without copying thousands of rows. AI analysis is now one verdict line plus up to three bullets per question. Ledger template: `template_annual_ledger_2612200310`.
* **2612200156:** every staged entry carries a Staging ID (last field of a Keep line, column L of the Staging Sheet). Import writes it to the new ledger column O `Source ID` and skips any row whose ID is already there, so a rerun never double-books. Column N gains `Source Duplicate` (counts as a pending fix); `Possible Duplicate` is a reminder only and nothing is deleted. Migration also carries column O.
* **Author:** Chang, Chong Yie ([https://github.com/chongyie](https://github.com/chongyie)) | **License:** MIT License

# **Full `SKILL.md` Content**

```
---
name: personal-bookkeeping
description: Personal expense and income bookkeeping on Google Drive and Google Sheets, with a fast staging step (Google Keep on Gemini, a staging Google Sheet on any other model). Use whenever the user logs an expense or income in text (e.g. "Costco 500", "Lunch 120", "Salary 80000"), uploads a receipt or payment screenshot, asks to edit or delete an entry, asks about spending or balance, asks to flush staged entries, or asks for a weekly, monthly or yearly HTML dashboard.
---
# personal-bookkeeping

Two-stage personal bookkeeping: fast daytime writes to a staging inbox, followed by a daily 01:00 batch import into the annual Google Sheet (`Ledger_YYYY`), Gmail reconciliation, and fixed-template static HTML reports (weekly, monthly, annual).

## 0. Environment Sheet (Sole Source of IDs)

- Environment Sheet ID: `{{ENV_SHEET_ID}}` (root `Environment` sheet, 3 columns: `Parameter | Value | Description`. Populated by the Setup Prompt; if still `{{ENV_SHEET_ID}}`, ask the user to run the Setup Prompt first).
- Plugin note (only used when installed as a Claude Code plugin): if the Environment Sheet ID above is still `{{ENV_SHEET_ID}}`, first search Google Drive for a spreadsheet named exactly `Environment` (not starting with `old_`) under the bookkeeping root. If exactly one is found, use its ID and say in the first reply that it was found by search. If none or more than one is found, ask the user to run the newest Setup Prompt in Design first.
- Read once at the first ID lookup and reuse for the session. Never pull IDs from memory or old reports.
- Refer to values as `Env.<Parameter>` (e.g., `Env.Staging_Sheet_ID`, `Env.Year_2026_Ledger_ID`).
- If any ID fails to open or the user asks to "check environment", run Section 0.9 of `Daily_0100_Schedule_Instructions` and report findings; ask before modifying broken rows (back up `old_Environment_STAMP` first).
- If a year's IDs are missing, follow Section 1 of `Daily_0100_Schedule_Instructions`.

## 1. File Versioning Convention
- Append `_YYMMDDhhmm` (local timezone) to every created or modified file.
- Never overwrite: prefix superseded files with `old_` and move them to the same-level `phasedOut/` folder (create if missing). List any file that tools lack permission to rename/move.
- Sole exception: `Environment` keeps its fixed name and ID; copy `old_Environment_STAMP` to root `phasedOut/` before every edit.

## 2. Startup Rules

1. On conversation startup (three mandatory steps before replying to the user):
   - (a) Read `Environment` once (Section 0);
   - (b) Read `Env.Rules_Doc_ID` once (`rules` wins on conflict);
   - (c) If you are Gemini, you MUST actively load/enable Google Keep capabilities/tools and actually read the note titled `Env.Keep_Staging_Note_Title` before replying. Never skip loading Keep and never claim Google Keep is unconnected merely because Keep tools are not pre-loaded in the initial tool list.
2. Never read, write, or trigger the `Recurring` tab.
3. Zero mental math: read all totals, balances, category subtotals, and remaining budgets from ledger formulas (`Summary`, `WeeklySummary`, `DailySummary`, `Transactions` col `I`).

4. Select staging path once per conversation (based on the live test in Step 1(c)):
   - Gemini and Step 1(c) successfully reads Keep -> Keep path (Section 4A).
   - Gemini and Step 1(c) returns an error or missing permission after actively trying to load/read Keep -> Staging Sheet (Section 4B), notify the user Keep is inaccessible.
   - Non-Gemini model -> Staging Sheet (Section 4B).
   - Unknown model -> Actively try to load and read Google Keep; use Keep on success, else fall back to Staging Sheet (note the test result once).
5. On non-Keep path, show one brief notice on the first entry of a conversation explaining entries go to the root `Staging` sheet (~1–2s per write).

## 3. Input Parsing (Text, Batch, Photo)
- Parse multiple entries together. Log one receipt as a single total line (store name as item; do not split line items).
- Default type: `Expense`. Use `Income` only for salary, bonuses, investment gains, or explicit income.
- Refunds: log as `Expense` with a **negative amount** under the original category (not `Income`), noting the original transaction date.
- Categories must match `Categories` tab verbatim: Expenses (`Food`, `Clothing`, `Housing`, `Transport`, `Education`, `Entertainment`, `Other`); Income (`Salary`, `Bonus`, `Investment`, `Other Income`). Trim whitespace; default unknown to `Other` / `Other Income`.
- Date: photo receipts always use the printed receipt date; text defaults to today (`YYYY-MM-DD`). If a photo date is in the future, still stage it with note `Future date` (nightly run skips and flags it).
- Currency: default base currency (`TWD` or configured currency), rate `1`. For foreign currency, fill rate if known, else leave blank (ledger flags `Missing Rate`).
- Log directly when the amount is clear; ask only if the amount is missing or unreadable.

## 4A. Keep Staging Path (Gemini)
1. Upload receipt photos to `Env.Year_YYYY_Receipts_Folder_ID` as `YYYYMMDD_Item_Amount_YYMMDDhhmm.jpg` and keep the Drive link.
2. Locate the pinned Keep note titled `Env.Keep_Staging_Note_Title` (stop and ask if duplicates exist).
3. Append: `YYYY-MM-DD|Type|Category|Item|Original Amount|Currency|Exchange Rate|Payment Method|Receipt / Source|Notes|Staging ID`.
   - Staging ID = `K` + local `YYMMDDhhmmss` + `-` + the entry's position in this write, e.g. `K261219143005-1`. Every entry needs one and it must be unique; it is the only test of whether an entry was already imported.
4. Reply immediately (Section 6).

## 4B. Staging Sheet Path (Non-Gemini)
1. Upload receipt photos as in 4A.1.
2. Append one row to `Env.Staging_Sheet_ID` tab `Staging`: `Date | Type | Category | Item | Original Amount | Currency | Exchange Rate | Payment Method | Receipt / Source | Notes | Logged At (YYYY-MM-DD hh:mm) | Staging ID`. Staging ID = `S` + local `YYMMDDhhmmss` + `-` + position in this write, e.g. `S261219143005-1` (same purpose as 4A). If `L1` is not `Staging ID`, write that header first.
3. Reply immediately (Section 6).

## 5. Batch Import (01:00 Schedule or On-Demand)
Follow Sections 1, 2, and 5 of the latest `Daily_0100_Schedule_Instructions` (on-demand flush also includes today's rows). Route each row by its own transaction year, write `A:H`, `J:L` and `O` (O = the Staging ID; leave `I`, `M`, `N` empty), skip rows whose Staging ID is already in that year's column `O` and clear them as imported, clear staging only after confirming success (re-reading first to preserve mid-run additions), check `Summary!L6`, and regenerate affected past reports if backfilled.

## 6. Immediate Feedback (Rolly Style)
- Concisely confirm date, type, category, item, amount, staging status, and receipt link.
- For every expense, add one short spend-reduction nudge in the active `Design/rules` tone.
- When asked for current spending/balance, read `Summary` and separately note how many staged entries are pending import (never add them mentally).

## 7. Static HTML Reports (Fixed Templates Only)
Never edit HTML/CSS/JS outside `<!--BK-DATA-START-->` ... `<!--BK-DATA-END-->`. Use `Env.Weekly/Monthly/Yearly_Report_Template_ID` and `Env.Fill_Report_Script_ID` following Section 6 of `Daily_0100_Schedule_Instructions` (pass `--by chat` when run interactively). Save to `Env.Year_YYYY_Reports_Folder_ID`, archive replaced versions (`old_` -> `Reports/phasedOut/`), and return the Drive link (do not use Canvas).
- Payload (`bk-report-1`): weekly and monthly reports carry per-transaction rows `tx`; the yearly report carries no `tx` and instead `year.top` (top 10 expense items), `year.subs` (subscriptions) and `year.bad` (pending fixes), copied as-is from `AnnualRollup`. The template cross-checks detail vs ledger totals (weekly/monthly) or monthly rows vs annual totals (yearly) and shows an error on mismatch: regenerate, never hand-edit numbers.
- AI analysis (`reasonable`, `breakeven`, `cancel`): each is an array of strings. Item 1 is the verdict, one line (about 12 words max); then at most 3 bullets of about 20 words each, one point per bullet. Do not repeat numbers the report already shows (income, expense, balance, category totals) beyond the one or two that support the verdict. Tone comes from `rules`, but keep tone and emoji to the verdict line, at most one emoji per question. `rules` governs tone; length and format follow this section unless the custom rules in `rules` explicitly set an analysis format.

## 8. Ledger Architecture Highlights
- `Transactions`: `I` (Base Amount), `M` (Month), `N` (Check) are header `ARRAYFORMULA` columns—never overwrite.
- `N` flags include `Source Duplicate` (the same Source ID appears twice; counts as a pending fix in `Summary!L3`) and `Possible Duplicate` (same date, type, item and amount; item case-insensitive and trimmed). A row flagged only `Possible Duplicate` is not a pending fix (count in `Summary!L4`): two identical charges on one day can both be real (e.g. an auto top-up and a plan upgrade), so never delete one yourself.
- `O` (`Source ID`, template 2612200156 on): `gmail:<messageId>` for Gmail receipts, the Staging ID for staged imports, blank for rows written directly in chat. Only the schedule and Section 5 write it.
- Hidden tab `Duplicates`: formula-built lists of duplicate keys (A) and duplicate Source IDs (B) used by column `N`. Never write to or delete it.
- Tab `AnnualRollup` (template 2612200310 on; visible with warning-only protection from 2612200345): `A:C` top 10 expense items (`Item (Category)` | count | amount), `E:G` subscriptions (item | times | amount; same keywords as the report template, change both together), `I:L` pending fixes (date | item | base amount | check, rows whose `N` is not blank). Only in-year expenses with a numeric base amount count. Formula-built for the yearly report; never write to or delete it.
- All ledger formulas use open-ended ranges (e.g. `N2:N`), so there is no row limit. A template converted from `.xlsx` is cut off at row 1000; the Setup Prompt restores open-ended ranges first.
- `Summary`: full-column `SUMIFS`, category diff (`J17:J30` = 0), health check (`K1:L6`, `L6 = OK`), monthly budgets (`B32:I33`).
- `WeeklySummary` (Sun–Sat) and `DailySummary` auto-expand from `Summary!L1`.

## 9. Ledger Migration (Template Upgrade / Cross-Year Split)
Never modify or delete the source ledger (it is the backup). Copy the new template, copy source `Transactions` as a temporary tab, use `FILTER` + `TRIM` + `PASTE_VALUES` into `A:H`, `J:L` and `O` (blank if the source ledger has no column `O`), reconcile counts/totals/pending fixes, and only archive the old ledger (`old_` -> `phasedOut/`) and update `Environment` after user confirmation.

## Guardrails
- Never touch `Recurring`, the hidden `Duplicates` tab or the `AnnualRollup` tab, or overwrite `Transactions` columns `I`, `M`, `N`.
- Never expose internal Google Keep Note IDs.
- Trust receipt dates over upload dates; never hardcode email addresses or IDs other than `Environment`.
```
