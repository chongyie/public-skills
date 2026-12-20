# **Personal Bookkeeping System — Architecture & System Design (EN)**

**Version**: 2612210100 (v1.21)
**Target Directory**: `BookKeeping/Design/EN/` (Template — zero real Drive IDs, zero personal rules)

# **0. Document Purpose & Decision Framework**

This document records the architecture, operational boundaries, and engineering rationale behind the Personal Bookkeeping System built on Google Workspace and AI assistants (Gemini, Claude, and other MCP/connector-capable platforms).

Every major design decision is documented using a four-part structure:

* **Background**: The constraint or failure mode that motivated the decision.
* **Choice**: The adopted design.
* **Trade-offs**: Known compromises and costs.
* **When to Reconsider**: Concrete conditions under which the choice should be revisited.

## **0.1 Core System Goals**

* **Sub-25s Daytime Logging**: Logging a text expense or receipt photo must feel effortless during the day, minimizing tool round trips and avoiding slow spreadsheet sub-agents.
* **Audit-Grade Nightly Accounting**: Heavy work—multi-source deduplication, FX lookup, receipt URL resolution, custom rule classification, annual ledger posting, and HTML dashboard generation—runs unattended at 01:00.
* **Portability & Multi-Platform Compatibility**: Templates in `Design/EN/` contain zero real Drive IDs and zero personal rules, allowing clean deployment on Gemini, Claude, or any future assistant.

## **Inviolable Principles**

* **Never lose or overwrite user financial data**: `Environment`, `Staging`, annual ledgers (`Ledger_YYYY`), `ReceiptInbox/`, `Receipts/`, `Reports/`, and active `Deployment/rules` are data files—always find and reuse, never blindly recreate.
* **Idempotent nightly import**: Running the 01:00 job twice for the same day must never produce duplicate ledger entries.
* **Zero secrets or personal IDs in `Design/`**: All live IDs and personal rules live strictly in `Deployment/` and `Environment`.

# **1. Storage & Directory Architecture**

* **Background**: Mixing templates, live ID-filled instructions, raw receipts, annual ledgers, and archived versions in a flat folder causes accidental overwrites and makes upgrades error-prone.
* **Choice**: Partition `BookKeeping/` into:
  * `Design/` (and `Design/EN/`): Clean, portable templates (`BookKeeping_Skill_Definition`, `Daily_0100_Schedule_Instructions`, `Setup_Prompt`, `BookKeeping_System_Design`, `README`, `history`, `rules`, `fill_report.py`, `UC_Diagrams.md`, `UC1–UC5.png`, and `.xlsx` ledger template).
  * `Deployment/`: Live, ID-filled Skill definition, nightly schedule instructions, and the user's active `rules` document.
  * `ReceiptInbox/`: Global flat upload target for daytime receipt photos.
  * `Environment`: Central key-value configuration Sheet.
  * `Staging`: Global staging Sheet with `Staging` and `RunLog` tabs.
  * `YYYY/` (per calendar year): `Ledger_YYYY`, `Receipts/`, `Reports/`, and `phasedOut/`.
* **Trade-offs**: Slightly deeper folder tree during initial setup.
* **When to Reconsider**: Only if Google Drive API introduces native versioned environments.

# **2. Daytime Staging Architecture (Fast Write Path)**

## **2.1 Dual-Backend Staging: Google Keep (Gemini) vs. `Staging` Sheet (Non-Gemini)**

* **Background**: On Gemini, writing to Google Sheets invokes a dedicated Sheets sub-agent (~28–33s per call), whereas Google Keep note read/append uses direct lightweight tools (~9.5s per turn, ~1.8–2.2s pure API). Conversely, on non-Gemini platforms (e.g., Claude with a direct Google Sheets API connector), appending a row to `Staging` takes ~0.35s pure API (~5.7–5.9s end-to-end with reasoning) and Google Keep is typically unavailable.
* **Choice**:
  * **Gemini**: Daytime entries append to the Google Keep note `BookKeeping_Staging` (one pipe-delimited line per entry).
  * **Non-Gemini (Claude, etc.)**: Daytime entries append directly to the `Staging` Google Sheet (`Staging` tab).
  * **Nightly 01:00 Job**: Reads BOTH `BookKeeping_Staging` (if accessible) and the `Staging` Sheet, merges, deduplicates, and posts to `Ledger_YYYY`.
