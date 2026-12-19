import uuid

from fastapi import Header

from app.ingestion.exceptions import ImportBadRequestError


def get_dev_organization_id(
    x_organization_id: str | None = Header(default=None, alias="X-Organization-ID"),
) -> uuid.UUID:
    """Development-only transitional organization context extractor.

    WARNING: X-Organization-ID is NOT authentication or production authorization.
    Must be replaced with verified token claims before any non-local deployment.
    """
    if not x_organization_id or not x_organization_id.strip():
        raise ImportBadRequestError(
            "Missing required 'X-Organization-ID' header (development-only organization context)."
        )
    try:
        return uuid.UUID(x_organization_id.strip())
    except ValueError as exc:
        raise ImportBadRequestError(
            "Invalid 'X-Organization-ID' header format; expected UUID."
        ) from exc
