from collections.abc import AsyncIterator
from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
from pathlib import Path
import time
import uuid
import zipfile

from fastapi import UploadFile
from httpx import AsyncClient
import openpyxl
import pytest
from sqlalchemy import func, select

from app.core.config import Settings, get_settings
from app.db.base import Base
from app.db.session import dispose_engine, get_engine, get_session_factory
from app.ingestion.csv_parser import parse_and_discover_csv
from app.ingestion.exceptions import ImportTooLargeError
from app.ingestion.staging import stream_upload_to_quarantine
from app.ingestion.xlsx_parser import parse_and_discover_xlsx
from app.models import (
    Device,
    DevicePatchStatus,
    DeviceSourceRecord,
    IngestionBatch,
    Organization,
    PatchUpdate,
    PatchUpdateSourceRecord,
)


def _build_xlsx_bytes(
    sheets: dict[str, list[list[object]]],
    *,
    hidden_sheets: set[str] | None = None,
) -> bytes:
    wb = openpyxl.Workbook()
    first_sheet = True
    all_hidden = bool(hidden_sheets) and set(sheets.keys()).issubset(hidden_sheets)
    for title, rows in sheets.items():
        if first_sheet:
            ws = wb.active
            assert ws is not None
            ws.title = title
            first_sheet = False
        else:
            ws = wb.create_sheet(title=title)
        for row in rows:
            ws.append(row)
        if hidden_sheets and title in hidden_sheets and not all_hidden:
            ws.sheet_state = "hidden"

    buffer = io.BytesIO()
    wb.save(buffer)
    wb.close()

    if not all_hidden:
        return buffer.getvalue()

    # openpyxl blocks hiding the sole worksheet at save time; patch workbook.xml to test all-hidden rejection.
    patched = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(buffer.getvalue()), "r") as src, zipfile.ZipFile(
        patched, "w", compression=zipfile.ZIP_DEFLATED
    ) as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename == "xl/workbook.xml":
                text = data.decode("utf-8")
                if 'state="visible"' in text:
                    text = text.replace('state="visible"', 'state="hidden"')
                else:
                    text = text.replace("<sheet ", '<sheet state="hidden" ')
                data = text.encode("utf-8")
            dst.writestr(item, data)
    return patched.getvalue()


@pytest.fixture
async def seeded_orgs(
    test_settings: Settings,
) -> AsyncIterator[tuple[uuid.UUID, uuid.UUID, uuid.UUID]]:
    """Initialize DB tables and seed two active orgs plus one inactive org."""
    assert test_settings.environment == "test"
    await dispose_engine()
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = get_session_factory()
    async with session_factory() as session:
        org_a = Organization(slug="org-alpha", name="Alpha Corp", is_active=True)
        org_b = Organization(slug="org-beta", name="Beta Corp", is_active=True)
        org_inactive = Organization(
            slug="org-inactive", name="Inactive Corp", is_active=False
        )
        session.add_all([org_a, org_b, org_inactive])
        await session.commit()
        ids = (org_a.id, org_b.id, org_inactive.id)

    yield ids
    await dispose_engine()


