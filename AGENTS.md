# PatchOps — Agent Instructions

## Project

PatchOps is an AI-powered predictive patch failure analytics and controlled remediation platform for Microsoft Intune-managed Windows endpoints. It helps IT administrators monitor devices, predict patch failures, understand failure causes through ML explainability, approve remediation actions and maintain compliance audit trails.

This is a greenfield project. All code is new.

## Technology Stack

### Frontend

- **React 18+** — component framework.
- **TypeScript** — strict mode enabled, no `any` types.
- **Vite** — build tool and development server.
- **Tailwind CSS** — utility-first styling. All styling uses Tailwind utility classes referencing design tokens. No CSS modules, no styled-components, no inline style objects.
- **React Router v6+** — client-side routing with nested layouts.
- **TanStack Query (React Query)** — server state management, caching and data fetching. All API calls flow through React Query hooks.
- **Recharts** — charting library for dashboards, metrics and SHAP visualizations.
- **Lucide React** — icon library. No other icon libraries.

### Backend

- **Python 3.12.10** — runtime. Document any compatibility exception if a dependency requires a different version.
- **FastAPI** — web framework. Async endpoints where I/O is involved.
- **SQLAlchemy 2.0+** — ORM with the 2.0-style query API.
- **Alembic** — database schema migrations. Every schema change requires a migration.
- **Pydantic v2** — request and response validation, settings management.

### ML

- **Pandas** — data manipulation and feature engineering.
- **NumPy** — numerical operations.
- **scikit-learn** — preprocessing, evaluation metrics, baseline models.
- **XGBoost or LightGBM** — gradient-boosted tree models for prediction. The choice is subject to evaluation during model development. Do not commit to one before benchmarking.
- **SHAP** — model explainability. Per-prediction feature contributions.

### Integration

- **Microsoft Graph API** — device inventory, update compliance data, Intune management actions.
- **MSAL (Microsoft Authentication Library)** — OAuth2 application authentication for Graph API access.
- **httpx** — async HTTP client for Graph API calls.

### Infrastructure

Do not introduce infrastructure dependencies (Redis, Celery, message queues, Docker orchestration) until an implemented feature requires them. Document the justification when adding infrastructure.

## Repository Structure

```
intune-wipro/
├── DESIGN.md              # Design system specification
├── AGENTS.md              # This file
├── README.md              # Project overview
├── .gitignore             # Version control exclusions
├── docs/                  # Documentation
│   └── design/
│       └── references/    # Design reference analyses
├── backend/               # Python FastAPI application (planned)
└── frontend/              # React TypeScript application (planned)
```

The structure will expand as implementation proceeds. Backend and frontend directories will be created during their respective implementation tasks.

## Design System

Read `DESIGN.md` at the repository root before implementing any UI.

Key rules:

- **Dark-only interface.** Canvas background: `#10171C`. No light theme.
- **One accent color.** Forest green (`#83AE91`) for primary actions, active states and links.
- **Semantic colors are scoped.** Amber (`#D9A653`) for warnings, rust (`#CE765D`) for errors, blue (`#83AFC4`) for information. These appear on badges and banners, never on primary action buttons.
- **Surface-lift elevation.** Depth is `canvas → surface → raised-surface`. No drop shadows.
- **Inter for UI text.** JetBrains Mono for device identifiers, KB numbers, error codes, scripts and log output.
- **Controls: 6px radius. Cards: 8px radius.** Nothing larger.
- **Data tables are the primary interface pattern.** Most pages center a sortable, filterable table.
- **Maximum heading size is 20px.** This is an operational interface, not a marketing page.
- **No gradients, glassmorphism, neon colors, decorative animations or chatbot navigation.**

## Coding Standards

### TypeScript and React

- Enable `strict: true` in `tsconfig.json`. Do not use `any`, `@ts-ignore` or `@ts-expect-error` unless documenting a specific, temporary workaround.
- Name components in PascalCase. Name hooks with the `use` prefix. Name utility functions in camelCase.
- One component per file. The filename matches the export name.
- Props interfaces are defined in the same file as the component, named `{ComponentName}Props`.
- Use functional components only. No class components.
- Use React Query hooks for all data fetching. Do not use `useEffect` for API calls.
- Colocate feature-specific components, hooks and types in `features/{feature}/` directories.
- Shared reusable components live in `components/`. Shared hooks in `hooks/`. Shared types in `types/`.

