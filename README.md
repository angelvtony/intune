# PatchOps

AI-powered predictive patch failure analytics and controlled remediation platform for Microsoft Intune-managed Windows endpoints.

- **Live Frontend Demo (Netlify):** https://patchops-demo.netlify.app
- **Mode:** Frontend Presentation Milestone (`DEMO DATA` active in browser) + FastAPI Backend Foundation & Stage 1 Secure CSV/XLSX Ingestion Staging

---

## Table of Contents

1. [What Is Implemented](#what-is-implemented)
2. [Feature-by-Feature Navigation Guide](#feature-by-feature-navigation-guide)
3. [Architecture & Repository Structure](#architecture--repository-structure)
4. [Local Development Setup](#local-development-setup)
5. [Hosting & Deployment (Netlify)](#hosting--deployment-netlify)
6. [Security & Data Integrity Principles](#security--data-integrity-principles)
7. [Documentation Index](#documentation-index)

---

## What Is Implemented

PatchOps currently includes a **fully interactive frontend presentation application** backed by a deterministic demonstration dataset, alongside an **implemented and tested FastAPI backend foundation and Stage 1 ingestion security layer**.

### Frontend (`frontend/`)

- **Application Shell & Design System:** Dark-first enterprise operations UI (`#10171C` canvas, `#151F26` sidebar, `#1C2931` surface, `#25343C` raised surface, `#83AE91` forest accent) built with React, TypeScript (strict mode), Vite, Tailwind CSS v4, React Router, TanStack Query, Recharts, and Lucide icons.
- **Deterministic Demo Dataset (`frontend/src/data/demo/`):** One consistent, deterministic dataset of **24 Windows endpoints** (`14` compliant, `7` non-compliant, `3` pending; `5` high risk, `8` medium risk, `11` low risk), **7 KB releases**, **30 patch records** (`10` failed, `3` pending, `17` installed), illustrative risk predictions, remediation proposals, demonstration ML models, and initial audit events.
- **Interactive Simulation State (`frontend/src/app/DemoContext.tsx`):** Local approve/reject/complete remediation transitions, confirmation dialogs, live notification bell popover, toast feedback, workspace preferences, and live simulated audit logging.
- **Backend Connectivity Check (`frontend/src/hooks/useBackendHealth.ts`):** Queries `GET /api/v1/health` and degrades cleanly to `API: Offline` when running standalone without the backend.

### Backend (`backend/`)

- **FastAPI Foundation (`backend/app/main.py`):** Startup settings validation (`Pydantic Settings`), structured JSON logging with secret redaction, restrictive CORS, standardized `{ detail: str }` error handling, and `GET /api/v1/health`.
- **Normalized Fleet Data Model & Migrations (`backend/app/models/`, `backend/migrations/`):** Async SQLAlchemy 2.0 + Alembic migrations (`20261130_0001`, `20261130_0002`) modeling `Organization`, `IngestionBatch`, canonical `Device` + `DeviceSourceRecord`, canonical `PatchUpdate` + `PatchUpdateSourceRecord`, and `DevicePatchStatus` with composite organization-level foreign keys.
- **Stage 1 Secure CSV/XLSX Staging & Discovery (`backend/app/ingestion/`, `backend/app/api/v1/routes/imports.py`):**
  - `POST /api/v1/imports/upload` and `GET /api/v1/imports/{import_id}/columns` (scoped via dev-only `X-Organization-ID` header).
  - Pre-spool ASGI multipart body-size middleware (`BoundedUploadBodyMiddleware`), quarantined UUID storage outside the repo, SHA-256 streaming checksums, bounded threadpool offloading (`anyio.CapacityLimiter`), atomic `.meta.json` writes with lease pinning, strict UTF-8 CSV parser, and hardened XLSX parser (`defusedxml` XML/ZIP bomb/macro checks, `<dimension>` bypass protection, sparse-coordinate DoS limits, formula rejection, and masked sample previews).
- **Automated Backend Tests (`backend/tests/`):** `pytest` + `pytest-asyncio` suite (`31` tests covering health, fleet models, migrations, upload security, CSV/XLSX parsers, concurrency, and middleware).

### Implementation Status Summary

| Capability | Status | Notes |
|---|---|---|
| Visual Design System (`DESIGN.md`) | ✅ Implemented | Dark surface-lift hierarchy, Inter + JetBrains Mono |
| Frontend Application Shell & 10 Screens | ✅ Implemented | Hosted on Netlify with interactive demo data |
| FastAPI Health, Logging & CORS | ✅ Implemented | `GET /api/v1/health` |
| Fleet Database Schema & Alembic | ✅ Implemented | Canonical + source-provenance models, SQLite local DB |
| CSV/XLSX Secure Upload Staging & Discovery | ✅ Implemented | Stage 1 validation & column discovery only |
| CSV/XLSX Mapping Confirmation & Fleet Persistence | ⬜ Planned | Next backend stage (Task 007C) |
| Microsoft Graph / Intune MSAL Live Sync | ⬜ Planned | Integration card currently shows `NOT CONFIGURED / DEMO MODE` |
| ML Training Pipeline & Live SHAP Inference | ⬜ Planned | UI shows clearly labeled illustrative demo predictions |
| JWT Authentication & RBAC | ⬜ Planned | Backend staging currently uses dev-only `X-Organization-ID` |

---

## Feature-by-Feature Navigation Guide

Use the **left sidebar** (organized into four sections: **Operations**, **Intelligence**, **Governance**, and **Configuration**) or the **top header bar** (breadcrumb trail, `DEMO DATA` status indicator, quick search shortcut to Device Inventory, and interactive Notification Bell).

| Group | Screen | Route | What It Shows & How to Navigate / Demo |
|---|---|---|---|
| **Operations** | **Fleet Overview** | `/overview` | **Main landing dashboard.** Displays 6 live KPI cards (`24` devices, `14` compliant, `7` non-compliant, `10` failed patches, `5` high-risk, `4` pending remediations), `7D` / `30D` / `90D` time-range toggle, 4 Recharts visualizations (Compliance Trend, Risk Distribution Donut, Installs vs. Failures, OS Distribution), Recent Patch Failures table, High-Risk Endpoints list, and Recent Activity feed. **Click any device row or high-risk item** to open the slide-over `DeviceDetailDrawer`, or click **Review Queue** to jump to Remediation. |
| **Operations** | **Device Inventory** | `/devices` | **Endpoint inventory table.** Search by hostname, UUID, serial, build, or department; filter by **OS edition**, **Risk level**, or **Compliance state**; click column headers to sort; use footer controls (`Prev` / page numbers / `Next`) to paginate. **Click any row** (for example `FIN-WS-0142`) to open the **Device Detail Drawer** with endpoint posture, illustrative SHAP feature breakdown, and KB patch history. |
| **Operations** | **Prediction Centre** | `/predictions` | **Illustrative failure risk forecasts.** Marked with an `ILLUSTRATIVE DEMO ONLY` banner. Displays high/medium/low tier counts, Risk Score Distribution, Predicted Failure Categories, Top Illustrative Risk Factors, a filterable Device Predictions table, and an Update-Specific Risk Analysis table. **Click any prediction row** to open its per-device SHAP feature attribution drawer. |
| **Operations** | **Remediation Centre** | `/remediation` | **Interactive approval queue (local simulation).** Filter by status tabs (`All Actions`, `Pending Approvals`, `Approved`, `Completed`, `Failed`, `Rejected`) or search. **Click `View`** to inspect PowerShell script preview and verification plan; **click `Approve`** or **`Reject`** to open the confirmation modal with an optional note; **click `Complete (Demo)`** on approved items. Watch Pending/Approved KPIs update immediately and see new simulated events logged in Audit Centre. Use **Reset Demo Queue** to restore baseline state. |
| **Intelligence** | **Model Laboratory** | `/models` | **Demonstration ML registry.** Clearly labeled as non-production demo records. **Click between model cards** (`PatchFail-XGB-Demo`, `PatchFail-LGBM-Demo`, `Baseline-LogReg-Demo`) to inspect training dataset notes, Feature Schema, Illustrative Feature Importance chart, and Model Version History. |
| **Intelligence** | **Model Monitoring** | `/model-monitoring` | **Illustrative model health & drift.** Displays clearly labeled illustrative Precision (`83%`), Recall (`79%`), and F1 (`81%`), a 6-week PSI Drift Monitoring line chart with a `0.20` reference threshold, Prediction Distribution buckets, Model Health Indicators, and Evaluation History. Explicitly states no live production drift is monitored. |
| **Intelligence** | **Analytics** | `/analytics` | **Deep-dive reporting.** Combine the **OS edition dropdown** and **`Last 7 Days` / `Last 30 Days` / `Last 90 Days` toggle** to dynamically slice 7 visualizations: Patch Compliance Over Time, Monthly Patch Failure Trends, OS-Wise Compliance, Update-Wise Installation Success, Failure Category Breakdown, Risk Distribution, and Device Health Trends. |
| **Governance** | **Audit Centre** | `/audit` | **Simulated event trail.** Search by actor, action, or target and filter by **Category** (`Remediation`, `Policy & Settings`, `Synchronization`, `Model Governance`), **Date range**, and **Outcome** (`Simulated`, `Success`, `Rejected`, `Failed`). Any approval, rejection, completion, or settings save you trigger in the browser appears live at the top of this table. |
| **Configuration** | **Integrations** | `/integrations` | **Microsoft Intune connector readiness.** Displays status as `NOT CONFIGURED · DEMO MODE`, tenant/sync placeholders, required least-privilege Microsoft Graph application permissions, backend setup checklist, and backend API connectivity status (`API: Offline` when running frontend standalone). |
| **Configuration** | **Settings** | `/settings` | **Workspace & display preferences.** Adjust workspace display name, planned sync cadence, default chart window (`7D`/`30D`/`90D`), Device Inventory rows per page (`8`/`10`/`15`), compact row density, illustrative risk alert threshold slider, and approval confirmation prompt toggle. Click **Save Demo Preferences** (applied immediately across pages) or **Reset Demo Defaults**. No raw API URLs or secrets are exposed. |

### Recommended 3-Minute Demo Flow

1. Start on **Fleet Overview** (`/overview`), switch `7D / 30D / 90D`, and click `FIN-WS-0142` in Recent Patch Failures to show the **Device Detail Drawer** and KB error diagnostics (`0x80070070`).
2. Visit **Device Inventory** (`/devices`) to demonstrate search, OS/risk filters, sorting, and pagination.
3. Open **Prediction Centre** (`/predictions`) and click `FIN-WS-0142` or `ENG-LT-0087` to explain the illustrative risk factors (low disk space, pending reboot, CBS errors).
4. Go to **Remediation Centre** (`/remediation`), click **View** on `FIN-WS-0142`, then click **Approve** and confirm in the modal—show the toast alert and updated Pending KPI (`4 -> 3`).
5. Open **Audit Centre** (`/audit`) to show the newly recorded simulated approval event at the top of the trail.
6. Walk through **Analytics** (`/analytics`), **Model Laboratory** (`/models`), **Model Monitoring** (`/model-monitoring`), **Integrations** (`/integrations`), and **Settings** (`/settings`) to highlight governance, clear demo/illustrative labeling, and security boundaries.

---

## Architecture & Repository Structure

```text
intune-wipro/
├── frontend/                   # React + TypeScript + Vite application
│   ├── public/_redirects       # SPA fallback rule for Netlify static hosting
│   └── src/
│       ├── app/                # Providers, Router, Navigation config, DemoContext
│       ├── components/         # Layout shell, UI primitives, Recharts components
│       ├── data/demo/          # Centralized deterministic demo dataset & selectors
│       ├── features/           # All 10 page views and detail drawers
│       ├── hooks/              # React Query data hooks & backend health hook
│       ├── lib/                # API client, env config, formatters, cn helper
│       └── styles/             # Tailwind v4 design tokens (globals.css)
├── backend/                    # FastAPI + SQLAlchemy + Alembic backend
│   ├── app/
│   │   ├── api/v1/             # Versioned API routes (/health, /imports)
│   │   ├── core/               # Settings validation, logging, exception handlers
│   │   ├── db/                 # Async SQLAlchemy engine/session setup
│   │   ├── ingestion/          # Upload middleware, quarantine staging, CSV/XLSX parsers
│   │   ├── models/             # Canonical fleet & source provenance models
│   │   ├── schemas/            # Pydantic v2 contracts
│   │   └── services/           # Business logic layer
│   ├── migrations/             # Alembic schema migrations
│   └── tests/                  # pytest test suite (31 tests)
├── docs/
│   ├── architecture/           # FLEET-DATA-MODEL.md, IMPORT-STAGING.md
│   └── design/references/      # Design reference notes
├── netlify.toml                # Netlify build & SPA redirect configuration
├── DESIGN.md                   # Visual design system specification
└── AGENTS.md                   # Engineering, ML integrity, and security standards
```

---

## Local Development Setup

### Prerequisites

- **Node.js** 20 LTS or later (tested with Node 22)
- **Python** 3.12.10
- **Git**

### 1. Run Frontend Locally

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

To run frontend typechecks and build production assets:

```bash
cd frontend
npm run typecheck
npm run build
```

### 2. Run Backend Locally (Optional for Frontend Demo)

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Once the backend is running on port `8000`, the frontend header/overview badge (`GET /api/v1/health`) transitions from `API: Offline` to `API: Connected`.

To run backend tests and migration checks:

```bash
cd backend
pytest -v
alembic check
```

---

## Hosting & Deployment (Netlify)

The frontend is configured for standalone static hosting on Netlify:

- [netlify.toml](netlify.toml) sets `base = "frontend"`, `publish = "dist"`, `command = "npm run build"`, `NODE_VERSION = "22"`, and `/* -> /index.html` (`200`) for React Router `BrowserRouter` history fallback.
- [frontend/public/_redirects](frontend/public/_redirects) mirrors the SPA redirect rule inside `frontend/dist/_redirects` for direct bundle uploads.

Live presentation URL: https://patchops-demo.netlify.app

---

## Security & Data Integrity Principles

- **No credentials in source or browser:** `.env` files, databases (`*.db`), `.venv/`, `frontend/dist/`, and `.netlify/` are excluded in [.gitignore](.gitignore). No Microsoft Entra or Graph secrets are stored in frontend state.
- **Honest labeling of demo/ML data:** Synthetic endpoints, illustrative prediction scores, demonstration models, and simulated remediation approvals are explicitly labeled throughout the UI.
- **Human-in-the-loop remediation design:** Remediation execution requires explicit review, confirmation, and post-action verification.
- **Hardened file staging:** Backend Stage 1 CSV/XLSX staging enforces streaming body caps, UUID quarantine paths outside the repo, `defusedxml` XML protections, `<dimension>` bypass mitigation, sparse-row DoS bounds, and formula-cell rejection.

---

## Documentation Index

| Document | Purpose |
|---|---|
| [DESIGN.md](DESIGN.md) | Complete UI color tokens, typography, layout, and component rules |
| [AGENTS.md](AGENTS.md) | Coding standards, API conventions, security & ML integrity rules |
| [docs/architecture/FLEET-DATA-MODEL.md](docs/architecture/FLEET-DATA-MODEL.md) | Normalized canonical fleet schema, provenance, and tenant isolation |
| [docs/architecture/IMPORT-STAGING.md](docs/architecture/IMPORT-STAGING.md) | Stage 1 CSV/XLSX quarantine staging, limits, and parser security |
| [docs/design/references/](docs/design/references/) | Infrastructure UI design reference analyses |
