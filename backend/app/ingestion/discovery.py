from collections import Counter
import re

from app.schemas.imports import DiscoveredColumnRead

_WHITESPACE_CTRL_RE = re.compile(r"[\t\r\n]+")
_NON_WHITESPACE_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_HEADER_NORMALIZE_RE = re.compile(r"[^a-z0-9]+")

# Static synonym mapping from common spreadsheet headers to canonical PatchOps fields.
CANONICAL_HEADER_SYNONYMS: dict[str, str] = {
    "device name": "device_name",
    "computername": "device_name",
    "computer name": "device_name",
    "hostname": "device_name",
    "host name": "device_name",
    "endpoint name": "device_name",
    "entra id": "azure_ad_device_id",
    "entra device id": "azure_ad_device_id",
    "azureaddeviceid": "azure_ad_device_id",
    "azure ad device id": "azure_ad_device_id",
    "aad device id": "azure_ad_device_id",
    "intune device id": "source_record_id",
    "managed device id": "source_record_id",
    "source record id": "source_record_id",
    "serial number": "serial_number",
    "serial": "serial_number",
    "serialnumber": "serial_number",
    "manufacturer": "manufacturer",
    "vendor": "manufacturer",
    "make": "manufacturer",
    "model": "model",
    "device model": "model",
    "os name": "os_name",
    "operating system": "os_name",
    "os version": "os_version",
    "operating system version": "os_version",
    "os build": "os_build",
    "build number": "os_build",
    "os architecture": "os_architecture",
    "architecture": "os_architecture",
    "management state": "management_state",
    "compliance state": "compliance_state",
    "ownership type": "ownership_type",
    "owner type": "ownership_type",
    "update ring": "update_ring",
    "patch ring": "update_ring",
    "kb": "kb_number",
    "kb number": "kb_number",
    "kb article": "kb_number",
    "article id": "kb_number",
    "kb id": "kb_number",
    "update title": "patch_title",
    "patch title": "patch_title",
    "update name": "patch_title",
    "patch status": "status",
    "install status": "status",
    "update status": "status",
    "error code": "error_code",
    "hresult": "error_code",
    "error message": "error_message",
}

_SENSITIVE_FIELDS = frozenset(
    {"serial_number", "azure_ad_device_id", "source_record_id"}
)
_SENSITIVE_HEADER_KEYWORDS = (
    "serial",
    "entra",
    "azuread",
    "azure ad",
    "aad",
    "token",
    "secret",
    "password",
    "key",
)


def normalize_header_key(header: str) -> str:
    """Normalize a raw column header for static synonym matching."""
    return _HEADER_NORMALIZE_RE.sub(" ", header.strip().lower()).strip()


def _is_sensitive_column(header: str, suggested_field: str | None) -> bool:
    if suggested_field in _SENSITIVE_FIELDS:
        return True
    normalized = normalize_header_key(header)
    return any(keyword in normalized for keyword in _SENSITIVE_HEADER_KEYWORDS)


def _mask_identifier(value: str) -> str:
    if len(value) <= 4:
        return "***"
    return f"***{value[-4:]}"


def sanitize_sample_value(
    raw_value: object,
    *,
    max_length: int,
    mask_sensitive: bool,
) -> str | None:
    """Sanitize control characters, truncate, and mask sensitive identifiers in sample previews."""
    if raw_value is None:
        return None
    text = _NON_WHITESPACE_CTRL_RE.sub("", str(raw_value))
    text = _WHITESPACE_CTRL_RE.sub(" ", text).strip()
    if not text:
        return None
    if mask_sensitive:
        text = _mask_identifier(text)
    if len(text) > max_length:
        if max_length <= 3:
            return text[:max_length]
        return f"{text[: max_length - 3]}..."
    return text


def build_discovered_columns(
    headers: list[str],
    raw_samples_by_col: list[list[object]],
    *,
    max_sample_length: int,
) -> tuple[list[DiscoveredColumnRead], list[str]]:
    """Suggest canonical fields without silently auto-selecting ambiguous duplicate matches."""
    raw_matches: list[str | None] = []
    for header in headers:
        normalized = normalize_header_key(header)
        raw_matches.append(CANONICAL_HEADER_SYNONYMS.get(normalized))

    counts = Counter(match for match in raw_matches if match is not None)
    ambiguous_fields = {field for field, count in counts.items() if count > 1}

    warnings: list[str] = []
    for field in sorted(ambiguous_fields):
        matched_headers = [
            headers[idx] for idx, match in enumerate(raw_matches) if match == field
        ]
        warnings.append(
            f"Ambiguous suggested mapping for '{field}' across columns {matched_headers}; explicit mapping is required."
        )

    columns: list[DiscoveredColumnRead] = []
    for idx, header in enumerate(headers):
        matched_field = raw_matches[idx]
        suggested = None if matched_field in ambiguous_fields else matched_field
        sensitive = _is_sensitive_column(header, matched_field)

        sanitized_samples: list[str] = []
        seen_samples: set[str] = set()
        for raw_val in raw_samples_by_col[idx]:
            cleaned = sanitize_sample_value(
                raw_val,
                max_length=max_sample_length,
                mask_sensitive=sensitive,
            )
            if cleaned is not None and cleaned not in seen_samples:
                seen_samples.add(cleaned)
                sanitized_samples.append(cleaned)

        columns.append(
            DiscoveredColumnRead(
                index=idx,
                header=header,
                suggested_field=suggested,
                sample_values=sanitized_samples,
            )
        )

    return columns, warnings