* **Trade-offs**: Maintaining two staging formats requires a unified parser in the nightly job.
* **When to Reconsider**: If Gemini exposes a direct low-latency `sheets:append_row` tool bypassing the Sheets sub-agent, Gemini can converge onto the `Staging` Sheet directly.

## **2.2 Parallel Receipt Upload & Deterministic Filenames**

* **Background**: Uploading a photo first to obtain a Drive URL, then writing the staging entry sequentially, adds an extra full LLM round trip (+10–15s) and requires looking up the current year's `Receipts/` folder ID.
* **Choice**: Daytime photo logging generates a deterministic filename (`YYYYMMDD_HHmmss_<short_merchant>.jpg`) and executes the Drive upload to `ReceiptInbox/` (whose ID is hot-cached in the Skill) **in parallel** with writing the staging entry (which records only the filename, not the Drive URL). At 01:00, the nightly job moves files from `ReceiptInbox/` into `YYYY/Receipts/` and resolves the clickable Drive URL into `Ledger_YYYY`.
* **Trade-offs**: Receipt URLs are not immediately clickable in `Staging` until after 01:00.
* **When to Reconsider**: Never for Gemini; parallelization is a strict latency win with zero data-loss risk.

## **2.3 Edit & Delete During Daytime**

* **Background**: Users occasionally mistype an amount or log a duplicate before 01:00.
* **Choice**: Daytime edits/deletes modify the pending entry in `BookKeeping_Staging` (or `Staging` Sheet) directly; once posted to `Ledger_YYYY`, edits target `Ledger_YYYY` directly.
* **Trade-offs**: Slight branching logic between pending vs. posted entries.
* **When to Reconsider**: If real-time ledger posting becomes sub-3s.

# **3. Nightly 01:00 Batch Processing Architecture**

## **3.1 Single-Source Nightly Orchestration**

* **Background**: Spreading accounting logic across daytime prompts slows down logging and leads to inconsistent categorization or FX rates.
* **Choice**: Concentrate all heavy accounting work in `Daily_0100_Schedule_Instructions` executed at 01:00 local time: read `Environment` & `Deployment/rules`, drain `BookKeeping_Staging` + `Staging`, move & link receipts from `ReceiptInbox/`, resolve FX rates, apply custom rules, assign `RowID`, post to `Ledger_YYYY`, update `RunLog`, and refresh dashboards.
* **Trade-offs**: Annual ledger is up to 24 hours behind daytime entries (unless user triggers manual flush).
* **When to Reconsider**: If users require instant real-time ledger analytics.

## **3.2 Deduplication Strategy**

* **Background**: Dual staging sources or retried nightly runs can introduce duplicates.
* **Choice**: Assign deterministic `RowID`s during nightly import and cross-check `(Date, Amount, Merchant, Payment)` against existing `Ledger_YYYY` rows and the `Duplicates` audit tab.
* **Trade-offs**: Legitimate identical same-day purchases at the same merchant require distinct timestamps or notes.
* **When to Reconsider**: If bank/card transaction IDs become available via API.

## **3.3 Nightly Assignment of Staging IDs (`RowID`)**

* **Background**: Generating sequential IDs during daytime logging requires reading the current max ID from Sheets, breaking the fast hot path.
* **Choice**: Leave `RowID` blank during daytime staging; assign sequential/deterministic `RowID`s solely during the 01:00 nightly import.
* **Trade-offs**: Daytime confirmation messages do not show a permanent `RowID`.
* **When to Reconsider**: Only if external systems need an immediate daytime primary key.

