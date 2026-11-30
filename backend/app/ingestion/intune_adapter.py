from app.ingestion.base import (
    IngestionRequest,
    IngestionSourceAdapter,
    NormalizedBatchPayload,
)
from app.models.enums import SourceType


class IntuneGraphAdapter(IngestionSourceAdapter):
    """Contract boundary for future Microsoft Graph / Intune synchronization."""

    source_type = SourceType.INTUNE_GRAPH

    async def fetch_normalized_batch(
        self,
        request: IngestionRequest,
    ) -> NormalizedBatchPayload:
        """Defer Microsoft Graph / Intune sync implementation to the integration task."""
        raise NotImplementedError(
            "Microsoft Graph / Intune ingestion is intentionally not implemented in the fleet data foundation."
        )
