# **BookKeeping System Design Document (English Edition)**

Version: 2612200156 (aligned with zh-TW v2612200156) | Author: [Chang, Chong Yie](https://github.com/chongyie) | MIT License

| About this document |
| :---- |
| This document explains **why** the system is designed this way: context, choices, trade-offs, and when to reconsider. For **how** it runs, refer directly to the Skill Definition, Daily 01:00 Schedule Instructions, HTML Report Templates, and `fill_report.py`. |

# **0. Core Principle: Built on Google Workspace**

## **Background**

Traditional bookkeeping solutions typically require dedicated database instances, backend application servers, and custom frontend UIs. This introduces recurring operational costs, server maintenance overhead, and security credential management. Furthermore, interacting with external proprietary applications limits an AI agent's autonomy and conversational integration.

## **Choice**

The system is built entirely on Google Workspace native components (Google Sheets, Google Drive, Google Docs) manipulated via model-integrated Workspace connectors and APIs. The architecture requires zero dedicated backend servers, zero database hosting costs, and zero custom external UI components. Any Large Language Model (LLM) equipped with standard Google Workspace tool interfaces (e.g., Google Gemini, Claude with Workspace Connectors) can manage, execute, and verify the bookkeeping lifecycle.

## **Trade-offs / What Was Given Up**

* **Raw Execution Speed:** Direct database writes (e.g., PostgreSQL, Redis) complete in single-digit milliseconds. Google Workspace tool-call latency ranges from 4 to 7 seconds per call.
* **Complex Transaction Atomicity:** Google Sheets lacks ACID-compliant nested transaction boundaries across multiple files, necessitating strict sequential workflows and defensive recovery logic.
* **Universal Accessibility Gained:** Data resides securely in the user's personal Google Drive, editable visually from any browser or mobile app, with zero ongoing cloud infrastructure bills.

## **When to Reconsider**

Reconsider if the user's volume exceeds hundreds of transactional entries per day, if multi-user concurrent write collisions become frequent, or if an enterprise environment strictly forbids document-based accounting storage in favor of ERP/SQL databases.

# **0.1 Conceptual Architecture Portable to Other Office Suites**

## **Background**

While implemented on Google Workspace, the underlying bookkeeping abstractions—staging buffers, centralized registries, formula-driven ledgers, and deterministic template rendering—are universal data management patterns.

## **Choice**

The architecture explicitly separates platform-dependent execution layers from platform-independent logic layers:

| Architectural Layer | Implementation in Current System | Portable Equivalent (Microsoft 365 / Lark / Feishu) | Portability Status |
| :---- | :---- | :---- | :---- |
| File Storage & Directory Tree | Google Drive Folders | OneDrive / SharePoint / Lark Drive Folders | Replaceable Platform Layer |
| Staging Buffer & Annual Ledgers | Google Sheets | Excel Online / Lark Base & Spreadsheets | Replaceable Platform Layer |
| Parameter Registry | `Environment` Google Sheet | Excel Config Table / Lark Config Base | Replaceable Platform Layer |
| Scheduled Execution Trigger | AI Agent Scheduled Run (01:00) | Power Automate / Lark Scheduled Flow / Cron | Replaceable Platform Layer |
| Report Visualization Engine | Fixed HTML Templates | Self-contained HTML / Canvas / Web Component | Platform-Independent |
| Deterministic Filler Script | `fill_report.py` (Python 3) | `fill_report.py` (Local/Cloud Runner) | Platform-Independent |
| Classification & Validation Rules | Prompt-based Skill Definitions | Agent System Instructions / Prompts | Platform-Independent |
| Data Isolation & Migration Logic | Backup to `phasedOut/` & Append | Same folder lifecycle pattern | Platform-Independent |

## **Trade-offs / What Was Given Up**

Porting to another office suite requires rewriting tool invocation wrappers and re-benchmarking connector latencies. However, the system's core mental model, validation invariants, data structures, and HTML templates remain 100% portable.

## **When to Reconsider**

Re-benchmark and evaluate porting when deploying in enterprise environments standardizing exclusively on Microsoft 365 (via Graph API) or Lark/Feishu (via Lark Open API).

# **Non-Negotiable Principles**

The system strictly enforces three non-negotiable architectural invariants:

1. **All File and Resource IDs Come Exclusively from the Environment Sheet:** Prompts, skills, and execution scripts must never store hardcoded file IDs, folder IDs, or workbook keys. The single source of truth for runtime addresses is the active `Environment` sheet.
2. **Reports Are Generated Strictly from Fixed Templates:** AI agents are forbidden from authoring HTML, inline styling, or synthesizing report structural code from scratch. All output visual reports must be produced by interpolating validated data into predefined HTML templates.
3. **Never Overwrite In-Place; Archive to Same-Level `phasedOut/`:** Destructive overwrites and file deletions are strictly prohibited. Before any structural configuration, template, or environment registry is replaced, the existing asset must be renamed with an `old_` prefix and moved to the `phasedOut/` subdirectory residing at the exact same folder level.

# **1. AI vs. Traditional Code: Spreadsheets Compute, AI Moves Data**

## **Background**

LLMs are probabilistic semantic engines. When tasked with arithmetic calculations (e.g., running balances, expense aggregations, category subtotals, savings rates), LLMs are prone to floating-point errors, hallucinated figures, and compounding rounding discrepancies across multiple records.

## **Choice**

* **Division of Responsibility:** AI agents classify unstructured natural language, parse transaction details, validate schemas, and route data across sheets. Spreadsheets perform 100% of the mathematical calculations.
* **Formula Delegation:** Monthly totals, category breakdowns, cumulative cash flows, balance reconciliations, and budget health indicators are executed entirely via built-in Google Sheets formulas (`SUM`, `SUMIFS`, `COUNTIFS`, `INDEX/MATCH`, `ARRAYFORMULA`).
* **Zero Mental Math:** The AI agent is explicitly instructed to never perform manual arithmetic during imports or report generation; it simply populates input rows or extracts computed cell values.

## **Trade-offs / What Was Given Up**

* **Formula Brittleness:** Formulas can be damaged if rows are inserted incorrectly or if structural references shift unexpectedly without proper range locking (`$`).
* **Absolute Accuracy Gained:** Eliminates arithmetic hallucinations entirely. Bookkeeping figures remain mathematically sound, auditable, and dynamically reactive to direct manual cell edits.

## **When to Reconsider**

Reconsider if formulas degrade sheet calculation performance due to extreme volume (tens of thousands of rows per year), requiring batch pre-computation via serverless Python functions.

# **2. Multi-LLM Ecosystem Differences: Keep on Gemini, Staging Sheet Elsewhere**

## **Background**

Different LLMs interact with Google Workspace through varying tool implementations. On December 18, 2026, extensive benchmarking was conducted evaluating tool latency, reliability, and structured write efficiency across Claude (using Google Workspace connectors) and Gemini.

## **Benchmark Data (2026-12-18 Test Baseline)**

* **Append Operation:** Google Sheets append completed in ~6.72s versus Google Docs append in ~7.15s.
* **Read Operation:** Google Sheets structured range read completed in ~4.10s versus Google Docs content extraction in ~5.10s.
* **Clear Operation:** Google Sheets range clear completed in ~9.06s versus Google Docs document body clear in ~10.94s.
* **Format Stability:** Appending unstructured text into Google Docs introduced inconsistent spacing, header drift, and markdown interpretation issues. Google Sheets writes enforced strict tabular integrity per row.

## **Choice**

* **Chat Integration (Gemini):** Gemini natively integrates with Google Workspace APIs with minimal tool overhead, making it ideal for continuous daytime logging.
* **Cross-Model Staging Buffer:** A dedicated Google Sheet staging buffer provides structured row validation, enabling any supported LLM (Gemini, Claude, GPT via tool proxies) to write records reliably without corrupting layout formatting.

## **Trade-offs / What Was Given Up**

* **Chat-Only Flow:** Requires the model to issue structured tool calls rather than plain markdown chat responses.
* **Interoperability Gained:** Standardized tabular structures allow multi-LLM workflows to share the exact same ledger ecosystem without parser fragmentation.

## **When to Reconsider**

Reconsider if a single conversational provider offers an end-to-end proprietary ledger ecosystem that obsoletes decoupled file storage while preserving local data ownership.

# **2.1 Why Startup Actively Probes Google Keep Instead of Checking the Tool List**

## **Background**

Some AI platforms (including Gemini) load connected tools lazily (on-demand) rather than pre-loading every tool at the start of a new conversation. Combined with the inherent unpredictability of LLM tool-calling behavior, instructions that merely ask the model to "check if Keep tools are available"—or place Keep detection later in the startup sequence—frequently cause the model to inspect its initial tool list, see no Keep tool yet, and falsely conclude Keep is unconnected. This triggers an unnecessary fallback to the Staging Sheet and splits entries across Keep and Sheets. Field testing on the Gemini mobile app (2026-12-19) further confirmed that sending only `@personal-bookkeeping` on Turn 1 may not trigger platform-level Keep tool mounting, whereas including the keyword `keep` (e.g., `@personal-bookkeeping use keep`) immediately activates Keep on Turn 1—delivering noticeably faster writes than the Staging Sheet.

## **Choice**

Elevate "actively load/enable Google Keep and run a live read of the staging note (`Env.Keep_Staging_Note_Title`)" into Step 1 of conversation startup (mandatory before replying to the user) and nightly scheduling. Explicitly forbid skipping tool loading or inferring unavailability from the initial tool list; fall back to the Staging Sheet only if actively loading or reading Keep returns an error or missing permission. In addition, document in the README and user-facing quick-start graphics that Gemini users should start a new chat with `@personal-bookkeeping use keep` to guarantee Turn-1 Keep activation and faster logging.

## **Trade-offs / What Was Given Up**

Adds one lightweight Keep read call (~1 second) at the start of each new Gemini bookkeeping session, in exchange for deterministic staging-path routing and preventing entries from scattering across two stores.

## **When to Reconsider**

Reconsider if AI platforms guarantee that all connected tools are pre-loaded on Turn 1 without requiring explicit on-demand activation.

# **2.2 Why the Nightly Schedule Checks Both Google Keep and the Staging Sheet**

## **Background**

Even with mandatory Turn-1 Keep probing and user prompts to include the keep keyword, real-world sessions cannot guarantee 100% single-store routing. LLM tool calling remains inherently non-deterministic: a session may fail to mount Keep on Turn 1 and fall back to the Staging Sheet, a user may occasionally omit "use Keep", or a user may log transactions across both Gemini (Keep) and another LLM such as Claude (Staging Sheet) on the same day. If the nightly 01:00 schedule reads only one staging store, entries sitting in the other store will be left behind and omitted from the ledger and reports.

## **Choice**

The nightly 01:00 schedule checks BOTH staging stores on every run—reading the Google Keep staging note (BookKeeping_暫存區 / `Env.Keep_Staging_Note_Title`) AND the root Staging Sheet (記帳暫存區 / `Env.Staging_Sheet_ID`). Whenever either or both stores contain qualifying rows, all rows are merged, grouped by transaction year, appended to the annual ledger, audited, and included in scheduled reports in one unified pass. Only after confirming all ledger writes succeed does the schedule clear imported rows from each store independently (preserving each store's retained rows and any entries added mid-run). If the model running the schedule lacks Keep access, it processes the Staging Sheet and notes in the report that Keep could not be accessed.

## **Trade-offs / What Was Given Up**

Adds one lightweight read-only check per nightly run (reading a second staging store that is often empty, ~1–4 seconds) in exchange for full fault tolerance against LLM tool-calling instability and mixed-model daytime logging, guaranteeing zero missed transactions.

## **When to Reconsider**

Reconsider only when all AI platforms and models used in the workflow can reliably access a single shared staging medium with 100% stability, making dual-store staging unnecessary.

# **3. Why Stage First and Batch-Import Nightly**

## **Background**

Directly writing daytime transactions into the primary annual ledger introduces significant operational risks. Annual ledgers contain dozens of interconnected summary formulas, cross-sheet references, category dropdown validations, and formatting scripts. Direct daytime appends can trigger race conditions, user edit collisions, partial writes, or corrupted formulas while the user is actively viewing the sheet.

## **Choice**

The system enforces a decoupled two-phase architecture:

* **Daytime Staging:** Transactions recorded during conversational chat are immediately appended to an isolated `Staging` sheet. This operation is lightweight, low-latency, and risk-free.
* **Nightly Batch Processing (01:00 Schedule):** A single scheduled batch run executes during idle hours. It validates staging rows, handles cross-year routing, copies clean data to annual ledgers, updates formula indexes, and clears the staging buffer in a verified transaction sequence.

## **Trade-offs / What Was Given Up**

* **Instant Ledger Updating:** Ledger dashboards, monthly aggregations, and visual reports reflect data as of the previous night's 01:00 batch run rather than instantaneous real-time updates.
* **System Stability Gained:** Daytime transaction capture never fails due to formula locks or complex ledger migrations. Uninterrupted, sub-10-second user interaction is guaranteed throughout the day.

## **When to Reconsider**

Reconsider if the user demands sub-minute real-time dashboard reflections for time-critical intraday business financial accounting.

# **4. Single Cross-Year Staging Sheet in Root**

## **Background**

Managing separate staging sheets for every calendar year introduces boundary ambiguity around late December and early January. Chat models would need complex logic to detect calendar shifts, locate or create new staging sheets, and switch tool references dynamically mid-conversation.

## **Choice**

The system maintains a single, permanent `Staging` sheet located at the root folder level (`BookKeeping/`). This staging buffer is never recreated or renamed annually. The nightly import process reads each transaction row, inspects its specific transaction date (Date column), and routes each record to the appropriate annual ledger (`Ledger_YYYY`) automatically.

## **Trade-offs / What Was Given Up**

* **Strict Year-Based Storage Isolation:** Staging records from late December and early January temporarily coexist in the same flat table until the nightly job processes them.
* **Zero Configuration Friction Gained:** Chat interfaces and conversational skills maintain a static, unchanging file ID for daytime logging indefinitely. Boundary switching logic is isolated exclusively to the nightly scheduled script.

## **When to Reconsider**

Reconsider if the staging table processes millions of multi-year backlogs concurrently, which exceeds typical personal ledger parameters.

# **5. Environment Sheet as Sole ID Registry**

## **Background**

Decentralized file management causes agent drift. When an agent searches for files by name, it risks binding to outdated backups, duplicate filenames, or moved folders. Storing file IDs in plain .json files inside Google Drive creates severe write bottlenecks, as Google Drive does not support in-place granular block edits on raw JSON files without full file overwrites.

## **Choice**

The system centralizes all configuration parameters and asset IDs into a single 3-column Google Sheet named `Environment`:

| Parameter | Value | Description |
| :---- | :---- | :---- |
| `ROOT_FOLDER_ID` | `1A2b3C...` | Root Google Drive folder ID (`BookKeeping/`) |
| `DESIGN_FOLDER_ID` | `2B3c4D...` | System engineering asset folder ID (`Design/`) |
| `LEDGERS_FOLDER_ID` | `3C4d5E...` | Historical and active ledgers folder ID (`Ledgers/`) |
| `REPORTS_FOLDER_ID` | `4D5e6F...` | Generated HTML and visual reports folder ID (`Reports/`) |
| `STAGING_SHEET_ID` | `5E6f7G...` | Cross-year daytime transaction staging sheet ID |
| `ACTIVE_LEDGER_ID` | `6F7g8H...` | Current operational year ledger ID |
| `ACTIVE_YEAR` | `2026` | Current bookkeeping operational year |
| `LEDGER_TEMPLATE_ID` | `7G8h9I...` | Base annual ledger template sheet ID |
| `REPORT_TEMPLATE_ID` | `8H9i0J...` | Latest verified HTML report template file ID |
| `REPORT_SCRIPT_ID` | `9I0j1K...` | Latest verified report filler script ID (`fill_report.py`) |

When updating parameters, the system creates a backup of the sheet (`old_Environment_YYMMDDhhmm`) in the root `phasedOut/` directory, and then modifies cell values directly in place using the Sheets API.

## **Trade-offs / What Was Given Up**

* **Raw Machine-Readable JSON:** Standard JSON tooling cannot parse the environment directly without interacting with Google Sheets API endpoints.
* **In-Place Atomic Updates Gained:** The agent can inspect, read, and patch individual parameters in real time without downloading, re-encoding, and re-uploading entire configuration files.

## **When to Reconsider**

Reconsider if Google Workspace introduces native in-place atomic block-level editing for raw configuration text files on Google Drive.

# **5.1 Pre-Run Environment ID Health Check**

## **Background**

Scheduled AI agents running unattended can cause cascading failures if referenced files have been moved, permissions revoked, or templates corrupted.

## **Choice**

Prior to performing any batch data writes or migrations, the nightly script executes an exhaustive 5-step Pre-Run Health Check:

1. **Accessibility Verification:** Validates that every ID listed in `Environment` opens successfully.
2. **Type Enforcement:** Confirms that each asset matches its expected MIME type (e.g., verifying `STAGING_SHEET_ID` is a Google Sheet, not a Doc or PDF).
3. **Hierarchy Integrity:** Verifies that files reside inside their designated parent folder structures.
4. **PhasedOut Sanitation:** Confirms that no active ID points to an asset located inside any `phasedOut/` subdirectory.
5. **Auto-Adoption of Engineering Updates:** Inspects the `Design/` directory; if a newer template or script exists compared to what is currently registered in `Environment`, the system auto-updates the registry pointers before execution.

If any check fails, the execution immediately halts, logs a structured error report, and makes zero modifications to production data.

## **Trade-offs / What Was Given Up**

* **Execution Overhead:** Adds several seconds of tool-read latency to every scheduled execution run.
* **Bulletproof Determinism Gained:** Prevents corrupt runs, broken foreign key references, and silent write failures during unattended operations.

## **When to Reconsider**

Reconsider if the underlying storage layer guarantees transactional file system constraints and static immutable linking out of the box.

# **5.2 Setup Starts by Checking the Environment Sheet**

## **Background**

Installation and upgrade scripts frequently fail when users run them repeatedly or attempt in-place upgrades without clean state detection.

## **Choice**

The setup process follows a strictly deterministic triage tree based entirely on the presence and validity of the `Environment` sheet:

* **Scenario A: Clean Install:** No `Environment` sheet detected. The setup engine generates folder trees, copies templates, instantiates the cross-year staging sheet, records all newly minted IDs into a fresh `Environment` sheet, and injects runtime configurations.
* **Scenario B: Verify & Repair:** Valid `Environment` sheet detected with matching active year. Verifies structural integrity, regenerates missing folders if needed, and validates prompt-to-environment alignment.
* **Scenario C: Upgrade Migration:** Valid `Environment` sheet detected with outdated schema or template versions. Invokes section 5.4 schema migration protocols safely.

The setup process concludes by outputting the ready-to-run Schedule Prompt and Skill Definition with all runtime IDs fully compiled.

## **Trade-offs / What Was Given Up**

* **One-Click Blind Setup:** Requires the setup prompt to perform pre-flight environmental introspection before taking action.
* **Idempotent Deployment Gained:** Setup and verification routines can be re-run indefinitely without duplicate file sprawl or state corruption.

## **When to Reconsider**

Reconsider if cloud environments provide managed container images or declarative Terraform providers that package Workspace assets as code.

# **5.3 README as Entry Point Only**

## **Background**

Documentation files frequently become execution dependencies, leading AI agents to waste significant token context parsing developer instructions during daily production runs.

## **Choice**

`README.md` resides exclusively inside the Design/ folder (mirroring the root of the open-source GitHub repository). It serves as human-onboarding and agent-setup guidance. Daily scheduled jobs and chat skills do not read, parse, or touch `README.md`.

## **Trade-offs / What Was Given Up**

* **Single-File Context:** Instructions are decoupled across architectural design specs and active runtime parameter registries.
* **Token Efficiency Gained:** Daily executions conserve context windows, consuming only necessary operational tokens from `Environment` and execution prompts.

## **When to Reconsider**

Reconsider if LLM context windows become effectively zero-cost, infinite, and latency-free with zero semantic retrieval degradation.

# **5.4 Schema Migration on Upgrade & Verification**

## **Background**

Over time, ledger templates evolve: new columns are added, summary formulas are optimized, or validation rules are adjusted. Modifying existing, data-filled ledgers in place risks formula corruption, mismatched column alignments, and historical data loss.

## **Choice**

Upgrades and structural verifications follow a strict migration protocol:

* **Current Year Only:** Past historical annual ledgers are permanently frozen and never altered.
* **Side-by-Side Replication:** A new ledger is created by instantiating the latest ledger template.
* **Column-by-Header Remapping:** Data from the existing operational ledger is migrated into the new instance by matching column header names, not numeric column indexes.
* **Reconciliation Gate:** The migration runner compares total row counts, balance sums, and pending review flags between the old and new instances.
* **Atomic Cutover:** Only when reconciliation matches 100% is the old ledger renamed (`old_Ledger_YYYY_YYMMDDhhmm`), moved to `Ledgers/phasedOut/`, and the new ledger ID registered in `Environment`.

## **Trade-offs / What Was Given Up**

* **Instantaneous In-Place Upgrades:** Requires disk space duplication during migration and multi-step data verification.
* **Zero Data Loss Guarantee:** Schema evolutions will never corrupt existing financial data; rollback is instantly possible via `phasedOut/`.

## **When to Reconsider**

Reconsider if annual ledgers use a schema-free key-value database instead of structured tabular spreadsheets.

# **5.5 Read Dependency Chain**

## **Background**

Unclear architectural dependencies cause AI agents to enter circular reads or make hallucinated routing guesses when executing tasks.

## **Choice**

The system formalizes three explicit, unidirectional read dependency chains:

```
[Daily Schedule Execution]
└── Trigger: Daily 01:00 Schedule
    └── 1. Read Design Folder ID (Hardcoded in Thin Schedule Prompt)
        └── 2. Scan Design Folder for Latest "Schedule Instructions"
            └── 3. Read Environment Sheet ID (Resolved from Design / Root)
                └── 4. Read Environment Sheet Parameters
                    ├── Ledger Template ID
                    ├── Active Ledger ID
                    ├── Staging Sheet ID
                    └── Report Template & Script IDs
                        └── 5. Execute Staging Import, Validations, and Reporting

[Daytime Chat Execution]
└── Trigger: User Natural Language Transaction
    └── 1. Skill Definition (Embedded Prompt)
        └── 2. Read Environment Sheet (via Resolved ID)
            └── 3. Append Clean Row to Staging Sheet ID

[System Setup & Verification]
└── Trigger: Setup Prompt Execution
    └── 1. Detect or Create Environment Sheet
        └── 2. Build Folder Hierarchy & Populate Assets
            └── 3. Compile & Output Hardcoded Schedule Prompts & Skill Definitions
```

## **Trade-offs / What Was Given Up**

* **Total Dynamic Flexibility:** Paths are strictly determined; agents cannot bypass the dependency hierarchy to access ledgers directly.
* **Deterministic Execution Gained:** Every run traverses a verifiable, reproducible path that guarantees asset lineage.

## **When to Reconsider**

Reconsider if an autonomous meta-agent is granted arbitrary file system discovery capabilities with automated visual verification.

# **6. Early New-Year Ledger Creation (Dec 1)**

## **Background**

Annual ledger transitions that trigger on midnight of January 1st regularly fail. New Year's Day often coincides with timezone edge cases, high holiday transaction activity, or scheduled execution hiccups, leaving users unable to log transactions on January 1st.

## **Choice**

Starting December 1st of every calendar year, the nightly scheduled execution proactively creates the upcoming year's ledger (Ledger_YYYY+1) based on the latest template registered in Environment. The new ledger is pre-formatted, formulas linked, and placed in `Ledgers/`. The system maintains a fallback check during nightly import to instantiate the ledger if it does not already exist.

## **Trade-offs / What Was Given Up**

* **Clean Calendar Alignment:** Two ledgers exist simultaneously inside `Ledgers/` during December.
* **Zero Transition Downtime:** Eliminates midnight January 1st race conditions entirely. Staging rows with January 1st dates seamlessly route to the ready-and-waiting new ledger.

## **When to Reconsider**

Reconsider if the system transitions to an infinite single-table continuous storage format that completely eliminates annual ledger boundaries.

# **7. Fixed HTML Report Templates (Method A Python Filler vs. Method B Direct Read)**

## **Background**

Allowing AI models to generate HTML/CSS reports directly leads to visual drift, unstable layouts, missing styling, broken responsive designs, and unpredictable arithmetic aggregations.

## **Choice**

Reports are decoupled into fixed, self-contained HTML templates (`bk-report-1` schema) and populated via two supported ingestion methods:

* **Method A (Python Filler - Preferred):** A deterministic Python runner (`fill_report.py`) reads ledger formula summaries, validates structural invariants, extracts data slices, and populates the fixed HTML template placeholder blocks. The Python script only slices data—it performs zero arithmetic aggregations.
* **Method B (Direct Read - Lightweight):** For environments lacking local Python execution, the AI model directly reads pre-computed summary formula cells from the annual ledger and injects values into the HTML template without modifying markup structure.
* **Template Self-Check:** The HTML template contains client-side JavaScript that performs an immediate browser-level check: comparing the sum of rendered detail rows against the ledger-provided total cell (weekly/monthly), or monthly rows against annual totals (yearly, see 7.3). A visual warning appears if numbers mismatch.

## **Trade-offs / What Was Given Up**

* **Free-Form Report Creativity:** Users cannot ask the model to spontaneously re-layout reports into arbitrary card or table designs on the fly.
* **Visual Perfection & Auditability Gained:** Produces publication-grade, responsive, theme-consistent financial statements with verified arithmetic alignment.

## **When to Reconsider**

Reconsider if AI models achieve 100% deterministic layout and CSS generation capabilities with built-in zero-shot mathematical consistency.

# **7.1 Duplicates Are Judged by Source ID, Not a Content Hash**

## **Background**

The old schedule judged a Gmail receipt a duplicate when its date, item and amount were close to an existing row, and then did not import it. On 2026-12-19 this failed in practice: xAI auto-topped-up USD 50, and an upgrade to SuperGrok charged another USD 50 the same day. Date, merchant and amount were identical, so any content-based check (or a hash of the content) would drop the second charge. A second risk: if clearing staging fails, the next run imports the same staged rows again.

## **Choice**

* Ledger column `O` `Source ID` records where each row came from: `gmail:<messageId>` for Gmail receipts (`#2` for a second charge in one email), and for staged rows the Staging ID the Skill writes when logging (older rows get one from the schedule first).
* Before writing, compare against that year's column `O`: a row is skipped only when its Source ID is already in the ledger. This is the only case that blocks. Source IDs don't collide, so two identical charges from different emails both import.
* Staging IDs are written back to staging before import, so a rerun after a failed clear sees the same IDs and skips them.
* Identical content (date, type, item, amount) only gets a `Possible Duplicate` flag in column `N` for a human to glance at; nothing is deleted or blocked and it is not a pending fix. The same Source ID twice gets `Source Duplicate`, which is a pending fix because it is always a double write.
* A Gmail receipt that is close in date and amount to a hand-logged row (column `O` not starting with `gmail:`) is still held back for the user to confirm, because users often log a charge themselves first.

## **Trade-offs / What Was Given Up**

One more ledger column; the Skill writes one more field per staged entry; migrating an old ledger carries one more column. Hand-logged rows have no Source ID, so two identical hand-logged rows are only flagged and the system does not decide for the user.

## **When to Reconsider**

Not needed. Whenever a data source has its own unique ID (email ID, bank transaction number), use it instead of guessing from content.

# **7.2 Why WeeklySummary and DailySummary Stay as Sheet Formulas (External v2 Proposal, 2026-12-20)**

## **Background**

An external review proposed a v2: remove the `WeeklySummary` and `DailySummary` tabs and have the fill-report script compute weekly and daily sums and duplicate hashes, because recalculation took 70 seconds at 30k rows in LibreOffice. That would overturn Sections 1 and 7. It would also mean that on Gemini, which usually cannot run Python, skipping the script loses the weekly and daily sums and the duplicate flags altogether.

## **Benchmark (Google Sheets via the Claude connector, test folder, fake data)**

* 10k rows pasted in one go and read back: current template 6.9 s; new template (Source ID, QUERY duplicate lists) 5.6 s.
* 30k rows pasted and read back: current 14.2 s; new 12.6 s.
* One cell edited and read back: about 4 s at 10k; at 30k, 8.0 s with the weekly and daily tabs and 9.9 s without them, so removing them did not help.
* Conclusion: LibreOffice's 70 s does not reproduce on Google Sheets. Removing the tabs buys no speed but costs the numbers on platforms that cannot run the script.

## **Choice**

Keep the `WeeklySummary` and `DailySummary` tabs and all formulas; the fill-report script stays optional and only moves data. Adopt the worthwhile parts of v2: duplicate detection moves from whole-column `COUNTIFS` (which grows with the square of row count) to a `QUERY` group list in the hidden `Duplicates` tab, looked up with `XMATCH` (immune to wildcards); plus Source IDs (Section 7.1). Whole-column references are not changed to a fixed 10001 rows, because whole columns have no limit while a fixed row count silently stops counting one day.

## **Trade-offs / What Was Given Up**

v2's script-side computation is not adopted. Performance was tested only up to 30k rows (a personal year is far below that).

## **When to Reconsider**

When real ledger size pushes a single-cell edit in Google Sheets past 30 seconds, or when every scheduling platform can run Python reliably. Always measure on Google Sheets; numbers from other spreadsheet software are only relative.

# **7.3 The Yearly Report Carries No Per-Transaction Rows; It Reads `AnnualRollup` (2026-12-20)**

## **Background**

The yearly report never listed every transaction on screen, only the few pending fixes. Its payload still held every row of the year, just to compute three things: the top 10 items, annual subscriptions, and the detail-vs-ledger cross-check. Method A did not care; Method B (e.g. Gemini without Python) had to read thousands of rows and copy them into JSON, which is slow and error-prone, and one failed cross-check meant copying everything again, so the yearly report might never get produced.

## **Choice**

The ledger gains an `AnnualRollup` tab whose `QUERY`/`FILTER` formulas compute the top 10 expense items, subscription totals and the pending-fix list. The yearly payload holds only `Summary` plus those few dozen rows; the cross-check becomes monthly rows vs annual totals and monthly category totals vs the annual category total. Weekly and monthly reports keep their detail rows, because they list them on screen and a month is only a few hundred rows.

## **Trade-offs / What Was Given Up**

The subscription keywords now live in two places (template JS and the `AnnualRollup` formula) and must change together. The yearly report can no longer cross-check every row: a miscopied `Summary` is caught, a miscopied item ranking is not. The ledger gains a tab, so existing ledgers migrate once.

## **When to Reconsider**

When the yearly report needs a new per-transaction statistic, first try to compute it in `AnnualRollup`; only carry detail rows again if that is impossible and Method B can still copy them. If ledger size pushes a single-cell edit toward 30 seconds, drop the subscription formula first (compute it in the template instead) or write the formulas only when producing the yearly report.

## **Visible with Warning-Only Protection (2612200345)**

The first version hid the tab like `Duplicates`. It is now visible: `Duplicates` is a technical lookup list for column `N` and means nothing to a person, whereas `AnnualRollup` holds things people want to see any time (item ranking, subscriptions, pending fixes); hidden, they only showed up in the January report. Hiding is not protection either, since anyone can open hidden sheets. So the tab is visible with warning-only protection on the whole sheet: typing there blocks the formula output, so Google warns before a manual edit, without blocking normal use by the AI or the user. Copying the template in Drive keeps the protection; exporting to `.xlsx` keeps the tab visible but drops the protection, so setup adds it back.

## **Benchmark (2026-12-20, Google Sheets via the Claude connector, test folder, fake data; calls run back to back, timed from request to read-back, baseline overhead about 0.5 s)**

* Bulk paste plus read-back: 10k rows, old template (2612200156) 2.9 s vs new 5.2 s; 30k rows, old 7.7 s vs new 13.7 s.
* Edit one cell plus read-back (two runs each): 10k rows, old 2.0 / 1.8 s vs new 3.7 / 3.3 s; 30k rows, old 4.8 / 4.5 s vs new 8.4 / 9.9 s.
* Breakdown at 30k rows on the same file: all three formulas about 9 s; without the pending-fix list 8.3 s; top items only 7.0 s; none 6.7 s. In the same period the old-template file measured 5.3 / 4.2 s and the stripped file 6.3 / 6.7 s, so files differ by 1.5 to 2 s on their own.
* Conclusion: at 30k rows `AnnualRollup` adds about 2.5 s per edit (up to about 4.5 s across files), about 1.5 s at 10k rows, and under 1 s for a typical personal year of 1,100 to 3,000 rows. That is far from the 30-second threshold in 7.2, so it is adopted. The subscription formula (`REGEXMATCH` over the whole column) costs the most, then the pending-fix list.

# **7.4 AI Analysis Fixed to "One Verdict Line Plus Up to Three Bullets" (2026-12-20)**

## **Background**

In a real weekly report each of the three analysis answers was one long paragraph that repeated numbers already shown on the cards, with tone phrases mixed in between; the owner called it nearly unreadable. `rules` sets tone but not length, and a dramatic tone naturally grows longer.

## **Choice**

Each analysis answer becomes an array of strings: a one-line verdict first (about 12 words in English, 25 characters in Chinese), then at most three short bullets; quote only the one or two numbers that support the verdict; keep tone and emoji to the verdict line. The template shows the verdict in bold and the rest as bullets. The format lives in the Skill Definition and Schedule Instructions; `rules` still governs tone only, and custom rules that explicitly set an analysis format win. Old single-paragraph text still renders.

## **Trade-offs / What Was Given Up**

Less room for the playful guilt-trip build-up; word limits are approximate and the AI may overshoot.

## **When to Reconsider**

If a user wants long-form analysis, write it into the custom rules in `rules`; no template change is needed.

# **7.5 Ledger Template Published as `.xlsx`; Setup Converts It and Restores Open-Ended Ranges (2026-12-20)**

## **Background**

Ledger formulas use open-ended ranges with no row limit, but GitHub can only hold an `.xlsx`, and `.xlsx` cannot store open-ended ranges, so the export writes them as ending at row 1000. Uploading that `.xlsx` and converting it to a Google Sheet was tested: the base amount, month and check columns came back wrapped in `ARRAY_CONSTRAIN(..., 1000, 1)`, and the pending-fix count and duplicate lists also stopped at row 1000. With 1,250 fake transactions, annual income counted only the first 999 rows (940,488 instead of 1,264,929) while the check status still said OK, because the missing rate and duplicates after row 1000 were never seen. After restoring open-ended ranges the totals matched an independent computation. A typical user logs about 1,100 to 3,000 rows a year and would hit this in about four months.

## **Choice**

Do not switch the template to a fixed 5,000 or 10,000 rows (see 7.2: a fixed row count silently undercounts later). The Setup Prompt runs a "Template check" when it locates the template: convert an `.xlsx` to a Google Sheet, remove `ARRAY_CONSTRAIN` and turn ranges ending at row 1000 back into open-ended ranges in 10 formula cells, then read them back. The ledger schema check and new-year creation check the same 10 cells and treat a cut-off as outdated or fix it on the spot.

## **Trade-offs / What Was Given Up**

One more setup step; the fix relies on the AI editing formulas literally, so it is limited to two mechanical rules with a mandatory read-back. Publishing a public Google Sheet to copy would keep formulas intact but requires sharing a file publicly from the author's Drive and adds one more thing to keep in sync, so it is not adopted for now.

## **When to Reconsider**

If Google's conversion stops cutting off open-ended ranges, or the project switches to publishing a Google Sheet copy link.

# **8. Thin Schedule Prompt**

## **Background**

Embedding large amounts of execution code and multi-step logic directly into scheduled trigger prompts makes maintenance difficult. When updates are released, users must manually edit their scheduled agent configurations across different UIs.

## **Choice**

The scheduled prompt is reduced to a "thin prompt" consisting of a single directive pointing directly to the `DESIGN_FOLDER_ID`:*"Access the folder ID `{{DESIGN_FOLDER_ID}}`, locate the latest 'Schedule Instructions' document, and execute all instructions contained therein precisely."*

All operational business logic, validation rules, migration workflows, and reporting steps reside in the version-controlled `Schedule Instructions` document inside the `Design/` folder.

## **Trade-offs / What Was Given Up**

* **Self-Contained Trigger:** The schedule trigger cannot run in isolation if Google Drive folder access fails during initial connection.
* **Seamless Upgrades Gained:** Upgrades to scheduling logic are deployed by simply placing a new `Schedule Instructions` file in `Design/`. The scheduled agent picks up new logic automatically without touching cron or schedule configs.

## **When to Reconsider**

Reconsider if agent scheduling platforms provide Git-synced workflow trigger definitions natively.

# **9. Versioning & Same-Level `phasedOut/`**

## **Background**

Overwriting files in cloud drives destroys audit trails and makes rolling back impossible. Conversely, scattering deprecated files across different archive paths or renaming them haphazardly causes agent search confusion and orphaned assets.

## **Choice**

The system enforces strict timestamped versioning and local archiving rules:

* **Format:** Deprecated files are prepended with `old_` and appended with a Taiwan-time timestamp: `old_[OriginalName]_YYMMDDhhmm`.
* **Same-Level Archiving:** Every directory tier maintains its own dedicated `phasedOut/` subdirectory (e.g., `BookKeeping/phasedOut/`, `Ledgers/phasedOut/`, `Design/phasedOut/`).
* **Conventions over Registry:** `phasedOut/` directories are strictly discovered via local directory conventions and are never registered as active parameters in the `Environment` sheet.

## **Trade-offs / What Was Given Up**

* **Storage Footprint:** Deprecated spreadsheets and templates accumulate over time, requiring periodic manual batch deletion if drive storage is constrained.
* **Complete Disaster Recovery Gained:** Any upgrade, schema migration, or template update can be instantly reversed by swapping back the archived file.

## **When to Reconsider**

Reconsider if the underlying storage layer features native, enterprise-grade Git commit histories and branch rollbacks for binary spreadsheet documents.

# **10. Approaches Tried and Discarded**

During the evolutionary design of the BookKeeping architecture, several alternative approaches were prototyped, thoroughly evaluated, and discarded:

| Discarded Approach | Prototyped Design | Reason for Abandonment |
| :---- | :---- | :---- |
| **Doc Staging Buffer** | Using a Google Doc as the daytime staging buffer. | Slower read/append latencies than Google Sheets (~7.15s vs 6.72s). Prone to formatting drift, inconsistent markdown, and parsing ambiguity. |
| **Per-Year Staging Sheets** | Creating separate staging sheets for every year (`Staging_2026`). | Introduced severe boundary issues in late December. Required daytime chat skills to dynamically discover and switch targets. |
| **Canvas Interactive Reports** | Rendering reports inside dynamic workspace canvas tools. | Lacked self-contained offline portability, difficult to share statically, and suffered from unpredictable canvas rendering across devices. |
| **AI-Authored HTML Reports** | Prompting LLMs to generate HTML/CSS reports from scratch. | Frequent CSS styling bugs, broken grid alignments, unpredictable visual themes, and hallucinated arithmetic sub-totals. |
| **Plain `.json` Environment File** | Storing system parameter IDs inside an `environment.json` file. | Google Drive connector cannot patch JSON in place. Required downloading, decoding, uploading, and overwriting entire files for simple parameter edits. |
| **Doc-Wrapped JSON Registry** | Storing JSON strings inside a Google Doc for easy agent editing. | Complex string escaping, accidental character deletions by LLMs, and slower connector parsing times compared to 3-column spreadsheets. |

# **11. Known Tool Limitations**

Deploying an autonomous bookkeeping architecture on top of conversational LLMs and office suite connectors encounters concrete platform limitations:

* **Drive Connector Ownership & Rename Limits:** Certain connector integrations lack native file-rename or cross-folder move primitives, requiring the agent to perform copy-and-relink sequences to archive into `phasedOut/`.
* **No In-Place Overwrites for Flat Files:** Google Drive treats flat binary files as immutable blobs; updates require generating new file IDs, making Google Sheets the superior choice for dynamic registries.
* **Formatted String Extraction:** Sheets API reads often return currency-formatted strings (e.g., `"$1,250.00"`) rather than pure floats, requiring deterministic stripping logic in both Python scripts and prompts.
* **`.xlsx` Export Advantage:** When feeding entire historical sheets to Python or analytical LLMs, exporting the sheet as an `.xlsx` or `.csv` stream significantly reduces tool-call roundtrips.
* **Cross-Year Filtering In Staging:** If the staging buffer contains mixed dates from multiple years, the import routine must explicitly partition rows by year before writing to prevent cross-contamination.
* **Stale Skill Cache:** If a user runs an older skill configuration pointing to an archived staging sheet, writes divert into limbo; the nightly health check must flag orphaned staging activity.
* **`append` Row-Shift Hazards:** Inserting rows dynamically in formula-heavy sheets can shift relative formula coordinates (`$A1` vs `$A$1`). Ledgers must use explicit whole-column array references (`A:A`) to maintain formula integrity.
* **`.xlsx` Export Writes Whole Columns as Row 1000:** When a sheet is exported to `.xlsx`, a whole-column reference such as `N2:N` is written as ending at row 1000. The original sheet is unaffected, but converting that `.xlsx` back to a Google Sheet really does stop at row 1000, and `ARRAYFORMULA` columns get wrapped in `ARRAY_CONSTRAIN(..., 1000, 1)`; installing from `.xlsx` must restore open-ended ranges first (see 7.5).
* **Use `XMATCH`, Not `MATCH`, for Text Lookup:** `MATCH` treats `*` and `?` as wildcards, so an item containing them can match the wrong row.

# **11.1 Two Rules for Maintainability**

To preserve long-term stability and cross-model compatibility, contributors and agents must adhere to two absolute rules:

1. **Parameter Names Are the Public Interface—Never Rename, Only Add:** The parameter keys in the `Environment` sheet (e.g., `ACTIVE_LEDGER_ID`, `STAGING_SHEET_ID`) constitute the immutable API contract. Never rename or delete an existing parameter key. If new functionality is introduced, append new parameter rows.
2. **Update This Design Document Whenever a Decision Changes:** Architecture code and prompts must never diverge from documentation. If an architectural decision, benchmark baseline, or file invariant is modified, this design document must be updated and version-stamped in the same commit.

# **12. Intentionally Out of Scope**

To prevent scope creep and maintain absolute system reliability, the following features are intentionally excluded from the core architecture:

* **`Recurring` Tab Automation:** While the ledger template preserves a structural `Recurring` tab definition for user convenience and manual tracking, automated recurring transaction generation is intentionally disabled. Scheduled transaction synthesis without explicit bank feed sync introduces duplicate risk and phantom expense entries.
* **Bank Account Balance Tracking:** The system functions purely as a cash-flow and expenditure ledger (tracking incoming and outgoing transactions). It does not attempt to maintain real-time double-entry general ledger reconciliation with external bank account balances or credit facility limits.
