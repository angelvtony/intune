from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.db.session import check_database_connection
from app.schemas.health import HealthResponse


async def get_health_status(
    session: AsyncSession,
    settings: Settings,
) -> HealthResponse:
    """Evaluate service and database readiness for the health endpoint."""
    db_connected = await check_database_connection(session)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return HealthResponse(
        status="ok" if db_connected else "degraded",
        service="patchops-api",
        version=settings.app_version,
        database="connected" if db_connected else "error",
        timestamp=timestamp,
    )