## **3.4 Nightly FX Rate Resolution**

* **Background**: Fetching live exchange rates during daytime logging adds web search latency and network variance.
* **Choice**: Record the original amount and currency code (`JPY`, `USD`, `EUR`, etc.) during daytime staging; resolve the daily closing/spot FX rate to `Base_Currency` once per currency at 01:00.
* **Trade-offs**: Minor intraday FX variance compared to exact card settlement rate (adjustable later if needed).
* **When to Reconsider**: If users routinely reconcile against exact credit card billing statements via automated statement import.

## **3.5 Nightly Custom Rules & `rules` Scope**

* **Background**: Loading a long personal `rules` document on every daytime log adds ~5–12s of extra tool latency and token overhead.
* **Choice**: During daytime logging, apply only lightweight default categorization; evaluate full personal custom rules from `Deployment/rules` during the 01:00 nightly run (which can re-categorize, split, tag, or flag entries).
* **Trade-offs**: Daytime confirmation may show a generic category that gets refined overnight.
* **When to Reconsider**: If a platform provides zero-latency pinned context for `Deployment/rules`.

# **4. Annual Ledger Schema & Formula Integrity**

* **Background**: Converting `.xlsx` templates into Google Sheets frequently causes Google's importer to wrap dynamic array formulas in `ARRAY_CONSTRAIN(..., 1000, ...)`, silently breaking totals once a ledger exceeds 1,000 rows.
* **Choice**: Standardize every `Ledger_YYYY` with tabs `Transactions`, `Summary`, `WeeklySummary`, `DailySummary`, `Duplicates`, and `AnnualRollup`. Mandate an 11-cell formula audit during setup (`Transactions!I1, M1, N1`; `Summary!L3, L4`; `Duplicates!A1, B1`; `AnnualRollup!A1, E1, I1, N1`) to eliminate any `ARRAY_CONSTRAIN` or 1,000-row cap, and keep `AnnualRollup` visible with warning-only protection.
* **Trade-offs**: Requires a one-time verification pass per new year.
* **When to Reconsider**: If Google Sheets fixes `.xlsx` dynamic array import truncation.

# **5. Configuration, Parameter Tiering & File Lifecycle**

## **5.1–5.5 Core Parameter Management**

* Centralize all folder and file IDs in `Environment` (`Key | Value | Notes`) so nightly jobs and upgrades have a single source of truth.
  |---|only global, stable IDs belong in the hot tier.

## **5.6 Hot vs. Cold Parameter Tiering**

* **Background**: Reading `Environment` on every daytime log adds ~6.6s and 1 full round trip.
* **Choice**: Embed exactly three stable, global hot parameters into `Deployment/BookKeeping_Skill_Definition`: `{{ENV_SHEET_ID}}`, `{{STAGING_SHEET_ID}}`, and `{{RECEIPT_INBOX_ID}}` (plus `BookKeeping_Staging` note title). All year-specific ledger/folder IDs and personal rules remain cold parameters read only at 01:00 or on-demand queries.
* **Trade-offs**: Re-running setup is required if `Environment`, `Staging`, or `ReceiptInbox/` is ever replaced.
* **When to Reconsider**: Never—these three IDs are immutable across years.

## **5.7 `Design/` vs. `Deployment/` Separation**

* **Background**: Editing live IDs directly inside `Design/` files contaminated templates and made sharing or cross-platform replication unsafe.
* **Choice**: Keep `Design/` and `Design/EN/` 100% template-only (`{{...}}` placeholders, blank custom rules). Generate all live ID-filled files into `Deployment/`.
* **Trade-offs**: Setup must copy and substitute placeholders into `Deployment/`.
* **When to Reconsider**: Never.

## **5.8 Data Files vs. Code Files**

