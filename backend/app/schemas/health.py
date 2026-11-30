from typing import Literal

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Health check response schema."""

    status: Literal["ok", "degraded"]
    service: str
    version: str
    database: Literal["connected", "error"]
    timestamp: str
