from datetime import datetime, timezone
from typing import Annotated
import uuid

from pydantic import BaseModel, BeforeValidator, ConfigDict, PlainSerializer

from app.models.enums import (
    BatchStatus,
    CorrelationConfidence,
    DeviceComplianceState,
    DeviceManagementState,
    DeviceOwnershipType,
    IdentityReviewStatus,
    PatchClassification,
    PatchInstallStatus,
    PatchSeverity,
    SourceType,
)


def _normalize_utc_datetime(value: datetime) -> datetime:
    """Normalize naive datetimes (such as SQLite read-backs) to UTC without altering instant."""
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _serialize_iso_utc(value: datetime) -> str:
    return _normalize_utc_datetime(value).strftime("%Y-%m-%dT%H:%M:%SZ")


UtcDatetime = Annotated[
    datetime,
    BeforeValidator(_normalize_utc_datetime),
    PlainSerializer(_serialize_iso_utc, return_type=str),
]


class OrganizationRead(BaseModel):
    """Normalized organization summary response."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    slug: str
    name: str
    entra_tenant_id: str | None
    is_active: bool
    created_at: UtcDatetime
    updated_at: UtcDatetime


class IngestionBatchRead(BaseModel):
    """Normalized ingestion batch provenance and count summary."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    organization_id: uuid.UUID
    source_type: SourceType
    status: BatchStatus
    source_label: str | None
    source_checksum: str | None
    started_at: UtcDatetime
    completed_at: UtcDatetime | None
    records_read: int
    records_created: int
    records_updated: int
    records_skipped: int
    records_conflicted: int
    error_summary: str | None


class DeviceSourceRecordRead(BaseModel):
    """Normalized source-specific device provenance summary."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    organization_id: uuid.UUID
    device_id: uuid.UUID
    ingestion_batch_id: uuid.UUID
    source_type: SourceType
    source_record_id: str | None
    first_ingested_at: UtcDatetime
    last_ingested_at: UtcDatetime
    source_updated_at: UtcDatetime | None
    source_device_name: str
    source_azure_ad_device_id: str | None
    source_serial_number: str | None
    correlation_confidence: CorrelationConfidence
    correlation_note: str | None


class DeviceRead(BaseModel):
    """Normalized canonical managed Windows endpoint output schema."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    organization_id: uuid.UUID
    first_ingestion_batch_id: uuid.UUID
    last_ingestion_batch_id: uuid.UUID
    primary_source_type: SourceType
    identity_status: IdentityReviewStatus
    first_ingested_at: UtcDatetime
    last_ingested_at: UtcDatetime
    device_name: str
    azure_ad_device_id: str | None
    serial_number: str | None
    manufacturer: str | None
    model: str | None
    os_name: str | None
    os_version: str | None
    os_build: str | None
    os_architecture: str | None
    management_state: DeviceManagementState
    compliance_state: DeviceComplianceState
    ownership_type: DeviceOwnershipType
    update_ring: str | None
    enrolled_at: UtcDatetime | None
    last_check_in_at: UtcDatetime | None
    created_at: UtcDatetime
    updated_at: UtcDatetime


class PatchUpdateSourceRecordRead(BaseModel):
    """Normalized source-specific patch provenance summary."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    organization_id: uuid.UUID
    patch_update_id: uuid.UUID
    ingestion_batch_id: uuid.UUID
    source_type: SourceType
    source_record_id: str | None
    first_ingested_at: UtcDatetime
    last_ingested_at: UtcDatetime
    source_updated_at: UtcDatetime | None
    source_kb_number: str | None
    source_title: str


class PatchUpdateRead(BaseModel):
    """Normalized canonical Windows patch/update catalog output schema."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    organization_id: uuid.UUID
    first_ingestion_batch_id: uuid.UUID
    last_ingestion_batch_id: uuid.UUID
    primary_source_type: SourceType
    identity_status: IdentityReviewStatus
    first_ingested_at: UtcDatetime
    last_ingested_at: UtcDatetime
    canonical_update_key: str
    kb_number: str | None
    title: str
    classification: PatchClassification
    severity: PatchSeverity
    target_os_build: str | None
    requires_reboot: bool | None
    released_at: UtcDatetime | None


class DevicePatchStatusRead(BaseModel):
    """Normalized device-to-patch installation status output schema."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    organization_id: uuid.UUID
    device_id: uuid.UUID
    patch_update_id: uuid.UUID
    ingestion_batch_id: uuid.UUID
    source_type: SourceType
    source_record_id: str | None
    first_ingested_at: UtcDatetime
    last_ingested_at: UtcDatetime
    source_updated_at: UtcDatetime | None
    status: PatchInstallStatus
    error_code: str | None
    error_message: str | None
    detected_at: UtcDatetime | None
    installed_at: UtcDatetime | None
