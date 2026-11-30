from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import StrEnum
import uuid

from app.models.enums import SourceType
from app.schemas.ingestion import (
    NormalizedDevicePatchStatusRecord,
    NormalizedDeviceRecord,
    NormalizedPatchRecord,
)


class ConflictResolutionPolicy(StrEnum):
    """Policy governing cross-source correlation and conflicts during ingestion."""

    PRESERVE_AUTHORITATIVE_AND_FLAG_AMBIGUOUS = (
        "preserve_authoritative_and_flag_ambiguous"
    )
    RECORD_CONFLICT_WITHOUT_MERGE = "record_conflict_without_merge"


@dataclass(frozen=True, slots=True)
class IngestionRequest:
    """Explicit stateless input passed to source adapters without mutable instance state."""

    organization_id: uuid.UUID
    source_label: str | None = None
    payload_bytes: bytes | None = None
    source_checksum: str | None = None


@dataclass(slots=True)
class NormalizedBatchPayload:
    """Normalized records produced by a source adapter for a single organization."""

    organization_id: uuid.UUID
    source_type: SourceType
    source_label: str | None = None
    source_checksum: str | None = None
    devices: list[NormalizedDeviceRecord] = field(default_factory=list)
    patches: list[NormalizedPatchRecord] = field(default_factory=list)
    device_patch_statuses: list[NormalizedDevicePatchStatusRecord] = field(
        default_factory=list
    )


class IngestionSourceAdapter(ABC):
    """Stateless boundary contract implemented by all fleet data source adapters."""

    source_type: SourceType
    conflict_policy: ConflictResolutionPolicy = (
        ConflictResolutionPolicy.PRESERVE_AUTHORITATIVE_AND_FLAG_AMBIGUOUS
    )

    @abstractmethod
    async def fetch_normalized_batch(
        self,
        request: IngestionRequest,
    ) -> NormalizedBatchPayload:
        """Read records from the explicit request/source and return normalized fleet payloads."""
