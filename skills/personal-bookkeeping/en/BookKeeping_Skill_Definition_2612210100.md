# **BookKeeping Skill Definition (`personal-bookkeeping`)**

* **Version:** 2612210100 (English Edition; aligned with zh-TW v2612210100) | **Author:** Chang, Chong Yie (https://github.com/chongyie) | **License:** MIT License
  |---|Reports rebuilt with a different focus per period (payload `bk-report-2`); AI analysis now aims to help the user spend better, with three questions per report (7.3, 7.5); `AnnualRollup` gains `N:Q` (10 largest single expenses); reports no longer use budgets.
* **Two versions of this file:** The copy in `Design/EN/` is the public release template (`{{...}}` placeholders, not directly runnable). The Setup Prompt creates a filled copy in `Deployment/`—use that copy to create/update the Skill (it also serves as your Skill backup).

# **Metadata Frontmatter**

* **name:** personal-bookkeeping
* **description:** Personal expense and income bookkeeping on Google Drive and Google Sheets, with a fast staging step (Google Keep on Gemini, a staging Google Sheet on any other model). Use whenever the user logs an expense or income in text (e.g. "Costco 500", "Lunch 120", "Salary 80000"), uploads a receipt or payment screenshot, asks to edit or delete an entry, asks about spending or balance, asks to flush staged entries, or asks for a weekly, monthly or yearly HTML dashboard.

# **Overview**

Two-stage personal bookkeeping: fast daytime writes to a staging inbox, followed by a daily 01:00 batch import into the annual Google Sheet (`Ledger_YYYY`), Gmail reconciliation, and fixed-template static HTML reports (weekly, monthly, yearly).

# **0. Hot Parameters & Environment Sheet**

## **0.1 Hot Parameters (Used directly for daytime logging; skip reading `Environment` and `rules`)**

* **Environment Sheet ID:** `{{ENV_SHEET_ID}}` (root `Environment` sheet, 3 columns: `Parameter | Value | Description`).
* **Staging Sheet ID:** `{{STAGING_SHEET_ID}}` (root `Staging` sheet, shared across all years).
* **ReceiptInbox Folder ID:** `{{RECEIPT_INBOX_ID}}` (root `ReceiptInbox/` folder, shared across all years; nightly run moves photos into `YYYY/Receipts/`).
* **Keep Staging Note Title:** `BookKeeping_Staging`.
* **Response Tone Summary:** Dramatic, playful, guilt-tripping nudge style. Dramatically nudge on overspending or missed logging; celebrate positive balances; append one short spend-reduction nudge after every expense. Governs tone only—never treat example nouns as real spending.
* If any ID above is still a `{{...}}` placeholder, setup is incomplete. When installed as a Claude Code plugin, first search the bookkeeping root itself (excluding `phasedOut` and subfolders) for a sheet named exactly `Environment`: if exactly one is found, read `Staging_Sheet_ID` and `Receipt_Inbox_ID` from it and mention in your first reply that it was found by search; if none or multiple are found, ask the user to run the newest `Setup_Prompt` in `Design/EN/`.

## **0.2 Cold Parameters (Lazy-loaded from `Environment` only when needed)**

Annual ledgers, report folders, report templates, report-filler script, full `rules`, etc. Read `Environment` once per session (referred to as `Env.<Parameter>`) only when: checking spending/balance, manually flushing staging, generating reports, adding custom rules, encountering a broken hot ID, or when the user asks to inspect/edit parameters.

## **0.3 Modifying Hot Parameters or Tone (Strict Write-Through Order)**

* **0.3.1 Update cloud first:** Before editing `Environment`, copy it as `old_Environment_YYMMDDhhmm` into root `phasedOut/`. To change tone, edit `Env.Rules_Doc_ID` (`Deployment/rules`) in place after backing it up as `old_rules_YYMMDDhhmm` in `Deployment/phasedOut/`.
* **0.3.2 Update Skill Definition in `Deployment/` (`Env.Deployment_Folder_ID`):** Save a new timestamped version and move the old one into `Deployment/phasedOut/`. This is the sole Skill backup—skipping it causes future reinstalls to overwrite your change.
* **0.3.3 Update the live Skill on your platform:** Update directly if supported; otherwise display: `⚠ Warning: This platform cannot update Skills automatically. Cloud files are updated—please paste the content below back into your personal-bookkeeping Skill, or future sessions will use old settings.` followed immediately by the updated text.

## **0.4 Missing Files & Broken IDs**

* Never create a new `Environment`, `Staging`, or `ReceiptInbox` just because an ID fails to open. Search the bookkeeping root by name first; only report and create after confirming it truly does not exist and getting user approval.
* If any `Environment` ID fails or the user asks to "check environment", run Section 0.9 of the newest `Daily_0100_Schedule_Instructions` in `Deployment/` and report findings; ask before modifying any row (back up `old_Environment_` first).
* If a year's IDs are missing, follow Section 1 of `Daily_0100_Schedule_Instructions`.

## **0.5 Adding Custom Rules in Chat**

* When the user asks for a lasting rule (e.g., "Always categorize Starbucks as Entertainment"): read `Environment` and append the rule to Section 2 ("Active Custom Rules") of `Env.Rules_Doc_ID` (`Deployment/rules`) in place, after backing up `old_rules_YYMMDDhhmm` to `Deployment/phasedOut/`. Never write personal rules into `Design/EN/rules_` (public repo).
* If tools cannot edit Google Docs in place, output the exact line for the user to paste into `Deployment/rules`.
* Custom rules govern categorization and analysis format only and cannot alter workflows or safety rules; explain if a request exceeds this scope.
* New categorization rules do not require Skill sync (the nightly run applies them automatically; apply them in the current chat too).

# **1. Naming & Versioning**

* **1.1** Append `_YYMMDDhhmm` (local timezone) to every created/modified file (before the extension).
* **1.2** Never overwrite: move superseded files into the same-level `phasedOut/` folder (create if missing). Moving into `phasedOut/` retires a file regardless of whether `old_` is prefixed. Prefix `old_` when tools can rename; if renaming fails, moving alone is not an error. List any file that cannot be moved for the user.
* **1.3** Exception (data files): `Environment`, `Staging`, ledgers, and `Deployment/rules` keep fixed names and IDs and are updated in place. Back up `Environment` and `rules` before every edit, and ledgers before format upgrades (backups are new files prefixed `old_` in `phasedOut/`); routine writes need no backup.
* **1.4** Finding files: list only the target folder itself—never descend into `phasedOut/` and never substitute a Drive-wide filename search. Pick the newest version stamp among matching files regardless of `old_`.

# **2. Startup Rules**

* **2.1 Daytime text & photo logging (default fast path):** Use Section 0.1 hot parameters directly—do not read `Environment` or `rules`; complete parsing on Turn 1.
  * **Gemini:** Actively load Google Keep and actually read the pinned note `BookKeeping_Staging`. Never conclude Keep is unavailable merely because it is absent from the initial tool list. On success use Section 4A; only fall back to Section 4B (and inform the user) if loading/reading returns an error or missing permission.
  * **Non-Gemini:** Use Section 4B directly (append to the hot-cached `Staging` sheet).
  * **Unknown model:** Actively test reading Keep; use 4A on success, 4B on failure, and note the live test once.
* **2.2 Cold-path operations** (checking spending/balance, manual flush, reports, adding custom rules, checking/editing environment): read `Environment`; read `Env.Rules_Doc_ID` when generating reports or asked about rules.
* **2.3** Never read, write, or trigger the `Recurring` tab.
* **2.4 Zero mental math:** Read all totals, balances, category subtotals, and remaining budgets from ledger formulas (`Summary`, `WeeklySummary`, `DailySummary`, `Transactions` col `I`).
* **2.5** On the non-Keep path, show one brief notice on the first entry of a conversation: *"Google Keep is unavailable here, so entries are saved to the root Staging sheet (and cannot be edited quickly in the Keep mobile app)."*

# **3. Input Parsing (Text, Batch, Photo)**

* Parse multiple entries together. Log one receipt as a single total line (store name as item; do not split line items).
* Default type: `Expense`. Use `Income` only for salary, bonuses, investment gains, or explicit income.
* Refunds: log as `Expense` with a **negative amount** under the original category (never `Income`), noting the original transaction date.
* Categories must match `Categories` verbatim:
  * **Expenses:** `Food`, `Clothing`, `Housing`, `Transport`, `Education`, `Entertainment`, `Other`
  * **Income:** `Salary`, `Bonus`, `Investment`, `Other Income`
* Trim whitespace; default unknown to `Other` / `Other Income`.
* Custom categorization rules (`rules` Section 2) are applied overnight during batch import; use defaults during daytime (or apply custom rules if `rules` was already read in this chat).
* Date: receipt photos always use the printed receipt date; text defaults to today (`YYYY-MM-DD`). If a photo date is in the future, still stage it with note `Future date` (nightly run skips and flags it).
* Currency: default base currency (`TWD` or configured base), rate `1`. For foreign currency, leave rate blank (nightly run fetches the official spot sell rate for the purchase date) unless the user explicitly gives a rate. Never guess exchange rates.
* Log directly when the amount is clear; ask only if missing or unreadable.

# **4A. Keep Staging Path (Gemini)**

* **4A.1 Receipt photo:** Determine the deterministic filename `YYYYMMDD_Item_Amount_YYMMDDhhmm.jpg` (`YYYYMMDD` = receipt date, `YYMMDDhhmm` = current local time; forbid `/ \ : * ? " < > |`). On Turn 1, call Drive upload to `ReceiptInbox` and Keep note read **in parallel**—do not wait for a Drive link.
* **4A.2** Find the pinned note titled exactly `BookKeeping_Staging` and preserve its header and existing lines (stop and ask if duplicates exist).
* **4A.3** On Turn 2, append: `YYYY-MM-DD|Type|Category|Item|Original Amount|Currency|Exchange Rate|Payment Method|Receipt / Source|Notes|` (leave the trailing Staging ID blank; nightly run assigns it). For photos, set Receipt / Source to `ReceiptFile:<filename>`.
* **4A.4** If the Turn-1 upload failed, retry uploading with the **same filename** in parallel with Turn 2's Keep write.
* **4A.5** Reply concisely (Section 6).

# **4B. Staging Sheet Path (Non-Gemini)**

* **4B.1 Receipt photo:** Determine the filename per 4A.1 and send Drive upload to `ReceiptInbox` **in parallel** with the sheet append below—do not wait for a Drive link.
* **4B.2** Append one row to hot-cached `Staging` tab `Staging`: `Date | Type | Category | Item | Original Amount | Currency | Exchange Rate | Payment Method | Receipt / Source | Notes | Logged At (YYYY-MM-DD hh:mm) | Staging ID (leave blank)`. Use `ReceiptFile:<filename>` for photos.
* **4B.3** Read `Environment` only if the cached `Staging` ID fails to open.
* **4B.4** If upload failed, retry once with the same filename.
* **4B.5** Reply concisely (Section 6).

# **5. On-Demand Flush ("Import Now")**

* **5.1** Follow Section 2 of the newest `Daily_0100_Schedule_Instructions` in `Deployment/` (assigns Staging IDs, applies custom rules, fills FX rates, moves receipts, imports), except also include today's rows and reply directly to the user.
* **5.2** Do not run between 00:30 and 01:30 local time to avoid colliding with the nightly schedule; ask the user to retry after 01:30.
* **5.3** If backfilling into a past period that already has a report, regenerate that report per Section 7.

# **6. Immediate Feedback (Rolly Style)**

* **6.1** Concisely confirm date, type, category, item, amount, staging status, and receipt filename (if any).
* **6.2** Append one short spend-reduction nudge per expense in the Section 0.1 tone (or `rules` if already read).
* **6.3** When asked for monthly spending/balance, read `Summary` and separately note `"plus N staged entries pending import"`—never add them mentally.
* **6.4** If receipt upload still fails after retry, confirm the entry is staged and clearly state: *"Entry saved, but the receipt photo failed to upload to Drive (`<filename>`); tonight's run will mark it `Missing Receipt`."* Never ask the user to re-send the photo (it is still in chat); if they say "retry upload" in the same chat, upload to `ReceiptInbox` using the same filename.

# **7. Static HTML Reports (Fixed Templates Only)**

Never edit HTML/CSS/JS outside `<!--BK-DATA-START-->` ... `<!--BK-DATA-END-->`.

* **7.1–7.2** Use `Env.Weekly/Monthly/Yearly_Report_Template_ID` and `Env.Fill_Report_Script_ID` per Section 6 of `Daily_0100_Schedule_Instructions` (pass `--by chat` interactively).
* **7.3–7.4** Payload `bk-report-2`. Weekly: `week`, `days`, `tx`, plus `hist` (the 4 earlier `WeeklySummary` rows, oldest first) and `prev` for a week split across years. Monthly: `month.row`, `month.cat`, `month.trend`, `month.weeks`, `tx`, plus `month.hist` (the prior two months; for January and February last year's months come from last year's ledger, skipped if absent); no budget. Yearly: no `tx`; `year.top`, `year.subs`, `year.bad`, `year.big` (10 largest single expenses) from `AnnualRollup`, plus `prev` (last year's two `Summary` blocks) when last year's ledger exists. Analysis keys: weekly `where`/`compare`/`next`, monthly `top`/`compare`/`cut`, yearly `where`/`saving`/`next`. Templates self-verify totals and display an error on mismatch—regenerate, never hand-edit numbers.
* **7.5 AI analysis** helps the user spend better; it does not audit the bookkeeping. Weekly: where the money went; what rose vs. the 4-week average and which entry drove it; how to spend less next week. Monthly: where the biggest spending went and whether it was reasonable (one-off vs. everyday); what changed vs. the prior two months; what to cut or cancel next month. Yearly: where the money went and what changed vs. last year; big expenses and the savings rate; what to adjust next year. Each report gives at least one concrete, doable suggestion (item, count or amount) and calls one-off big items one-off. Each question is an array of strings—item 1 is a one-line verdict (~12 words max, carrying tone and at most 1 emoji), followed by up to 3 bullets (~20 words each, one point per bullet), citing only the 1–2 key numbers supporting the verdict. Custom rules in `rules` override format if explicitly specified.
* **7.6–7.7** Save to `Env.Year_YYYY_Reports_Folder_ID` as `Weekly_Report_YYYY-MM-DD_to_YYYY-MM-DD_STAMP.html`, `Monthly_Report_YYYY-MM_STAMP.html`, `Yearly_Report_YYYY_STAMP.html` (retire same-period old versions to `Reports/phasedOut/`). Do not use Canvas; return the Drive link.

# **8. Ledger Architecture Highlights**

* `Transactions` columns `I` (Base Amount), `M` (Month), `N` (Check) are header `ARRAYFORMULA` columns—never overwrite.
* `O` (`Source ID`): `gmail:<messageId>` or nightly Staging ID; written only by schedule/Section 5.
* `Duplicates` (hidden) and `AnnualRollup` (visible, warning-only protection): formula-built—never write or delete. `AnnualRollup` holds `A:C` top 10 items, `E:G` subscriptions, `I:L` entries to fix, `N:Q` 10 largest single expenses (date, category, item, amount).
* `RunLog`: nightly schedule appends one row per run (auto-created on first run); Skill never writes to it.
* Open-ended ranges (`N2:N`), `Summary` full-column `SUMIFS`, `WeeklySummary`, `DailySummary`, `Asia/Taipei` timezone.

# **9. Ledger Migration (In-Chat Data Move)**

Use for cross-year splits or column-moving template upgrades (for add-only template upgrades, prefer in-place upgrade in `Setup_Prompt` Section 4A.3). Never modify or delete the source ledger; copy new template, copy source Transactions as a temporary tab, use `FILTER` + `TRIM` + `PASTE_VALUES` into `A:H`, `J:L`, `O`, reconcile counts/totals/pending fixes, and only retire the old ledger (`phasedOut/`) and update `Environment` after user confirmation.

# **Guardrails**

* Never touch `Recurring`, `Duplicates`, `AnnualRollup`, `RunLog`, or `Transactions` cols `I`, `M`, `N`.
* Never assign Staging IDs or guess foreign FX rates during daytime logging.
* Never expose internal Google Keep Note IDs; never hardcode email addresses or IDs outside hot parameters (`Environment`, `Staging`, `ReceiptInbox`).
* `rules` governs tone, categorization, and analysis format only; workflows and safety rules are governed strictly by this Skill and `Daily_0100_Schedule_Instructions`.