* **Background**: Treating all files uniformly during upgrades risked overwriting `Environment`, `Staging`, or `rules`.
* **Choice**: Strictly classify `Environment`, `Staging`, `Ledger_YYYY`, `ReceiptInbox/`, `Receipts/`, `Reports/`, and `Deployment/rules` as **data files** (find & reuse, never overwrite), and `BookKeeping_Skill_Definition`, `Daily_0100_Schedule_Instructions`, and `fill_report.py` as **code files** (regenerate & retire old versions).
* **Trade-offs**: None.
* **When to Reconsider**: Never.

## **5.9 `rules` Template vs. Active `Deployment/rules`**

* **Background**: Storing personal merchant/category rules inside `Design/rules_STAMP` leaked personal data into templates and caused merge conflicts on upgrade.
* **Choice**: `Design/EN/rules_STAMP` ships with an empty custom rules section; the user's active rules live exclusively in `Deployment/rules` and are preserved across all upgrades.
* **Trade-offs**: Users must remember to edit `Deployment/rules`, not `Design/EN/rules_STAMP`.
* **When to Reconsider**: Never.

# **6. HTML Dashboards & `fill_report.py`**

* **Background**: Relying on an LLM to hand-code HTML/CSS charts for every weekly/monthly/annual report is slow, token-heavy, and prone to arithmetic or formatting drift.
* **Choice**: Use `fill_report_STAMP.py` in the VM sandbox to read exported ledger summary tabs (`WeeklySummary`, `DailySummary`, `AnnualRollup`, `Summary`, `Transactions`) and deterministically populate responsive HTML dashboard templates saved to `YYYY/Reports/`.
* **Trade-offs**: Requires Python execution environment (available in Gemini/Claude sandboxes).
* **When to Reconsider**: If native Google Sheets dashboards support portable offline HTML export.

## **6.1 A Different Focus per Report; AI Analysis Aims at Spending Better (2026-12-21)**

* **Background**: The three reports used the same layout and the same three questions (reasonable, break-even, what to cancel), differing only in period. The user has no budget and does not go back to audit a weekly report; he wants to see where the money went and how to improve. He has poor eyesight and mostly reads on a phone.
* **Choice**:
  * Weekly shows the distribution: category share and amount vs. the 4-week average, top items per category, daily and 5-week stacked charts. No income or balance, since salary arrives monthly.
  * Monthly shows the biggest spending: top 10 single expenses and highest-total items, categories vs. the prior two months, weeks of the month, months of the year, subscriptions. Budgets removed. Details grouped by category, collapsed.
  * Yearly shows the year vs. last year: category totals, each month vs. the same month last year (single items of 10,000+ marked), biggest single expenses, yearly subscription totals, monthly savings rate, a category heat table.
  * AI analysis sits at the top of each report with three report-specific questions (Skill 7.5) and must give doable suggestions. Red ▲ means more spending, green ▼ less.
  * Phone first: 17px body, 15px minimum; charts redraw at the screen width so text never shrinks; wide tables scroll sideways with a hint; dark mode.
  * Earlier periods need no new formulas: the prior 4 weeks, two months and last year are just more rows of existing ranges, with last year's ledger passed as `--prev`. Only the 10 largest single expenses needed a new `AnnualRollup` formula (`N:Q`).
* **Trade-offs**: The payload changes from `bk-report-1` to `bk-report-2`, so old templates and the new script do not mix; the monthly report no longer shows budgets; ledgers need one added formula. Without last year's ledger the comparisons are missing.
* **When to Reconsider**: If the user starts using budgets, add a budget block back to the monthly report; if longer comparisons are needed (e.g. 12 weeks), first confirm existing ranges can supply them.

# **7. Reliability, Auditing & Catch-Up**

## **7.1–7.5 Section 0.9 Integrity Checks & Idempotency**

* Every setup/upgrade runs Section 0.9 ID verification to confirm all Drive IDs resolve to non-trashed targets with zero leftover `{{...}}` tokens.
* Nightly imports validate row counts and currency totals before clearing staged items.