async def test_valid_csv_upload_columns_masking_and_no_fleet_mutation(
    async_client: AsyncClient,
    seeded_orgs: tuple[uuid.UUID, uuid.UUID, uuid.UUID],
    test_settings: Settings,
) -> None:
    """Valid CSV uploads safely, masks identifiers, detects ambiguous mappings, and mutates zero fleet tables."""
    org_a_id, _, _ = seeded_orgs
    csv_text = (
        "Device Name,Entra ID,Serial Number,OS Build,KB Number,Update Title,Patch Status,Long Notes\n"
        'WIN11-FIN-01,11111111-2222-3333-4444-555555551234,SN-998877,22631.4317,KB5044285,"Cumulative Update, Oct",failed,"'
        + ("X" * 150)
        + '"\n'
        "WIN11-FIN-02,11111111-2222-3333-4444-555555555678,SN-112233,22631.4000,KB5044284,Security\x07 Update,installed,ok\n"
    )
    csv_bytes = csv_text.encode("utf-8")
    expected_sha = hashlib.sha256(csv_bytes).hexdigest()

    response = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_a_id)},
        files={"file": ("fleet_oct.csv", csv_bytes, "text/csv")},
    )
    assert response.status_code == 201
    body = response.json()

    assert body["status"] == "staged"
    assert body["source_type"] == "csv_import"
    assert body["source_label"] == "fleet_oct.csv"
    assert body["source_checksum"] == expected_sha
    assert body["file_size_bytes"] == len(csv_bytes)
    assert body["total_rows"] == 2
    assert body["expires_at"].endswith("Z")

    # Ensure no staging directory or local path leaks in JSON response.
    serialized = json.dumps(body)
    assert str(test_settings.staging_dir) not in serialized
    assert ".meta.json" not in serialized

    col_map = {col["header"]: col for col in body["columns"]}
    assert col_map["Device Name"]["suggested_field"] == "device_name"
    assert col_map["KB Number"]["suggested_field"] == "kb_number"
    assert col_map["Entra ID"]["sample_values"] == ["***1234", "***5678"]
    assert col_map["Serial Number"]["sample_values"] == ["***8877", "***2233"]
    assert col_map["Update Title"]["sample_values"] == [
        "Cumulative Update, Oct",
        "Security Update",
    ]
    assert len(col_map["Long Notes"]["sample_values"][0]) == 120
    assert col_map["Long Notes"]["sample_values"][0].endswith("...")

    # GET /columns matches discovery result
    cols_resp = await async_client.get(
        f"/api/v1/imports/{body['import_id']}/columns",
        headers={"X-Organization-ID": str(org_a_id)},
    )
    assert cols_resp.status_code == 200
    assert cols_resp.json()["total_rows"] == 2

    # Confirm zero fleet DB tables were mutated
    session_factory = get_session_factory()
    async with session_factory() as session:
        for model in (
            Device,
            DeviceSourceRecord,
            PatchUpdate,
            PatchUpdateSourceRecord,
            DevicePatchStatus,
            IngestionBatch,
        ):
            count = (await session.execute(select(func.count()).select_from(model))).scalar_one()
            assert count == 0


async def test_valid_xlsx_upload_and_multiple_vs_hidden_worksheets(
    async_client: AsyncClient,
    seeded_orgs: tuple[uuid.UUID, uuid.UUID, uuid.UUID],
) -> None:
    """Support valid XLSX, require explicit selection for multi-sheet, and block hidden sheets."""
    org_a_id, _, _ = seeded_orgs

    # 1. Single visible sheet + 1 hidden sheet -> auto-selects visible sheet, excludes hidden
    single_visible_xlsx = _build_xlsx_bytes(
        {
            "Endpoints": [
                ["Device Name", "Hostname", "OS Build", "Serial Number"],
                ["WIN11-01", "WIN11-01-ALT", "22631.4317", "SN-ABC1234"],
            ],
            "SecretTab": [["Col1"], ["HiddenVal"]],
        },
        hidden_sheets={"SecretTab"},
    )
    resp = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_a_id)},
        files={
            "file": (
                "single_visible.xlsx",
                single_visible_xlsx,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["selected_worksheet"] == "Endpoints"
    assert data["available_worksheets"] == ["Endpoints"]
    # Ambiguous duplicate suggested mapping ("Device Name" + "Hostname" -> device_name) must NOT auto-select
    col_map = {col["header"]: col for col in data["columns"]}
    assert col_map["Device Name"]["suggested_field"] is None
    assert col_map["Hostname"]["suggested_field"] is None
    assert any("Ambiguous suggested mapping" in w for w in data["warnings"])
    assert col_map["Serial Number"]["sample_values"] == ["***1234"]

    # Attempting to select hidden sheet via GET /columns fails with 422
    hidden_resp = await async_client.get(
        f"/api/v1/imports/{data['import_id']}/columns",
        params={"worksheet_name": "SecretTab"},
        headers={"X-Organization-ID": str(org_a_id)},
    )
    assert hidden_resp.status_code == 422

    # 2. Multiple visible sheets -> awaiting_worksheet_selection, then explicit selection on GET /columns
    multi_xlsx = _build_xlsx_bytes(
        {
            "SheetOne": [["Device Name"], ["HOST-1"]],
            "SheetTwo": [["ComputerName", "KB"], ["HOST-2", "KB5044285"]],
        }
    )
    multi_resp = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_a_id)},
        files={"file": ("multi.xlsx", multi_xlsx, "application/octet-stream")},
    )
    assert multi_resp.status_code == 201
    multi_data = multi_resp.json()
    assert multi_data["status"] == "awaiting_worksheet_selection"
    assert multi_data["worksheet_selection_required"] is True
    assert multi_data["available_worksheets"] == ["SheetOne", "SheetTwo"]

    # Missing worksheet_name on GET /columns returns 422
    missing_ws = await async_client.get(
        f"/api/v1/imports/{multi_data['import_id']}/columns",
        headers={"X-Organization-ID": str(org_a_id)},
    )
    assert missing_ws.status_code == 422

    # Explicit worksheet_name succeeds
    selected_ws = await async_client.get(
        f"/api/v1/imports/{multi_data['import_id']}/columns",
        params={"worksheet_name": "SheetTwo"},
        headers={"X-Organization-ID": str(org_a_id)},
    )
    assert selected_ws.status_code == 200
    assert selected_ws.json()["selected_worksheet"] == "SheetTwo"
    assert [c["header"] for c in selected_ws.json()["columns"]] == ["ComputerName", "KB"]


