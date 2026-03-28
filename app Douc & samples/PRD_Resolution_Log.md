# PRD v2.0 — Pre-Development Resolution Log
## Abraj Insight Engine

**Document type:** Mandatory pre-coding normalization record  
**Status:** FINAL — supersedes all conflicting PRD appendix definitions  
**Issued:** 2026-03-28  
**Authority:** Development owner — Haitham Allamki  
**Scope:** Resolves 5 structural conflicts identified in PRD logical review.  
All downstream implementation must reference this document for the affected items.

---

## How to Read This Document

Each resolution entry contains:
- **Decision** — the single canonical answer
- **Rationale** — why this choice over alternatives
- **Affected PRD sections** — where conflicting definitions exist (do not implement these)
- **Affected schema objects** — exact table/column/constraint names
- **Migration impact** — what changes if Supabase data is already present
- **API impact** — endpoint naming, request/response shape changes
- **UI impact** — form, table, and display changes
- **Backward compatibility** — whether old data can be preserved

---

## Resolution 1 — Canonical Transactional Model for Billing Activity

### Decision

**`time_logs` is the one and only table for capturing daily billing activity.**  
`billing_ticket_daily` is **abolished**. It does not exist in the final schema.  
A view named `billing_daily_totals` is provided as a read-only, derived reporting surface.

### Rationale

`billing_ticket_daily` (one row per day, pre-summed hours per rate type) was defined in Appendix C before the PowerApps analysis (Appendix G) was completed. The PowerApps system (`dev_TimeLogs`) uses a From/To time-block model because:

1. Drillers work in activity blocks, not in aggregated-hour buckets.  
2. A 6-hour "operating" block followed by a 2-hour "breakdown" block followed by 16-hour "operating" is impossible to represent accurately in a single daily row.  
3. The `UNIQUE (rig_id, log_date)` constraint on `billing_ticket_daily` prevents multiple entries per day — which is the entire point of time logs.  
4. Audit and compliance require time-block granularity (N2 notification, investigation reports tie to specific time windows).

### Affected PRD Sections — Do Not Implement These Definitions

| Section | Conflicting content | Status |
|---------|--------------------|----|
| Appendix C.4 — Report 4 (Billing Ticket) | `billing_ticket_daily` table definition | **VOID** |
| Appendix C.4 — CONSTRAINT `daily_hrs_check CHECK (total_hrs <= 24)` | Per-row 24-hour cap | **VOID** |
| Appendix D.4.2 — WatermelonDB schema | `billing_ticket_daily` table schema | **VOID** |
| Appendix D.5 — Offline scope table | `billing_ticket_daily` row | **VOID** |
| Appendix E.11 — Migration impact | References `billing_ticket_daily` | **VOID** |
| Appendix F.3 — `budget_variance` view | `FROM billing_ticket_daily btd` queries | **UPDATE REQUIRED** |
| Appendix F.6 — NPT definition | `billing_ticket_daily` as NPT source | **UPDATE REQUIRED** |
| Appendix G.11 — Amendment summary | Lists this as an amendment | **CONFIRMED** — this Resolution formalizes it |

### Canonical Schema Objects

```sql
-- CANONICAL TABLE: time_logs
-- Replaces billing_ticket_daily entirely
CREATE TABLE time_logs (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  ddor_id         UUID REFERENCES ddor_entries(id),      -- links to daily report
  ticket_id       UUID REFERENCES billing_tickets(id),   -- links to billing ticket
  rig_id          INTEGER NOT NULL REFERENCES dim_rig(rig_no),
  log_date        DATE NOT NULL,
  from_time       TIME NOT NULL,
  to_time         TIME NOT NULL,
  rate_type       TEXT NOT NULL
                    CHECK (rate_type IN (
                      'operating','reduced','breakdown','special',
                      'zero','stack','rig_move','annual_maintenance'
                    )),
  incident        TEXT,
  description     TEXT,
  duration_hrs    NUMERIC GENERATED ALWAYS AS (
                    EXTRACT(EPOCH FROM (to_time - from_time)) / 3600.0
                  ) STORED,
  created_by      UUID REFERENCES users(id),
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  sync_status     TEXT DEFAULT 'synced',
  updated_at      TIMESTAMPTZ DEFAULT NOW(),
  deleted_at      TIMESTAMPTZ,
  -- INTEGRITY: no two time blocks for the same rig+date may overlap
  CONSTRAINT no_time_overlap EXCLUDE USING gist (
    rig_id WITH =,
    log_date WITH =,
    tsrange(
      (log_date + from_time)::TIMESTAMP,
      (log_date + to_time)::TIMESTAMP
    ) WITH &&
  )
);

-- CANONICAL VIEW: billing_daily_totals
-- Derived read-only reporting surface — not a stored table
-- Used by: budget variance queries, NPT tracking, billing ticket summary
CREATE VIEW billing_daily_totals AS
SELECT
  ticket_id,
  rig_id,
  log_date,
  SUM(duration_hrs) FILTER (WHERE rate_type = 'operating')            AS op_hrs,
  SUM(duration_hrs) FILTER (WHERE rate_type = 'reduced')              AS reduced_hrs,
  SUM(duration_hrs) FILTER (WHERE rate_type = 'breakdown')            AS breakdown_hrs,
  SUM(duration_hrs) FILTER (WHERE rate_type = 'special')              AS special_hrs,
  SUM(duration_hrs) FILTER (WHERE rate_type = 'zero')                 AS zero_hrs,
  SUM(duration_hrs) FILTER (WHERE rate_type = 'stack')                AS stack_hrs,
  SUM(duration_hrs) FILTER (WHERE rate_type = 'rig_move')             AS rig_move_hrs,
  SUM(duration_hrs) FILTER (WHERE rate_type = 'annual_maintenance')   AS am_hrs,
  SUM(duration_hrs)                                                    AS total_hrs,
  -- NPT definition: breakdown (repair rate) + zero rate hours
  SUM(duration_hrs) FILTER (WHERE rate_type IN ('breakdown','zero'))  AS npt_hrs
FROM time_logs
WHERE deleted_at IS NULL
GROUP BY ticket_id, rig_id, log_date;
```

