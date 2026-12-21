# BookKeeping System Design Document

Version: 2612211335 (English Edition; aligned with zh-TW 2612211316) | MIT + NO CLAUDE License (MITNC-1.0), Copyright (c) 2026 Chang, Chong Yie

This document explains **why** the system is designed this way: context, choices, trade-offs, and when to reconsider. For **how** to execute each workflow, read the Skill Definition, Schedule Instructions, Setup Prompt, report templates, and `fill_report.py` directly—they are the authoritative specifications readable by both humans and AI.

Each decision follows four parts: Context, Choice, Trade-offs, When to Reconsider.

## 0. Core Principle: Built on Ubiquitous Google Workspace

- **Context:** This system is a **public design**. Adopters may not have cloud compute resources, or may use different cloud providers and LLMs.
- **Choice:** Use Google Drive, Sheets, and Keep as the operational core. All data, rules, templates, and instructions live in Drive (every document is `.md`), so any AI with Google Workspace tools can operate it.
- **Trade-offs:** Latency. Every step goes through AI tool calls to Google APIs, much slower than a dedicated database or server.
- **When to reconsider:** When target users share a standard cloud runtime, or if Google Workspace APIs become slow, costly, or restricted.

## 0.1 A Conceptual Architecture Portable to Other Office Suites

- **Context:** Google Workspace is our reference implementation, not the only option. Others use Lark, Microsoft 365, or similar suites.
- **Choice:** The core pattern—separate staging from ledger, delegate math to spreadsheet formulas, centralize IDs in `Environment`, render reports from fixed templates, run schedules from one instruction file, separate public templates from private deployment—is portable. An AI agent can swap each layer cleanly.
- **Swappable layers:** File storage & folder structure; annual ledger spreadsheet & formulas; staging store; `Environment` file; scheduler; platform connectors.
- **Unchanged layers:** HTML report templates, `fill_report.py`, `rules`, and the workflow logic in the Skill Definition and Schedule Instructions.
- **Always re-benchmark when porting:** Latency figures in Sections 2, 2.3, and 13 and tool limits in Section 11 are specific to the tested AI + Google connectors.

## Inviolable Principles

- **`Environment` is the sole authoritative source of IDs:** Never hardcode year-dependent IDs across files. The Skill caches three year-invariant hot parameters for daytime speed (5.6), but edits always start in `Environment`.
- **Reports come strictly from fixed templates:** AI-improvised HTML drifts in layout and numbers; change templates to change layout.
- **Retire into `phasedOut/`, never overwrite:** Enables rollback if AI breaks a file. Location (not filename) determines retirement; AI lookup inspects only the target folder itself (Section 9).
- **Zero real IDs or personal content in `Design/`:** `Design/` is the GitHub repo. ID-filled copies and live `rules_` live in `Deployment/` (5.7, 5.9).

## 1. AI vs. Traditional Code: Spreadsheets Compute, AI Moves Data

- **Context:** LLMs are non-deterministic and make mental arithmetic mistakes.
- **Choice:** Spreadsheet formulas (`SUMIFS`, `ARRAYFORMULA`, `QUERY`) perform 100% of calculations; AI writes line items and reads computed summaries using explicit step-by-step instructions and fixed templates.
- **Trade-offs:** Less ad-hoc flexibility—layout or math changes require updating formulas, instructions, or templates.
- **When to reconsider:** When LLM arithmetic and instruction adherence become 100% deterministic (not today).

## 2. LLM Ecosystem Differences: Keep on Gemini, Staging Sheet Elsewhere

- **Context:** Google Keep is fast, but only Gemini has a Keep connector; Claude and other models do not.
- **Choice:** Gemini stages to Keep; other models append to a `Staging` Google Sheet.
- **Benchmarks (2026-12-18, Claude + Google connector, full round with reasoning):** Append: Sheet 6.72s vs. Doc 7.15s; Read: Sheet 4.1s vs. Doc 5.1s; Clear: Sheet 9.06s vs. Doc 10.94s. Sheets is slightly faster and structured.
- **Trade-offs:** Non-Gemini platforms cannot use Keep; staging value there is isolation (Section 3) rather than raw write speed.
- **When to reconsider:** If other LLMs gain Keep access or Google offers a faster append API.

## 2.1 Always Actually Read Keep at Startup

