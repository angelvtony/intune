# PatchOps

AI-powered predictive patch failure analytics and controlled remediation for Microsoft Intune-managed Windows endpoints.

## Product Objectives

PatchOps helps IT administrators:

- **Monitor** managed Windows device fleets and their patch compliance status.
- **Predict** Windows update and patch failures before they occur using machine learning.
- **Understand** why devices or updates may fail through ML explainability (SHAP feature contributions).
- **Remediate** failures through reviewed and approved actions executed via Microsoft Intune.
- **Track** ML model performance, drift and experiments over time.
- **Audit** all predictions, approvals, remediations and system events for compliance.

## Architecture

PatchOps is a full-stack application with a Python backend, React frontend and ML prediction pipeline.

### Planned Technology Stack

| Layer | Technology | Status |
|---|---|---|
| **Frontend** | React, TypeScript, Vite, Tailwind CSS, React Router, TanStack Query, Recharts, Lucide | Planned |
| **Backend** | Python 3.12.10, FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2 | Planned |
| **ML** | Pandas, NumPy, scikit-learn, XGBoost or LightGBM, SHAP | Planned |
| **Integration** | Microsoft Graph API, MSAL, httpx | Planned |
| **Database** | SQLite (development), PostgreSQL (production) | Planned |

### Planned Architecture Diagram

```
┌────────────────────────────────────────────────┐
│                  React Frontend                 │
│         (Vite + TypeScript + Tailwind)          │
│                                                 │
│  Dashboard │ Devices │ Predictions │ Remediation│
│  Models    │ Audit   │ Settings                 │
└──────────────────────┬──────────────────────────┘
                       │ HTTP / WebSocket
                       ▼
┌──────────────────────────────────────────────────┐
│                FastAPI Backend                    │
│                                                  │
│  ┌──────────┐  ┌──────────┐  ┌───────────────┐  │
│  │  Routers │  │ Services │  │  Middleware    │  │
│  │  (API)   │→ │ (Logic)  │  │ (Auth, Audit) │  │
│  └──────────┘  └────┬─────┘  └───────────────┘  │
│                     │                            │
│  ┌──────────────────┴───────────────────────┐    │
│  │            ML Pipeline                    │    │
│  │  Feature Eng → Prediction → SHAP Explain  │    │
│  └──────────────────────────────────────────┘    │
│                     │                            │
│  ┌──────────┐  ┌────┴─────┐                      │
│  │ Database │  │  Graph   │                      │
│  │ (SQLAlch)│  │  Client  │                      │
│  └──────────┘  └──────────┘                      │
└──────────────────────────────────────────────────┘
                       │
                       ▼
           ┌───────────────────────┐
           │  Microsoft Graph API  │
           │  (Intune Devices,     │
           │   Update Compliance)  │
           └───────────────────────┘
```

## Implementation Status

> **Current phase: Foundation**
>
> Project documentation and design system are established. No application code has been implemented yet.

| Component | Status | Notes |
|---|---|---|
| Design system (DESIGN.md) | ✅ Complete | Color tokens, typography, spacing, components |
| Agent instructions (AGENTS.md) | ✅ Complete | Coding standards, security rules, conventions |
| Repository hygiene (.gitignore) | ✅ Complete | Python, Node, secrets, build output excluded |
| Project documentation (README.md) | ✅ Complete | This file |
| Frontend application | ⬜ Not started | React + Vite project initialization pending |
| Backend application | ⬜ Not started | FastAPI project initialization pending |
| Database models | ⬜ Not started | SQLAlchemy models and Alembic setup pending |
| Microsoft Graph integration | ⬜ Not started | MSAL auth and Graph client pending |
| ML prediction pipeline | ⬜ Not started | Feature engineering and model training pending |
| SHAP explainability | ⬜ Not started | Dependent on ML pipeline |
| Remediation workflow | ⬜ Not started | Approval and execution engine pending |
| Audit logging | ⬜ Not started | Event capture middleware pending |
| Authentication and authorization | ⬜ Not started | JWT auth and RBAC pending |
| Testing | ⬜ Not started | Test infrastructure pending with application code |

## Development Setup

Development environment setup will be documented as part of the backend and frontend initialization tasks.

**Prerequisites** (planned):
- Python 3.12.10
- Node.js 20 LTS or later
- Git

## Security Principles

- Credentials, API keys and tokens are never committed to the repository.
- All API inputs are validated.
- Remediation actions require explicit authorized human approval.
- Every remediation is verified after execution.
- Security-relevant events are logged to an audit trail.
- ML metrics and predictions are never fabricated.

## Documentation

| File | Purpose |
|---|---|
| [DESIGN.md](DESIGN.md) | Complete visual design system specification |
| [AGENTS.md](AGENTS.md) | Development instructions and coding standards |
| [docs/design/references/](docs/design/references/) | Design reference analyses (SAP, HashiCorp, ClickHouse) |

## License

To be determined.
