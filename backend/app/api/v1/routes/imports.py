import uuid

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.dependencies import get_dev_organization_id
from app.core.config import Settings, get_settings
from app.db.session import get_db_session
from app.schemas.imports import ImportColumnsResponse, ImportUploadResponse
from app.services.import_staging_service import (
    get_staged_import_columns,
    upload_and_stage_import,
)

router = APIRouter(prefix="/imports", tags=["imports"])


@router.post(
    "/upload",
    response_model=ImportUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload and validate a CSV or XLSX file for staging",
)
async def upload_import_file(
    file: UploadFile = File(...),
    worksheet_name: str | None = Form(default=None),
    organization_id: uuid.UUID = Depends(get_dev_organization_id),
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> ImportUploadResponse:
    """Quarantine an uploaded CSV/XLSX file, validate security/syntax, and discover columns."""
    try:
        return await upload_and_stage_import(
            session=session,
            settings=settings,
            organization_id=organization_id,
            upload_file=file,
            worksheet_name=worksheet_name,
        )
    finally:
        await file.close()


@router.get(
    "/{import_id}/columns",
    response_model=ImportColumnsResponse,
    status_code=status.HTTP_200_OK,
    summary="Inspect discovered columns and sanitized samples for a staged import",
)
async def get_import_columns(
    import_id: uuid.UUID,
    worksheet_name: str | None = Query(default=None),
    organization_id: uuid.UUID = Depends(get_dev_organization_id),
    session: AsyncSession = Depends(get_db_session),
    settings: Settings = Depends(get_settings),
) -> ImportColumnsResponse:
    """Return discovered headers, suggested mappings, and sanitized sample values."""
    return await get_staged_import_columns(
        session=session,
        settings=settings,
        organization_id=organization_id,
        import_id=import_id,
        worksheet_name=worksheet_name,
    )
