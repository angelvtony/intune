from dataclasses import dataclass, field
from pathlib import Path
import posixpath
import re
from urllib.parse import unquote, urlsplit
import zipfile
import zlib

from defusedxml import DefusedXmlException
from defusedxml import ElementTree as DefusedET
import openpyxl
from openpyxl.worksheet._read_only import ReadOnlyWorksheet
from openpyxl.worksheet.worksheet import Worksheet

from app.ingestion.discovery import build_discovered_columns
from app.ingestion.exceptions import (
    ImportUnsupportedMediaError,
    ImportValidationError,
)
from app.schemas.imports import DiscoveredColumnRead

_DISALLOWED_ZIP_SUBSTRINGS = (
    "vbaproject.bin",
    "xl/macrosheets/",
    "xl/intlmacrosheets/",
    "xl/activex/",
    "xl/embeddings/",
)
_CELL_REF_RE = re.compile(r"^([A-Za-z]{1,3})([1-9][0-9]{0,6})$")
_POSITIVE_INT_RE = re.compile(r"^[1-9][0-9]{0,6}$")
_RELATIONSHIP_ID_ATTRS = (
    "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id",
    "{http://purl.oclc.org/ooxml/officeDocument/relationships}id",
)


@dataclass(slots=True)
class ParsedXlsxDiscovery:
    """Result of secure XLSX inspection and optional worksheet column discovery."""

    available_worksheets: list[str]
    selected_worksheet: str | None
    worksheet_selection_required: bool
    headers: list[str] = field(default_factory=list)
    columns: list[DiscoveredColumnRead] = field(default_factory=list)
    total_rows: int | None = None
    warnings: list[str] = field(default_factory=list)


def _validate_xlsx_zip_container(
    file_path: Path,
    *,
    max_zip_entries: int,
    max_uncompressed_bytes: int,
    max_compression_ratio: float,
    ratio_threshold_bytes: int,
) -> None:
    """Inspect ZIP structure before opening with openpyxl to stop ZIP bombs, macros, and XXE."""
    with file_path.open("rb") as f:
        magic = f.read(4)
    if magic != b"PK\x03\x04":
        raise ImportUnsupportedMediaError(
            "Uploaded file content does not match XLSX archive format."
        )

    try:
        with zipfile.ZipFile(file_path, "r") as archive:
            infos = archive.infolist()
            if len(infos) == 0:
                raise ImportValidationError("XLSX archive is empty.")
            if len(infos) > max_zip_entries:
                raise ImportValidationError(
                    f"XLSX archive exceeds maximum ZIP entry count ({max_zip_entries})."
                )

            declared_total = 0
            entry_names_lower: set[str] = set()

            for info in infos:
                lowered_name = info.filename.replace("\\", "/").lower()
                entry_names_lower.add(lowered_name)

                if any(bad in lowered_name for bad in _DISALLOWED_ZIP_SUBSTRINGS):
                    raise ImportUnsupportedMediaError(
                        "Macro-enabled, ActiveX, or embedded binary workbooks are not permitted."
                    )

                if info.file_size < 0 or info.compress_size < 0:
                    raise ImportValidationError("Malformed XLSX ZIP entry metadata.")

                declared_total += info.file_size
                if declared_total > max_uncompressed_bytes:
                    raise ImportValidationError(
                        f"XLSX archive exceeds maximum uncompressed size ({max_uncompressed_bytes} bytes)."
                    )

                if info.file_size > ratio_threshold_bytes:
                    if info.compress_size == 0:
                        raise ImportValidationError(
                            "XLSX archive failed compression ratio check."
                        )
                    ratio = info.file_size / info.compress_size
                    if ratio > max_compression_ratio:
                        raise ImportValidationError(
                            f"XLSX entry exceeds maximum compression ratio ({max_compression_ratio}:1)."
                        )

            if (
                "[content_types].xml" not in entry_names_lower
                or "xl/workbook.xml" not in entry_names_lower
            ):
                raise ImportValidationError(
                    "Uploaded ZIP archive is not a valid XLSX workbook."
                )

            # Stream-verify actual decompressed bytes across XML/content entries against spoofed ZipInfo headers.
            actual_total_bytes = 0
            for info in infos:
                actual_entry_bytes = 0
                with archive.open(info, "r") as entry_stream:
                    while True:
                        chunk = entry_stream.read(64 * 1024)
                        if not chunk:
                            break
                        actual_entry_bytes += len(chunk)
                        actual_total_bytes += len(chunk)
                        if actual_total_bytes > max_uncompressed_bytes:
                            raise ImportValidationError(
                                f"XLSX archive exceeds maximum uncompressed size ({max_uncompressed_bytes} bytes)."
                            )
                        if actual_entry_bytes > ratio_threshold_bytes:
                            compressed_size = max(info.compress_size, 1)
                            if (
                                actual_entry_bytes / compressed_size
                            ) > max_compression_ratio:
                                raise ImportValidationError(
                                    f"XLSX entry exceeds maximum compression ratio ({max_compression_ratio}:1)."
                                )

                if lowered_name == "[content_types].xml":
                    # Re-read bounded [Content_Types].xml safely with defusedxml to block macro content types / XXE.
                    with archive.open(info, "r") as ct_stream:
                        ct_bytes = ct_stream.read(max_uncompressed_bytes)
                    try:
                        ct_root = DefusedET.fromstring(
                            ct_bytes,
                            forbid_dtd=True,
                            forbid_entities=True,
                            forbid_external=True,
                        )
                    except (DefusedXmlException, DefusedET.ParseError) as exc:
                        raise ImportValidationError(
                            "Malformed XLSX [Content_Types].xml."
                        ) from exc
                    for elem in ct_root.iter():
                        content_type = (elem.attrib.get("ContentType") or "").lower()
                        if (
                            "macroenabled" in content_type
                            or "vbaproject" in content_type
                        ):
                            raise ImportUnsupportedMediaError(
                                "Macro-enabled workbooks are not permitted."
                            )
    except (zipfile.BadZipFile, zlib.error, EOFError, RuntimeError) as exc:
        raise ImportValidationError("Corrupt or malformed XLSX archive.") from exc


