# CLAUDE.md — Abraj Insight Engine v2.0

## Project Overview

Abraj Insight Engine is a **Business Intelligence platform for oil & gas rig operations**. It provides analytics dashboards, financial reports, operational tracking, and AI-powered insights for Abraj Energy Services. The system is undergoing a **complete migration from Supabase cloud to on-premises infrastructure** using Docker Compose.

- **Domain:** Oil & Gas Drilling Operations BI
- **Language:** Bilingual (Arabic primary, English secondary)
- **Users:** Field supervisors, analysts, finance teams, administrators
- **Roles:** admin, analyst, field_supervisor, viewer
- **Routes:** 52 canonical frontend routes (per Resolution Log R3)
- **API Endpoints:** 74 canonical backend endpoints

---

## Tech Stack

### Frontend (existing — being migrated)
| Layer | Technology | Version |
|-------|-----------|---------|
| Framework | React | 18.3.1 |
| Build Tool | Vite | 5.4.19 |
| Language | TypeScript | 5.8.3 |
| Styling | Tailwind CSS | 3.4.17 |
| UI Components | shadcn/ui (Radix primitives) | 20+ packages |
| Charts | Recharts + D3 | 3.2.1 / 7.9.0 |
| Server State | TanStack React Query | 5.83.0 |
| Routing | React Router DOM | 6.30.1 |
| Forms | React Hook Form + Zod | 7.61.1 / 3.25.76 |
| Excel Export | xlsx | 0.18.5 |
| PDF Export | jsPDF + jspdf-autotable | 3.0.3 |

### Backend (new — being built)
| Layer | Technology | Notes |
|-------|-----------|-------|
| API Server | Express.js (Node.js) | Docker container |
| Database | PostgreSQL 16 | Docker, replaces Supabase cloud PG |
| AI/LLM | Ollama / vLLM (llama3.1:70b) | Docker GPU container, replaces OpenAI |
| Reverse Proxy | Nginx | TLS termination, static file serving |
| Auth | Corporate SSO (SAML/OIDC) | Replaces Supabase Auth |
| Connection Pool | PgBouncer | Transaction mode |

### Infrastructure
- Docker Compose orchestrates all services
- All services on internal network (`*.abraj.internal`)
- No external API calls except internal Ollama container

---

## Architecture

### Current State (Supabase Cloud)
```
Browser ──► Supabase Auth (cloud)
Browser ──► Supabase PostgreSQL (cloud) via supabase-js
Browser ──► Supabase Edge Functions (Deno) ──► OpenAI API
```

### Target State (On-Premises)
```
Browser ──► Nginx (443)
             ├── /        ──► Static frontend (Vite build)
             └── /api/v1  ──► Express API (3000)
                               ├── PostgreSQL 16 (Docker)
                               ├── PgBouncer (connection pool)
                               ├── Corporate SSO (SAML/OIDC)
                               └── Ollama/vLLM (Docker, GPU)

docker-compose.yml manages all containers
```

---

## Directory Structure

