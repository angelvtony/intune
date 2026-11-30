# PatchOps Fleet Data Foundation Architecture

## Purpose

PatchOps aggregates Windows endpoint inventory and update telemetry into a canonical relational schema regardless of ingestion origin. Both Microsoft Intune (via Microsoft Graph) and manual CSV/Excel imports feed the same canonical entities while preserving immutable per-source provenance in dedicated source-record tables.

---

## Entity Relationship Model

```mermaid
erDiagram
    ORGANIZATIONS ||--o{ INGESTION_BATCHES : owns
    ORGANIZATIONS ||--o{ DEVICES : owns
    ORGANIZATIONS ||--o{ DEVICE_SOURCE_RECORDS : owns
    ORGANIZATIONS ||--o{ PATCH_UPDATES : owns
    ORGANIZATIONS ||--o{ PATCH_UPDATE_SOURCE_RECORDS : owns
    ORGANIZATIONS ||--o{ DEVICE_PATCH_STATUSES : owns

    INGESTION_BATCHES ||--o{ DEVICES : first_or_last_seen
    INGESTION_BATCHES ||--o{ DEVICE_SOURCE_RECORDS : ingests
    INGESTION_BATCHES ||--o{ PATCH_UPDATES : first_or_last_seen
    INGESTION_BATCHES ||--o{ PATCH_UPDATE_SOURCE_RECORDS : ingests
    INGESTION_BATCHES ||--o{ DEVICE_PATCH_STATUSES : ingests

    DEVICES ||--o{ DEVICE_SOURCE_RECORDS : provenance
    DEVICES ||--o{ DEVICE_PATCH_STATUSES : has
    PATCH_UPDATES ||--o{ PATCH_UPDATE_SOURCE_RECORDS : provenance
    PATCH_UPDATES ||--o{ DEVICE_PATCH_STATUSES : applies_to
```

### Entities

1. **`organizations`** — Multi-organization ownership boundary (`slug`, `name`, optional `entra_tenant_id`, `is_active`).
2. **`ingestion_batches`** — Tracks every Intune sync or CSV/Excel import batch (`source_type`, `status`, `source_label`, `source_checksum`, timestamps, non-negative record counters enforced by `CHECK` constraints, and sanitized `error_summary`).
3. **`devices`** — One canonical PatchOps logical endpoint per Windows device within an organization. Distinguishes `first_ingestion_batch_id`/`first_ingested_at` from `last_ingestion_batch_id`/`last_ingested_at`, tracks `primary_source_type` and `identity_status` (`verified`, `needs_review`, `ambiguous`), and stores normalized OS and management attributes.
4. **`device_source_records`** — Source-specific representations (`intune_graph`, `csv_import`, `excel_import`) linked to a canonical `Device`. Preserves `source_record_id`, `source_device_name`, `source_azure_ad_device_id`, `source_serial_number`, `correlation_confidence`, `correlation_note`, `first_ingested_at`, `last_ingested_at`, and `source_updated_at`.
5. **`patch_updates`** — One canonical organization-scoped update identity keyed by `(organization_id, canonical_update_key)` and `(organization_id, kb_number)` (when a normalized KB exists).
6. **`patch_update_source_records`** — Source-specific patch provenance linked to a canonical `PatchUpdate`, allowing Intune, CSV, and Excel imports of the same KB or update to converge onto one `PatchUpdate` without losing source metadata.
7. **`device_patch_statuses`** — Canonical installation state (`installed`, `pending`, `downloading`, `failed`, `not_applicable`, `unknown`) linking a canonical `Device` and canonical `PatchUpdate` within the same organization.

---

## Canonical Identity and Conservative Correlation

### Devices (`Device` + `DeviceSourceRecord`)
- **Non-unique hostnames and serial numbers:** `devices.device_name` and `devices.serial_number` are indexed non-uniquely. Placeholder serials (e.g., `"Default string"`, `"To be filled by O.E.M."`, `"N/A"`) are stripped to `NULL` during input normalization.
- **Unique tenant Entra ID:** `(organization_id, azure_ad_device_id)` is unique when non-null (`NULL`s remain distinct in SQLite and PostgreSQL).
- **Per-source uniqueness:** `device_source_records` enforces `UNIQUE (organization_id, source_type, source_record_id)`. Keyed source records match deterministically within their source; multiple unkeyed CSV/Excel rows (`source_record_id IS NULL`) remain permitted.
- **Conservative cross-source correlation:**
  - Strong tenant-scoped identifiers (verified Intune `source_record_id` or `azure_ad_device_id`) support linking a new source record to an existing canonical `Device`.
  - Hostname-only or unverified serial matches are **never** automatically merged; ambiguous candidates remain separate canonical `Device` rows marked `identity_status = needs_review` / `ambiguous` with `CorrelationConfidence.AMBIGUOUS` on `DeviceSourceRecord`.
  - Authoritative source records (`intune_graph`) and tabular imports (`csv_import`, `excel_import`) coexist as separate `DeviceSourceRecord` rows under the canonical `Device`, preventing later imports from destroying prior source provenance.

