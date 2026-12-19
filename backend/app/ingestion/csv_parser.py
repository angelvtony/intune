from collections.abc import Iterator
from contextlib import contextmanager
import csv
from dataclasses import dataclass, field
import io
from pathlib import Path
import threading

from app.ingestion.discovery import build_discovered_columns
from app.ingestion.exceptions import (
    ImportUnsupportedMediaError,
    ImportValidationError,
)
from app.schemas.imports import DiscoveredColumnRead

_BINARY_SIGNATURES: tuple[bytes, ...] = (
    b"PK\x03\x04",
    b"PK\x05\x06",
    b"\xD0\xCF\x11\xE0",  # OLE2 (.xls / .doc)
    b"%PDF-",
    b"\x7fELF",
    b"MZ",
    b"\x89PNG\r\n\x1a\n",
    b"\xff\xd8\xff",
)

# Guard process-global csv.field_size_limit updates across concurrent worker threads.
# Limitation: Python's stdlib _csv C module stores a single process-wide limit, so while
# concurrent parses run in parallel, the active C buffer ceiling reflects the largest
# active request limit (and exact max_cell_length is enforced per cell in Python).
_CSV_LIMIT_LOCK = threading.Lock()
_ACTIVE_CSV_LIMITS: dict[int, int] = {}
_BASELINE_CSV_LIMIT: int | None = None
_CSV_TOKEN_COUNTER = 0


@contextmanager
def _scoped_csv_field_limit(required_limit: int) -> Iterator[None]:
    """Coordinate process-global csv.field_size_limit safely across concurrent threads."""
    global _BASELINE_CSV_LIMIT, _CSV_TOKEN_COUNTER
    with _CSV_LIMIT_LOCK:
        if not _ACTIVE_CSV_LIMITS:
            _BASELINE_CSV_LIMIT = csv.field_size_limit()
        _CSV_TOKEN_COUNTER += 1
        token = _CSV_TOKEN_COUNTER
        _ACTIVE_CSV_LIMITS[token] = required_limit
        csv.field_size_limit(max(_ACTIVE_CSV_LIMITS.values()))
    try:
        yield
    finally:
        with _CSV_LIMIT_LOCK:
            _ACTIVE_CSV_LIMITS.pop(token, None)
            if _ACTIVE_CSV_LIMITS:
                csv.field_size_limit(max(_ACTIVE_CSV_LIMITS.values()))
            elif _BASELINE_CSV_LIMIT is not None:
                csv.field_size_limit(_BASELINE_CSV_LIMIT)
                _BASELINE_CSV_LIMIT = None


@dataclass(slots=True)
class ParsedCsvDiscovery:
    """Result of streaming CSV structural validation and column discovery."""

    headers: list[str]
    columns: list[DiscoveredColumnRead]
    total_rows: int
    warnings: list[str] = field(default_factory=list)


def _scan_csv_bytes_prefix_and_nulls(file_path: Path) -> None:
    """Reject binary file signatures and null bytes before opening the CSV reader."""
    chunk_size = 64 * 1024
    with file_path.open("rb") as raw_file:
        first_chunk = raw_file.read(chunk_size)
        if not first_chunk:
            raise ImportValidationError("Uploaded CSV file is empty.")

        stripped_bom = (
            first_chunk[3:] if first_chunk.startswith(b"\xef\xbb\xbf") else first_chunk
        )
        for signature in _BINARY_SIGNATURES:
            if first_chunk.startswith(signature) or stripped_bom.startswith(signature):
                raise ImportUnsupportedMediaError(
                    "Uploaded file content does not match plain-text CSV format."
                )

        if b"\x00" in first_chunk:
            raise ImportValidationError("CSV file contains invalid null bytes.")

        while True:
            chunk = raw_file.read(chunk_size)
            if not chunk:
                break
            if b"\x00" in chunk:
                raise ImportValidationError("CSV file contains invalid null bytes.")