- **Context:** Platforms like Gemini lazy-load tools; Keep may not appear in the initial tool list. Checking only the tool list caused Gemini to fall back to `Staging` Sheet, splitting entries. Testing (2026-12-19, Gemini mobile) also showed adding "use Keep" in the first message loads Keep on round 1.
- **Choice:** Skill and schedule must actively attempt to read Keep first, falling back to `Staging` Sheet only on real error. README advises Gemini users to start with `@personal-bookkeeping use Keep`.
- **Trade-offs:** Zero extra cost—Keep requires read-before-write anyway.

## 2.2 Nightly Schedule Checks Both Staging Stores

- **Context:** Users may mix models within a day or experience a transient Keep fallback.
- **Choice:** Every 01:00 run reads BOTH Keep and `Staging` Sheet, merges, imports, and clears each side independently after ledger writes succeed.
- **Trade-offs:** One extra read-only check nightly in exchange for zero dropped entries across models.

## 2.3 Why Not Unify on Staging Sheet (2026-12-20 Benchmarks)

- **Context:** Sheets append is 1 round while Keep is 2 rounds (read then write)—why keep both?
- **Choice:** Keep both. Tool internals dominate round count: Gemini's Google Sheets tool invokes a sub-agent taking 28–33s per write, whereas Gemini Keep is direct (~2s raw write; 19.4s end-to-end across 2 rounds). Claude's Sheets connector appends in ~0.4s (~6s per round).
- **When to reconsider:** When Gemini's Sheets write latency drops to a few seconds.

## 3. Why Stage Daytime Entries and Batch-Import Nightly

- **Context:** Annual ledgers carry heavy formulas; daytime logging needs speed and isolation.
- **Choice:** Daytime appends to staging only; 01:00 nightly run imports, audits, reconciles Gmail, deduplicates, and builds reports.
- **Trade-offs:** Daytime entries appear in the ledger/reports the next day.

## 3.1 Fewer Daytime Rounds; Offload Complexity to Nightly Run

- **Context:** Parsing takes <1s; tool-call round trips dominate latency.
- **Choice:** Daytime does minimal writes (1–2 rounds). Nightly run handles Staging IDs (3.3), exchange rates (3.4), custom categories (3.5), receipt filing & links (3.2), and deduplication.

## 3.2 Receipt Photos: Filename-First, Single Inbox, Nightly Filing

- **Context:** Waiting for a Drive upload URL before staging adds a blocking round; caching a yearly `Receipts/` folder ID expires every January.
- **Choice:** Decide filename (`YYYYMMDD_<item>_<amount>_YYMMDDhhmm.jpg`) up front, upload to root `ReceiptInbox/` in parallel with staging `ReceiptFile:<filename>`, retry once with the same filename on failure (never ask user to re-send), and let the 01:00 run move photos to `YYYY/Receipts/` and swap in Drive links.

## 3.3 Assign Staging IDs at Nightly Run, Not Daytime

- **Context:** LLM-generated daytime timestamps can collide across chats, causing silent skips.
- **Choice:** Daytime leaves `StagingID` blank; the single-threaded nightly run assigns `S`/`K` + `STAMP` + sequence, writes back and reads back to confirm BEFORE touching ledgers, making failed-clear retries 100% idempotent.

## 3.4 Foreign Exchange Rates Filled Only at Nightly Run

- **Choice:** Daytime records Currency only (leaving Rate blank unless user provides one); nightly run fetches the purchase-date official spot sell rate and logs source/date in Notes.

## 3.5 Custom Categorization at Nightly Run; Narrow Scope for `rules`

- **Choice:** Custom rules in `rules` Section 2 apply at nightly import (and in chat if `rules` was already loaded). `rules` governs ONLY tone, categorization, and analysis format—never workflows or safety checks.

## 4. Single Global `Staging` and `ReceiptInbox` in Root

- **Choice:** One `Staging` sheet and one `ReceiptInbox/` folder in Root, shared across all years; nightly import routes each row by its own Date year.

## 5. `Environment` Sheet as Single Source of IDs

