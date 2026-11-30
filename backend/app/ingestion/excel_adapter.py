from app.ingestion.base import (
    IngestionRequest,
    IngestionSourceAdapter,
    NormalizedBatchPayload,
)
from app.models.enums import SourceType


class ExcelImportAdapter(IngestionSourceAdapter):
    """Contract boundary for future Excel (.xlsx) fleet and patch imports."""

    source_type = SourceType.EXCEL_IMPORT

    async def fetch_normalized_batch(
        self,
        request: IngestionRequest,
    ) -> NormalizedBatchPayload:
        """Defer Excel ingestion implementation to the import pipeline task."""
        raise NotImplementedError(
            "Excel ingestion is intentionally not implemented in the fleet data foundation."
        )
