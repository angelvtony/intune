from app.ingestion.base import (
    IngestionRequest,
    IngestionSourceAdapter,
    NormalizedBatchPayload,
)
from app.models.enums import SourceType


class CsvImportAdapter(IngestionSourceAdapter):
    """Contract boundary for future CSV fleet and patch telemetry imports."""

    source_type = SourceType.CSV_IMPORT

    async def fetch_normalized_batch(
        self,
        request: IngestionRequest,
    ) -> NormalizedBatchPayload:
        """Defer CSV ingestion implementation to the import pipeline task."""
        raise NotImplementedError(
            "CSV ingestion is intentionally not implemented in the fleet data foundation."
        )