async def test_upload_security_rejections_and_cross_org_isolation(
    async_client: AsyncClient,
    seeded_orgs: tuple[uuid.UUID, uuid.UUID, uuid.UUID],
    test_settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Enforce upload byte limits, MIME/extension checks, traversal safety, org isolation, and TTL expiration."""
    org_a_id, org_b_id, org_inactive_id = seeded_orgs

    # 1. Missing/invalid X-Organization-ID -> 400; nonexistent -> 404; inactive -> 403
    no_org = await async_client.post(
        "/api/v1/imports/upload",
        files={"file": ("a.csv", b"Device Name\nHOST-1\n", "text/csv")},
    )
    assert no_org.status_code == 400

    inactive_org = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_inactive_id)},
        files={"file": ("a.csv", b"Device Name\nHOST-1\n", "text/csv")},
    )
    assert inactive_org.status_code == 403

    unknown_org = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(uuid.uuid4())},
        files={"file": ("a.csv", b"Device Name\nHOST-1\n", "text/csv")},
    )
    assert unknown_org.status_code == 404

    # 2. Spoofed extension (.xlsm / .exe claiming text/csv) -> 415
    for bad_name in ("macros.xlsm", "payload.exe", "notes.txt", "legacy.xls"):
        bad_ext = await async_client.post(
            "/api/v1/imports/upload",
            headers={"X-Organization-ID": str(org_a_id)},
            files={"file": (bad_name, b"Device Name\nHOST-1\n", "text/csv")},
        )
        assert bad_ext.status_code == 415

    # 3. Spoofed MIME type (ZIP/PE bytes uploaded as .csv claiming text/csv) -> 415
    zip_as_csv = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_a_id)},
        files={"file": ("spoofed.csv", b"PK\x03\x04fakezip", "text/csv")},
    )
    assert zip_as_csv.status_code == 415

    # Valid CSV claiming application/octet-stream (untrusted MIME ignored when content & ext valid) -> 201
    octet_csv = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_a_id)},
        files={"file": ("../../etc/passwd/../endpoints.csv", b"Device Name\nHOST-1\n", "application/octet-stream")},
    )
    assert octet_csv.status_code == 201
    # Path traversal sanitized in display label and file stored strictly inside org staging dir
    assert octet_csv.json()["source_label"] == "endpoints.csv"
    org_a_dir = test_settings.staging_dir / str(org_a_id)
    assert (org_a_dir / f"{octet_csv.json()['import_id']}.csv").exists()

    # 4. Cross-organization access returns 404 without leaking existence
    cross_org = await async_client.get(
        f"/api/v1/imports/{octet_csv.json()['import_id']}/columns",
        headers={"X-Organization-ID": str(org_b_id)},
    )
    assert cross_org.status_code == 404

    # 5. Oversized upload -> 413 and cleans up temp files
    monkeypatch.setenv("IMPORT_MAX_UPLOAD_BYTES", "32")
    get_settings.cache_clear()
    oversized = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_a_id)},
        files={"file": ("big.csv", b"Device Name\n" + (b"A" * 100), "text/csv")},
    )
    assert oversized.status_code == 413
    assert list(org_a_dir.glob("*.part")) == []

    # 6. Expired session returns 410 Gone and deletes staged artifacts
    monkeypatch.setenv("IMPORT_MAX_UPLOAD_BYTES", str(10 * 1024 * 1024))
    get_settings.cache_clear()
    import_id = octet_csv.json()["import_id"]
    meta_file = org_a_dir / f"{import_id}.meta.json"
    meta_payload = json.loads(meta_file.read_text(encoding="utf-8"))
    meta_payload["expires_at"] = (
        datetime.now(timezone.utc) - timedelta(minutes=5)
    ).isoformat()
    meta_file.write_text(json.dumps(meta_payload), encoding="utf-8")

    expired_resp = await async_client.get(
        f"/api/v1/imports/{import_id}/columns",
        headers={"X-Organization-ID": str(org_a_id)},
    )
    assert expired_resp.status_code == 410
    assert not meta_file.exists()
    assert not (org_a_dir / f"{import_id}.csv").exists()


async def test_interrupted_upload_cleans_up_partial_files(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Interrupted UploadFile streams delete partial quarantine files reliably."""
    monkeypatch.setenv("STAGING_DIR", str(tmp_path / "staging"))
    get_settings.cache_clear()
    settings = get_settings()
    org_id = uuid.uuid4()

    class _FailingUploadFile:
        filename = "interrupted.csv"
        _calls = 0

        async def read(self, _size: int) -> bytes:
            self._calls += 1
            if self._calls == 1:
                return b"Device Name\n"
            raise RuntimeError("Simulated client disconnect")

    with pytest.raises(RuntimeError):
        await stream_upload_to_quarantine(
            _FailingUploadFile(),  # type: ignore[arg-type]
            org_id,
            settings,
        )

    org_dir = settings.staging_dir / str(org_id)
    assert list(org_dir.iterdir()) == []

    # Also test exceeding byte limit inside stream_upload_to_quarantine directly
    monkeypatch.setenv("IMPORT_MAX_UPLOAD_BYTES", "10")
    get_settings.cache_clear()
    small_settings = get_settings()
    upload = UploadFile(file=io.BytesIO(b"Device Name\nHOST-1\n"), filename="too_big.csv")
    with pytest.raises(ImportTooLargeError):
        await stream_upload_to_quarantine(upload, org_id, small_settings)
    await upload.close()
    assert list(org_dir.iterdir()) == []


def test_csv_parser_edge_cases_and_limits(tmp_path: Path) -> None:
    """Verify strict UTF-8/BOM, quoting, embedded newlines, malformed syntax, and structural limits."""
    def _parse(content: bytes, **overrides: int) -> object:
        p = tmp_path / "case.csv"
        p.write_bytes(content)
        return parse_and_discover_csv(
            p,
            max_rows=overrides.get("max_rows", 100),
            max_columns=overrides.get("max_columns", 10),
            max_cell_length=overrides.get("max_cell_length", 100),
            max_samples_per_column=5,
            max_sample_length=120,
        )

    # UTF-8 BOM + quoted commas + embedded newlines
    bom_csv = (
        b'\xef\xbb\xbfDevice Name,Notes\n"WIN11, 01","Line 1\nLine 2"\n'
    )
    res = _parse(bom_csv)
    assert res.headers == ["Device Name", "Notes"]  # type: ignore[attr-defined]
    assert res.total_rows == 1  # type: ignore[attr-defined]

    # Invalid encoding (non-UTF-8 byte 0xFF)
    with pytest.raises(Exception) as exc_enc:
        _parse(b"Device Name\n\xff\xfeBAD\n")
    assert getattr(exc_enc.value, "status_code", None) == 422

    # Malformed quoting (stray quote & unclosed quote)
    with pytest.raises(Exception) as exc_quote1:
        _parse(b'Device Name,Notes\n"HOST"BAD,ok\n')
    assert getattr(exc_quote1.value, "status_code", None) == 422

    with pytest.raises(Exception) as exc_quote2:
        _parse(b'Device Name,Notes\nHOST,"unclosed\nHOST2,ok\n')
    assert getattr(exc_quote2.value, "status_code", None) == 422

    # Duplicate headers (case-insensitive)
    with pytest.raises(Exception) as exc_dup:
        _parse(b"Device Name,device name\nA,B\n")
    assert getattr(exc_dup.value, "status_code", None) == 422

    # Empty headers
    with pytest.raises(Exception) as exc_empty_hdr:
        _parse(b"Device Name,,OS\nA,B,C\n")
    assert getattr(exc_empty_hdr.value, "status_code", None) == 422

    # Inconsistent row lengths
    with pytest.raises(Exception) as exc_len:
        _parse(b"Device Name,OS\nA\n")
    assert getattr(exc_len.value, "status_code", None) == 422

    # Excessive columns
    with pytest.raises(Exception) as exc_cols:
        _parse(b"C1,C2,C3\n1,2,3\n", max_columns=2)
    assert getattr(exc_cols.value, "status_code", None) == 422

    # Excessive rows
    with pytest.raises(Exception) as exc_rows:
        _parse(b"Device Name\nH1\nH2\nH3\n", max_rows=2)
    assert getattr(exc_rows.value, "status_code", None) == 422

    # Oversized cells
    with pytest.raises(Exception) as exc_cell:
        _parse(b"Device Name\n" + (b"X" * 50) + b"\n", max_cell_length=20)
    assert getattr(exc_cell.value, "status_code", None) == 422

    # Null bytes
    with pytest.raises(Exception) as exc_nul:
        _parse(b"Device Name\nH1\x00\n")
    assert getattr(exc_nul.value, "status_code", None) == 422


def test_xlsx_security_and_formula_rejection(tmp_path: Path) -> None:
    """Verify XLSX rejects empty sheets, corrupt ZIPs, ZIP bombs, macros/VBA, formulas, and closes handles."""
    def _parse_xlsx(raw_bytes: bytes, **overrides: object) -> object:
        p = tmp_path / f"{uuid.uuid4()}.xlsx"
        p.write_bytes(raw_bytes)
        res = parse_and_discover_xlsx(
            p,
            max_rows=int(overrides.get("max_rows", 100)),
            max_columns=int(overrides.get("max_columns", 10)),
            max_cell_length=int(overrides.get("max_cell_length", 100)),
            max_samples_per_column=5,
            max_sample_length=120,
            max_zip_entries=int(overrides.get("max_zip_entries", 250)),
            max_uncompressed_bytes=int(
                overrides.get("max_uncompressed_bytes", 50 * 1024 * 1024)
            ),
            max_compression_ratio=float(overrides.get("max_compression_ratio", 20.0)),
            ratio_threshold_bytes=int(
                overrides.get("ratio_threshold_bytes", 1 * 1024 * 1024)
            ),
        )
        # Confirm workbook handle is reliably closed (Windows unlink fails if handle remains open).
        p.unlink()
        return res

    # 1. Valid workbook + handle cleanup verification
    valid_bytes = _build_xlsx_bytes({"Endpoints": [["Device Name"], ["WIN11-01"]]})
    valid_res = _parse_xlsx(valid_bytes)
    assert valid_res.headers == ["Device Name"]  # type: ignore[attr-defined]

    # 2. Only hidden worksheets -> 422
    only_hidden = _build_xlsx_bytes(
        {"HiddenSheet": [["Device Name"], ["H1"]]}, hidden_sheets={"HiddenSheet"}
    )
    with pytest.raises(Exception) as exc_hidden:
        _parse_xlsx(only_hidden)
    assert getattr(exc_hidden.value, "status_code", None) == 422
    assert "no visible worksheets" in getattr(exc_hidden.value, "detail", "").lower()

    # 3. Empty workbook (blank sheet) -> 422
    empty_xlsx = _build_xlsx_bytes({"Empty": []})
    with pytest.raises(Exception) as exc_empty:
        _parse_xlsx(empty_xlsx)
    assert getattr(exc_empty.value, "status_code", None) == 422

    # 4. Corrupt ZIP -> 422
    with pytest.raises(Exception) as exc_corrupt:
        _parse_xlsx(b"PK\x03\x04corrupt_zip_payload")
    assert getattr(exc_corrupt.value, "status_code", None) == 422

    # 5. Excessive ZIP entries -> 422
    many_entries_buf = io.BytesIO()
    with zipfile.ZipFile(many_entries_buf, "w") as zf:
        zf.writestr("[Content_Types].xml", "<Types/>")
        zf.writestr("xl/workbook.xml", "<workbook/>")
        for idx in range(10):
            zf.writestr(f"xl/extra_{idx}.xml", "<x/>")
    with pytest.raises(Exception) as exc_entries:
        _parse_xlsx(many_entries_buf.getvalue(), max_zip_entries=5)
    assert getattr(exc_entries.value, "status_code", None) == 422

    # 6. Excessive uncompressed size -> 422
    big_uncompressed_buf = io.BytesIO()
    with zipfile.ZipFile(
        big_uncompressed_buf, "w", compression=zipfile.ZIP_DEFLATED
    ) as zf:
        zf.writestr("[Content_Types].xml", "<Types/>")
        zf.writestr("xl/workbook.xml", "<workbook/>")
        zf.writestr("xl/worksheets/sheet1.xml", "A" * 100_000)
    with pytest.raises(Exception) as exc_uncomp:
        _parse_xlsx(big_uncompressed_buf.getvalue(), max_uncompressed_bytes=50_000)
    assert getattr(exc_uncomp.value, "status_code", None) == 422

    # 7. Compression-ratio violation (bomb simulation) -> 422
    ratio_buf = io.BytesIO()
    with zipfile.ZipFile(ratio_buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", "<Types/>")
        zf.writestr("xl/workbook.xml", "<workbook/>")
        zf.writestr("xl/worksheets/sheet1.xml", "0" * 200_000)
    with pytest.raises(Exception) as exc_ratio:
        _parse_xlsx(
            ratio_buf.getvalue(),
            ratio_threshold_bytes=50_000,
            max_compression_ratio=20.0,
        )
    assert getattr(exc_ratio.value, "status_code", None) == 422

    # 8. Macro/VBA rejection -> 415
    macro_buf = io.BytesIO()
    with zipfile.ZipFile(macro_buf, "w") as zf:
        zf.writestr("[Content_Types].xml", "<Types/>")
        zf.writestr("xl/workbook.xml", "<workbook/>")
        zf.writestr("xl/vbaProject.bin", b"VBA")
    with pytest.raises(Exception) as exc_macro:
        _parse_xlsx(macro_buf.getvalue())
    assert getattr(exc_macro.value, "status_code", None) == 415

    # 9. Formula cell rejection -> 422
    formula_xlsx = _build_xlsx_bytes(
        {
            "Endpoints": [
                ["Device Name", "Calc"],
                ["WIN11-01", "=1+1"],
            ]
        }
    )
    with pytest.raises(Exception) as exc_formula:
        _parse_xlsx(formula_xlsx)
    assert getattr(exc_formula.value, "status_code", None) == 422

    # 10. Oversized cell in XLSX -> 422
    oversized_cell_xlsx = _build_xlsx_bytes(
        {
            "Endpoints": [
                ["Device Name"],
                ["Z" * 150],
            ]
        }
    )
    with pytest.raises(Exception) as exc_xlsx_cell:
        _parse_xlsx(oversized_cell_xlsx, max_cell_length=50)
    assert getattr(exc_xlsx_cell.value, "status_code", None) == 422


def _rewrite_zip_xml(
    xlsx_bytes: bytes,
    replacements: dict[str, tuple[str, str]],
) -> bytes:
    """Replace exact substrings inside targeted XML entries of an XLSX archive."""
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(xlsx_bytes), "r") as src, zipfile.ZipFile(
        out, "w", compression=zipfile.ZIP_DEFLATED
    ) as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename in replacements:
                old, new = replacements[item.filename]
                text = data.decode("utf-8")
                assert old in text
                data = text.replace(old, new).encode("utf-8")
            dst.writestr(item, data)
    return out.getvalue()


async def test_xlsx_forged_dimension_cannot_hide_formulas_or_bounds_via_api(
    async_client: AsyncClient,
    seeded_orgs: tuple[uuid.UUID, uuid.UUID, uuid.UUID],
    test_settings: Settings,
) -> None:
    """Forged small <dimension> cannot bypass formula checks in later columns, later rows, or multi-sheet inspection."""
    org_a_id, _, _ = seeded_orgs
    xlsx_mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

    # 1. Forged small dimension hiding a formula in a later column (B2 = =1+1)
    hidden_col_base = _build_xlsx_bytes(
        {
            "Endpoints": [
                ["Device Name", "Calc"],
                ["WIN11-01", "=1+1"],
            ]
        }
    )
    forged_col_xlsx = _rewrite_zip_xml(
        hidden_col_base,
        {"xl/worksheets/sheet1.xml": ('ref="A1:B2"', 'ref="A1:A2"')},
    )
    resp_col = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_a_id)},
        files={"file": ("forged_col.xlsx", forged_col_xlsx, xlsx_mime)},
    )
    assert resp_col.status_code == 422
    assert "formula" in resp_col.json()["detail"].lower()

    # Confirm failed post-quarantine parse left zero files behind.
    org_dir = test_settings.staging_dir / str(org_a_id)
    assert list(org_dir.iterdir()) == []

    # 2. Forged small dimension hiding a formula in a later row (A3 = =SUM(1,2))
    hidden_row_base = _build_xlsx_bytes(
        {
            "Endpoints": [
                ["Device Name", "Notes"],
                ["WIN11-01", "ok"],
                ["=SUM(1,2)", "hidden_row"],
            ]
        }
    )
    forged_row_xlsx = _rewrite_zip_xml(
        hidden_row_base,
        {"xl/worksheets/sheet1.xml": ('ref="A1:B3"', 'ref="A1:B2"')},
    )
    resp_row = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_a_id)},
        files={"file": ("forged_row.xlsx", forged_row_xlsx, xlsx_mime)},
    )
    assert resp_row.status_code == 422
    assert "formula" in resp_row.json()["detail"].lower()
    assert list(org_dir.iterdir()) == []

    # 3. Cached formula (<f> + <v>) with forged dimension must never trust cached value
    cached_formula_xlsx = _rewrite_zip_xml(
        _build_xlsx_bytes(
            {
                "Endpoints": [
                    ["Device Name", "Notes"],
                    ["WIN11-01", "placeholder"],
                ]
            }
        ),
        {
            "xl/worksheets/sheet1.xml": (
                '<c r="B2" t="inlineStr"><is><t>placeholder</t></is></c>',
                '<c r="B2"><f>1+1</f><v>2</v></c>',
            )
        },
    )
    resp_cached = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_a_id)},
        files={"file": ("cached_formula.xlsx", cached_formula_xlsx, xlsx_mime)},
    )
    assert resp_cached.status_code == 422
    assert "formula" in resp_cached.json()["detail"].lower()

    # 4. Multi-sheet workbook: selection preserves clean sheet, rejects second sheet with forged-dim formula
    multi_base = _build_xlsx_bytes(
        {
            "CleanSheet": [["Device Name"], ["WIN11-01"]],
            "MaliciousSheet": [["Device Name", "Extra"], ["WIN11-02", "=1+1"]],
        }
    )
    multi_forged = _rewrite_zip_xml(
        multi_base,
        {"xl/worksheets/sheet2.xml": ('ref="A1:B2"', 'ref="A1:A2"')},
    )
    multi_upload = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_a_id)},
        files={"file": ("multi_forged.xlsx", multi_forged, xlsx_mime)},
    )
    assert multi_upload.status_code == 201
    multi_id = multi_upload.json()["import_id"]
    assert multi_upload.json()["available_worksheets"] == ["CleanSheet", "MaliciousSheet"]

    bad_sheet_resp = await async_client.get(
        f"/api/v1/imports/{multi_id}/columns",
        params={"worksheet_name": "MaliciousSheet"},
        headers={"X-Organization-ID": str(org_a_id)},
    )
    assert bad_sheet_resp.status_code == 422
    assert "formula" in bad_sheet_resp.json()["detail"].lower()

    clean_sheet_resp = await async_client.get(
        f"/api/v1/imports/{multi_id}/columns",
        params={"worksheet_name": "CleanSheet"},
        headers={"X-Organization-ID": str(org_a_id)},
    )
    assert clean_sheet_resp.status_code == 200
    assert clean_sheet_resp.json()["total_rows"] == 1