### Migration Impact

| Scenario | Action |
|---------|--------|
| Supabase has existing `billing_ticket_daily` rows | Run conversion script: for each daily row, create a single time_log from 00:00 to `{op_hrs × 3600}` seconds with rate_type='operating', then create additional time_logs for other rate types. Mark all as `sync_status = 'migrated'`. Review migrated records before promoting. |
| No Supabase billing data | No migration needed. Deploy canonical schema directly. |
| Existing PowerApps `dev_TimeLogs` data | Import directly — fields map 1:1 (from_time → from_time, to_time → to_time, rate → rate_type). |

### API Impact

| Old endpoint behavior | New canonical behavior |
|----------------------|----------------------|
| `POST /api/data/billing_ticket_daily` | **REMOVED** — does not exist |
| Response included `daily_hrs_check` constraint error | **REMOVED** |
| `GET /api/data/billing_ticket_daily` | **REMOVED** |
| New: `POST /api/time-logs` | Create one or more time blocks for a rig+date |
| New: `GET /api/time-logs?rig_id=X&date=Y` | Get all time blocks for a rig+date |
| New: `GET /api/billing-daily-totals?ticket_id=X` | Get derived daily summary (read-only view) |

**Validation — 24-hour rule:**  
The `EXCLUDE USING gist (no_time_overlap)` constraint guarantees no overlapping time blocks. The daily total of 24 hours is validated at the API layer before insert — not at the DB constraint level — because time blocks may span midnight (i.e., 23:00 to 01:00 the next day is a valid 2-hour block).

**API-level 24-hour validation logic:**
```typescript
// server/src/services/timeLog.service.ts
async function validateDailyTotal(rigId: number, logDate: Date, newBlock: TimeLogInsert) {
  const existing = await timeLogRepo.getByRigAndDate(rigId, logDate);
  const totalIncludingNew = existing.reduce((s, t) => s + t.duration_hrs, 0)
                            + (newBlock.to_time - newBlock.from_time) / 3600;
  if (totalIncludingNew > 24 + 0.01) {
    throw new ValidationError(`Total hours for ${logDate} would exceed 24h (${totalIncludingNew.toFixed(2)}h)`);
  }
}
```

### UI Impact

| Component | Change |
|-----------|--------|
| Billing Ticket daily entry form | Replace single daily-row grid with timeline interface: add time block (From, To, Rate, Description). Running daily total shown. Warning when day approaches 24h. |
| Billing Ticket summary table | Reads from `billing_daily_totals` view — no change in displayed columns, only source changes. |
| Mobile DDOR form | Time logs section: user adds blocks from 00:00 to 24:00 for the day. |
| Excel template `template_billing_ticket.xlsx` | **UPDATED**: replace single daily row with time-block format (Date, From Time, To Time, Rate Type, Description). |
| Excel upload validation | Replace `hours_sum_24` row-level check with daily-aggregate check from parsed time blocks. |
| WatermelonDB mobile schema | Replace `billing_ticket_daily` table with `time_logs` table (from_time, to_time, rate_type, duration_hrs). |

### Backward Compatibility

**No backward compatibility with `billing_ticket_daily`.** The table is removed. Any frontend component, hook, or query referencing this table must be updated before Phase 2 completion. Search term for migration: `billing_ticket_daily`.

---

## Resolution 2 — Canonical Pricing Entity Name