def _xml_localname(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _lookup_zip_entry(
    entries: list[zipfile.ZipInfo], target_path: str
) -> zipfile.ZipInfo | None:
    normalized = target_path.replace("\\", "/").lstrip("/")
    for info in entries:
        if info.filename.replace("\\", "/") == normalized:
            return info
    lowered = normalized.lower()
    for info in entries:
        if info.filename.replace("\\", "/").lower() == lowered:
            return info
    return None


def _parse_cell_ref(ref: str, *, sheet_name: str) -> tuple[int, int]:
    match = _CELL_REF_RE.match(ref.strip())
    if match is None:
        raise ImportValidationError(
            f"Worksheet '{sheet_name}' contains invalid cell reference '{ref}'."
        )
    col_letters, row_digits = match.groups()
    col_num = 0
    for ch in col_letters.upper():
        col_num = col_num * 26 + (ord(ch) - ord("A") + 1)
    return col_num, int(row_digits)


def _resolve_selected_worksheet_target(
    archive: zipfile.ZipFile,
    *,
    worksheet_name: str | None,
    require_worksheet_selection: bool,
    max_uncompressed_bytes: int,
) -> tuple[list[str], set[str], str | None, zipfile.ZipInfo | None]:
    """Resolve sheet visibility and target ZIP member using workbook.xml and workbook.xml.rels."""
    entries = archive.infolist()
    wb_entry = _lookup_zip_entry(entries, "xl/workbook.xml")
    if wb_entry is None:
        raise ImportValidationError("Uploaded XLSX archive is missing xl/workbook.xml.")

    with archive.open(wb_entry, "r") as wb_stream:
        wb_bytes = wb_stream.read(max_uncompressed_bytes)
    try:
        wb_root = DefusedET.fromstring(
            wb_bytes,
            forbid_dtd=True,
            forbid_entities=True,
            forbid_external=True,
        )
    except (DefusedXmlException, DefusedET.ParseError) as exc:
        raise ImportValidationError("Malformed XLSX xl/workbook.xml.") from exc

    sheets: list[tuple[str, str, str | None]] = []
    for elem in wb_root.iter():
        if _xml_localname(elem.tag) != "sheet":
            continue
        title = elem.attrib.get("name")
        if title is None:
            raise ImportValidationError("Workbook contains a sheet without a name.")
        state = elem.attrib.get("state") or "visible"
        rel_id: str | None = None
        for rel_attr in _RELATIONSHIP_ID_ATTRS:
            if rel_attr in elem.attrib:
                rel_id = elem.attrib[rel_attr]
                break
        if rel_id is None and "{" not in elem.tag:
            rel_id = elem.attrib.get("id")
        sheets.append((title, state, rel_id))

    if not sheets:
        raise ImportValidationError("Workbook contains no worksheets.")

    visible_sheets = [title for title, state, _ in sheets if state == "visible"]
    hidden_sheets = {title for title, state, _ in sheets if state != "visible"}
    sheet_rel_by_name = {title: rel_id for title, _, rel_id in sheets}

    if not visible_sheets:
        raise ImportValidationError("Workbook contains no visible worksheets.")

    rels_entry = _lookup_zip_entry(entries, "xl/_rels/workbook.xml.rels")
    if rels_entry is None:
        raise ImportValidationError(
            "Uploaded XLSX workbook is missing xl/_rels/workbook.xml.rels."
        )
    with archive.open(rels_entry, "r") as rels_stream:
        rels_bytes = rels_stream.read(max_uncompressed_bytes)
    try:
        rels_root = DefusedET.fromstring(
            rels_bytes,
            forbid_dtd=True,
            forbid_entities=True,
            forbid_external=True,
        )
    except (DefusedXmlException, DefusedET.ParseError) as exc:
        raise ImportValidationError(
            "Malformed XLSX xl/_rels/workbook.xml.rels."
        ) from exc

    rel_targets: dict[str, tuple[str, str, str]] = {}
    for elem in rels_root.iter():
        if _xml_localname(elem.tag) != "Relationship":
            continue
        rid = elem.attrib.get("Id")
        if not rid:
            continue
        rel_targets[rid] = (
            (elem.attrib.get("Type") or "").lower(),
            elem.attrib.get("Target") or "",
            (elem.attrib.get("TargetMode") or "Internal").lower(),
        )

    selected_name: str | None = None
    if worksheet_name is not None:
        cleaned_ws = worksheet_name.strip()
        if cleaned_ws in hidden_sheets:
            raise ImportValidationError(
                "Hidden worksheets cannot be selected for import."
            )
        if cleaned_ws not in visible_sheets:
            raise ImportValidationError(
                f"Worksheet '{cleaned_ws}' was not found among visible worksheets."
            )
        selected_name = cleaned_ws
    elif len(visible_sheets) == 1:
        selected_name = visible_sheets[0]
    else:
        if require_worksheet_selection:
            raise ImportValidationError(
                "Workbook contains multiple visible worksheets; explicit 'worksheet_name' query parameter is required."
            )
        return visible_sheets, hidden_sheets, None, None

    selected_rid = sheet_rel_by_name.get(selected_name)
    if not selected_rid or selected_rid not in rel_targets:
        raise ImportValidationError(
            f"Worksheet '{selected_name}' has no valid workbook relationship."
        )

    rel_type, raw_target, target_mode = rel_targets[selected_rid]
    if target_mode == "external":
        raise ImportValidationError(
            "External worksheet relationships are not permitted."
        )
    if not rel_type.endswith("/worksheet"):
        raise ImportValidationError(
            f"Sheet '{selected_name}' is not a supported worksheet type."
        )

    clean_target = raw_target.strip()
    if not clean_target:
        raise ImportValidationError(
            f"Worksheet '{selected_name}' relationship target is empty."
        )
    parsed_target = urlsplit(clean_target)
    if parsed_target.scheme or parsed_target.netloc:
        raise ImportValidationError(
            "External or URI-anchored worksheet relationships are not permitted."
        )

    decoded_target = unquote(parsed_target.path).replace("\\", "/").strip()
    if (
        not decoded_target
        or "\x00" in decoded_target
        or any(ord(ch) < 32 for ch in decoded_target)
    ):
        raise ImportValidationError(
            f"Worksheet '{selected_name}' resolves to an invalid archive path."
        )
    if ".." in [seg for seg in decoded_target.split("/") if seg]:
        raise ImportValidationError(
            f"Worksheet '{selected_name}' relationship target contains disallowed traversal segments."
        )

    if decoded_target.startswith("/"):
        normalized_target = posixpath.normpath(decoded_target.lstrip("/"))
    else:
        normalized_target = posixpath.normpath(posixpath.join("xl", decoded_target))

    if (
        normalized_target.startswith("..")
        or ".." in normalized_target.split("/")
        or normalized_target == "."
        or posixpath.isabs(normalized_target)
        or not normalized_target.lower().endswith(".xml")
    ):
        raise ImportValidationError(
            f"Worksheet '{selected_name}' resolves to an invalid archive path."
        )

    target_entry = _lookup_zip_entry(entries, normalized_target)
    if target_entry is None:
        raise ImportValidationError(
            f"Worksheet XML entry for '{selected_name}' was not found in archive."
        )
    return visible_sheets, hidden_sheets, selected_name, target_entry


def _preflight_worksheet_xml(
    archive: zipfile.ZipFile,
    target_entry: zipfile.ZipInfo,
    *,
    sheet_name: str,
    max_rows: int,
    max_columns: int,
    max_cell_length: int,
) -> None:
    """Incrementally validate row/column bounds and reject formulas independently of <dimension>."""
    # Account for header row (row 1) plus at most max_rows data rows.
    max_row_coordinate = max_rows + 1
    max_total_cells = max_row_coordinate * max_columns

    in_row = False
    in_cell = False
    current_row_num = 0
    last_col_in_row = 0
    physical_rows = 0
    physical_cells_in_row = 0
    total_cells = 0
    cell_type: str | None = None

    try:
        with archive.open(target_entry, "r") as ws_stream:
            context = DefusedET.iterparse(
                ws_stream,
                events=("start", "end"),
                forbid_dtd=True,
                forbid_entities=True,
                forbid_external=True,
            )
            for event, elem in context:
                tag = _xml_localname(elem.tag)

                if event == "start":
                    if tag == "row":
                        if in_row:
                            raise ImportValidationError(
                                f"Worksheet '{sheet_name}' contains invalid nested row elements."
                            )
                        in_row = True
                        physical_cells_in_row = 0
                        last_col_in_row = 0
                        physical_rows += 1
                        if physical_rows > max_row_coordinate:
                            raise ImportValidationError(
                                f"Worksheet '{sheet_name}' exceeds maximum allowed data rows ({max_rows})."
                            )

                        row_attr = elem.attrib.get("r")
                        if row_attr is not None:
                            if not _POSITIVE_INT_RE.match(row_attr.strip()):
                                raise ImportValidationError(
                                    f"Worksheet '{sheet_name}' contains invalid row index '{row_attr}'."
                                )
                            row_num = int(row_attr.strip())
                            if row_num <= current_row_num:
                                raise ImportValidationError(
                                    f"Worksheet '{sheet_name}' contains duplicate or out-of-order row index ({row_num})."
                                )
                            if row_num > max_row_coordinate:
                                raise ImportValidationError(
                                    f"Worksheet '{sheet_name}' row {row_num} exceeds maximum allowed data rows ({max_rows})."
                                )
                            current_row_num = row_num
                        else:
                            current_row_num += 1
                            if current_row_num > max_row_coordinate:
                                raise ImportValidationError(
                                    f"Worksheet '{sheet_name}' exceeds maximum allowed data rows ({max_rows})."
                                )

                    elif tag == "c":
                        if not in_row:
                            raise ImportValidationError(
                                f"Worksheet '{sheet_name}' contains a cell outside a row element."
                            )
                        if in_cell:
                            raise ImportValidationError(
                                f"Worksheet '{sheet_name}' contains invalid nested cell elements."
                            )
                        in_cell = True
                        cell_type = elem.attrib.get("t")
                        physical_cells_in_row += 1
                        total_cells += 1
                        if (
                            physical_cells_in_row > max_columns
                            or total_cells > max_total_cells
                        ):
                            raise ImportValidationError(
                                f"Worksheet '{sheet_name}' exceeds maximum allowed column count ({max_columns})."
                            )

                        ref = elem.attrib.get("r")
                        if ref is not None:
                            col_num, cell_row = _parse_cell_ref(
                                ref, sheet_name=sheet_name
                            )
                            if cell_row != current_row_num:
                                raise ImportValidationError(
                                    f"Worksheet '{sheet_name}' cell '{ref}' does not match row {current_row_num}."
                                )
                            if cell_row > max_row_coordinate:
                                raise ImportValidationError(
                                    f"Worksheet '{sheet_name}' row {cell_row} exceeds maximum allowed data rows ({max_rows})."
                                )
                            if col_num > max_columns:
                                raise ImportValidationError(
                                    f"Worksheet '{sheet_name}' cell '{ref}' exceeds maximum allowed column count ({max_columns})."
                                )
                            if col_num <= last_col_in_row:
                                raise ImportValidationError(
                                    f"Worksheet '{sheet_name}' contains duplicate or out-of-order cell '{ref}'."
                                )
                            last_col_in_row = col_num
                        else:
                            last_col_in_row += 1
                            if last_col_in_row > max_columns:
                                raise ImportValidationError(
                                    f"Worksheet '{sheet_name}' exceeds maximum allowed column count ({max_columns})."
                                )

                    elif tag == "f" and in_cell:
                        raise ImportValidationError(
                            f"Formula cells are not permitted (worksheet '{sheet_name}', row {current_row_num})."
                        )

                else:  # event == "end"
                    if tag == "c" and in_cell:
                        if cell_type == "inlineStr":
                            inline_text = "".join(
                                child.text or ""
                                for child in elem.iter()
                                if _xml_localname(child.tag) == "t"
                            )
                            if inline_text.lstrip().startswith("="):
                                raise ImportValidationError(
                                    f"Formula cells are not permitted (worksheet '{sheet_name}', row {current_row_num})."
                                )
                            if len(inline_text) > max_cell_length:
                                raise ImportValidationError(
                                    f"Cell exceeds maximum length ({max_cell_length}) in worksheet '{sheet_name}', row {current_row_num}."
                                )
                        elif cell_type == "str":
                            for child in elem:
                                if _xml_localname(child.tag) == "v" and child.text:
                                    if child.text.lstrip().startswith("="):
                                        raise ImportValidationError(
                                            f"Formula cells are not permitted (worksheet '{sheet_name}', row {current_row_num})."
                                        )
                        in_cell = False
                        cell_type = None
                        elem.clear()
                    elif tag == "row":
                        in_row = False
                        elem.clear()
                    elif tag not in {"worksheet", "sheetData", "f", "v", "is", "t", "r"}:
                        elem.clear()
    except ImportValidationError:
        raise
    except (
        DefusedXmlException,
        DefusedET.ParseError,
        zipfile.BadZipFile,
        zlib.error,
        EOFError,
        RuntimeError,
    ) as exc:
        raise ImportValidationError(
            f"Malformed XML in worksheet '{sheet_name}'."
        ) from exc


def _preflight_xlsx_archive(
    file_path: Path,
    *,
    worksheet_name: str | None,
    require_worksheet_selection: bool,
    max_rows: int,
    max_columns: int,
    max_cell_length: int,
    max_zip_entries: int,
    max_uncompressed_bytes: int,
    max_compression_ratio: float,
    ratio_threshold_bytes: int,
) -> tuple[list[str], set[str], str | None, str | None]:
    """Validate ZIP container security and stream-inspect target worksheet XML before openpyxl."""
    _validate_xlsx_zip_container(
        file_path,
        max_zip_entries=max_zip_entries,
        max_uncompressed_bytes=max_uncompressed_bytes,
        max_compression_ratio=max_compression_ratio,
        ratio_threshold_bytes=ratio_threshold_bytes,
    )
    try:
        with zipfile.ZipFile(file_path, "r") as archive:
            (
                visible_sheets,
                hidden_sheets,
                selected_name,
                target_entry,
            ) = _resolve_selected_worksheet_target(
                archive,
                worksheet_name=worksheet_name,
                require_worksheet_selection=require_worksheet_selection,
                max_uncompressed_bytes=max_uncompressed_bytes,
            )
            target_zip_path: str | None = None
            if selected_name is not None and target_entry is not None:
                target_zip_path = target_entry.filename
                _preflight_worksheet_xml(
                    archive,
                    target_entry,
                    sheet_name=selected_name,
                    max_rows=max_rows,
                    max_columns=max_columns,
                    max_cell_length=max_cell_length,
                )
            return visible_sheets, hidden_sheets, selected_name, target_zip_path
    except (zipfile.BadZipFile, zlib.error, EOFError, RuntimeError) as exc:
        raise ImportValidationError("Corrupt or malformed XLSX archive.") from exc


def _is_formula_cell(cell_value: object, data_type: str | None) -> bool:
    if data_type == "f":
        return True
    if type(cell_value).__name__ == "ArrayFormula":
        return True
    if isinstance(cell_value, str) and cell_value.lstrip().startswith("="):
        return True
    return False


def _inspect_worksheet(
    ws: Worksheet,
    *,
    max_rows: int,
    max_columns: int,
    max_cell_length: int,
    max_samples_per_column: int,
    max_sample_length: int,
) -> tuple[list[str], list[DiscoveredColumnRead], int, list[str]]:
    # Never trust declared <dimension> metadata during read-only iteration.
    if hasattr(ws, "reset_dimensions"):
        ws.reset_dimensions()
    row_iter = ws.iter_rows(values_only=False)
    try:
        header_cells = next(row_iter)
    except StopIteration:
        raise ImportValidationError(
            f"Worksheet '{ws.title}' is empty and contains no header row."
        )

    raw_headers = list(header_cells)
    # Trim trailing empty cells in header row while rejecting interior empty headers.
    while raw_headers and (
        raw_headers[-1].value is None or str(raw_headers[-1].value).strip() == ""
    ):
        if _is_formula_cell(raw_headers[-1].value, raw_headers[-1].data_type):
            raise ImportValidationError(
                f"Formula cells are not permitted (worksheet '{ws.title}', header row)."
            )
        raw_headers.pop()

    if not raw_headers:
        raise ImportValidationError(
            f"Worksheet '{ws.title}' contains no header columns."
        )
    if len(raw_headers) > max_columns:
        raise ImportValidationError(
            f"Worksheet '{ws.title}' exceeds maximum allowed column count ({max_columns})."
        )

    headers: list[str] = []
    seen_headers: set[str] = set()
    for col_idx, cell in enumerate(raw_headers, start=1):
        if _is_formula_cell(cell.value, cell.data_type):
            raise ImportValidationError(
                f"Formula cells are not permitted (worksheet '{ws.title}', row 1, column {col_idx})."
            )
        text = "" if cell.value is None else str(cell.value)
        if len(text) > max_cell_length:
            raise ImportValidationError(
                f"Header column {col_idx} exceeds maximum cell length ({max_cell_length})."
            )
        cleaned = text.strip()
        if not cleaned:
            raise ImportValidationError(
                f"Worksheet '{ws.title}' contains an empty column header at column {col_idx}."
            )
        lowered = cleaned.lower()
        if lowered in seen_headers:
            raise ImportValidationError(
                f"Duplicate column header detected in worksheet '{ws.title}': '{cleaned}'."
            )
        seen_headers.add(lowered)
        headers.append(cleaned)

    col_count = len(headers)
    raw_samples: list[list[object]] = [[] for _ in headers]
    total_rows = 0

    for row_num, row_cells in enumerate(row_iter, start=2):
        cells = list(row_cells)
        # Check formula/oversize on any non-empty cell beyond header width too.
        if len(cells) > max_columns:
            extra_populated = any(
                c.value is not None or _is_formula_cell(c.value, c.data_type)
                for c in cells[max_columns:]
            )
            if extra_populated:
                raise ImportValidationError(
                    f"Worksheet '{ws.title}' row {row_num} exceeds maximum column count ({max_columns})."
                )

        # Check formulas across row before checking blank row.
        for col_idx, cell in enumerate(cells[: max(len(cells), col_count)], start=1):
            if _is_formula_cell(cell.value, cell.data_type):
                raise ImportValidationError(
                    f"Formula cells are not permitted (worksheet '{ws.title}', row {row_num}, column {col_idx})."
                )

        # Treat completely blank rows as trailing/empty padding only if no non-empty cells.
        relevant_cells = cells[:col_count]
        is_blank_row = all(
            c.value is None or str(c.value).strip() == "" for c in relevant_cells
        ) and all(
            c.value is None or str(c.value).strip() == "" for c in cells[col_count:]
        )
        if is_blank_row:
            continue

        # Reject populated data in unheadered extra columns.
        if any(
            c.value is not None and str(c.value).strip() != ""
            for c in cells[col_count:]
        ):
            raise ImportValidationError(
                f"Worksheet '{ws.title}' row {row_num} has data outside defined header columns."
            )

        total_rows += 1
        if total_rows > max_rows:
            raise ImportValidationError(
                f"Worksheet '{ws.title}' exceeds maximum allowed data rows ({max_rows})."
            )

        for col_idx in range(col_count):
            val = relevant_cells[col_idx].value if col_idx < len(relevant_cells) else None
            if val is not None:
                text_val = str(val)
                if len(text_val) > max_cell_length:
                    raise ImportValidationError(
                        f"Cell exceeds maximum length ({max_cell_length}) at worksheet '{ws.title}', row {row_num}, column {col_idx + 1}."
                    )
                if len(raw_samples[col_idx]) < max_samples_per_column:
                    raw_samples[col_idx].append(val)

    columns, warnings = build_discovered_columns(
        headers,
        raw_samples,
        max_sample_length=max_sample_length,
    )
    if total_rows == 0:
        warnings.append(
            f"Worksheet '{ws.title}' contains a header row with 0 data rows."
        )

    return headers, columns, total_rows, warnings


def parse_and_discover_xlsx(
    file_path: Path,
    *,
    worksheet_name: str | None = None,
    require_worksheet_selection: bool = False,
    max_rows: int,
    max_columns: int,
    max_cell_length: int,
    max_samples_per_column: int,
    max_sample_length: int,
    max_zip_entries: int,
    max_uncompressed_bytes: int,
    max_compression_ratio: float,
    ratio_threshold_bytes: int,
) -> ParsedXlsxDiscovery:
    """Validate an XLSX file's ZIP and XML security, then inspect visible worksheet columns."""
    (
        visible_sheets,
        hidden_sheets,
        preflight_selected,
        target_zip_path,
    ) = _preflight_xlsx_archive(
        file_path,
        worksheet_name=worksheet_name,
        require_worksheet_selection=require_worksheet_selection,
        max_rows=max_rows,
        max_columns=max_columns,
        max_cell_length=max_cell_length,
        max_zip_entries=max_zip_entries,
        max_uncompressed_bytes=max_uncompressed_bytes,
        max_compression_ratio=max_compression_ratio,
        ratio_threshold_bytes=ratio_threshold_bytes,
    )

    warnings: list[str] = []
    if hidden_sheets:
        warnings.append(
            f"Workbook contains {len(hidden_sheets)} hidden worksheet(s) which are excluded from selection."
        )

    if preflight_selected is None:
        warnings.append(
            "Workbook contains multiple visible worksheets; select a worksheet via 'worksheet_name' to inspect columns."
        )
        return ParsedXlsxDiscovery(
            available_worksheets=visible_sheets,
            selected_worksheet=None,
            worksheet_selection_required=True,
            warnings=warnings,
        )

    wb = None
    try:
        wb = openpyxl.load_workbook(file_path, read_only=True, data_only=False)
        if preflight_selected in wb.sheetnames:
            ws = wb[preflight_selected]
        elif target_zip_path is not None:
            # Fallback for valid URI-escaped relationship targets (e.g. %20) that openpyxl skips.
            ws = ReadOnlyWorksheet(
                wb, preflight_selected, target_zip_path, wb.shared_strings
            )  # type: ignore[assignment]
        else:
            raise ImportValidationError(
                f"Worksheet '{preflight_selected}' was not found among visible worksheets."
            )
        headers, columns, total_rows, ws_warnings = _inspect_worksheet(
            ws,
            max_rows=max_rows,
            max_columns=max_columns,
            max_cell_length=max_cell_length,
            max_samples_per_column=max_samples_per_column,
            max_sample_length=max_sample_length,
        )
        warnings.extend(ws_warnings)

        return ParsedXlsxDiscovery(
            available_worksheets=visible_sheets,
            selected_worksheet=preflight_selected,
            worksheet_selection_required=False,
            headers=headers,
            columns=columns,
            total_rows=total_rows,
            warnings=warnings,
        )
    except ImportValidationError:
        raise
    except Exception as exc:
        raise ImportValidationError("Failed to parse XLSX workbook structure.") from exc
    finally:
        if wb is not None:
            wb.close()
