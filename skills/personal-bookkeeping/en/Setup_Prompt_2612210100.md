# **Personal Bookkeeping System — Setup & Upgrade Prompt (EN)**

**Version**: 2612210100 (v1.21)
**Target Directory**: `BookKeeping/Design/EN/` (Template — contains ZERO real Drive IDs and ZERO personal custom rules)

# **General Rules (Read Before Executing)**

1. **Data Files vs. Code Files**:
   * **Data files** (`Environment`, `Staging`, annual ledgers `Ledger_YYYY`, `ReceiptInbox/`, `Receipts/`, `Reports/`, and active `Deployment/rules`) must ALWAYS be found and reused if they already exist. Never duplicate, overwrite, or discard existing user data.
   * **Code / Instruction files** (`Daily_0100_Schedule_Instructions_STAMP`, `BookKeeping_Skill_Definition_STAMP`) are generated into `BookKeeping/Deployment/` with real Drive IDs substituted in, and superseded versions are retired into `Deployment/phasedOut/`.
2. **Position-Based `phasedOut/` Retirement**:
   * Retired files are moved into the `phasedOut/` subfolder at the same level (`Design/EN/phasedOut/`, `Deployment/phasedOut/`, or `<Year>/phasedOut/`) and prefixed with `old_` (e.g., `old_<filename>`).
   * Never store `phasedOut/` folder IDs in `Environment`.
3. **Clean Separation of `Design/EN/` vs. `Deployment/`**:
   * `Design/EN/` holds only clean, portable templates with placeholder tokens (`{{ENV_SHEET_ID}}`, `{{STAGING_SHEET_ID}}`, `{{RECEIPT_INBOX_ID}}`) and an empty custom rules section in `rules_STAMP`.
   * `Deployment/` holds the user's live, ID-filled Skill definition, nightly schedule instructions, and active `rules` document.
4. **Timestamp Convention**:
   * Use `STAMP = YYMMDDHHmm` in the user's local timezone (e.g., `2612202100`).

# **Step-by-Step Execution Procedure**

## **Step 1: Verify or Create Core Folder Structure**

Locate or create the root folder `BookKeeping/` in Google Drive, and ensure the following subfolders exist inside it:

* `BookKeeping/Design/` (and `BookKeeping/Design/EN/`)
* `BookKeeping/Deployment/` and `BookKeeping/Deployment/phasedOut/`
* `BookKeeping/ReceiptInbox/` (global flat inbox for daytime parallel receipt photo uploads)

## **Step 2: Locate or Initialize `Environment` Spreadsheet**

Search `BookKeeping/` for an existing `Environment` Google Sheet:

* **If found (Verify / Upgrade mode)**: Read all existing rows (`Key`, `Value`, `Notes`), preserve all user-configured values (e.g., `Base_Currency`, `Default_Payment`, `User_Timezone`, existing year ledger/folder IDs), and record any missing keys to add in Step 5.
* **If not found (Fresh Install mode)**: Create a new Google Sheet named `Environment` in `BookKeeping/` with header row `Key | Value | Notes` and default settings (`Base_Currency`, `Default_Payment`, `User_Timezone`, `Platform`, etc.).
  |---|

## **Step 3: Verify or Create Annual Folders (3A: Upgrade Existing Years / 3B: Create Current Year)**

* **3A (Upgrade Existing Years)**: For every existing year folder (`YYYY/`, e.g., `2025/`, `2026/`) under `BookKeeping/`, verify it contains `Receipts/` and `Reports/` subfolders (create if missing) and record their IDs.
* **3B (Create Current Year)**: If the current calendar year folder (`YYYY/`) does not exist, create `BookKeeping/YYYY/`, `BookKeeping/YYYY/Receipts/`, and `BookKeeping/YYYY/Reports/`.

## **Step 4: Locate `Design/EN/` Templates & Validate Ledger Template**