async def test_xlsx_sparse_rows_oversized_coords_and_huge_dimension_dos_bounds(
    async_client: AsyncClient,
    seeded_orgs: tuple[uuid.UUID, uuid.UUID, uuid.UUID],
    test_settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Enforce sparse row/column bounds via XML preflight without stalling on huge <dimension> ranges."""
    org_a_id, _, _ = seeded_orgs
    xlsx_mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

    # Use small limits to keep regression fixtures fast and lightweight
    monkeypatch.setenv("IMPORT_MAX_ROWS", "5")
    monkeypatch.setenv("IMPORT_MAX_COLUMNS", "4")
    get_settings.cache_clear()

    # 1. Exact boundary valid workbook (header row 1 + 5 data rows = row 6, 4 columns) still passes
    boundary_rows = [["Device Name", "OS", "KB Number", "Status"]] + [
        [f"WIN-{i}", "Win11", f"KB500000{i}", "installed"] for i in range(1, 6)
    ]
    valid_boundary_xlsx = _build_xlsx_bytes({"Endpoints": boundary_rows})
    ok_resp = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_a_id)},
        files={"file": ("boundary.xlsx", valid_boundary_xlsx, xlsx_mime)},
    )
    assert ok_resp.status_code == 201
    assert ok_resp.json()["total_rows"] == 5

    # 2. Sparse row index far beyond max_rows (header row 1 + row 100000) is rejected quickly
    wb_sparse = openpyxl.Workbook()
    ws_sparse = wb_sparse.active
    assert ws_sparse is not None
    ws_sparse.title = "Sparse"
    ws_sparse.append(["Device Name"])
    ws_sparse.cell(row=100_000, column=1, value="HOST-FAR")
    sparse_buf = io.BytesIO()
    wb_sparse.save(sparse_buf)
    wb_sparse.close()

    started = time.perf_counter()
    sparse_resp = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_a_id)},
        files={"file": ("sparse.xlsx", sparse_buf.getvalue(), xlsx_mime)},
    )
    elapsed = time.perf_counter() - started
    assert sparse_resp.status_code == 422
    assert "maximum allowed data rows" in sparse_resp.json()["detail"].lower()
    assert elapsed < 2.0

    # 3. Cell reference exceeding max_columns (col E / column 5 when limit=4), even past forged dim
    wide_base = _build_xlsx_bytes(
        {
            "Endpoints": [
                ["Device Name", "OS", "KB", "Status", "ExtraCol"],
                ["WIN11-01", "Win11", "KB5044285", "ok", "overflow"],
            ]
        }
    )
    wide_forged = _rewrite_zip_xml(
        wide_base,
        {"xl/worksheets/sheet1.xml": ('ref="A1:E2"', 'ref="A1:D2"')},
    )
    wide_resp = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_a_id)},
        files={"file": ("wide_forged.xlsx", wide_forged, xlsx_mime)},
    )
    assert wide_resp.status_code == 422
    assert "maximum allowed column count" in wide_resp.json()["detail"].lower()

    # 4. Huge declared <dimension ref="A1:XFD1048576"/> on small valid workbook completes fast cleanly
    huge_dim_base = _build_xlsx_bytes(
        {
            "Endpoints": [
                ["Device Name", "KB Number"],
                ["WIN11-01", "KB5044285"],
            ]
        }
    )
    huge_dim_xlsx = _rewrite_zip_xml(
        huge_dim_base,
        {"xl/worksheets/sheet1.xml": ('ref="A1:B2"', 'ref="A1:XFD1048576"')},
    )
    t0 = time.perf_counter()
    huge_dim_resp = await async_client.post(
        "/api/v1/imports/upload",
        headers={"X-Organization-ID": str(org_a_id)},
        files={"file": ("huge_dim.xlsx", huge_dim_xlsx, xlsx_mime)},
    )
    huge_dim_elapsed = time.perf_counter() - t0
    assert huge_dim_resp.status_code == 201
    assert huge_dim_resp.json()["total_rows"] == 1
    assert [c["header"] for c in huge_dim_resp.json()["columns"]] == [
        "Device Name",
        "KB Number",
    ]
    assert huge_dim_elapsed < 2.0
