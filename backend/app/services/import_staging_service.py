import logging
import threading
import uuid

import anyio
from fastapi import UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.ingestion.csv_parser import parse_and_discover_csv
from app.ingestion.exceptions import ImportNotFoundError, ImportStagingError
from app.ingestion.staging import (
    load_staged_import,
    release_import_lease,
    save_staged_metadata,
    stream_upload_to_quarantine,
)
from app.ingestion.xlsx_parser import parse_and_discover_xlsx
from app.models.enums import SourceType
from app.models.organization import Organization
from app.schemas.imports import ImportColumnsResponse, ImportUploadResponse

logger = logging.getLogger("patchops.imports.staging")

_LIMITER_LOCK = threading.Lock()
_WORKER_LIMITER: anyio.CapacityLimiter | None = None
_WORKER_LIMITER_SIZE: int | None = None


def _get_worker_limiter(settings: Settings) -> anyio.CapacityLimiter:
    """Return a bounded CapacityLimiter for offloading blocking import I/O and parsing."""
    global _WORKER_LIMITER, _WORKER_LIMITER_SIZE
    with _LIMITER_LOCK:
        if (
            _WORKER_LIMITER is None
            or _WORKER_LIMITER_SIZE != settings.import_worker_concurrency
        ):
            _WORKER_LIMITER = anyio.CapacityLimiter(settings.import_worker_concurrency)
            _WORKER_LIMITER_SIZE = settings.import_worker_concurrency
        return _WORKER_LIMITER


async def _require_active_organization(
    session: AsyncSession,
    organization_id: uuid.UUID,
) -> Organization:
    """Validate that the target organization exists and is active."""
    result = await session.execute(
        select(Organization).where(Organization.id == organization_id)
    )
    organization = result.scalar_one_or_none()
    if organization is None:
        raise ImportNotFoundError("Organization was not found.")
    if not organization.is_active:
        raise ImportStagingError(
            "Organization is inactive.",
            status_code=status.HTTP_403_FORBIDDEN,
        )
    return organization


async def upload_and_stage_import(
    *,
    session: AsyncSession,
    settings: Settings,
    organization_id: uuid.UUID,
    upload_file: UploadFile,
    worksheet_name: str | None = None,
) -> ImportUploadResponse:
    """Validate org, quarantine upload, run parser security checks, and discover columns."""
    await _require_active_organization(session, organization_id)
    limiter = _get_worker_limiter(settings)

    quarantined = await stream_upload_to_quarantine(
        upload_file=upload_file,
        organization_id=organization_id,
        settings=settings,
        limiter=limiter,
    )
    try:
        if quarantined.source_type == SourceType.CSV_IMPORT:
            csv_result = await anyio.to_thread.run_sync(
                lambda: parse_and_discover_csv(
                    quarantined.file_path,
                    max_rows=settings.import_max_rows,
                    max_columns=settings.import_max_columns,
                    max_cell_length=settings.import_max_cell_length,
                    max_samples_per_column=settings.import_max_samples_per_column,
                    max_sample_length=settings.import_max_sample_length,
                ),
                limiter=limiter,
            )
            metadata = await anyio.to_thread.run_sync(
                save_staged_metadata,
                quarantined,
                settings,
                limiter=limiter,
            )
            logger.info(
                "import_staged",
                extra={
                    "extra_fields": {
                        "import_id": str(metadata.import_id),
                        "organization_id": str(organization_id),
                        "source_type": metadata.source_type.value,
                        "file_size_bytes": metadata.file_size_bytes,
                        "total_rows": csv_result.total_rows,
                        "column_count": len(csv_result.columns),
                    }
                },
            )
            return ImportUploadResponse(
                import_id=metadata.import_id,
                organization_id=metadata.organization_id,
                source_type=metadata.source_type,
                status="staged",
                source_label=metadata.source_label,
                file_size_bytes=metadata.file_size_bytes,
                source_checksum=metadata.source_checksum,
                available_worksheets=[],
                selected_worksheet=None,
                worksheet_selection_required=False,
                total_rows=csv_result.total_rows,
                columns=csv_result.columns,
                warnings=csv_result.warnings,
                expires_at=metadata.expires_at,
            )

        xlsx_result = await anyio.to_thread.run_sync(
            lambda: parse_and_discover_xlsx(
                quarantined.file_path,
                worksheet_name=worksheet_name,
                require_worksheet_selection=False,
                max_rows=settings.import_max_rows,
                max_columns=settings.import_max_columns,
                max_cell_length=settings.import_max_cell_length,
                max_samples_per_column=settings.import_max_samples_per_column,
                max_sample_length=settings.import_max_sample_length,
                max_zip_entries=settings.import_xlsx_max_zip_entries,
                max_uncompressed_bytes=settings.import_xlsx_max_uncompressed_bytes,
                max_compression_ratio=settings.import_xlsx_max_compression_ratio,
                ratio_threshold_bytes=settings.import_xlsx_ratio_threshold_bytes,
            ),
            limiter=limiter,
        )
        metadata = await anyio.to_thread.run_sync(
            save_staged_metadata,
            quarantined,
            settings,
            limiter=limiter,
        )
        logger.info(
            "import_staged",
            extra={
                "extra_fields": {
                    "import_id": str(metadata.import_id),
                    "organization_id": str(organization_id),
                    "source_type": metadata.source_type.value,
                    "file_size_bytes": metadata.file_size_bytes,
                    "total_rows": xlsx_result.total_rows,
                    "column_count": len(xlsx_result.columns),
                    "worksheet_selection_required": xlsx_result.worksheet_selection_required,
                }
            },
        )
        return ImportUploadResponse(
            import_id=metadata.import_id,
            organization_id=metadata.organization_id,
            source_type=metadata.source_type,
            status=(
                "awaiting_worksheet_selection"
                if xlsx_result.worksheet_selection_required
                else "staged"
            ),
            source_label=metadata.source_label,
            file_size_bytes=metadata.file_size_bytes,
            source_checksum=metadata.source_checksum,
            available_worksheets=xlsx_result.available_worksheets,
            selected_worksheet=xlsx_result.selected_worksheet,
            worksheet_selection_required=xlsx_result.worksheet_selection_required,
            total_rows=xlsx_result.total_rows,
            columns=xlsx_result.columns,
            warnings=xlsx_result.warnings,
            expires_at=metadata.expires_at,
        )
    except BaseException:
        with anyio.CancelScope(shield=True):
            await anyio.to_thread.run_sync(quarantined.cleanup, limiter=limiter)
        raise
    finally:
        release_import_lease(organization_id, quarantined.import_id)


