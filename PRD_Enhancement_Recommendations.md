# PRD v2.0 — Enhancement Recommendations
## Abraj Insight Engine

**Document type:** Pre-development advisory
**Date:** 2026-03-28
**Scope:** Identifies inconsistencies, missing elements, and enhancements for PRD v2.0 and Resolution Log
**Action required:** Review and incorporate before Phase 0 begins

---

## 1. Critical Inconsistencies to Fix

These items contradict the Resolution Log and must be corrected in the PRD to avoid developer confusion.

### 1.1 Route Count (PRD Section 2.2 + Section 13)

| Location | Current Value | Correct Value |
|----------|--------------|---------------|
| Section 2.2, line ~56 | `صفحات / مسارات: 23` | `صفحات / مسارات: 52 (see Resolution Log R3)` |
| Section 13, line ~699 | `جميع 23 مسار تعمل` | `جميع 52 مسار تعمل` |

**Impact:** Developers may scope work for 23 routes instead of 52.

### 1.2 Table Count (PRD Section 2.2)

| Current | Correct |
|---------|---------|
| `جداول قاعدة البيانات: 25` | `جداول قاعدة البيانات: 33+` |

Resolution Log introduces: `time_logs`, `job_activity_rates`, `contracts`, `ddor_entries`, `billing_tickets`, `billing_accruals`, `staging_batches`, `staging_records`, `fuel_monthly` + view `billing_daily_totals`.

### 1.3 API Endpoint Count (PRD Sections 4.4-4.5)

PRD lists ~16 endpoints (7 CRUD + 9 Edge Function replacements). Resolution Log R3 establishes **74 canonical API endpoints**. The PRD needs either:
- A complete API endpoint register (similar to the route register in Resolution Log R3), or
- An explicit reference: "See API register in [separate document]"

### 1.4 Target Directory Structure (PRD Section 9)

Missing feature directories for the 29 new routes:

```
src/features/
  data-entry/       # R18-R26: 9 data entry forms (MISSING)
  staging/          # R27-R34: 8 staging workflow pages (MISSING)
  workflow/         # R35-R37: 4 approval pages (MISSING)
  billing/          # time_logs, billing_tickets, accruals (MISSING)
  rig-status/       # R13-R17: 5 status pages (MISSING)
  rig-performance/  # R11-R12: rig moves, well tracker (MISSING)
```

### 1.5 Phase Timelines (PRD Section 10)

The 8-week timeline was scoped for 23 routes. With 52 routes (29 new, including 9 data-entry forms with complex validation), the scope has approximately doubled. Recommended revision: **10-12 weeks** across 6 phases (see Section 4 below).

### 1.6 btree_gist Extension Not Mentioned

Resolution 1 uses `EXCLUDE USING gist` on `time_logs`, which requires the `btree_gist` PostgreSQL extension. This is not mentioned in the PRD's Docker Compose or migration sections.

**Add to PRD Section 4.1 (Docker Compose):**
```yaml
postgres:
  image: postgres:16-alpine
  # Add to initialization:
  # CREATE EXTENSION IF NOT EXISTS btree_gist;
```

### 1.7 Verification Plan Outdated (PRD Section 13)

| Item | Current | Should Be |
|------|---------|-----------|
| Item 2 | "9 نقاط نهاية API" | "74 نقطة نهاية API" |
| Item 6 | "23 مسار" | "52 مسار" |
| Missing | — | Add: "All Resolution Log schema objects deployed (time_logs, job_activity_rates, billing_daily_totals view, resolve_rate() function)" |
| Missing | — | Add: "btree_gist extension installed and EXCLUDE USING gist constraint functional" |

---

## 2. Missing Elements — Must Add Before Coding

### 2.1 Error Handling Strategy (CRITICAL)

**Problem:** No unified error approach for backend or frontend-to-backend error mapping.

**Recommendation — Add as PRD Section 4.7:**

