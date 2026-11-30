"""Fleet ingestion source adapter contracts."""

from app.ingestion.base import (
    ConflictResolutionPolicy,
    IngestionRequest,
    IngestionSourceAdapter,
    NormalizedBatchPayload,
)
from app.ingestion.csv_adapter import CsvImportAdapter
from app.ingestion.excel_adapter import ExcelImportAdapter
from app.ingestion.intune_adapter import IntuneGraphAdapter

__all__ = [
    "ConflictResolutionPolicy",
    "CsvImportAdapter",
    "ExcelImportAdapter",
    "IngestionRequest",
    "IngestionSourceAdapter",
    "IntuneGraphAdapter",
    "NormalizedBatchPayload",
]