def parse_and_discover_csv(
    file_path: Path,
    *,
    max_rows: int,
    max_columns: int,
    max_cell_length: int,
    max_samples_per_column: int,
    max_sample_length: int,
) -> ParsedCsvDiscovery:
    """Stream-validate a staged CSV file and extract headers and sanitized samples."""
    _scan_csv_bytes_prefix_and_nulls(file_path)

    required_limit = max(max_cell_length * 4, 8192)
    with _scoped_csv_field_limit(required_limit):
        with file_path.open("rb") as binary_stream:
            text_stream = io.TextIOWrapper(
                binary_stream,
                encoding="utf-8-sig",
                errors="strict",
                newline="",
            )
            try:
                reader = csv.reader(text_stream, strict=True)
                try:
                    raw_headers = next(reader)
                except StopIteration:
                    raise ImportValidationError("CSV file contains no header row.")
                except UnicodeDecodeError as exc:
                    raise ImportValidationError(
                        "CSV file encoding must be valid UTF-8 (with optional BOM)."
                    ) from exc
                except csv.Error as exc:
                    raise ImportValidationError(
                        f"Malformed CSV header syntax: {exc}"
                    ) from exc

                if len(raw_headers) == 0:
                    raise ImportValidationError("CSV header row must not be empty.")
                if len(raw_headers) > max_columns:
                    raise ImportValidationError(
                        f"CSV exceeds maximum allowed column count ({max_columns})."
                    )

                headers: list[str] = []
                seen_headers: set[str] = set()
                for col_idx, raw_header in enumerate(raw_headers, start=1):
                    if len(raw_header) > max_cell_length:
                        raise ImportValidationError(
                            f"Header column {col_idx} exceeds maximum cell length ({max_cell_length})."
                        )
                    cleaned = raw_header.strip()
                    if not cleaned:
                        raise ImportValidationError(
                            f"CSV header contains an empty column name at column {col_idx}."
                        )
                    lowered = cleaned.lower()
                    if lowered in seen_headers:
                        raise ImportValidationError(
                            f"Duplicate column header detected: '{cleaned}'."
                        )
                    seen_headers.add(lowered)
                    headers.append(cleaned)

                raw_samples: list[list[object]] = [[] for _ in headers]
                total_rows = 0

                while True:
                    try:
                        row = next(reader)
                    except StopIteration:
                        break
                    except UnicodeDecodeError as exc:
                        raise ImportValidationError(
                            f"CSV contains invalid UTF-8 bytes near data row {total_rows + 1}."
                        ) from exc
                    except csv.Error as exc:
                        raise ImportValidationError(
                            f"Malformed CSV syntax near data row {total_rows + 1}: {exc}"
                        ) from exc

                    # Skip completely empty lines (zero elements from blank line).
                    if not row:
                        continue

                    total_rows += 1
                    if total_rows > max_rows:
                        raise ImportValidationError(
                            f"CSV exceeds maximum allowed data rows ({max_rows})."
                        )

                    if len(row) != len(headers):
                        raise ImportValidationError(
                            f"Inconsistent column count at data row {total_rows}: expected {len(headers)}, got {len(row)}."
                        )

                    for col_idx, cell in enumerate(row):
                        if len(cell) > max_cell_length:
                            raise ImportValidationError(
                                f"Cell exceeds maximum length ({max_cell_length}) at data row {total_rows}, column {col_idx + 1}."
                            )
                        if len(raw_samples[col_idx]) < max_samples_per_column:
                            raw_samples[col_idx].append(cell)
            finally:
                text_stream.detach()

    columns, warnings = build_discovered_columns(
        headers,
        raw_samples,
        max_sample_length=max_sample_length,
    )
    if total_rows == 0:
        warnings.append("CSV file contains a header row with 0 data rows.")

    return ParsedCsvDiscovery(
        headers=headers,
        columns=columns,
        total_rows=total_rows,
        warnings=warnings,
    )