```
## 4.7 Error Handling

### Backend (Express)
- Standard ApiError class: { code: string, message: string, statusCode: number, details?: object }
- Central error middleware catches all errors and returns consistent JSON envelope
- Error codes: VALIDATION_ERROR, AUTH_ERROR, FORBIDDEN, NOT_FOUND, CONFLICT, RATE_LIMITED, LLM_ERROR, INTERNAL_ERROR
- Structured logging for all 5xx errors (stack trace, request context)

### Frontend
- useApiError hook maps HTTP status codes to user-facing toast messages
- Error messages support Arabic/English based on i18n locale
- Network errors show offline/retry UI
- LLM timeout errors show graceful degradation (hide AI panel, show "unavailable")
```

### 2.2 Logging & Monitoring (CRITICAL)

**Problem:** No structured logging, no health monitoring for Docker services.

**Recommendation — Add as PRD Section 8.5:**

```
## 8.5 Logging & Monitoring

### Structured Logging
- Library: Pino (JSON structured logs)
- Log levels: error, warn, info, debug (configurable via LOG_LEVEL env var)
- Every log entry includes: timestamp, request_id, user_id, endpoint, duration_ms
- Console.log forbidden in production code

### Health Endpoints
- GET /api/v1/health → { status: "ok", services: { db: "ok", llm: "ok" } }
- Docker healthcheck per service:
  - postgres: pg_isready
  - api: curl /api/v1/health
  - ollama: curl /api/tags
  - nginx: curl /healthz
```

### 2.3 Database Connection Pooling (CRITICAL)

**Problem:** `pg pool` mentioned but no sizing or PgBouncer.

**Recommendation — Add to PRD Section 4.1:**

```yaml
# Add to docker-compose.yml
pgbouncer:
  image: edoburu/pgbouncer
  environment:
    DATABASE_URL: postgresql://abraj:${DB_PASSWORD}@postgres:5432/abraj_insight
    POOL_MODE: transaction
    DEFAULT_POOL_SIZE: 20
    MAX_CLIENT_CONN: 200
  depends_on: [postgres]
```

API server connects to PgBouncer (port 6432), not directly to PostgreSQL.

### 2.4 Data Migration Procedure (CRITICAL)

**Problem:** pg_dump mentioned in risk section but no actual procedure.

**Recommendation — Add as PRD Section 10.0:**

```
## 10.0 Pre-Migration Data Transfer

### Step 1: Export from Supabase
- pg_dump --no-owner --no-acl --format=custom from Supabase cloud
- Export only data tables (exclude auth.*, storage.*, supabase_functions.*)

### Step 2: Schema Transformation
- Run transformation script to:
  - Replace auth.uid() with current_user_id() in all policies
  - Remove auth.users references (replaced by local users table)
  - Add btree_gist extension
  - Apply Resolution Log schema changes (time_logs, job_activity_rates, fuel_monthly)

### Step 3: Data Transformation
- Resolution 1: Convert billing_ticket_daily rows → time_logs blocks
- Resolution 2: Convert rate_cards rows → job_activity_rates entries
- Mark all migrated rows with sync_status = 'migrated'

### Step 4: Validation
- Row count comparison (source vs target) for all tables
- Referential integrity check (all FKs resolve)
- Spot-check financial totals (revenue, budget sums)
- Verify billing_daily_totals view produces correct aggregates

### Step 5: Rollback Plan
- Keep Supabase cloud active for 2 weeks post-migration
- Feature flag VITE_USE_ONPREM=true/false to switch backends
- If critical issues found: flip flag, investigate, re-migrate
```

### 2.5 CI/CD Pipeline (CRITICAL)

**Problem:** No build/test/deploy pipeline defined.

**Recommendation — Add as PRD Section 10.5:**