- **Choice:** One 3-column Google Sheet (`Key | Value | Notes`) in Root, updated in place with fixed ID (`.json` files cannot be edited in place by Drive connectors).
- **5.1 Pre-flight ID Check:** Every nightly run validates every `*_ID` (openable, MIME type, parent folder) and verifies `phasedOut/` folders before writing anything; also auto-adopts newer report/ledger templates and `fill_report.py` from `Design/EN/` (excluding `rules_`).
- **5.2 Setup Prompt Checks `Environment` First:** Branches cleanly into Verify, Upgrade, or Fresh Install; generates ID-filled `.md` copies in `Deployment/` so users never paste IDs manually.
- **5.3 README as Entry Point:** Onboarding & file map only; never read during daily execution.
- **5.4 Current-Year Ledger Schema Upgrades:** Add-only changes upgrade in place after backup (rollback to backup on reconciliation mismatch); column moves copy a new ledger and reconcile before switching.
- **5.5 Read Chain:** Schedule -> newest `Deployment/Daily_0100_Schedule_Instructions_` -> `Environment` -> `Staging`, `ReceiptInbox`, `Ledger_YYYY`, newest `Deployment/rules_`, templates, `fill_report.py`. Daytime hot path uses only the Skill's 3 cached IDs.
- **5.6 Hot-Parameter Cache & Write-Through Order:** Skill caches `Environment`, `Staging`, `ReceiptInbox`, Keep title, and tone summary. Edits follow strict order: cloud file (`Environment` or new `Deployment/rules_`) -> new `Deployment/BookKeeping_Skill_Definition_` -> platform Skill (or warning + paste-back text).
- **5.7 Separate `Design/` and `Deployment/`:** Clean folder boundary: `Design/` is public (GitHub); `Deployment/` is private (live IDs & rules). Legacy schedules pointing to `Design/` auto-redirect to `Deployment/`.
- **5.8 Data Files vs. Code Files:** Data files (`Environment`, `Staging`, ledgers, `ReceiptInbox`) keep fixed IDs and update in place (with `old_` backup before structural edits). Code files (Skill definition, schedule instructions, `Deployment/rules_`, templates, scripts, docs) always save new `_YYMMDDhhmm` versions and retire old copies to `phasedOut/`.
- **5.9 Separate `rules` Template and Live Versioned `rules_`:** `Design/EN/rules_` is a blank template; `Deployment/rules_YYMMDDhhmm.md` is the live versioned copy. Switched to versioned `.md` in v1.24 because Drive connectors cannot edit `.md` in place, all-`.md` eliminates the Google Docs connector dependency, and every rule edit keeps history.

## 6. Proactive Next-Year Ledger Opening on December 1

- **Choice:** Nightly run on Dec 1 creates next year's folder, ledger, `Receipts/`, and `Reports/` early so Jan 1 never fails.

## 7. Fixed HTML Report Templates & Data-Only Injection

- **Choice:** Weekly, monthly, and yearly reports use fixed HTML templates with a single `<!--BK-DATA-START-->`..`<!--BK-DATA-END-->` JSON block (`bk-report-2`). Method A (`fill_report.py`, stdlib only, zero math) and Method B (direct Sheets reads) produce identical output. Templates self-verify totals and show a red error banner on mismatch.
- **7.1 SourceID Deduplication:** Uses `gmail:<messageId>` or `StagingID` in column `O` (solving same-day identical charges like two $50 xAI/SuperGrok charges on 2026-12-19). Content matches flag `Possible Duplicate` (reminder only, never auto-dropped).
- **7.2 Keeping `WeeklySummary` & `DailySummary` as Formulas:** Benchmarked on Google Sheets up to 30,000 rows (14.2s bulk paste, 8.0s single-cell edit—no LibreOffice 70s slowdown); adopted `Duplicates` QUERY+XMATCH lookup while keeping non-Python platforms fully supported.
- **7.3 `AnnualRollup` Tab for Yearly Reports:** Visible with warning-only protection; computes top 10 items, subscriptions, pending fixes, and top 10 single expenses (`N:Q`), keeping yearly reports fast without embedding thousands of rows.
- **7.4 Concise AI Analysis Format:** One-line verdict (~15 words / ~25 chars, tone + max 1 emoji) plus up to 3 short bullets per question.
- **7.5 `.xlsx` on GitHub + Setup Formula Audit:** `.xlsx` truncates open-ended ranges to row 1000 on import; Setup Prompt mechanically restores 11 formula cells to open-ended ranges and verifies read-back.
- **7.6 Missed-Night Resilience:** 3-day Gmail window (deduped by SourceID), latest-period report catch-up, and auto-created `RunLog` tab.
- **7.7 Distinct Weekly / Monthly / Yearly Focus (2026-12-21):** Mobile-first (17px/15px, dark mode, responsive charts), distinct questions per period focused on spending improvement rather than error auditing, no monthly budget block, prior-period comparisons via existing ranges + `--prev`.