### Decision

**`job_activity_rates` is the single canonical table for all contract pricing.**  
`rate_cards` as a standalone table is **abolished**.  
The term "rate card" survives as a colloquial concept name (e.g., in UI labels: "View Rate Card for Rig 103") but maps to `job_activity_rates` rows filtered by `contract_id`.

### Rationale

`rate_cards` was defined in Appendix C (6 rate types) before the full PowerApps analysis revealed that contracts contain 80–150+ billable line items (`dev_JobActivity`, `cr743_Rigrates`). A 6-column table cannot model rig move distance brackets, casing packages, accommodation rates, penalties, OBM variants, and diesel fuel rates. `job_activity_rates` with one row per billable item per contract is the correct normalized model.

### Affected PRD Sections — Do Not Implement These Definitions

| Section | Conflicting content | Status |
|---------|--------------------|----|
| Appendix C.4 — `CREATE TABLE rate_cards` (6-column version) | Original simplified table | **VOID** |
| Appendix C.4 — `billing_tickets.rate_card_id FK → rate_cards` | FK to old table | **UPDATE: FK → job_activity_rates** |
| Appendix E.3.5 — `DROP TABLE IF EXISTS rate_cards CASCADE` then recreated | Partial update, still wrong model | **VOID** |
| Appendix E.3.5 — `rate_cards` with `contract_id` FK (8 columns) | Closer but still not normalized | **VOID** |
| Appendix E.5.5 — `/admin/rate-cards` route and CRUD | Route name incorrect | **UPDATE: `/admin/job-activity-rates`** |
| Appendix E.6 — `resolveRateCard()` function | Uses `rate_cards` table name | **UPDATE** |
| Appendix E.7 — `GET /api/master/rate-cards` endpoints | Endpoint path incorrect | **UPDATE** |
| Appendix E.11 — `rate_cards` in migration impact list | References old table | **UPDATE** |
| Appendix F.8.1 — template `template_rate_card_full.xlsx` | Template name | **RETAINED** — name is fine for UX |
| D.4.2 — WatermelonDB `rate_cards` table | Mobile schema | **UPDATE: table name → `job_activity_rates`** |
| D.5 — Initial sync table list includes `rate_cards` | Sync list | **UPDATE** |
| Section 2027 — Service Worker cache pattern `rate_cards` | Cache pattern | **UPDATE** |

### Canonical Schema Objects

```sql
-- CANONICAL TABLE: job_activity_rates
-- One row per billable line item per contract
-- Replaces all previous rate_cards definitions
CREATE TABLE job_activity_rates (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  contract_id     UUID NOT NULL REFERENCES contracts(id),
  category        TEXT NOT NULL
                    CHECK (category IN (
                      'daily_rate','rig_move','camp_move','casing','liner','tubing',
                      'fuel_diesel','accommodation','mob_demob','penalty','stacking',
                      'standby','obm','fishing','force_majeure','special'
                    )),
  code            TEXT NOT NULL,        -- e.g. 'RIGMOVE_WITH_CAMP_25_50KM'
  description     TEXT NOT NULL,        -- e.g. 'Rig Move With Camp (25–50 KM)'
  unit            TEXT NOT NULL
                    CHECK (unit IN ('day','hour','km','package','trip','person','meal','item')),
  rate_value      NUMERIC NOT NULL,
  currency        TEXT DEFAULT 'USD',
  valid_from      DATE NOT NULL,
  valid_to        DATE,                 -- NULL = currently active
  is_active       BOOLEAN DEFAULT TRUE,
  notes           TEXT,
  created_by      UUID REFERENCES users(id),
  created_at      TIMESTAMPTZ DEFAULT NOW(),
  updated_at      TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE (contract_id, code, valid_from)
);

-- Core rate codes that MUST exist for every contract (minimum set)
-- (seeded automatically when a new contract is created)
-- 'OP_RATE'         → Operating rate / day
-- 'REDUCED_RATE'    → Reduced rate / day
-- 'BREAKDOWN_RATE'  → Breakdown (repair) rate / day
-- 'SPECIAL_RATE'    → Special rate / day
-- 'ZERO_RATE'       → Zero rate / day (usually 0)
-- 'STACK_RATE'      → Stacking rate / day
-- 'OBM_OP_RATE'     → OBM operating / day

-- time_logs.rate_type → job_activity_rates.code lookup helper:
-- 'operating'          → 'OP_RATE'
-- 'reduced'            → 'REDUCED_RATE'
-- 'breakdown'          → 'BREAKDOWN_RATE'
-- 'special'            → 'SPECIAL_RATE'
-- 'zero'               → 'ZERO_RATE'
-- 'stack'              → 'STACK_RATE'
-- 'annual_maintenance' → 'AM_RATE' (if applicable under contract)

-- UPDATED: billing_tickets FK
-- billing_tickets no longer has rate_card_id
-- Instead, the contract_id is sufficient — rates are resolved from job_activity_rates
-- by contract_id + code at billing time
ALTER TABLE billing_tickets
  DROP COLUMN IF EXISTS rate_card_id;
-- billing_tickets.contract_id FK is the only required reference

-- Rate resolution function (used in billing ticket and non-hour items)
-- Usage: SELECT resolve_rate(contract_id, 'OP_RATE', billing_date)
CREATE OR REPLACE FUNCTION resolve_rate(
  p_contract_id UUID,
  p_code TEXT,
  p_date DATE DEFAULT CURRENT_DATE
) RETURNS NUMERIC AS $$
  SELECT rate_value FROM job_activity_rates
  WHERE contract_id = p_contract_id
    AND code = p_code
    AND valid_from <= p_date
    AND (valid_to IS NULL OR valid_to >= p_date)
    AND is_active = TRUE
  ORDER BY valid_from DESC
  LIMIT 1;
$$ LANGUAGE sql STABLE;
```