```
## 10.5 CI/CD Pipeline

### Pipeline Stages
1. Lint: npm run lint (ESLint)
2. Type Check: tsc --noEmit
3. Unit Tests: vitest run
4. Build: npm run build (Vite production build)
5. Docker Build: docker build for api service
6. Integration Tests: Run against Docker Compose test environment
7. Deploy to Staging: docker-compose up on staging server
8. Smoke Tests: E2E Playwright suite against staging
9. Promote to Production: Manual approval → deploy

### Environments
| Environment | API URL | Database | LLM |
|-------------|---------|----------|-----|
| Development | localhost:3000 | Local PG (Docker) | Ollama (local) |
| Staging | staging.abraj.internal | Staging PG | Ollama (staging GPU) |
| Production | api.abraj.internal | Production PG | Ollama (production GPU) |
```

### 2.6 Testing Strategy (CRITICAL)

**Problem:** No test framework installed, no test files exist.

**Recommendation — Add as PRD Section 7.6:**

```
## 7.6 Testing Strategy

### Frameworks
- Unit Tests: Vitest + React Testing Library
- E2E Tests: Playwright
- API Tests: Vitest + supertest
- Coverage Target: 80% for services and repositories, 60% for UI components

### Test Pyramid
- Unit (services, repositories, hooks, utils): 70% of tests
- Integration (API routes with DB): 20% of tests
- E2E (critical user flows): 10% of tests

### Critical E2E Flows
1. SSO Login → Dashboard → Filter → Export PDF
2. Data Entry → Staging → Approval → Promotion
3. Billing Ticket → Time Log Entry → Daily Totals View
4. Admin → Budget Config → Budget Upload → Variance Alert
```

### 2.7 Backup & Disaster Recovery (CRITICAL)

**Problem:** Docker volumes need backup strategy.

**Recommendation — Add as PRD Section 8.6:**

```
## 8.6 Backup & Disaster Recovery

### PostgreSQL Backup
- Daily full backup: pg_basebackup at 02:00 local time
- Continuous WAL archiving to backup volume
- Retention: 30 days of daily backups, 7 days of WAL
- Monthly restore test (automated via CI)

### Docker Volume Backup
- pgdata volume: backed up with pg_basebackup (above)
- ollama_data volume: model files (re-downloadable, low priority)

### Recovery Procedure
1. Stop docker-compose
2. Restore pgdata volume from latest backup
3. Apply WAL replay to point-in-time
4. Start docker-compose
5. Verify health endpoints
6. Run data validation queries
```

---

## 3. Important Additions (Add During Phase 1)

### 3.1 API Versioning
Add `/api/v1/` prefix to all endpoints. PRD Section 4.4 currently uses `/api/` without version. Versioning from day one prevents breaking changes when v2 API is needed.

### 3.2 Docker Health Checks
Add to docker-compose.yml for each service:
```yaml
services:
  api:
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000/api/v1/health"]
      interval: 30s
      timeout: 10s
      retries: 3
  postgres:
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U abraj"]
      interval: 10s
      timeout: 5s
      retries: 5
  ollama:
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:11434/api/tags"]
      interval: 30s
      timeout: 10s
      retries: 3
```

### 3.3 LLM Rate Limiting
Add specific limits for expensive LLM endpoints:
- `/api/v1/insights/*`: 5 requests/minute per user
- `/api/v1/analytics/predict`: 3 requests/minute per user
- `/api/v1/voice/command`: 10 requests/minute per user
- `/api/v1/filters/parse-natural-language`: 20 requests/minute per user

### 3.4 Environment Configuration
Define three environment configs:
- `.env.development` — localhost URLs, verbose logging, no TLS
- `.env.staging` — staging.abraj.internal, info logging, TLS
- `.env.production` — api.abraj.internal, warn logging, TLS, strict CORS

### 3.5 Rollback Strategy
Feature flag approach for migration safety:
```
VITE_BACKEND_MODE=supabase|onprem
```
During parallel-run period (2 weeks post-migration), both backends are active. Frontend reads flag to determine which API layer to use. If on-prem fails, flip to supabase and investigate.

---

## 4. Revised Phase Plan

The current 5-phase, 8-week plan does not account for:
- 29 new routes from Resolution Log R3
- New schema objects from Resolutions 1, 2, 5
- Testing infrastructure (not currently installed)
- CI/CD pipeline
- Data migration procedure