### Patch Updates (`PatchUpdate` + `PatchUpdateSourceRecord`)
- **KB normalization:** Valid KB values match `^KB\d{4,9}$` case-insensitively and normalize to uppercase `KB...`.
- **Canonical update key (`canonical_update_key`):**
  - **Verified KB identifier:** `"kb:KB5044285"` (`identity_status = verified`) — Intune, CSV, and Excel records sharing a valid KB converge to one canonical `PatchUpdate` while keeping separate `PatchUpdateSourceRecord` rows.
  - **Reliable external source identifier (no KB):** `"ext:{source_type}:{source_record_id}"` (`identity_status = verified`) — keyed non-KB updates (such as Microsoft Graph update catalog IDs or vendor driver IDs) are deterministically scoped to their source.
  - **Provisional identity (no KB and no reliable source ID):** `"provisional:{source_type}:{uuid}"` (`identity_status = needs_review`) — updates lacking both a KB number and a reliable source identifier receive a unique provisional identity that **never** merges records across or within sources based on title similarity or title hashing. Original `title` and `PatchUpdateSourceRecord` provenance are preserved verbatim.
- **Future reconciliation of provisional patch records:**
  - When an operator manually confirms—or an authoritative Intune/Microsoft Catalog sync later verifies—that a provisional `PatchUpdate` represents an existing canonical `PatchUpdate` (or receives a verified KB number):
    1. Reassign `PatchUpdateSourceRecord.patch_update_id` from the provisional `PatchUpdate` to the target canonical `PatchUpdate`, retaining original `source_title`, `source_type`, `ingestion_batch_id`, and ingestion timestamps.
    2. Re-point or safely merge `DevicePatchStatus` rows to the canonical `PatchUpdate` while enforcing `(organization_id, device_id, patch_update_id)` uniqueness.
    3. If a provisional `PatchUpdate` itself gains a verified KB number with no conflicting canonical entry, promote its `canonical_update_key` to `"kb:{KB_NUMBER}"` and `identity_status` to `verified`.
    4. Record the reconciliation action in the audit trail (once audit logging is implemented).

---

## Database-Level Organization Isolation

All child relationships use composite unique keys (`(id, organization_id)` on `ingestion_batches`, `devices`, and `patch_updates`) paired with composite foreign keys on child tables:
- `devices` → `(first_ingestion_batch_id, organization_id)` and `(last_ingestion_batch_id, organization_id)`
- `device_source_records` → `(device_id, organization_id)` and `(ingestion_batch_id, organization_id)`
- `patch_updates` → `(first_ingestion_batch_id, organization_id)` and `(last_ingestion_batch_id, organization_id)`
- `patch_update_source_records` → `(patch_update_id, organization_id)` and `(ingestion_batch_id, organization_id)`
- `device_patch_statuses` → `(device_id, organization_id)`, `(patch_update_id, organization_id)`, and `(ingestion_batch_id, organization_id)`

This prevents cross-organization links at the database constraint layer in both SQLite (`PRAGMA foreign_keys=ON`) and PostgreSQL.

---

## Input Hardening, Timestamps, and Adapter Contracts

- **Stateless adapters (`backend/app/ingestion/`):** `IngestionSourceAdapter.fetch_normalized_batch(request: IngestionRequest)` passes payload bytes, labels, and checksums explicitly via `IngestionRequest`, avoiding mutable adapter state.
- **Untrusted tabular inputs (`backend/app/schemas/ingestion.py`):** Strings reject ASCII control characters, trim whitespace, reject whitespace-only required values, discard OEM placeholder serials, and normalize KB identifiers. Legitimate strings are preserved untouched in the database; `neutralize_spreadsheet_cell()` provides explicit export-time formula neutralization (`=`, `+`, `-`, `@`, `\t`, `\r`).
- **UTC ISO 8601 serialization (`backend/app/schemas/fleet.py`):** `UtcDatetime` normalizes naive SQLite `datetime` read-backs to UTC and serializes timestamps as `YYYY-MM-DDTHH:mm:ssZ`.

---

## Deliberately Deferred Scope

- Live Microsoft Graph / Entra ID OAuth authentication and sync engine.
- CSV/Excel upload endpoints and frontend upload UI.
- Runtime reconciliation / identity-merging workflow and UI.
- ML feature engineering, predictions, SHAP explainability, and controlled remediation.