### Migration Impact

| Scenario | Action |
|---------|--------|
| Supabase has `rate_cards` table | Extract rows, transform to `job_activity_rates` format. Map existing 6 columns to codes: op_rate → 'OP_RATE', reduced_rate → 'REDUCED_RATE', etc. Set category = 'daily_rate'. Run validation that all active billing tickets resolve correctly after migration. |
| Historical contracts with expired rates | Preserve all rows with `valid_to` set. `job_activity_rates` supports full rate history per contract. |
| Existing `billing_tickets.rate_card_id` FK | Drop column. Billing tickets reference `contract_id` only; rates are resolved dynamically. |

### API Impact

| Old endpoint | New canonical endpoint |
|-------------|----------------------|
| `GET /api/master/rate-cards` | **RENAMED** → `GET /api/master/job-activity-rates` |
| `GET /api/master/rate-cards/resolve?rig_id=X&date=Y` | **RENAMED** → `GET /api/master/job-activity-rates/resolve?contract_id=X&date=Y` |
| `POST /api/master/rate-cards` | **RENAMED** → `POST /api/master/job-activity-rates` |
| `PUT /api/master/rate-cards/:id` | **RENAMED** → `PUT /api/master/job-activity-rates/:id` |
| Billing ticket creation response included `rate_card_id` | **REMOVED** — response includes `contract_id` only; UI resolves rates via `/resolve` |

**New endpoint — batch rate lookup (for billing ticket non-hour items):**
```
GET /api/master/job-activity-rates?contract_id=X&category=rig_move
→ Returns all rig move rate items for this contract (for dropdown in billing ticket items)
```

### UI Impact

| Component | Change |
|-----------|--------|
| `/admin/rate-cards` page | **RENAMED** to `/admin/job-activity-rates`. UI label can still say "Rate Schedule" or "Rate Card". |
| Billing Ticket form — rate display | Reads from `job_activity_rates` via `resolve_rate()`. No user-visible change. |
| Non-hour billing items form | Item code dropdown populates from `job_activity_rates` filtered by category for the current contract. |
| Contract detail page | Shows all associated `job_activity_rates` rows grouped by category. |
| Rate card upload template | Template `template_rate_card_full.xlsx` retained. One row per billable item. |
| Service Worker cache pattern | Update `rate_cards` → `job_activity_rates` in Workbox cache config. |

### Backward Compatibility

Colloquial references to "rate card" in UI labels, help text, and user-facing messaging are retained. Only the technical entity name changes. The concept is identical. API clients that hard-code `/api/master/rate-cards` must update their endpoint paths. There is no redirect — the old path returns 404.

---

## Resolution 3 — Canonical Route Register and Final Route Count

### Decision

**The canonical route register is defined below. Final count: 52 frontend routes.**  
All partial counts stated in Sections and Appendices (23, 37, 42, 46, 47) are superseded.  
The register is the authoritative source. Any route not listed here does not exist in v2.0.

### Rationale

Routes were added incrementally across 5 appendices without a reconciliation pass. Counts diverged because some appendices added routes without incrementing previous totals, and some routes were listed in multiple appendices without deduplication. The canonical register below is derived from a full dedup pass across all sections.

### Canonical Frontend Route Register