**Recommended: 6 phases, 10 weeks**

```
Phase 0 (Week 0): Foundation Setup [NEW]
  ├── Install Vitest + React Testing Library + Playwright
  ├── Set up CI/CD pipeline skeleton
  ├── Create .env.development / .env.staging / .env.production
  ├── Set up Pino structured logging utility
  └── Done: npm test runs, CI pipeline triggers on push

Phase 1 (Weeks 1-3): On-Premises Infrastructure [EXPANDED]
  ├── Docker Compose + PgBouncer + health checks ──┐
  ├── Express API server skeleton + error middleware ┤ parallel
  ├── PostgreSQL migration (31 files + btree_gist) ──┤
  ├── Resolution Log schema (time_logs, job_activity_rates, fuel_monthly) ┘
  ├── SSO authentication (SAML/OIDC) → JWT issuance
  ├── Migrate 9 Edge Functions → Express routes
  ├── Generic Data API endpoints (CRUD for 33+ tables)
  ├── Audit middleware + rate limiter
  └── Done: docker-compose up passes all healthchecks, SSO login works, 9 endpoints respond

Phase 2 (Weeks 2-5): Frontend Migration [UNCHANGED]
  ├── apiClient.ts + dataClient.ts compatibility layer
  ├── AuthContext SSO rewrite
  ├── Auth page SSO redirect + callback
  ├── Migrate 62 Supabase-dependent files
  ├── Environment variable cleanup
  └── Done: 23 existing routes work against Express API, zero Supabase imports

Phase 3 (Weeks 4-7): New Routes & Data Entry [NEW PHASE]
  ├── Data Entry forms (R18-R26): DDOR, Ahead Plan, Billing Ticket, YTD, Fuel, CSR, Accruals, Revenue, Utilization
  ├── Staging workflow (R27-R34): upload, review, approval, promotion
  ├── Workflow management (R35-R37): my reports, pending approvals, report detail
  ├── Admin master data (R38-R43): rigs, wells, clients, contracts, job-activity-rates
  ├── Admin system config (R44-R50): budgets, workflow-config, catalogs, settings, data-quality, audit
  ├── Special routes (R51-R52): public CSR survey, sync status
  └── Done: All 52 routes render, data-entry → staging → approval workflow works end-to-end

Phase 4 (Weeks 5-8): Report Unification + Code Quality [MERGED]
  ├── ReportPageTemplate + UnifiedFilterPanel + UnifiedExportMenu
  ├── Rebuild Maintenance (⭐⭐→⭐⭐⭐⭐⭐), Material (⭐⭐→⭐⭐⭐⭐⭐)
  ├── Rebuild YTD (⭐→⭐⭐⭐⭐), merge Fuel/FuelAnalytics
  ├── TypeScript strict: true migration
  ├── Split excelParser.ts (1920 lines → modules)
  ├── Extract magic numbers → src/constants/
  ├── Fix chart colors (hex → CSS variables)
  ├── Remove console.logs + duplicate components
  └── Done: All reports meet standard (KPIs+charts+filters+export+table), build succeeds with strict:true

Phase 5 (Weeks 7-10): Security, i18n & Polish [EXPANDED]
  ├── Remove exposed secrets from repo + history
  ├── CORS hardening + Helmet.js + rate limiting
  ├── Enhanced RBAC with scope_rigs enforcement
  ├── react-i18next + ar.json/en.json + RTL support
  ├── Feature directory restructuring
  ├── Backup & disaster recovery setup
  ├── API documentation (OpenAPI/Swagger)
  ├── Data migration from Supabase cloud (Section 10.0 procedure)
  └── Done: Security audit passes, i18n works, backups verified, E2E suite passes
```

