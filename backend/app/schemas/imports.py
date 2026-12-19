from typing import Literal
import uuid

from pydantic import BaseModel

from app.models.enums import SourceType
from app.schemas.fleet import UtcDatetime


class DiscoveredColumnRead(BaseModel):
    """Discovered column header, optional suggested canonical field, and sanitized samples."""

    index: int
    header: str
    suggested_field: str | None = None
    sample_values: list[str]


class ImportUploadResponse(BaseModel):
    """Response returned after secure upload and initial inspection."""

    import_id: uuid.UUID
    organization_id: uuid.UUID
    source_type: SourceType
    status: Literal["staged", "awaiting_worksheet_selection"]
    source_label: str
    file_size_bytes: int
    source_checksum: str
    available_worksheets: list[str]
    selected_worksheet: str | None
    worksheet_selection_required: bool
    total_rows: int | None
    columns: list[DiscoveredColumnRead]
    warnings: list[str]
    expires_at: UtcDatetime


class ImportColumnsResponse(BaseModel):
    """Response returned when inspecting discovered columns for a staged import."""

    import_id: uuid.UUID
    organization_id: uuid.UUID
    source_type: SourceType
    source_label: str
    source_checksum: str
    available_worksheets: list[str]
    selected_worksheet: str | None
    total_rows: int
    columns: list[DiscoveredColumnRead]
    warnings: list[str]
    expires_at: UtcDatetime
