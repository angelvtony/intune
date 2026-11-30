from datetime import datetime
import re
from typing import Annotated
import uuid

from pydantic import AfterValidator, BaseModel, BeforeValidator, Field

from app.models.enums import (
    DeviceComplianceState,
    DeviceManagementState,
    DeviceOwnershipType,
    IdentityReviewStatus,
    PatchClassification,
    PatchInstallStatus,
    PatchSeverity,
    SourceType,
)

_CONTROL_CHAR_RE = re.compile(r"[\x00-\x1f\x7f]")
_KB_PATTERN = re.compile(r"^KB\d{4,9}$", re.IGNORECASE)
_SPREADSHEET_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")

_PLACEHOLDER_SERIALS = frozenset(
    {
        "default string",
        "to be filled by o.e.m.",
        "to be filled by oem",
        "system serial number",
        "not applicable",
        "n/a",
        "na",
        "none",
        "null",
        "unknown",
        "0",
        "00000000",
        "0000000000",
        "123456789",
    }
)


def _clean_required_text(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError("Value must be a string.")
    if _CONTROL_CHAR_RE.search(value):
        raise ValueError("Control characters are not permitted.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("Value must not be empty or whitespace-only.")
    return cleaned


def _clean_optional_text(value: object) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError("Value must be a string.")
    if _CONTROL_CHAR_RE.search(value):
        raise ValueError("Control characters are not permitted.")
    cleaned = value.strip()
    return cleaned or None


def _normalize_serial(value: str | None) -> str | None:
    if value is None:
        return None
    if value.lower() in _PLACEHOLDER_SERIALS:
        return None
    return value


def _normalize_kb(value: str | None) -> str | None:
    if value is None:
        return None
    if not _KB_PATTERN.match(value):
        raise ValueError(
            "KB number must match 'KB' followed by 4 to 9 digits (e.g., KB5044285)."
        )
    return value.upper()


CleanRequiredStr = Annotated[str, BeforeValidator(_clean_required_text)]
CleanOptionalStr = Annotated[str | None, BeforeValidator(_clean_optional_text)]
NormalizedSerialStr = Annotated[
    CleanOptionalStr, AfterValidator(_normalize_serial)
]
NormalizedKbStr = Annotated[CleanOptionalStr, AfterValidator(_normalize_kb)]


def derive_canonical_update_key(
    kb_number: str | None,
    source_type: SourceType,
    source_record_id: str | None,
    provisional_id: uuid.UUID | None = None,
) -> str:
    """Build canonical patch identity from verified KB, external source ID, or a unique provisional key."""
    normalized_kb = _normalize_kb(_clean_optional_text(kb_number))
    if normalized_kb:
        return f"kb:{normalized_kb}"

    cleaned_record_id = _clean_optional_text(source_record_id)
    if cleaned_record_id:
        return f"ext:{source_type.value}:{cleaned_record_id}"

    token = provisional_id or uuid.uuid4()
    return f"provisional:{source_type.value}:{token}"


def derive_patch_identity_status(
    kb_number: str | None,
    source_record_id: str | None,
) -> IdentityReviewStatus:
    """Return VERIFIED for keyed/KB updates and NEEDS_REVIEW for provisional updates."""
    if _normalize_kb(_clean_optional_text(kb_number)) or _clean_optional_text(
        source_record_id
    ):
        return IdentityReviewStatus.VERIFIED
    return IdentityReviewStatus.NEEDS_REVIEW


def neutralize_spreadsheet_cell(value: str) -> str:
    """Prefix export cells starting with spreadsheet formula triggers without mutating DB values."""
    if value.startswith(_SPREADSHEET_FORMULA_PREFIXES):
        return f"'{value}"
    return value


class IntuneDeviceRecordInput(BaseModel):
    """Source-specific input contract for a Microsoft Intune / Graph managedDevice payload."""

    id: CleanRequiredStr = Field(min_length=1, max_length=128)
    device_name: CleanRequiredStr = Field(min_length=1, max_length=255)
    azure_ad_device_id: CleanOptionalStr = Field(default=None, max_length=64)
    serial_number: NormalizedSerialStr = Field(default=None, max_length=128)
    manufacturer: CleanOptionalStr = Field(default=None, max_length=128)
    model: CleanOptionalStr = Field(default=None, max_length=128)
    operating_system: CleanOptionalStr = Field(default=None, max_length=128)
    os_version: CleanOptionalStr = Field(default=None, max_length=64)
    management_state: CleanOptionalStr = Field(default=None, max_length=64)
    compliance_state: CleanOptionalStr = Field(default=None, max_length=64)
    owner_type: CleanOptionalStr = Field(default=None, max_length=64)
    enrolled_date_time: datetime | None = None
    last_sync_date_time: datetime | None = None


class TabularDeviceRowInput(BaseModel):
    """Source-specific input contract for CSV or Excel imported device rows."""

    source_record_id: CleanOptionalStr = Field(default=None, max_length=128)
    device_name: CleanRequiredStr = Field(min_length=1, max_length=255)
    azure_ad_device_id: CleanOptionalStr = Field(default=None, max_length=64)
    serial_number: NormalizedSerialStr = Field(default=None, max_length=128)
    manufacturer: CleanOptionalStr = Field(default=None, max_length=128)
    model: CleanOptionalStr = Field(default=None, max_length=128)
    os_name: CleanOptionalStr = Field(default=None, max_length=128)
    os_version: CleanOptionalStr = Field(default=None, max_length=64)
    os_build: CleanOptionalStr = Field(default=None, max_length=64)
    os_architecture: CleanOptionalStr = Field(default=None, max_length=32)
    management_state: CleanOptionalStr = Field(default=None, max_length=64)
    compliance_state: CleanOptionalStr = Field(default=None, max_length=64)
    ownership_type: CleanOptionalStr = Field(default=None, max_length=64)
    update_ring: CleanOptionalStr = Field(default=None, max_length=128)
    enrolled_at: datetime | None = None
    last_check_in_at: datetime | None = None
    source_updated_at: datetime | None = None


class CsvDeviceRowInput(TabularDeviceRowInput):
    """Source-specific input contract for CSV device imports."""


class ExcelDeviceRowInput(TabularDeviceRowInput):
    """Source-specific input contract for Excel device imports."""


class IntunePatchStatusInput(BaseModel):
    """Source-specific input contract for Microsoft Graph update compliance status."""

    source_record_id: CleanRequiredStr = Field(min_length=1, max_length=128)
    intune_device_id: CleanRequiredStr = Field(min_length=1, max_length=128)
    kb_number: NormalizedKbStr = Field(default=None, max_length=32)
    update_title: CleanRequiredStr = Field(min_length=1, max_length=500)
    status: CleanRequiredStr = Field(min_length=1, max_length=64)
    error_code: CleanOptionalStr = Field(default=None, max_length=64)
    error_message: CleanOptionalStr = Field(default=None, max_length=500)
    last_reported_date_time: datetime | None = None


class TabularPatchRowInput(BaseModel):
    """Source-specific input contract for CSV or Excel imported patch catalog rows."""

    source_record_id: CleanOptionalStr = Field(default=None, max_length=128)
    kb_number: NormalizedKbStr = Field(default=None, max_length=32)
    title: CleanRequiredStr = Field(min_length=1, max_length=500)
    classification: CleanOptionalStr = Field(default=None, max_length=64)
    severity: CleanOptionalStr = Field(default=None, max_length=64)
    target_os_build: CleanOptionalStr = Field(default=None, max_length=64)
    requires_reboot: bool | None = None
    released_at: datetime | None = None
    source_updated_at: datetime | None = None


class CsvPatchRowInput(TabularPatchRowInput):
    """Source-specific input contract for CSV patch catalog imports."""


class ExcelPatchRowInput(TabularPatchRowInput):
    """Source-specific input contract for Excel patch catalog imports."""


class TabularDevicePatchStatusRowInput(BaseModel):
    """Source-specific input contract for CSV or Excel device-patch status rows."""

    source_record_id: CleanOptionalStr = Field(default=None, max_length=128)
    device_source_record_id: CleanOptionalStr = Field(default=None, max_length=128)
    device_name: CleanRequiredStr = Field(min_length=1, max_length=255)
    kb_number: NormalizedKbStr = Field(default=None, max_length=32)
    patch_title: CleanRequiredStr = Field(min_length=1, max_length=500)
    status: CleanRequiredStr = Field(min_length=1, max_length=64)
    error_code: CleanOptionalStr = Field(default=None, max_length=64)
    error_message: CleanOptionalStr = Field(default=None, max_length=500)
    detected_at: datetime | None = None
    installed_at: datetime | None = None
    source_updated_at: datetime | None = None


class CsvDevicePatchStatusRowInput(TabularDevicePatchStatusRowInput):
    """Source-specific input contract for CSV device-patch status imports."""


class ExcelDevicePatchStatusRowInput(TabularDevicePatchStatusRowInput):
    """Source-specific input contract for Excel device-patch status imports."""


class NormalizedDeviceRecord(BaseModel):
    """Canonical normalized device representation produced by all source adapters."""

    source_type: SourceType
    source_record_id: CleanOptionalStr = Field(default=None, max_length=128)
    source_updated_at: datetime | None = None
    device_name: CleanRequiredStr = Field(min_length=1, max_length=255)
    azure_ad_device_id: CleanOptionalStr = Field(default=None, max_length=64)
    serial_number: NormalizedSerialStr = Field(default=None, max_length=128)
    manufacturer: CleanOptionalStr = Field(default=None, max_length=128)
    model: CleanOptionalStr = Field(default=None, max_length=128)
    os_name: CleanOptionalStr = Field(default=None, max_length=128)
    os_version: CleanOptionalStr = Field(default=None, max_length=64)
    os_build: CleanOptionalStr = Field(default=None, max_length=64)
    os_architecture: CleanOptionalStr = Field(default=None, max_length=32)
    management_state: DeviceManagementState = DeviceManagementState.UNKNOWN
    compliance_state: DeviceComplianceState = DeviceComplianceState.UNKNOWN
    ownership_type: DeviceOwnershipType = DeviceOwnershipType.UNKNOWN
    update_ring: CleanOptionalStr = Field(default=None, max_length=128)
    enrolled_at: datetime | None = None
    last_check_in_at: datetime | None = None


class NormalizedPatchRecord(BaseModel):
    """Canonical normalized patch/update representation produced by all source adapters."""

    source_type: SourceType
    source_record_id: CleanOptionalStr = Field(default=None, max_length=128)
    source_updated_at: datetime | None = None
    kb_number: NormalizedKbStr = Field(default=None, max_length=32)
    title: CleanRequiredStr = Field(min_length=1, max_length=500)
    classification: PatchClassification = PatchClassification.OTHER
    severity: PatchSeverity = PatchSeverity.UNSPECIFIED
    target_os_build: CleanOptionalStr = Field(default=None, max_length=64)
    requires_reboot: bool | None = None
    released_at: datetime | None = None


class NormalizedDevicePatchStatusRecord(BaseModel):
    """Canonical normalized device-to-patch status produced by all source adapters."""

    source_type: SourceType
    source_record_id: CleanOptionalStr = Field(default=None, max_length=128)
    source_updated_at: datetime | None = None
    device_source_record_id: CleanOptionalStr = Field(default=None, max_length=128)
    device_name: CleanRequiredStr = Field(min_length=1, max_length=255)
    kb_number: NormalizedKbStr = Field(default=None, max_length=32)
    patch_title: CleanRequiredStr = Field(min_length=1, max_length=500)
    status: PatchInstallStatus = PatchInstallStatus.UNKNOWN
    error_code: CleanOptionalStr = Field(default=None, max_length=64)
    error_message: CleanOptionalStr = Field(default=None, max_length=500)
    detected_at: datetime | None = None
    installed_at: datetime | None = None