### Phase Dependencies
```
Phase 0 ──► Phase 1 ──► Phase 2 ──► Phase 3
                  │                      │
                  └──────► Phase 4 ◄─────┘
                               │
                          Phase 5
```
- Phase 2 can start in Week 2 (overlaps Phase 1)
- Phase 3 requires Phase 1 backend to be complete
- Phase 4 can overlap with Phase 3 (report unification is independent of new routes)
- Phase 5 runs last (security audit needs all code in place)

---

## 5. Enhancement Opportunities

### 5.1 Acceptance Criteria Per Phase
Each phase should have a clear "Definition of Done" with verifiable criteria (not just "it works"). Example for Phase 1:
- `docker-compose up` starts all 5 services within 60 seconds
- All health endpoints return 200
- SSO login redirects correctly and returns valid JWT
- `curl -H "Authorization: Bearer <token>" /api/v1/data/revenue` returns data
- `POST /api/v1/time-logs` creates a time block and prevents overlapping blocks
- Audit log records the creation

### 5.2 Performance SLAs
Define target response times:
| Operation | Target |
|-----------|--------|
| Data query (filtered, <1000 rows) | < 200ms |
| Data query (paginated, any size) | < 300ms |
| LLM insight generation | < 5s |
| Page load (cached) | < 500ms |
| Excel export (1000 rows) | < 3s |
| PDF export (dashboard) | < 5s |
| Concurrent users | 50 simultaneous |

### 5.3 LLM Prompt Templates
Each of the 7 LLM-backed endpoints needs a documented prompt template:
1. `revenue-insights` — System: "You are a drilling operations financial analyst..."
2. `billing_npt_insights` — System: "You are an NPT analysis specialist..."
3. `predictive-analytics` — System: "You are a time-series forecasting expert..."
4. `parse-filter-query` — System: "Extract structured filters from natural language..."
5. `budget-recommendations` — System: "You are a drilling budget optimization advisor..."
6. `budget-variance-alerts` — System: "Analyze budget variances and generate alerts..."
7. `voice-command` — System: "Parse voice commands into application actions..."

### 5.4 Data Retention Policies
| Data Type | Retention | Rationale |
|-----------|-----------|-----------|
| Audit logs | 7 years | Compliance requirement |
| Staging batches (completed) | 1 year | Historical reference |
| Staging batches (rejected) | 90 days | Cleanup |
| Budget versions (archived) | 5 years | Financial records |
| Notifications (read) | 30 days | Cleanup |
| Dashboard layouts (deleted) | 90 days | Soft delete recovery |

### 5.5 Items Explicitly Deferred to v3.0
State these in PRD to prevent scope creep:
- Offline capability / WatermelonDB mobile support
- Accessibility (WCAG 2.1 AA) compliance
- Browser compatibility matrix
- SAP integration (automated export)
- Mobile-native app
- Multi-tenant support
- Real-time data (WebSocket subscriptions)

---

## 6. Summary of PRD Modifications Required

### Sections to Update
| Section | Change |
|---------|--------|
| 2.2 (Project Size) | Route count → 52, table count → 33+, add API endpoint count: 74 |
| 4.1 (Docker Compose) | Add PgBouncer, health checks, btree_gist |
| 4.4 (API Endpoints) | Add /api/v1/ prefix, reference full API register |
| 9 (Directory Structure) | Add 6 missing feature directories |
| 10 (Phases) | Replace with 6-phase, 10-week plan |
| 13 (Verification) | Update route/endpoint counts, add Resolution Log schema checks |

### New Sections to Add
| New Section | Content |
|-------------|---------|
| 4.7 Error Handling | Unified error strategy (backend + frontend) |
| 7.6 Testing Strategy | Vitest + Playwright, coverage targets, test pyramid |
| 8.5 Logging & Monitoring | Pino structured logging, health endpoints |
| 8.6 Backup & DR | pg_basebackup, WAL archiving, restore procedure |
| 10.0 Data Migration | Step-by-step Supabase → on-prem transfer procedure |
| 10.5 CI/CD Pipeline | Build/test/deploy stages, 3 environments |
| 14 Deferred Items | Explicit v3.0 backlog |