1. Locate the latest template files in `BookKeeping/Design/EN/`:
   * `BookKeeping_Skill_Definition_STAMP`
   * `Daily_0100_Schedule_Instructions_STAMP`
   * `rules_STAMP`
   * `fill_report_STAMP.py`
   * `template_weekly_report_STAMP.html`, `template_monthly_report_STAMP.html`, `template_yearly_report_STAMP.html`
   * Annual ledger `.xlsx` template (if present)
2. **Excel Ledger Template Conversion & Formula Audit**:
   * If creating a new annual ledger from the `.xlsx` template, convert it to a native Google Sheet named `Ledger_YYYY` inside `BookKeeping/YYYY/`.
   * Audit all **11 critical formula cells** to ensure Google Sheets import did not inject `ARRAY_CONSTRAIN(..., 1000, ...)` or truncate row ranges:
     * `Transactions!I1`, `Transactions!M1`, `Transactions!N1`
     * `Summary!L3`, `Summary!L4`
     * `Duplicates!A1`, `Duplicates!B1`
     * `AnnualRollup!A1`, `AnnualRollup!E1`, `AnnualRollup!I1`, `AnnualRollup!N1`
   * If the template has no `AnnualRollup` tab, or `AnnualRollup!N1` is empty, it is older than 2612210100: stop and tell the user to put the new template in `Design/EN/`.
   * Fix any `ARRAY_CONSTRAIN` or `1000`-row cap found.
   * Ensure the `AnnualRollup` tab is **visible** (not hidden) and protected with **warning-only** sheet protection so automated scripts and formulas can read/refresh cleanly while preventing accidental manual edits.
3. **Step 4A — Current Year Ledger Schema Check (Upgrade Mode)**:
   * Compare the existing `Ledger_YYYY` columns and tabs against the latest template.
   * **Add-only changes** (e.g., appending new columns or adding a new summary tab): First create a backup copy named `old_Ledger_YYYY_STAMP` in `BookKeeping/YYYY/phasedOut/`, then apply the additions in place.
   * Ledgers older than 2612210100 lack `AnnualRollup!N:Q` (10 largest single expenses). This is add-only: first widen the ledger's `AnnualRollup` tab to at least 17 columns (through `Q`), then copy the template's `AnnualRollup!N1` formula verbatim into the ledger's `N1` and read back the `Date` header; no new ledger is needed.
   * **Column moves or structural refactors**: Create a fresh ledger from the latest template, copy all existing transaction rows mapped to the new column positions, reconcile row count and total amount to 0.00 difference, then move the previous ledger to `BookKeeping/YYYY/phasedOut/old_Ledger_YYYY_STAMP`.

## **Step 5: Initialize `Staging`, Active `Deployment/rules`, `Environment`, and Keep Note**

1. **`Staging` Spreadsheet**:
   * Locate `Staging` in `BookKeeping/`. If missing, create it with two tabs:
     * `Staging` tab (columns matching the standard staging schema: `Timestamp`, `Date`, `Type`, `Category`, `Merchant`, `Amount`, `Currency`, `Payment`, `Note`, `ReceiptFile`, `Status`, `RowID` — where `RowID` is assigned at nightly import)
     * `RunLog` tab (columns: `RunDate`, `TargetDates`, `Status`, `ImportedCount`, `SkippedCount`, `ErrorSummary`, `CompletedAt`) for nightly run auditing and missed-night catch-up.
   * **Migrate Legacy Yearly Staging**: If any legacy `YYYY/Staging_YYYY` sheets exist with unimported rows, migrate pending rows into the root `Staging` sheet and move legacy staging sheets to `YYYY/phasedOut/old_Staging_YYYY_STAMP`.