## 8. Schedule Prompt as Single-Sentence Pointer & Platform-Agnostic Delivery

- **Choice:** Schedule prompt never changes—only `Deployment/Daily_0100_Schedule_Instructions_` changes. Every run ends with a Daily Summary starting with `✓ Bookkeeping OK` or `⚠ Action needed: N items` (emailed if the platform hides scheduled output).

## 9. Position-Based `phasedOut/` Retirement

- **Choice:** Moving a file into the same-level `phasedOut/` retires it regardless of filename (solving connector rename failures and manual drag-and-drop). AI lookup inspects ONLY the target folder itself and picks the newest timestamp. `old_` prefix is added when renaming works and always used for newly created backup copies.

## 10. Rejected Approaches

- Google Doc as staging (slower, formatting escapes, complex deletion).
- Per-year staging sheets (year-boundary complexity).
- Canvas reports (Gemini-only, inconsistent layout).
- Single in-place Google Doc `rules` (required Docs connector; replaced by versioned `.md` in v1.24).
- AI-generated HTML reports (inconsistent layout and math).
- `.json` or Doc-JSON `Environment` (not editable in place / smart-quote corruption).
- Caching yearly `Receipts/` ID in Skill (expired every Jan 1).
- Daytime LLM-generated Staging IDs (collision risk).
- Putting ID-filled files in `Design/` (leaks IDs to GitHub).
- Claude-only Morning Brief delivery.
- Filename-only `old_` retirement detection.
- Hand-drawn PNG sequence diagrams (replaced by Mermaid source in `UC_Diagrams.md`).
- Auto-replacing active `rules` from `Design/` template.

## 11. Known Tool Limits (Re-Verify When Porting)

- Drive connectors often cannot rename/move user-uploaded files, and cannot edit non-Workspace files (`.md`) in place.
- Sheets API returns formatted strings (`"18,885"`, `"55.1%"`); templates strip commas before parsing.
- Export-to-`.xlsx` truncates open-ended ranges at row 1000 (7.5); use `XMATCH` instead of `MATCH` to avoid `*`/`?` wildcards.
- `append` shifts fixed-row formulas; use whole-column `SUMIFS` references.
- Gemini's Sheets tool spawns a sub-agent (~28–33s/write), unsuitable for daytime staging (2.3).
- **Two maintenance rules:** (1) Parameter names are the interface—never rename, only add. (2) Whenever a change overturns a decision, update this design doc in the same release.

## 12. Deliberately Out of Scope

- `Recurring` tab structure is preserved but intentionally unused.
- No bank/account balance tracking.

## 13. Appendix: Latency Benchmarks

### 13.1 Gemini Environment (2026-12-20, long conversation, end-to-end)

- Read `Environment`: ~6.6s | Read `rules` + Keep: ~12.2s | Read Keep: ~9.9s | Write Keep: ~9.5s (raw ~1.8–2.2s) | Upload 760KB JPG: ~15.5s (raw ~5.5s) | Sheets append (sub-agent): ~28.0–32.8s.
- End-to-end: Text cold Keep 28.3s (3 rounds) -> **hot Keep 19.4s (2 rounds)** vs. hot Sheets 32.8s (1 round); Photo cold Keep 43.8s (4 rounds) -> **hot Keep + parallel filename-first 25.0s (2 rounds)** vs. hot Sheets parallel 28.0s (1 round).

### 13.2 Claude Environment (2026-12-20, Opus + Google Sheets connector)

- Raw connector append: ~0.35s; full tool round with reasoning: ~5.7–5.9s (excluding final reply generation; estimated ~8–10s end-to-end).

### 13.3 Cross-Platform Takeaway

- Tool write speed is not the bottleneck—reasoning and round count dominate. Minimizing round trips is the primary lever for faster daytime logging.
