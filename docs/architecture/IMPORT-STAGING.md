# PatchOps CSV & XLSX Import Staging Architecture

> **Status:** Stage 1 (Task 007B) — Quarantined Upload, Security Validation, and Column Discovery.  
> **Scope Boundary:** Uploading and inspecting files does **not** create or mutate `devices`, `patch_updates`, `device_patch_statuses`, or `ingestion_batches`.

---

## Accepted Formats

- **CSV (`.csv`)**: Strict UTF-8 (with optional UTF-8 BOM). Binary payloads, null bytes (`\x00`), invalid UTF-8 byte sequences, malformed quoting, empty/duplicate headers, and inconsistent column counts are rejected (`415` / `422`).
- **Excel (`.xlsx`)**: Office Open XML workbooks only. Legacy `.xls`, macro-enabled `.xlsm`/`.xltm`, binary `.xlsb`, VBA project entries (`xl/vbaProject.bin`), ActiveX/embedded binaries, and `macroEnabled` content types are rejected (`415`).

---

## Enforced Upload and Parser Limits

All limits are enforced in backend code via `Settings` (`backend/app/core/config.py`):

| Setting | Default | Purpose |
|---|---|---|
| `IMPORT_MAX_UPLOAD_BYTES` | `10485760` (10 MB) | File payload byte cap enforced during quarantine streaming (`413`) |
| `IMPORT_MULTIPART_OVERHEAD_BYTES` | `65536` (64 KB) | ASGI raw request-body framing allowance before multipart spooling (`413`) |
| `IMPORT_MAX_ROWS` | `25000` | Maximum data rows parsed per file/worksheet (`422`) |
| `IMPORT_MAX_COLUMNS` | `50` | Maximum header columns (`422`) |
| `IMPORT_MAX_CELL_LENGTH` | `2048` | Maximum character length per cell (`422`) |
| `IMPORT_MAX_SAMPLES_PER_COLUMN` | `5` | Maximum sanitized sample values returned per column |
| `IMPORT_MAX_SAMPLE_LENGTH` | `120` | Truncation length for sample preview values |
| `IMPORT_XLSX_MAX_ZIP_ENTRIES` | `250` | Maximum ZIP entries inside an `.xlsx` container (`422`) |
| `IMPORT_XLSX_MAX_UNCOMPRESSED_BYTES` | `52428800` (50 MB) | Maximum total uncompressed ZIP size (`422`) |
| `IMPORT_XLSX_MAX_COMPRESSION_RATIO` | `20.0` | Maximum uncompressed/compressed ratio for entries > 1 MB (`422`) |
| `IMPORT_SESSION_TTL_SECONDS` | `86400` (24 hours) | Staging expiration window (`410 Gone` once expired) |
| `IMPORT_ORPHAN_TTL_SECONDS` | `300` (5 minutes) | Age threshold for sweeping stale orphaned/unreferenced staging files |
| `IMPORT_WORKER_CONCURRENCY` | `8` | Bounded threadpool concurrency limit for blocking staging/parser I/O |

---

## Staging Storage and Configuration (`STAGING_DIR`)

- Configure `STAGING_DIR` in `backend/.env` to point to a dedicated directory **outside** the project repository and web root (defaults to `<system temp>/patchops_staging`). Paths inside the repository are rejected at startup.
- Files are streamed into `{STAGING_DIR}/{organization_id}/{import_id}.csv|xlsx.part` and promoted atomically after validation (`tmp -> replace`), using server-generated UUID filenames (`0600` permissions on POSIX). **Windows note:** `os.chmod(0o600)` only sets the legacy read-only attribute on Windows and does **not** establish NTFS ACL isolation; host operators must restrict NTFS permissions on `STAGING_DIR` separately.
- Raw HTTP multipart bodies exceeding `IMPORT_MAX_UPLOAD_BYTES + IMPORT_MULTIPART_OVERHEAD_BYTES` are rejected at the ASGI middleware layer (`BoundedUploadBodyMiddleware`) independently of `Content-Length` before Starlette spools oversized bodies to temporary files.
- Client filenames are sanitized for display metadata only (`source_label`) and never used as filesystem paths.
- Local filesystem paths and internal storage filenames are never returned in API responses or logs.

---

## Concurrency, Expiration, and Cleanup Behavior

- Blocking filesystem, ZIP, XML, CSV, and XLSX operations are offloaded via `anyio.to_thread.run_sync` using a bounded `CapacityLimiter` (`IMPORT_WORKER_CONCURRENCY`).
- Python's stdlib `csv.field_size_limit` is process-global; concurrent CSV parses share a reference-counted lock around the active ceiling and enforce exact `max_cell_length` per cell in Python.
- Metadata files (`.meta.json`) are written via temp files + `replace()`, and active uploads/column-discovery requests pin their `import_id` in an in-process lease table so opportunistic cleanup skips active sessions while sweeping expired, corrupt, and stale orphan files.
- **Single-process limitation:** In-process metadata locks, lease pinning, and local filesystem `STAGING_DIR` coordination do **not** synchronize across multiple Uvicorn worker processes or multiple containers; distributed/multi-worker deployments require database-backed import sessions and shared object storage (Task 007C+).
- Incomplete or failed uploads (oversized, invalid encoding, ZIP bomb, formula cell, malformed CSV, interrupted stream) are unlinked immediately.
- Staged uploads expire after `IMPORT_SESSION_TTL_SECONDS` (default 24 hours). Accessing an expired session returns `410 Gone` and deletes the staged file and metadata unless another in-flight request holds an active lease.

---

## Formula Rejection Policy

- Workbooks are inspected with `openpyxl.load_workbook(..., read_only=True, data_only=False)` and `defusedxml` XML protections.
- Formulas are **never** evaluated, and cached formula results are **never** trusted as imported values.
- Any formula cell (`data_type == "f"`, `ArrayFormula`, or cell values beginning with `=`) in the selected worksheet header or data region causes the upload/inspection to be rejected with `422 Unprocessable Content`.

---

## Development-Only Organization Context & Auth Limitations

- Stage 1 uses the `X-Organization-ID: <uuid>` header validated against active rows in `organizations`.
- **`X-Organization-ID` is NOT authentication or production authorization.**
- All staged files and metadata are isolated per `organization_id` (`404` on cross-organization access without leaking existence), and these unauthenticated endpoints must not be exposed publicly until JWT/Entra authentication and RBAC are implemented.