async def get_staged_import_columns(
    *,
    session: AsyncSession,
    settings: Settings,
    organization_id: uuid.UUID,
    import_id: uuid.UUID,
    worksheet_name: str | None = None,
) -> ImportColumnsResponse:
    """Inspect discovered columns and sanitized samples for an organization-scoped staged import."""
    await _require_active_organization(session, organization_id)
    limiter = _get_worker_limiter(settings)

    metadata, data_path = await anyio.to_thread.run_sync(
        lambda: load_staged_import(
            import_id,
            organization_id,
            settings,
            acquire_lease=True,
        ),
        limiter=limiter,
    )
    try:
        if metadata.source_type == SourceType.CSV_IMPORT:
            csv_result = await anyio.to_thread.run_sync(
                lambda: parse_and_discover_csv(
                    data_path,
                    max_rows=settings.import_max_rows,
                    max_columns=settings.import_max_columns,
                    max_cell_length=settings.import_max_cell_length,
                    max_samples_per_column=settings.import_max_samples_per_column,
                    max_sample_length=settings.import_max_sample_length,
                ),
                limiter=limiter,
            )
            return ImportColumnsResponse(
                import_id=metadata.import_id,
                organization_id=metadata.organization_id,
                source_type=metadata.source_type,
                source_label=metadata.source_label,
                source_checksum=metadata.source_checksum,
                available_worksheets=[],
                selected_worksheet=None,
                total_rows=csv_result.total_rows,
                columns=csv_result.columns,
                warnings=csv_result.warnings,
                expires_at=metadata.expires_at,
            )

        xlsx_result = await anyio.to_thread.run_sync(
            lambda: parse_and_discover_xlsx(
                data_path,
                worksheet_name=worksheet_name,
                require_worksheet_selection=True,
                max_rows=settings.import_max_rows,
                max_columns=settings.import_max_columns,
                max_cell_length=settings.import_max_cell_length,
                max_samples_per_column=settings.import_max_samples_per_column,
                max_sample_length=settings.import_max_sample_length,
                max_zip_entries=settings.import_xlsx_max_zip_entries,
                max_uncompressed_bytes=settings.import_xlsx_max_uncompressed_bytes,
                max_compression_ratio=settings.import_xlsx_max_compression_ratio,
                ratio_threshold_bytes=settings.import_xlsx_ratio_threshold_bytes,
            ),
            limiter=limiter,
        )
        return ImportColumnsResponse(
            import_id=metadata.import_id,
            organization_id=metadata.organization_id,
            source_type=metadata.source_type,
            source_label=metadata.source_label,
            source_checksum=metadata.source_checksum,
            available_worksheets=xlsx_result.available_worksheets,
            selected_worksheet=xlsx_result.selected_worksheet,
            total_rows=xlsx_result.total_rows or 0,
            columns=xlsx_result.columns,
            warnings=xlsx_result.warnings,
            expires_at=metadata.expires_at,
        )
    finally:
        release_import_lease(organization_id, import_id)