```
─────────────────────────────────────────────────────────────────────────
GROUP: Dashboards (3 routes)
─────────────────────────────────────────────────────────────────────────
R01  /mis-dashboard                     Main MIS control dashboard
R02  /dashboards                        Custom dashboard list
R03  /dashboard/new                     Create custom dashboard
     /dashboard/:id                     Edit custom dashboard          [R03 variant]

─────────────────────────────────────────────────────────────────────────
GROUP: Analytics Reports — read-only (8 routes)
─────────────────────────────────────────────────────────────────────────
R04  /rig-financials/revenue            Revenue analytics
R05  /rig-financials/utilization        Utilization rates
R06  /rig-financials/npt-root-cause     NPT root cause analysis
R07  /rig-financials/ytd                YTD summary
R08  /rig-consumption/fuel              Fuel analytics (merged — replaces fuel + fuel-analytics)
R09  /rig-consumption/material          Material consumption
R10  /rig-consumption/maintenance       Maintenance costs
R11  /rig-performance/rig-moves         Rig move tracking (view)
R12  /rig-performance/well-tracker      Well tracking (view)

─────────────────────────────────────────────────────────────────────────
GROUP: Status Reports — read-only (5 routes)
─────────────────────────────────────────────────────────────────────────
R13  /rig-status/stock                  Stock level view
R14  /rig-status/work-orders            Work order compliance view
R15  /rig-status/dr-line                Drill line status view
R16  /rig-status/customer-satisfaction  CSR dashboard view
R17  /rig-status/annual-maintenance     Annual maintenance overview

─────────────────────────────────────────────────────────────────────────
GROUP: Data Entry — form-based ingestion (9 routes)
─────────────────────────────────────────────────────────────────────────
R18  /data-entry/ddor                   DDOR daily report form
R19  /data-entry/ahead-plan             27 Ahead Plan (3-day task builder)
R20  /data-entry/billing-ticket         Billing Ticket (time-log timeline + non-hour items)
R21  /data-entry/ytd                    YTD NPT Events (conditional form)
R22  /data-entry/fuel                   Fuel Monthly form
R23  /data-entry/csr                    CSR score entry
R24  /data-entry/billing-accruals       Billing Accruals multi-row form
R25  /data-entry/revenue                Revenue monthly entry
R26  /data-entry/utilization            Utilization monthly entry

─────────────────────────────────────────────────────────────────────────
GROUP: Staging — ingestion management (8 routes)
─────────────────────────────────────────────────────────────────────────
R27  /staging                           My batches (submitted + pending approval)
R28  /staging/upload/:report            Upload Excel for a specific report
R29  /staging/form/:report              Manual form for a specific report
R30  /staging/pending-approvals         Batches awaiting my approval
R31  /staging/:batch_id                 Batch detail: validation + data preview + actions
R32  /staging/:batch_id/records         Full record list with row-level validation
R33  /admin/staging                     All batches across all users (admin view)
R34  /admin/staging/promotion-log       History of all promotions (admin)

─────────────────────────────────────────────────────────────────────────
GROUP: Workflow — approval management (4 routes)
─────────────────────────────────────────────────────────────────────────
R35  /workflow/my-reports               My reports + current status
R36  /workflow/pending-approvals        Reports awaiting my action (workflow layer)
R37  /workflow/report/:id               Report detail + approval history timeline

─────────────────────────────────────────────────────────────────────────
GROUP: Admin — master data (6 routes)
─────────────────────────────────────────────────────────────────────────
R38  /admin/users                       User management
R39  /admin/rigs                        Rig master data
R40  /admin/wells                       Well registry + pending approvals
R41  /admin/clients                     Client master data
R42  /admin/contracts                   Contract management
R43  /admin/job-activity-rates          Rate schedule management (replaces /admin/rate-cards)

─────────────────────────────────────────────────────────────────────────
GROUP: Admin — system configuration (8 routes)
─────────────────────────────────────────────────────────────────────────
R44  /admin/budgets                     Budget list (all rigs, all years)
     /admin/budgets/new                 Create budget                  [R44 variant]
     /admin/budgets/:id                 Budget detail + variance       [R44 variant]
     /admin/budgets/:id/upload          Upload budget from Excel        [R44 variant]
R45  /admin/workflow-config             Approval rule configuration
R46  /admin/catalogs                    Dropdown catalog management
R47  /admin/budget-config               Budget configuration
R48  /admin/settings                    System settings (NPT threshold, fiscal year, etc.)
R49  /admin/data-quality                Data quality dashboard
R50  /admin/audit-trail                 Full audit log

─────────────────────────────────────────────────────────────────────────
GROUP: Special / Public (2 routes)
─────────────────────────────────────────────────────────────────────────
R51  /survey/:token                     Public CSR survey (no auth required)
R52  /sync/status                       Sync status page (offline pending/failed)

─────────────────────────────────────────────────────────────────────────
GROUP: Auth (1 route)
─────────────────────────────────────────────────────────────────────────
R00  /login                             Login page (username + password)

─────────────────────────────────────────────────────────────────────────
TOTAL CANONICAL FRONTEND ROUTES: 52 (plus variants noted above)
─────────────────────────────────────────────────────────────────────────
```