### Frontend (`src/`)
```
src/
  App.tsx                    # Route definitions (52 routes target)
  main.tsx                   # Entry point
  index.css                  # Global Tailwind styles
  contexts/
    AuthContext.tsx           # Auth + RBAC [REWRITE for SSO]
    CrossReportFilterContext.tsx  # Filter sync across reports
    NotificationContext.tsx
  pages/
    Auth.tsx                 # Login page [REWRITE for SSO]
    NotFound.tsx
    Dashboard/               # Dashboard management pages
    RigFinancials/           # Revenue, Utilization, NPT, YTD
    RigConsumption/          # Fuel, Material, Maintenance
    RigPerformance/          # Rig Moves, Well Tracker
    RigStatus/               # Stock, Work Orders, DR Line, CSR
    Admin/                   # Users, Budgets, Audit, Config (7 pages)
    features/
      dashboard/pages/       # MIS Dashboard
      reports/pages/         # Report Manager
  components/
    ui/                      # shadcn/ui primitives (DO NOT modify)
    Reports/                 # Shared report components (filters, export, tables)
    Revenue/                 # Revenue-specific (EnhancedKPICard, charts, AI panel)
    BillingNPT/              # NPT analysis + AI insights
    Budget/                  # Budget components (14 files)
    Layout/                  # App shell (Sidebar, Header, DashboardLayout)
    NPTRootCause/            # NPT root cause analysis + Sankey
    Utilization/             # Utilization tracking
    Admin/                   # Admin panel components
  hooks/                     # 40+ custom React hooks (ALL use Supabase — must migrate)
  lib/
    supabaseQueries.ts       # [TO BE REMOVED] 515 lines, moves to server
    excelParser.ts           # [TO BE SPLIT] 1920 lines → excel/parser.ts, mappers.ts, validators.ts
    safeLocalStorage.ts      # Safe localStorage adapter
    utils.ts                 # General utilities
    apiClient.ts             # [NEW] Internal API client
    dataClient.ts            # [NEW] Supabase-compatible query builder facade
  integrations/supabase/
    client.ts                # [TO BE REMOVED] Supabase client
    types.ts                 # [TO BE MOVED] Auto-generated DB types
  types/                     # Shared TypeScript interfaces
  constants/                 # [NEW] Magic number extraction
  i18n/                      # [NEW] Internationalization (en.json, ar.json)
```

### Backend (`server/`) — TO BE CREATED
```
server/
  Dockerfile
  package.json
  tsconfig.json
  src/
    index.ts                 # Express entry point + middleware setup
    config/
      database.ts            # PostgreSQL connection (pg pool)
      auth.ts                # SSO + JWT config
      llm.ts                 # Ollama connection config
    middleware/
      authenticate.ts        # JWT verification from Authorization header
      authorize.ts           # RBAC: requireRole('admin'), requireRigAccess()
      audit.ts               # Log all mutations to audit_logs
      rateLimiter.ts         # Rate limiting per endpoint category
      errorHandler.ts        # Unified error middleware
    routes/
      auth.routes.ts         # SSO login/callback, logout, session, refresh
      data.routes.ts         # Generic CRUD for all 33+ tables
      budget.routes.ts       # Budget analysis and recommendations
      insights.routes.ts     # Revenue + NPT AI insights
      analytics.routes.ts    # Predictive analytics
      filters.routes.ts      # Natural language filter parsing
      voice.routes.ts        # Voice commands
      timeLog.routes.ts      # Time log CRUD (Resolution 1)
      jobActivityRates.routes.ts  # Rate management (Resolution 2)
    services/
      sso.service.ts         # SAML/OIDC integration via passport-saml
      jwt.service.ts         # JWT issuance and verification
      llm.service.ts         # Ollama abstraction layer
      timeLog.service.ts     # Time log business logic + 24h validation
      budget.service.ts      # Budget logic
      insights.service.ts    # AI insights logic
    repositories/
      base.repository.ts     # Generic CRUD with parameterized queries
      revenue.repository.ts
      npt.repository.ts
      timeLog.repository.ts
      jobActivityRates.repository.ts
      (... one per domain)
    types/
      database.ts
      api.ts
      auth.ts
```

### Infrastructure (project root)
```
docker-compose.yml           # All services (nginx, api, postgres, pgbouncer, ollama)
nginx.conf                   # Reverse proxy + static file serving
supabase/migrations/         # 31 SQL migration files (adapt for standalone PG)
docs/PRD.md                  # PRD v2.0 (canonical requirements)
PRD_Resolution_Log.md        # Resolution Log (supersedes PRD on 5 conflicts)
```

---

## Naming Conventions