### Python and FastAPI

- Use type hints on all function signatures.
- All API endpoints return Pydantic response models. Do not return raw dicts.
- All request bodies and query parameters are validated through Pydantic models.
- Route handlers call service functions. Business logic does not live in route handlers.
- Database operations use the repository or service layer. No direct ORM calls in route handlers.
- Use `async def` for route handlers that perform I/O.
- Use dependency injection (`Depends`) for database sessions, authentication context and shared services.
- Follow Python naming conventions: `snake_case` for functions, variables and modules; `PascalCase` for classes.

### API Design

- RESTful resource-based routes under `/api/v1/`.
- Standard HTTP methods: `GET` for reads, `POST` for creates, `PATCH` for partial updates, `DELETE` for removals.
- Paginated list endpoints return `{ items: [...], total: int, page: int, page_size: int }`.
- Error responses return `{ detail: str }` with appropriate HTTP status codes.
- Consistent date format: ISO 8601 (`YYYY-MM-DDTHH:mm:ssZ`).

### Database

- Every schema change requires an Alembic migration with a descriptive message.
- Do not use `alembic --autogenerate` without reviewing the generated migration.
- Models include `created_at` and `updated_at` timestamp columns.
- Use UUID primary keys.

## Security

- **Never expose credentials.** API keys, client secrets, tokens and passwords must be loaded from environment variables or a secrets manager. Never hardcode them. Never log them. Never include them in API responses.
- **Never commit secrets.** The `.env` file is in `.gitignore`. Use `.env.example` to document required variables without values.
- **Validate all inputs.** Every API endpoint validates its inputs through Pydantic. Do not trust client-submitted data.
- **Authorize protected operations.** Endpoints that modify state, approve remediations or trigger actions must check user authorization.
- **Log security-relevant events.** Authentication attempts, authorization failures, remediation approvals, remediation executions and configuration changes are logged to the audit trail.
- **Never execute remediation without explicit authorized approval.** Remediation actions require a human review and approval step. Automated execution without approval is prohibited.
- **Require verification after remediation.** Every executed remediation must be followed by a verification step that confirms the intended outcome.
- **Sanitize error messages.** Internal errors (stack traces, database details) are logged server-side. Client-facing error responses contain descriptive but non-leaking messages.

## ML and Data Integrity

- **Do not fabricate ML metrics.** Accuracy, precision, recall, F1 and AUC values must come from actual model evaluation on held-out data. Do not invent numbers.
- **Do not fabricate prediction confidence.** Prediction probabilities come from the model. Do not assign arbitrary confidence values.
- **Label demonstration data clearly.** If using synthetic or seed data for development, mark it as demonstration data in the UI and API responses. Do not mix it with production data.
- **Document model assumptions.** Feature engineering choices, training data sources, evaluation methodology and known limitations must be documented.
- **Track model versions.** Each trained model has a version identifier, training date, training data description and evaluation metrics.

## Testing

- Write tests for API endpoints, service functions and components with complex logic.
- Backend tests use `pytest` with `pytest-asyncio` for async tests.
- Frontend component tests use the testing library available with the React setup.
- Tests do not depend on external services. Mock external dependencies (Graph API, database) in tests.
- Test filenames match the module they test: `test_{module}.py` for backend, `{Component}.test.tsx` for frontend.

## Dependencies

- Do not add dependencies without a clear, documented reason.
- Prefer standard library solutions when they are sufficient.
- Each new dependency should solve a problem that cannot be reasonably solved with existing dependencies or a small utility function.
- Pin dependency versions in lock files.
- Avoid unnecessary abstraction layers and overengineering.

## Working Conventions

- Commit messages are concise and descriptive. Format: `type: description` where type is `feat`, `fix`, `docs`, `refactor`, `test` or `chore`.
- Do not leave `console.log`, `print` statements or debugging code in committed code. Use proper logging.
- Do not leave `TODO` comments without an associated task or ticket reference.
- Keep files focused. If a file exceeds approximately 300 lines, consider splitting it.