**Routes deliberately excluded from v2.0 (deferred):**
- `/rig-consumption/fuel-analytics` — merged into R08
- `/admin/analytics` — merged into `/admin/budgets/:id`
- `/admin/bulk-data-editor` — replaced by staging workflow
- `/admin/report-types` — deferred to v3.0
- `/billing/:id/export-sap` — covered by workflow status; SAP export is manual in v2.0

### Migration Impact

No database migration required. Route changes are frontend-only (React Router config). Existing bookmarks to deprecated paths return 404 — no redirects in v2.0.

### API Impact

API endpoints are not affected by frontend route normalization. The API route register is maintained separately in `server/src/routes/`. The canonical API count is **74 endpoints** (derived from the full list in Appendices C, E, F, G, I). This is not included in this resolution as there are no API naming conflicts.

### UI Impact

Navigation sidebar must be rebuilt to reflect canonical route structure. Deprecated routes (`/rig-consumption/fuel-analytics`, `/admin/bulk-data-editor`) must be removed from sidebar and breadcrumb config.

### Backward Compatibility

None. Legacy route paths are not redirected.

---

## Resolution 4 — Removal of Daily-Model Integrity Constraints

### Decision

**The constraint `CONSTRAINT daily_hrs_check CHECK (total_hrs <= 24)` is abolished.**  
It existed only in `billing_ticket_daily` (now removed per Resolution 1).  
All 24-hour integrity for billing activity is enforced by two mechanisms:

1. **DB-level:** `EXCLUDE USING gist (no_time_overlap)` on `time_logs` — prevents overlapping time blocks for the same rig+date.
2. **API-level:** pre-insert validation that the proposed block does not cause the daily total to exceed 24h.

No additional DB constraints are needed. The 24-hour rule emerges naturally from non-overlapping time blocks that span the day.

### Affected Schema Objects

| Object | Status |
|--------|--------|
| `billing_ticket_daily` entire table | **REMOVED** (per Resolution 1) |
| `CONSTRAINT daily_hrs_check CHECK (total_hrs <= 24)` | **REMOVED** (was on removed table) |
| `billing_ticket_daily.total_hrs GENERATED ALWAYS AS (op_hrs + ...)` | **REMOVED** |
| `time_logs CONSTRAINT no_time_overlap EXCLUDE USING gist (...)` | **RETAINED** — this is the replacement |

### Affected PRD Sections

| Section | Content | Action |
|---------|---------|--------|
| Appendix C.4 — `CONSTRAINT daily_hrs_check` | Daily cap constraint | **VOID** |
| Appendix F.8.3 — Upload validation, `billing_ticket` check | `total_hrs != 24` error | **UPDATE** — replace with time-log block validation |
| Appendix G.2 — `billing_daily_totals` view | `SUM(total_hrs) per day per rig = 24` | **RETAINED** as API-layer validation note, not a DB constraint |

### Migration Impact

If Supabase schema has the `daily_hrs_check` constraint — it is simply not replicated when deploying the new on-premises schema. No data migration required for the constraint itself.

### API Impact

**Old validation error (now removed):**
```json
{ "error": "daily_hrs_check violated: total_hrs (26.5) exceeds 24" }
```

**New validation error (API-layer, time_logs):**
```json
{ "error": "Adding this block would bring total hours for 2026-03-15 to 25.5h (limit: 24h)" }
```

**New validation error (DB-layer, overlap):**
```json
{ "error": "Time block 14:00–16:00 overlaps with existing block 15:00–18:00 for Rig 103 on 2026-03-15" }
```

### UI Impact

Excel upload validator (`excelUpload.service.ts`): replace `hours_sum_24` row-level check with a parsed-time-blocks daily-aggregate check. Error message updates from "Hours must sum to 24" to "Time blocks for [date] total [X]h — must not exceed 24h."

Billing ticket form: remove "Total Hours" editable input. Replace with live-computed running total display that updates as time blocks are added. Show warning (amber) at 22h and error (red) above 24h.

### Backward Compatibility

No backward compatibility. The removed constraint was on a removed table. Any code that catches `daily_hrs_check` violation errors must be updated to handle the new overlap/total-hours error messages.

---

## Resolution 5 — Canonical Model for `fuel_monthly.closing_balance`

### Decision

**`closing_balance_l` is a `GENERATED ALWAYS AS` computed column.**  
It is never stored as a manually-entered or separately-maintained value.  
The Appendix K.9 `ADD COLUMN closing_balance` instruction is void.

**However:** A separate column `closing_balance_reconciled_l` is introduced to handle the legitimate case where the physical closing balance at the rig differs from the calculated value (due to unmeasured spillage, measurement error, or fuel theft). This splits the concept cleanly:

| Column | Type | Source |
|--------|------|--------|
| `closing_balance_l` | GENERATED (computed) | Always = opening + received − consumed |
| `closing_balance_reconciled_l` | NUMERIC, nullable | Physical count at end of month — entered manually when it differs |
| `reconciliation_variance_l` | GENERATED | = closing_balance_reconciled_l − closing_balance_l (NULL if no reconciliation) |

### Rationale

The original Appendix C.9 correctly defined `closing_balance_l` as a GENERATED column. Appendix K.9 incorrectly listed it as an ADD COLUMN (manual) — this was a copy-paste error during gap analysis. The correct model is computed. The reconciled variant is added as a practical enhancement for field operations where physical tank dips may not match calculated values.

### Affected PRD Sections

| Section | Content | Action |
|---------|---------|--------|
| Appendix C.9 — `fuel_monthly` table | `closing_balance_l GENERATED ALWAYS AS` | **RETAINED** — this is canonical |
| Appendix C.9 — trigger `fuel_carry_opening_balance` | Copies closing → next month opening | **RETAINED** with update (see below) |
| Appendix K.9 — `ADD COLUMN closing_balance NUMERIC(10,2)` | Manual column addition | **VOID** |
| Appendix K.9 — `ADD COLUMN ... invoice_to_client_liters` etc. | Other field additions from Excel review | **RETAINED** — only `closing_balance` is voided |

### Canonical Schema Objects

```sql
CREATE TABLE fuel_monthly (
  id                        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  rig_id                    INTEGER NOT NULL REFERENCES dim_rig(rig_no),
  year                      INTEGER NOT NULL,
  month                     INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),

  -- Inputs
  opening_stock_l           NUMERIC,              -- auto-filled from trigger (prev month closing)
  received_l                NUMERIC DEFAULT 0,    -- fuel delivered this month
  rig_engine_l              NUMERIC DEFAULT 0,
  camp_engine_l             NUMERIC DEFAULT 0,
  invoice_client_l          NUMERIC DEFAULT 0,    -- fuel billed to client
  other_consumers_l         NUMERIC DEFAULT 0,    -- crane, forklift, vehicles, etc.
  vehicles_l                NUMERIC DEFAULT 0,
  fuel_cost_usd             NUMERIC,              -- actual monetary cost (from 2023+)
  po1                       TEXT,
  po2                       TEXT,
  po3                       TEXT,

  -- Computed
  total_consumed_l          NUMERIC GENERATED ALWAYS AS (
                              rig_engine_l + camp_engine_l + invoice_client_l
                              + other_consumers_l + vehicles_l
                            ) STORED,

  closing_balance_l         NUMERIC GENERATED ALWAYS AS (
                              COALESCE(opening_stock_l, 0) + COALESCE(received_l, 0)
                              - (rig_engine_l + camp_engine_l + invoice_client_l
                                 + other_consumers_l + vehicles_l)
                            ) STORED,

  -- Physical reconciliation (optional — entered when physical dip differs from calculated)
  closing_balance_reconciled_l   NUMERIC,         -- physical closing stock count
  reconciliation_variance_l      NUMERIC GENERATED ALWAYS AS (
                                   closing_balance_reconciled_l - (
                                     COALESCE(opening_stock_l, 0) + COALESCE(received_l, 0)
                                     - (rig_engine_l + camp_engine_l + invoice_client_l
                                        + other_consumers_l + vehicles_l)
                                   )
                                 ) STORED,
  reconciliation_notes      TEXT,                 -- reason for variance (spillage, theft, error)

  -- Metadata
  created_by                UUID REFERENCES users(id),
  created_at                TIMESTAMPTZ DEFAULT NOW(),
  updated_at                TIMESTAMPTZ DEFAULT NOW(),
  status                    TEXT DEFAULT 'draft',
  UNIQUE (rig_id, year, month)
);

-- Trigger: auto-carry closing balance to next month's opening
-- NOTE: trigger reads closing_balance_reconciled_l if present, else closing_balance_l
-- This means the physical count (if entered) carries forward, not the calculated value
CREATE OR REPLACE FUNCTION fuel_carry_opening_balance()
RETURNS TRIGGER AS $$
BEGIN
  SELECT
    COALESCE(closing_balance_reconciled_l, closing_balance_l)
  INTO NEW.opening_stock_l
  FROM fuel_monthly
  WHERE rig_id = NEW.rig_id
    AND (year * 12 + month) = (NEW.year * 12 + NEW.month - 1);
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_fuel_carry_opening
  BEFORE INSERT ON fuel_monthly
  FOR EACH ROW EXECUTE FUNCTION fuel_carry_opening_balance();
```