| Entity | Convention | Example |
|--------|-----------|---------|
| React Components | PascalCase | `EnhancedKPICard.tsx`, `RevenueFilterPanel.tsx` |
| Hooks | camelCase, `use` prefix | `useRevenueAnalytics.ts`, `useSyncedFilters.ts` |
| Utilities | camelCase | `monthToNumber.ts`, `safeLocalStorage.ts` |
| Database tables | snake_case | `billing_npt`, `dim_rig`, `fuel_consumption` |
| API routes | kebab-case | `/api/v1/billing-daily-totals`, `/api/v1/job-activity-rates` |
| Constants | UPPER_SNAKE_CASE | `BULK_INSERT_CHUNK_SIZE`, `TARGET_UTILIZATION` |
| CSS variables | kebab-case | `--chart-1`, `--sidebar-accent` |

---

## Key Patterns

### Data Fetching
- **Always** use TanStack React Query with custom hooks
- **Never** call API directly from components
- React Query config: staleTime=30s, gcTime=5min, retry=2, refetchOnWindowFocus=false
```typescript
// Pattern: src/hooks/useRevenueAnalytics.ts
export function useRevenueAnalytics(filters: Filters) {
  return useQuery({
    queryKey: ['revenue', filters],
    queryFn: () => apiClient.get('/api/v1/data/revenue', { params: filters }),
  });
}
```

### Forms
- React Hook Form + Zod schema validation
- Define Zod schema first, infer TypeScript type from it

### State Management
- **Server state:** TanStack React Query (sole source of truth for API data)
- **Cross-cutting:** React Context (AuthContext, CrossReportFilterContext, NotificationContext)
- **UI state:** Local component state (useState/useReducer)
- **No Redux/Zustand** — not needed with this architecture

### Immutability (CRITICAL)
- Always create new objects, never mutate existing ones
- Use spread operators or structuredClone for updates

### Error Handling
- Handle errors at every level
- User-friendly messages in UI, detailed context in server logs
- Never silently swallow errors

### Backend Pattern (Repository)
```typescript
// Pattern: server/src/repositories/base.repository.ts
// Parameterized queries ONLY — no string concatenation
const result = await pool.query(
  'SELECT * FROM $1 WHERE rig_id = $2 AND year = $3',
  [table, rigId, year]
);
```

---

## Database Schema

### Table Groups (33+ tables)

**Dimension Tables:** `dim_rig`, `dim_report`, `dim_metric`, `dim_date`

**Financial:** `revenue`, `fact_budget`, `budget_alerts`, `budget_version`, `billing_npt`, `billing_npt_summary`

**Operational:** `utilization`, `fuel_consumption`, `fuel_monthly`, `material`, `maintenance`, `work_orders`, `stock_levels`, `customer_satisfaction`, `rig_moves`, `well_tracker`, `dr_line`, `rig_daily_reports`

**Billing (Resolution Log):** `time_logs`, `job_activity_rates`, `contracts`, `ddor_entries`, `billing_tickets`, `billing_accruals`

**Staging:** `staging_batches`, `staging_records`

**Auth/Admin:** `users`, `user_roles`, `profiles`, `audit_logs`, `notifications`

**Dashboard:** `dashboard_layouts`, `dashboard_shares`, `import_logs`, `report_imports`

**Views:** `billing_daily_totals` (derived from `time_logs`)

### Key Schema Decisions (Resolution Log — supersedes PRD)

1. **`time_logs`** replaces `billing_ticket_daily` — time-block model with `EXCLUDE USING gist` for overlap prevention. Requires `btree_gist` extension.
2. **`job_activity_rates`** replaces `rate_cards` — normalized pricing (80-150 line items per contract). Use `resolve_rate(contract_id, code, date)` function for lookups.
3. **`fuel_monthly.closing_balance_l`** is `GENERATED ALWAYS AS` (computed) — never manually entered. Separate `closing_balance_reconciled_l` for physical dip reconciliation.
4. **24-hour rule** enforced at API layer (not DB constraint) + DB overlap exclusion.
5. **52 canonical routes**, not 23/37/42/46/47.

---

## API Conventions

