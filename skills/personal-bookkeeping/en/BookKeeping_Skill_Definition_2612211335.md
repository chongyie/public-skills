# BookKeeping Skill Definition (`personal-bookkeeping`)

- Version: 2612211335 (`<base>_YYMMDDhhmm`, aligned with zh-TW 2612211256) | Author: Chang, Chong Yie (https://github.com/chongyie) | MIT + NO CLAUDE License (MITNC-1.0)
- Highlights: `rules` is now a versioned `rules_YYMMDDhhmm.md` inside `Deployment/`: always read the newest version, and save a new version when changing tone or adding custom rules (Sections 0.3.1, 0.5, 1.3, 2.2). Includes Section 5A ("Edit or Delete an Entry").
- Two versions exist: the file in `Design/EN/` is the public release template with double-brace placeholders and cannot be used directly; the Setup Prompt generates an ID-filled copy inside `Deployment/`, which is used to create the Skill and also serves as the Skill's backup.

## Complete `SKILL.md` Content

The code block below contains the full text of `SKILL.md` (from the first `---` to the end of the block). Copy it verbatim when creating the Skill, excluding the outer ```` fences.

````markdown
---
name: personal-bookkeeping
description: Personal expense and income bookkeeping on Google Drive and Google Sheets, with a fast staging step (Google Keep on Gemini, a staging Google Sheet on any other model). Use whenever the user logs an expense or income in text (e.g. "Costco 500", "lunch 120", "salary 80000"), uploads a receipt or payment screenshot, asks to edit or delete an entry, asks about spending or balance, asks to flush staged entries, or asks for a weekly, monthly or yearly HTML dashboard.
---

# personal-bookkeeping

Two-stage bookkeeping: quickly stage entries during the day, then let the daily 01:00 scheduled run batch-import them into the annual ledger `Ledger_YYYY`, reconcile Gmail receipts, and generate static HTML weekly/monthly/yearly reports.

## 0. Hot Parameters and Environment Sheet

### 0.1 Hot Parameters (used directly for daily logging; do NOT read Environment or rules)

- Environment Sheet ID: {{ENV_SHEET_ID}} (`Environment` spreadsheet in the root folder, tab `Environment`, 3 columns: `Key | Value | Notes`).
- Staging Sheet ID: {{STAGING_SHEET_ID}} (`Staging` spreadsheet in the root folder, shared across all years).
- Receipt Inbox ID: {{RECEIPT_INBOX_ID}} (`ReceiptInbox` folder in the root folder, shared across all years. Receipt photos are always uploaded here first; the nightly run moves them into `YYYY/Receipts/`).
- Keep Staging Note Title: `BookKeeping_Staging`.
- Response Tone Summary: Dramatic, playful, guilt-tripping nudge style. Dramatically persuade when overspending or forgetting to log; give exaggerated praise when balance is positive; append one short spend-reduction nudge to every expense. Governs tone only—never treat example nouns as actual user spending.
- If any ID above is still wrapped in double braces, setup is incomplete. Plugin installations may first search the bookkeeping root folder itself (excluding `phasedOut` or other subfolders) for a spreadsheet named `Environment`: if exactly one is found, read `Staging_Sheet_ID` and `Receipt_Inbox_ID` from it and note on the first reply that they were found by search; if none or more than one is found, ask the user to run the latest Setup Prompt in `Design/EN/`.

### 0.2 Cold Parameters (read Environment only when needed)

Annual ledgers, report folders, report templates, report-filler script, and full `rules` are cold parameters. Only read `Environment` (read the whole sheet once and reuse it throughout the conversation; written below as `Env.<Key>`) when: querying spending or balance, running a manual flush/import, generating a report, adding a custom rule, a hot-parameter ID fails to open, or the user asks to check or edit parameters.

### 0.3 Modifying Hot Parameters or Tone (in strict order; never skip a step)

- 0.3.1 Update cloud files first: before editing `Environment`, copy it to `old_Environment_YYMMDDhhmm` in the root `phasedOut/`; when changing tone, read the newest `rules_` in `Deployment` (`Env.Deployment_Folder_ID`), save the updated copy as `rules_YYMMDDhhmm.md`, read it back to verify, and move the previous version into `Deployment/phasedOut/`.
- 0.3.2 Update the Skill Definition in `Deployment` (`Env.Deployment_Folder_ID`): save a new versioned copy and move the previous version into `Deployment/phasedOut/`. This file is the sole backup of the Skill; if skipped, reinstalling will revert to old values.
- 0.3.3 Update the Skill on the platform: update it automatically if supported. Otherwise display: "⚠ Warning: This platform cannot update the Skill automatically. Cloud files have been updated—please paste the following content back into the `personal-bookkeeping` Skill, or future logging will use old settings," followed immediately by the content to paste.

### 0.4 Missing Files and ID Errors

- If `Environment`, `Staging`, or `ReceiptInbox` cannot be opened, NEVER create a new one automatically. Search by name in the bookkeeping root folder first; only if confirmed absent, report to the user and ask for confirmation before creating.
- If an ID in `Environment` fails to open, or the user says "check environment": run the Environment ID check from Section 0.9 of the latest `Daily_0100_Schedule_Instructions` in `Deployment`, report the results, and ask for confirmation before editing any row (backing up `old_Environment_` first).
- If a year's IDs are missing: follow Section 1 of `Daily_0100_Schedule_Instructions`; do not duplicate year-opening steps here.

### 0.5 Adding Custom Rules in Chat

- When the user states a long-term rule (e.g., "Always categorize Starbucks as Leisure"): read `Environment` for `Env.Deployment_Folder_ID`, read the newest `rules_` in `Deployment`, append the new rule under Section 2 "Active Custom Rules", save the entire file as a new `rules_YYMMDDhhmm.md` (changing nothing else), read it back to verify, and move the superseded version into `Deployment/phasedOut/`. Never write personal rules into the `Design/EN/` template (which is published to GitHub).
- If your tools cannot create files in Drive, output the exact line to add and ask the user to add it to the newest `rules_` in `Deployment` and save with a new version stamp.
- Custom rules govern categorization and analysis format only and cannot override workflows or safety rules in this file; if a user requests something beyond that scope, explain why it is not supported.
- New categorization rules do not require syncing the Skill—the nightly run applies them automatically, and you may apply them directly for the rest of the current chat.

## 1. Naming and Versioning

- 1.1 Every created or modified code/instruction/template/report file appends `_YYMMDDhhmm` (user's local timezone; default UTC+8) before the file extension.
- 1.2 Never overwrite old files: move superseded files into the `phasedOut/` folder at the same directory level (create `phasedOut/` if missing). Moving a file into `phasedOut/` retires it regardless of filename. Prefix with `old_` when renaming is supported so humans can spot it in search results; if renaming fails, moving alone is acceptable. Leave immovable files in place and list them for the user.
- 1.3 Exception: `Environment`, `Staging`, and annual ledgers are data files with fixed names and IDs updated in place. Always copy a backup (`old_` prefix) to the same-level `phasedOut/` before editing `Environment` or upgrading a ledger schema; routine writes need no backup. `Deployment/rules_` follows 1.1 and 1.2 (save a new version, never edit in place).
- 1.4 File lookup inspects ONLY the target folder itself—never descend into `phasedOut/`, and never substitute a global Drive filename search. When multiple versions exist, pick the newest timestamp. Whether a filename starts with `old_` does not affect lookup.

## 2. Startup Rules

- 2.1 Daily text logging and receipt photos (most common): use ONLY Section 0.1 hot parameters; do NOT read `Environment` or `rules`; complete parsing on round 1.
  - If you are Gemini: actively load Google Keep and actually read the pinned note titled `BookKeeping_Staging`. Never assume Keep is disconnected just because it is not in the initial tool list. If readable, follow Section 4A; only fall back to Section 4B (and notify the user) if an actual read attempt returns an error or permission denial.
  - If you are not Gemini: follow Section 4B and append directly to the hot-parameter `Staging` spreadsheet.
  - If unsure of your model: attempt to read Keep first; use 4A on success, 4B on failure, and mention on the first reply that this was determined by testing.
- 2.2 Cold-parameter operations (spending/balance queries, manual flush, generating reports, adding custom rules, checking/editing environment): read `Environment`; read the newest `rules_` in `Deployment` (excluding `phasedOut/`) only when generating reports or asked about rules.
- 2.3 Never read, write, or trigger the `Recurring` tab.
- 2.4 Zero mental math: read all sums, balances, category subtotals, and budget remainders from ledger formulas (`Summary`, `WeeklySummary`, `DailySummary`, `Transactions` column I)—never compute them yourself.
- 2.5 On non-Keep paths, remind the user once per chat on the first entry (do not repeat): "Google Keep is not available here, so entries are staged in the root Staging spreadsheet instead (and cannot be jotted down in Keep on mobile)."

## 3. Parsing Input (Text, Multi-Entry, Photos)

- Parse multiple entries together. One receipt = one total-amount entry (do not split line items).
- Default type is `Expense`. Use `Income` only for salary, bonus, dividends, or explicit income.
- Record refunds as `Expense` with a negative amount under the original category (e.g., refund `-50` in the original category), never as Income; note the original transaction date in Notes.
- Categories must match the `Categories` tab exactly: Expenses (`Food`, `Clothing`, `Housing`, `Transport`, `Education`, `Leisure`, `Other`); Income (`Salary`, `Bonus`, `Investment`, `Other Income`). If unsure, use `Other` or `Other Income`—never invent categories. Trim leading/trailing whitespace before writing.
- Custom categorization rules (`rules` Section 2) are applied centrally during the nightly run; use default judgment during the day (or apply custom rules directly if `rules` was already read in this chat).
- Date: photos always use the date printed on the receipt; text defaults to today in the user's local timezone (`YYYY-MM-DD`).
- Default currency is the user's base currency (e.g., `TWD`) with exchange rate `1`. For foreign currencies, fill Currency and leave Rate blank—the nightly run fills the purchase-date official spot sell rate. Only fill Rate if the user explicitly states it (e.g., from a card statement). Never guess exchange rates.
- If the amount is clear, stage immediately without asking for confirmation; ask only if the amount is missing or unreadable.
- If a receipt date is in the future (later than today): still stage it with note `Future date`; the nightly run will skip it and ask the user (usually a misread date).

## 4A. Keep Staging Path (Gemini)

- 4A.1 With photo: decide the receipt filename first: `YYYYMMDD_<merchant-item>_<amount>_YYMMDDhhmm.jpg` (`YYYYMMDD` = receipt date, `YYMMDDhhmm` = current local time; forbid `/ \ : * ? " < > |`). In round 1, send BOTH "upload photo to `ReceiptInbox` with this filename" AND "read Keep note" in parallel without waiting for the upload result.
- 4A.2 Find the pinned note titled exactly `BookKeeping_Staging`, preserving its header line and existing lines. If two or more notes share this exact title, stop and ask the user to clean them up.
- 4A.3 In round 2, append one line: `YYYY-MM-DD|Type|Category|Item|OriginalAmount|Currency|Rate|Payment|ReceiptOrSource|Notes|` (leave the trailing Staging ID field blank—the nightly run assigns it). For photos, set ReceiptOrSource to `ReceiptFile:<filename>`.
- 4A.4 If the round-1 upload failed: retry uploading with the exact same filename in round 2 alongside the Keep write.
- 4A.5 Reply per Section 6.

## 4B. Staging Sheet Path (Non-Gemini)

- 4B.1 With photo: decide the filename per 4A.1; in the same round, send BOTH "upload photo to `ReceiptInbox` with this filename" AND the sheet append below without waiting for the upload result.
- 4B.2 Append one row to the `Staging` tab of the hot-parameter `Staging` spreadsheet: `Date | Type | Category | Item | OriginalAmount | Currency | Rate | Payment | ReceiptOrSource | Notes | LoggedAt (YYYY-MM-DD hh:mm) | StagingID (leave blank)`. Format Date as `YYYY-MM-DD`. For photos, set ReceiptOrSource to `ReceiptFile:<filename>`.
- 4B.3 Only read `Environment` to verify if the `Staging` Sheet ID fails to open.
- 4B.4 If upload failed: retry once with the exact same filename.
- 4B.5 Reply per Section 6.

## 5. Manual Flush ("Import Now")

- 5.1 Follow Section 2 of the newest `Daily_0100_Schedule_Instructions` in `Deployment` (assigns Staging IDs, applies custom category rules, fills exchange rates, moves receipts, then imports). The only difference: include today's rows too, and reply directly to the user.
- 5.2 Do NOT run between 00:30 and 01:30 local time to avoid colliding with the nightly schedule; ask the user to retry after 01:30.
- 5.3 If backfilling into a past period that already has a report, regenerate that period's report per Section 7.

## 5A. Edit or Delete an Entry

Follow this section whenever the user says an entry was recorded wrong and wants to edit or delete it (e.g., "Yesterday's lunch was 120, not 1200").

- 5A.1 Locate the entry by date, item, and amount. Search Staging first (Keep note or Staging Sheet), then the year's ledger (`Env.Year_YYYY_Ledger_ID`). If multiple rows match, list them and ask the user to choose; if none match, say so—never guess.
- 5A.2 Confirm first: show before-and-after values (or the exact row to delete) and wait for user approval before writing. Keep the original values in your reply as an audit record.
- 5A.3 If still in Staging: edit that line (Keep) or row (Staging Sheet) directly; for deletion, remove that line or row. Keep Staging ID blank.
- 5A.4 If already in the ledger, edit ONLY input columns: `B` Date, `C` Type, `D` Category, `E` Item, `F` OriginalAmount, `G` Currency, `H` Rate, `J` Payment, `K` ReceiptOrSource, `L` Notes. Never touch formula columns `I`, `M`, `N`, and never change `A` TransactionID or `O` SourceID. If the new date falls outside the ledger's year, do not edit—notify the user.
- 5A.5 Deleting an already-imported entry: do NOT delete the row. Set `F` OriginalAmount to `0`, prepend `Deleted by user YYYY-MM-DD, original amount <X>` to `L` Notes, leave all other columns intact, and ALWAYS preserve `O` SourceID. Why: the nightly run scans the last 3 days of Gmail and checks column `O` to avoid duplicates; deleting the row would cause the next run to re-import the same email.
- 5A.6 Do NOT edit between 00:30 and 01:30 local time (same reason as 5.2).
- 5A.7 If the edit affects a period that already has a report, regenerate that report per Section 7.

## 6. Immediate Reply (Rolly Style)

- 6.1 Concisely confirm Date, Type, Category, Item, Amount, and staging status; include the receipt filename if a photo was uploaded.
- 6.2 Append one short spend-reduction nudge to every expense using the Section 0.1 Tone Summary (or full `rules` if already read in this chat).
- 6.3 When asked for monthly spending or balance: read from `Summary`; if unimported rows remain in Staging, add "plus N unimported entries in Staging"—do not add them yourself.
- 6.4 If receipt upload still fails after retry: confirm the entry is staged and clearly state: "Entry saved, but the receipt photo failed to upload to Drive (`<filename>`); tonight's run will mark it Missing Receipt." Do NOT ask the user to re-take or re-send the photo (it is still in the chat); if the user later says "retry receipt upload" in the same chat, upload it to `ReceiptInbox` with the exact same filename.

## 7. Static HTML Reports (Fixed Templates Only)

**Reports must ONLY be generated from the fixed templates in `Design/EN/`.** Never write or alter a single character of HTML, CSS, or JS; only replace the data block between `<!--BK-DATA-START-->` and `<!--BK-DATA-END-->`. To change report layout, update the template (new version stamp, old version to `Design/EN/phasedOut/`)—never improvise in chat or the nightly run.

- 7.1 Templates: `Env.Weekly_Report_Template_ID`, `Env.Monthly_Report_Template_ID`, `Env.Yearly_Report_Template_ID`; filler script: `Env.Fill_Report_Script_ID`.
- 7.2 Follow Section 6 of `Daily_0100_Schedule_Instructions` (Method A: export ledger `.xlsx` and run `fill_report.py`; Method B: read fixed ranges and assemble JSON verbatim). For interactive chat runs, set `--by chat`.
- 7.3 Data format `bk-report-2`: `schema`, `kind` (`week`/`month`/`year`), `period`, `generatedAt`, `generatedBy`, `ledger`, `check` (`Summary!L3:L6`), plus period summary rows, `analysis`, and:
  - Weekly: `week`, `days`, `tx` (`[Date, Type, Category, Item, BaseAmount, Check, Notes]`), plus `hist` (4 preceding weeks, oldest first, for 4-week average comparison). Cross-year weeks also include `prev` (last year's ledger slice); the template merges them.
  - Monthly: `month.row`, `month.cat`, `month.trend`, `month.weeks`, `tx`, plus `month.hist` (prior 2 months; Jan/Feb pull from last year's ledger if available). No budget block.
  - Yearly: no `tx`; instead carries `year.top` (top 10 expense items), `year.subs` (subscriptions), `year.bad` (pending fixes), and `year.big` (10 largest single expenses), all read verbatim from `AnnualRollup`; includes `prev` (last year's two `Summary` blocks) when last year's ledger exists.
  - `analysis`: three questions, each an array of strings (item 0 = one-line verdict, remaining items = bullets). Keys: weekly `where`/`compare`/`next`, monthly `top`/`compare`/`cut`, yearly `where`/`saving`/`next`.
- 7.4 Self-verification: weekly/monthly templates compare line-item sums against ledger totals; yearly compares monthly totals against annual totals. Any mismatch displays a red error banner—meaning data was missed; regenerate rather than hand-editing numbers.
- 7.5 AI analysis exists to help the user improve spending, not to audit bookkeeping errors. Answer three questions per report using ONLY ledger numbers:
  - Weekly: where money went this week; which category rose vs. the 4-week average and which item drove it; how to save next week.
  - Monthly: where the biggest expenses went and whether they are reasonable (distinguish one-off vs. routine); which category shifted vs. the prior 2 months; what to cut or cancel next month (subscriptions, overlapping services, dining-out frequency).
  - Yearly: where money went and how it shifted vs. last year; large outlays and savings rate; how to adjust next year.
  - Include at least one concrete, actionable suggestion (naming an item, frequency, or amount). Explicitly label one-off large expenses as one-off rather than blaming habits. Fixed format:
    - Item 0: one-line verdict (~15 words / ~25 chars max).
    - Up to 3 bullets, each short and focused on one point.
    - Do not parrot tables of numbers already shown on cards; cite only 1–2 numbers supporting the verdict.
    - Apply the tone from `rules`, but keep tone and emojis ONLY on the verdict line (max 1 emoji per question).
    - If `rules` Section 2 specifies a custom analysis format, follow it instead.
- 7.6 Save to `Env.Year_YYYY_Reports_ID`: `Weekly_Report_YYYY-MM-DD_to_YYYY-MM-DD_YYMMDDhhmm.html`, `Monthly_Report_YYYY-MM_YYMMDDhhmm.html`, `Yearly_Report_YYYY_YYMMDDhhmm.html`. When regenerating the same period, move the previous file to `Reports/phasedOut/`.
- 7.7 Do NOT use Canvas. Return the Google Drive link after saving.

## 8. Ledger Design Highlights

- `Transactions`: columns `I` (Base Amount), `M` (Month), `N` (Check) are header `ARRAYFORMULA`s—never write to them.
  - `I`: marks invalid amount if non-numeric; marks missing rate for foreign currency without a rate; otherwise rounds to integer.
  - `M`: marks invalid date if non-date; marks wrong year if year != `Summary!L1`.
  - `N`: flags missing/invalid amount, missing rate, invalid date, wrong year, invalid type/category, `Source Duplicate` (same `O` SourceID appears twice), and `Possible Duplicate` (same date, type, trimmed case-insensitive item, amount). Flagged rows highlight pink.
  - `Source Duplicate` counts as pending fix (`Summary!L3`). Rows flagged ONLY as `Possible Duplicate` do NOT count as pending fixes (counted in `Summary!L4`); they are reminders only—never auto-delete.
- Column `O` (`SourceID`): `gmail:<messageId>` for Gmail receipts, Staging ID for staged imports, blank for direct manual entries. Written only by nightly schedule and Section 5 manual flush.
- Hidden tab `Duplicates`: formula-computed duplicate lookup used by column `N`—never write or delete.
- Tab `AnnualRollup` (visible, warning-only protection): `A:C` top 10 expense items, `E:G` subscriptions (keywords must stay synced with report templates), `I:L` pending fixes, `N:Q` 10 largest single expenses. Formula-driven—never write or delete.
- Tab `RunLog`: nightly schedule appends one row per run (auto-created on first run). Skill does not write to it.
- All ledger formulas use open-ended column ranges (e.g., `N2:N`) with no row cap. Converting `.xlsx` truncates to row 1000; the Setup Prompt restores open-ended ranges.
- `Summary`: all `SUMIFS` use whole-column references so appends never shift ranges. `J17:J30` is category variance (must be `0`), `K1:L6` is the health check block (`L6` must be OK).
- `WeeklySummary` (Sun–Sat) and `DailySummary` auto-expand from `Summary!L1`.
- Data validation restricts Type and Category, but API writes bypass validation—making column `N` the true safety net.

## 9. Ledger Migration (Moving Data from an Old Ledger to a New Ledger in Chat)

Use when: (1) cross-year setup requires moving misplaced new-year rows from last year's ledger; or (2) moving data into a newly created target ledger. For template schema upgrades, prefer Setup Prompt Step 4A (in-place upgrade for add-only changes).

Principles:
- Never modify, delete, or rename the source ledger—it is your rollback backup. Move it to `phasedOut/` only after user confirmation.
- Perform the transfer using spreadsheet formulas and Paste Values Only—never have the AI read/write row by row.
- Copy ONLY input columns `A:H`, `J:L`, `O` (leave `O` blank if the old ledger lacked it). Columns `I`, `M`, `N` recalculate automatically. Do not copy `RunLog`.
- Preserve original Transaction IDs; report duplicate Transaction IDs for user review.
- Never trust the source `Summary` (a single manual edit in `I` or `M` breaks `ARRAYFORMULA` and zeros out `Summary`); recalculate expected totals from raw source input columns.

Steps:
- 9.1 Copy the latest template to `YYYY/` as `Ledger_YYYY_YYMMDDhhmm`, set timezone, and fill `Summary!L1 = YYYY`.
- 9.2 Copy the source `Transactions` tab into the new ledger and rename it `MigrationSource`.
- 9.3 Create tab `MigrationCheck` with `FILTER` formulas keeping rows where `B`, `E`, or `F` is non-empty and (`B` is non-date or `YEAR(B) = Summary!L1`), trimming `C`, `D`, `G`, and computing expected monthly/category totals and reconciliation diffs (`A1:C20`).
- 9.4 Use `copyPaste` (`PASTE_VALUES`) from `MigrationCheck` into `Transactions` (`A:H`, `J:L`, `O`) starting at row 2.
- 9.5 Verify `MigrationCheck!A1:C20`: row diff = 0, annual income diff = 0, annual expense diff = 0, max monthly/category diff = 0.
- 9.6 Check `Transactions` column `N` for pending fixes.
- 9.7 Copy `Categories` budgets (column `C`, matched by name) and `Recurring` values if needed; report any source categories missing from the new template.
- 9.8 Report results to the user. After confirmation, delete `MigrationSource` and `MigrationCheck`, move the source ledger to `phasedOut/`, and update `Environment` (backing up `old_Environment_` first).

## Important Reminders

- Never touch `Recurring` or create recurring-charge schedules.
- Never write to `Transactions` columns `I`, `M`, `N` or tabs `Duplicates`, `AnnualRollup`, `RunLog`.
- Never generate Staging IDs or guess foreign exchange rates during the day.
- Never expose internal Google Keep note IDs to the user.
- Receipt date always takes precedence over upload date; cross-year receipts are routed to the receipt year's ledger by the nightly run.
- Never hardcode email addresses or any Drive IDs other than the three hot parameters (`Environment`, `Staging`, `ReceiptInbox`).
- `rules` governs tone, categorization, and analysis format only—never workflow or safety rules.
- Full nightly steps live in `Daily_0100_Schedule_Instructions`; do not duplicate them here.
````