2. **Active `Deployment/rules` (Step 5.3)**:
   * Check `BookKeeping/Deployment/` for an existing `rules` document.
   * If present: **Reuse it as-is** (never overwrite the user's personal custom rules).
   * If absent: Check if a legacy `rules` document with personal rules exists in `BookKeeping/` or `Design/`; if so, copy/move it to `BookKeeping/Deployment/rules`. Otherwise, copy `Design/EN/rules_STAMP` to `BookKeeping/Deployment/rules`.
   * Verify that `Design/EN/rules_STAMP` has a completely **blank** personal custom rules section (no private user rules leaked into `Design/EN/`).
3. **Update `Environment` Rows**:
   * Ensure `Environment` contains up-to-date IDs for:
     * `Root_Folder_ID`, `Design_Folder_ID`, `Deployment_Folder_ID`, `Receipt_Inbox_ID`
     * `Staging_Sheet_ID`, `Rules_Doc_ID` (pointing to `Deployment/rules`)
     * `Ledger_YYYY_ID`, `Receipts_YYYY_ID`, `Reports_YYYY_ID` for each active year
     * `Keep_Note_Title` = `BookKeeping_Staging`
   * Confirm **no `phasedOut/` folder IDs** are stored in `Environment`.
4. **Google Keep Staging Note (Gemini Environments)**:
   * Locate or create a Google Keep note titled `BookKeeping_Staging`. If it already exists, preserve its contents.

## **Step 6: Generate ID-Filled Live Files in `BookKeeping/Deployment/`**

1. Copy `Design/EN/Daily_0100_Schedule_Instructions_STAMP` and `Design/EN/BookKeeping_Skill_Definition_STAMP` into `BookKeeping/Deployment/`.
2. Substitute the three hot-path placeholder tokens with verified live IDs from `Environment`:
   * `{{ENV_SHEET_ID}}` → live `Environment` Sheet ID
   * `{{STAGING_SHEET_ID}}` → live `Staging` Sheet ID
   * `{{RECEIPT_INBOX_ID}}` → live `ReceiptInbox/` Folder ID
3. Retire any previous versions of `Daily_0100_Schedule_Instructions_*` or `BookKeeping_Skill_Definition_*` in `Deployment/` into `Deployment/phasedOut/` with `old_` prefix.
4. If any legacy ID-filled copies exist inside `Design/` or `Design/EN/`, move them to `Deployment/phasedOut/` so `Design/EN/` remains 100% template-only.

## **Step 7: Run Section 0.9 ID & Integrity Verification**

Execute the Section 0.9 verification checklist from `Daily_0100_Schedule_Instructions`:

* Verify every ID referenced in `Environment`, `Deployment/BookKeeping_Skill_Definition_STAMP`, and `Deployment/Daily_0100_Schedule_Instructions_STAMP` resolves to an active, non-trashed Drive file/folder with the expected title and MIME type.
* Confirm zero unresolved `{{...}}` placeholders remain in `Deployment/` files.
* Confirm zero real Drive IDs remain in `Design/EN/` files.

## **Step 8: Install or Update the `personal-bookkeeping` Skill**

* On platforms with Skill management (e.g., Gemini): Create or update the user skill `personal-bookkeeping` using the exact content of `BookKeeping/Deployment/BookKeeping_Skill_Definition_STAMP`.
* On platforms without native Skill storage: Output the complete, ready-to-paste system prompt / custom instruction text from `Deployment/BookKeeping_Skill_Definition_STAMP`.

## **Step 9: Create or Update the Daily 01:00 Scheduled Action**

* Create or update the recurring daily `01:00` (user local timezone) scheduled task so its prompt points directly to `BookKeeping/Deployment/Daily_0100_Schedule_Instructions_STAMP` (referencing the live `Environment` Sheet ID and `Staging` Sheet ID).

## **Step 10: Output Structured Setup Summary Report**

Present a concise summary confirming:

1. Mode executed (Fresh Install vs. Upgrade) and version stamp applied.
2. Verified folder structure and active data files (`Environment`, `Staging`, `Ledger_YYYY`, `ReceiptInbox/`, `Deployment/rules`, Keep note `BookKeeping_Staging`).
3. Newly generated `Deployment/` files, updated `personal-bookkeeping` Skill, and daily `01:00` schedule status.
4. Any legacy files retired to `phasedOut/` and any manual follow-up items (if any).