### Endpoint Pattern
```
GET    /api/v1/data/:table                  # Query with filters (?rig_id=X&year=Y)
GET    /api/v1/data/:table/paginated        # Paginated (?page=1&limit=50)
POST   /api/v1/data/:table                  # Insert record
POST   /api/v1/data/:table/bulk             # Bulk insert
PUT    /api/v1/data/:table/:id              # Update record
DELETE /api/v1/data/:table/:id              # Soft delete (set deleted_at)
```

### Authentication
- All requests require `Authorization: Bearer <JWT>` header (except `/api/v1/auth/*` and public routes)
- JWT payload: `{ sub, email, employee_id, roles[], scope_rigs[], iat, exp }`
- JWT lifetime: 1 hour, refresh via `POST /api/v1/auth/refresh`

### Authorization (RBAC)
| Role | Access |
|------|--------|
| admin | Full system access, user management, budget config, audit trail |
| analyst | Reports, data analysis, export |
| field_supervisor | Field data entry, limited to `scope_rigs` |
| viewer | Read-only access to reports |

### Error Response Format
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Human-readable message (Arabic or English based on Accept-Language)",
    "details": {}
  }
}
```

### Rate Limiting
| Category | Limit |
|----------|-------|
| Authentication (`/api/v1/auth/*`) | 10 req/sec |
| Data endpoints (`/api/v1/data/*`) | 100 req/sec |
| LLM endpoints (`/api/v1/insights/*`, `/api/v1/analytics/*`, `/api/v1/voice/*`) | 5 req/min per user |

---

## Security Guidelines

- **NEVER** commit `.env` files, API keys, certificates, or secrets
- `.gitignore` must include: `.env*`, `*.key`, `*.pem`, `*.p12`, `node_modules/`
- CORS restricted to `https://*.abraj.internal` origins only
- All data mutations logged to `audit_logs` table via middleware
- Parameterized queries ONLY — no string concatenation in SQL
- Helmet.js for security headers on Express
- RLS policies use `current_user_id()` function (NOT Supabase `auth.uid()`)
- RBAC enforced at API middleware level (`ProtectedRoute` is UX-only, not security)

---

## Development Setup

```bash
# Frontend development
npm install
npm run dev                    # Vite dev server on http://localhost:8080

# Production build
npm run build                  # Build to dist/
npm run preview                # Preview build on http://localhost:4173

# Linting
npm run lint                   # ESLint check

# Full stack (target — after Docker setup)
docker-compose up -d           # Start all services
docker-compose logs -f api     # Watch API logs
docker-compose down            # Stop all services
```

### Environment Variables

**Current (to be removed):**
```
VITE_SUPABASE_URL              # Remove after migration
VITE_SUPABASE_PUBLISHABLE_KEY  # Remove after migration
VITE_OPENAI_API_KEY            # Remove after migration
SUPABASE_SERVICE_ROLE_KEY      # Remove after migration
```

**Target:**
```
VITE_API_BASE_URL=https://api.abraj.internal
```

---

## Git Workflow

- **Main branch:** `main`
- **Feature branches:** `feature/<phase>-<description>` (e.g., `feature/phase1-docker-setup`)
- **Commit format:** Conventional Commits (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`, `perf:`, `ci:`)
- **No force pushes** to main
- **PR required** for main merges
- **No `--no-verify`** — fix hook issues at the source

---

## Canonical Documents

| Document | Location | Date | Status |
|----------|----------|------|--------|
| PRD v2.0 | `docs/PRD.md` | 2026-03-27 | FINAL |
| Resolution Log | `PRD_Resolution_Log.md` | 2026-03-28 | FINAL |

**Rule:** When PRD and Resolution Log conflict on any topic covered by the 5 resolutions, the **Resolution Log takes precedence**.

---

## Key Files Reference

| File | Purpose | Migration Phase |
|------|---------|----------------|
| `src/App.tsx` | Route definitions (23 current → 52 target) | Phase 2-3 |
| `src/contexts/AuthContext.tsx` | Auth logic (Supabase → SSO rewrite) | Phase 1-2 |
| `src/integrations/supabase/client.ts` | Supabase client (→ apiClient.ts) | Phase 2 |
| `src/lib/supabaseQueries.ts` | 515-line query file (→ server repositories) | Phase 1-2 |
| `src/lib/excelParser.ts` | 1920-line parser (→ split into modules) | Phase 4 |
| `src/hooks/` (40+ files) | All data hooks (all reference Supabase) | Phase 2 |
| `supabase/functions/` (9 dirs) | Edge Functions (→ Express routes) | Phase 1 |
| `supabase/migrations/` (31 files) | DB schema (→ standalone PG) | Phase 1 |
| `tsconfig.app.json` | TypeScript config (strict: false → true) | Phase 4 |
| `src/components/NPTRootCause/SankeyFlowChart.tsx` | Hardcoded hex colors (→ CSS vars) | Phase 4 |
| `src/pages/RigConsumption/Maintenance.tsx` | Hardcoded fake data (→ real analytics) | Phase 4 |
| `src/pages/RigConsumption/Material.tsx` | Hardcoded fake data (→ real analytics) | Phase 4 |

---

## Common Tasks

### Add a new report page
1. Create hook: `src/hooks/use<Report>Analytics.ts` (React Query + apiClient)
2. Create page: `src/pages/<Group>/<Report>.tsx`
3. Use `ReportPageTemplate` with: FilterPanel + KPICards (3-4) + Charts (2-4) + DataTable + ExportMenu
4. Add route in `src/App.tsx` inside `<ProtectedRoute>`
5. Add API endpoint in `server/src/routes/<domain>.routes.ts`
6. Follow Revenue page as the reference implementation (⭐⭐⭐⭐⭐ quality standard)

### Add a new API endpoint
1. Route handler: `server/src/routes/<domain>.routes.ts`
2. Service logic: `server/src/services/<domain>.service.ts`
3. Data access: `server/src/repositories/<domain>.repository.ts`
4. Wire up: authenticate + authorize middleware in route
5. Audit: mutations auto-logged via audit middleware
6. Tests: unit test for service, integration test for route

### Migrate a Supabase query to Express API
1. Find `supabase.from('table')` call in hook
2. Replace with `apiClient.get('/api/v1/data/table', { params })`
3. Keep React Query wrapper intact (only change `queryFn`)
4. Ensure error handling maps to new `{ error: { code, message } }` format
5. Remove Supabase import from the file
6. After all hooks migrated: delete `src/integrations/supabase/`

---

## Code Quality Rules

- **TypeScript strict mode** is the TARGET (currently `strict: false` — migration in Phase 4)
- **No `as any`** casts — use proper types or `@ts-expect-error` with explanation
- **No hardcoded data** in components — all data from hooks/API
- **No magic numbers** — extract to `src/constants/` (dataImport.ts, thresholds.ts, display.ts)
- **No `console.log`** in production — use structured logger utility
- **Chart colors** via CSS variables `hsl(var(--chart-N))`, not hex codes
- **Month handling** via `monthToNumber()` from `src/utils/monthFormat.ts`
- **Files:** 200-400 lines typical, 800 max — split if larger
- **Functions:** < 50 lines
- **Nesting:** < 4 levels deep
- **Immutability:** Always return new objects, never mutate

---

## Implementation Phases

```
Phase 0: Foundation (testing framework, CI/CD, env configs, logging)
Phase 1: On-Prem Infrastructure (Docker, Express, PostgreSQL, SSO, Edge Function migration)
Phase 2: Frontend Migration (apiClient, AuthContext SSO, migrate 62 Supabase files)
Phase 3: New Routes (29 new pages: data-entry, staging, workflow, admin)
Phase 4: Report Unification + Code Quality (rebuild low-quality reports, TS strict, refactor)
Phase 5: Security, i18n & Polish (secrets cleanup, CORS, Helmet, Arabic/RTL, backups)
```