## **7.6 Missed-Night Catch-Up & `RunLog`**

* **Background**: Scheduled jobs can occasionally be skipped due to platform outages or paused schedules.
* **Choice**: Record every nightly run in `Staging` → `RunLog` (`RunDate`, `TargetDates`, `Status`, `ImportedCount`, `SkippedCount`, `ErrorSummary`, `CompletedAt`). On each 01:00 run, inspect the latest `SUCCESS` date in `RunLog` and automatically process all unimported entries from the gap window through yesterday.
* **Trade-offs**: Catch-up runs take proportionally longer when multiple days accumulate.
* **When to Reconsider**: Never.

# **8. Multi-Platform Delivery & Skill Packaging**

## **8.1 Platform-Neutral Delivery**

* **Background**: Different AI platforms offer different persistence models (Gemini Skills + Scheduled Actions, Claude Projects + MCP connectors, etc.).
* **Choice**: Author all behavioral specs in plain Markdown/Google Docs (`BookKeeping_Skill_Definition`, `Daily_0100_Schedule_Instructions`, `Setup_Prompt`) so any platform can ingest them verbatim, with explicit backend routing (`Google Keep` on Gemini vs. `Staging` Sheet on non-Gemini).
* **Trade-offs**: Minor conditional branches in prompt text.
* **When to Reconsider**: If an open cross-platform agent skill standard unifies tool APIs.

# **9. Versioning & Position-Based `phasedOut/` Retirement**

* **Background**: Maintaining a single global `phasedOut/` folder ID in `Environment` created clutter and lost context about where retired files originally belonged.
* **Choice**: Use position-based `phasedOut/` subfolders (`Design/EN/phasedOut/`, `Deployment/phasedOut/`, `YYYY/phasedOut/`), move superseded files into their local `phasedOut/` with an `old_` prefix, and never store `phasedOut/` IDs in `Environment`.
* **Trade-offs**: Multiple `phasedOut/` folders to inspect if auditing old history.
* **When to Reconsider**: If Drive implements native immutable release tags.

# **10. Abandoned Approaches (Historical Lessons)**

* **Direct PNG diagram editing without source**: Replaced by Mermaid source (`UC_Diagrams_STAMP.md`) rendered to PNG (`UC1–UC5_STAMP.png`) so diagrams remain diffable and maintainable.
* **Storing personal `rules` inside `Design/`**: Caused template contamination; moved active rules to `Deployment/rules`.
* **Global `phasedOut/` folder ID in `Environment`**: Replaced by position-based `phasedOut/` folders.
* **Assigning `RowID` during daytime staging**: Forced a slow Sheet read on every log; deferred to 01:00 nightly import.
* **Sequential receipt upload → URL lookup → staging write**: Added an unnecessary round trip; replaced by parallel upload to `ReceiptInbox/` with deterministic filenames.
* **Storing `old_` files alongside active files in the same folder**: Cluttered directory listings; now always moved into `phasedOut/`.

# **11. Security, Privacy & Boundaries**

* **Scope Isolation**: The Skill operates strictly within `BookKeeping/` and the `BookKeeping_Staging` Keep note; it never accesses unrelated Drive folders, personal emails, or corporate workspaces.
* **Template Hygiene**: `Design/EN/` must contain zero real IDs, zero email addresses, and zero personal merchant rules.

## **11.1 Data Retention**

* Raw receipts remain permanently in `YYYY/Receipts/` linked from `Ledger_YYYY`.
* Retired templates and backups remain in local `phasedOut/` folders for manual audit and optional user cleanup.

# **12. Diagram Specifications (`UC1–UC5`)**

All five Use Case diagrams are maintained as Mermaid source in `UC_Diagrams_STAMP.md` (stored as raw `.md`, never converted to Google Doc) and rendered to clean white-background PNGs:

* `UC1_Initial_Setup_STAMP.png`: First-time setup & upgrade flow (`Design/EN/` → `Deployment/` + `Environment` + `Staging` + `Ledger_YYYY`).
* `UC2_Text_Entry_STAMP.png`: Hot-path text logging (Gemini Keep vs. Non-Gemini `Staging` Sheet).
* `UC3_Photo_Entry_STAMP.png`: Hot-path photo logging with parallel `ReceiptInbox/` upload + staging write.
* `UC4_Nightly_Run_STAMP.png`: Daily 01:00 batch run (dual-source drain, FX lookup, `Deployment/rules`, receipt move/URL resolution, `Ledger_YYYY`, `RunLog`).
* `UC5_Dashboards_STAMP.png`: On-demand or scheduled HTML dashboard generation via `fill_report_STAMP.py` → `YYYY/Reports/`.

# **13. Appendix: Empirical Performance Benchmarks (2026-12-20)**

## **13.1 Gemini Environment Benchmarks (2026-12-20)**

Measured live on Gemini with Google Workspace tools (`Google Keep`, `Google Drive`, `Google Sheets` sub-agent):

**Per-Operation Latency**

| Operation | Total Turn Latency | Pure API / Tool Time | Notes |
| :---- | :---- | :---- | :---- |
| Read `Environment` Sheet | ~6.6s | — | Cold-path overhead eliminated by hot params |
| Read `rules` + `BookKeeping_Staging` | ~12.2s | — | Cold-path overhead eliminated by nightly rules |
| Read Keep (`BookKeeping_Staging`) | ~9.9s | — | Lightweight direct tool |
| Write/Append Keep (`BookKeeping_Staging`) | ~9.5s | ~1.8–2.2s | Fast direct tool on Gemini |
| Upload Receipt Photo (~760 KB JPG) to Drive | ~15.5s | ~5.5s | Parallelizable with Keep write |
| Append Row to `Staging` Sheet (Gemini Sheets sub-agent) | ~28.0–32.8s | — | Spawns dedicated Sheets sub-agent |

**End-to-End Daytime Logging Comparison (Gemini)**

| Scenario | Architecture | Round Trips | Total Latency |
| :---- | :---- | :---- | :---- |
| Text Entry (Cold Path — Legacy) | Env + Rules + Keep | 3 rounds | 28.3s |
| Text Entry (Hot Path — Current) | Hot Params + Keep | 2 rounds | **19.4s** |
| Text Entry (Hot Path — Sheets) | Hot Params + Gemini Sheets Sub-Agent | 1 round | 32.8s |
| Photo Entry (Cold Path — Legacy) | Env + Rules + Sequential Upload + Keep | 4 rounds | 43.8s |
| Photo Entry (Hot Path — Current) | Hot Params + Parallel Upload & Keep | 2 rounds | **25.0s** |
| Photo Entry (Hot Path — Sheets) | Hot Params + Parallel Upload & Gemini Sheets | 1 round | 28.0s |

## **13.2 Claude Environment Benchmarks (2026-12-20)**

Measured on Claude (Opus + direct Google Sheets API connector):

* Pure `Staging` Sheet append API call: **~0.35s**
* Single round trip including model reasoning (excluding final reply streaming): **5.9s / 5.7s**

## **13.3 Cross-Platform Synthesis & Architectural Takeaway**

* **Non-Gemini (e.g., Claude)**: Direct Google Sheets API connectors bypass sub-agent overhead entirely, achieving **~8–10s** estimated end-to-end logging directly into the `Staging` Sheet—matching or exceeding Gemini's Google Keep speed without needing Keep.
* **Gemini**: Calling Google Sheets triggers the dedicated Sheets sub-agent (~28–33s), making Google Keep (~19.4s text / ~25.0s photo with parallel upload) the clearly faster daytime staging backend.
* **Shared Conclusion Across All Platforms**: Minimizing LLM tool round trips (via hot-cached global IDs, nightly custom rules, and parallel receipt upload) is the single highest-leverage optimization regardless of platform.