**Negative closing balance behavior:**  
`closing_balance_l` can be negative (more consumed than opening + received). This is a data integrity warning, not an error. The system:
1. Allows negative values — does not block entry
2. Displays a warning indicator (amber) in the fuel table when closing balance is negative
3. Flags the record in the `data_quality` dashboard for review

### Migration Impact

| Scenario | Action |
|---------|--------|
| Supabase has `fuel_monthly` with manual `closing_balance` column | Migrate: verify each row that `manual_closing ≈ opening + received − consumed`. Flag discrepancies as reconciliation variances. Drop old column; new GENERATED column auto-computes. |
| New deployment | No migration needed. GENERATED column computes automatically. |

### API Impact

**Reading fuel records:** Response includes both `closing_balance_l` (computed) and `closing_balance_reconciled_l` (nullable). If `closing_balance_reconciled_l` is non-null, the UI shows both values with a variance indicator.

**Writing fuel records:**
- `closing_balance_l` — **never sent in request body** (computed by DB; ignored if sent)
- `closing_balance_reconciled_l` — optional field in PUT request
- API returns 400 if `closing_balance_l` is included in request body

**New endpoint for fuel reconciliation:**
```
PUT /api/data/fuel_monthly/:id/reconcile
Body: { closing_balance_reconciled_l: 45200, reconciliation_notes: "Physical dip count differs — possible meter calibration error" }
Response: { ...record, closing_balance_l: 44800, closing_balance_reconciled_l: 45200, reconciliation_variance_l: 400 }
```

### UI Impact

| Component | Change |
|-----------|--------|
| Fuel Monthly form | `closing_balance` field is read-only, auto-computed. New optional field: "Physical closing stock (if different)" for reconciliation. |
| Fuel table | Two columns: "Calculated balance" and "Reconciled balance" (if present). Variance column shows difference with color coding. |
| Data Quality dashboard | Flag fuel records where `reconciliation_variance_l > 500` (liters) as requiring review. |
| Mobile offline form | `closing_balance_l` is computed locally from local inputs; `closing_balance_reconciled_l` is optional manual entry. Both sync on reconnect. |

### Backward Compatibility

If current Supabase schema has `closing_balance` as a regular column (manually entered), migration script must:
1. Read existing manual values into `closing_balance_reconciled_l`
2. Let the GENERATED column re-compute `closing_balance_l` from component fields
3. Compare both — records where they differ are flagged as reconciliation cases

---

## Appendix: Consolidated Impact Summary

### Schema Objects — Final Status

| Object | Status | Replaced By |
|--------|--------|-------------|
| `billing_ticket_daily` | ❌ ABOLISHED | `time_logs` table |
| `CONSTRAINT daily_hrs_check` | ❌ ABOLISHED | `no_time_overlap` EXCLUDE constraint |
| `billing_ticket_daily.total_hrs` GENERATED | ❌ ABOLISHED | `billing_daily_totals` VIEW |
| `rate_cards` (all previous definitions) | ❌ ABOLISHED | `job_activity_rates` table |
| `billing_tickets.rate_card_id` FK | ❌ DROPPED | rates resolved via `contract_id` + `resolve_rate()` |
| `fuel_monthly.closing_balance` (manual) | ❌ VOIDED | `closing_balance_l` GENERATED column |
| `time_logs` | ✅ CANONICAL | — |
| `billing_daily_totals` (VIEW) | ✅ CANONICAL | — |
| `job_activity_rates` | ✅ CANONICAL | — |
| `fuel_monthly.closing_balance_l` GENERATED | ✅ CANONICAL | — |
| `fuel_monthly.closing_balance_reconciled_l` | ✅ NEW ADDITION | — |
| `fuel_monthly.reconciliation_variance_l` GENERATED | ✅ NEW ADDITION | — |

### Frontend Route Count — Final

**52 routes** in v2.0. See Section 3 canonical register.

### Search Terms for Code Migration

When implementing, search these terms and verify against this resolution log before using:

| Search term | Resolution |
|-------------|-----------|
| `billing_ticket_daily` | Replace with `time_logs` or `billing_daily_totals` view |
| `rate_cards` | Replace with `job_activity_rates` |
| `rate_card_id` | Remove FK; use `contract_id` + `resolve_rate()` |
| `total_hrs <= 24` | Remove constraint; replace with API-layer validation |
| `daily_hrs_check` | Remove entirely |
| `closing_balance` (as a settable column) | Replace with `closing_balance_l` GENERATED + `closing_balance_reconciled_l` |
| `/admin/rate-cards` | Rename to `/admin/job-activity-rates` |
| `from billing_ticket_daily` | Update to query `billing_daily_totals` view or `time_logs` |

---

*End of Resolution Log*  
*All items in this document take precedence over any conflicting PRD section or appendix.*  
*Next step: begin Phase 1 implementation against this normalized model.*
