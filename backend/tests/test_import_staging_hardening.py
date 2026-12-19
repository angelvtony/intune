import asyncio
from collections.abc import AsyncIterator
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timedelta, timezone
import io
import json
import os
from pathlib import Path
import threading
import time
import uuid
import zipfile

from httpx import AsyncClient
import openpyxl
from pydantic import ValidationError
import pytest

from app.core.config import Settings, get_settings
from app.db.base import Base
from app.db.session import dispose_engine, get_engine, get_session_factory
from app.ingestion.csv_parser import parse_and_discover_csv
from app.ingestion.exceptions import ImportValidationError
from app.ingestion.staging import (
    cleanup_expired_org_sessions,
    is_import_leased,
    pin_import_session,
)
from app.ingestion.xlsx_parser import parse_and_discover_xlsx
from app.main import create_app
from app.models import Organization


def _build_simple_xlsx(sheets: dict[str, list[list[object]]]) -> bytes:
    wb = openpyxl.Workbook()
    first = True
    for title, rows in sheets.items():
        if first:
            ws = wb.active
            assert ws is not None
            ws.title = title
            first = False
        else:
            ws = wb.create_sheet(title=title)
        for row in rows:
            ws.append(row)
    buf = io.BytesIO()
    wb.save(buf)
    wb.close()
    return buf.getvalue()


@pytest.fixture
async def seeded_org_id(test_settings: Settings) -> AsyncIterator[uuid.UUID]:
    """Initialize tables and seed one active organization."""
    assert test_settings.environment == "test"
    await dispose_engine()
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = get_session_factory()
    async with session_factory() as session:
        org = Organization(slug="hardening-org", name="Hardening Corp", is_active=True)
        session.add(org)
        await session.commit()
        org_id = org.id

    yield org_id
    await dispose_engine()


def test_staging_dir_inside_repo_rejected_and_cors_allows_org_header() -> None:
    """STAGING_DIR inside the repository must fail Settings validation."""
    repo_root = Path(__file__).resolve().parents[2]
    with pytest.raises(ValidationError, match="outside the project repository"):
        Settings(staging_dir=repo_root / "backend" / "staged_uploads")
    with pytest.raises(ValidationError, match="outside the project repository"):
        Settings(staging_dir=repo_root)


async def test_cors_preflight_allows_dev_organization_header(
    async_client: AsyncClient,
) -> None:
    """Local dev CORS preflight permits the development X-Organization-ID header."""
    resp = await async_client.options(
        "/api/v1/imports/upload",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type, X-Organization-ID",
        },
    )
    assert resp.status_code == 200
    assert resp.headers.get("access-control-allow-origin") == "http://localhost:5173"
    allowed_headers = (resp.headers.get("access-control-allow-headers") or "").lower()
    assert "x-organization-id" in allowed_headers


async def test_multipart_body_limit_blocks_forged_and_missing_content_length_before_spooling(
    seeded_org_id: uuid.UUID,
    test_settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """ASGI body-limit middleware rejects missing or forged Content-Length uploads before handler/spooling."""
    import app.services.import_staging_service as staging_svc

    monkeypatch.setenv("IMPORT_MAX_UPLOAD_BYTES", "100")
    monkeypatch.setenv("IMPORT_MULTIPART_OVERHEAD_BYTES", "200")
    get_settings.cache_clear()
    cfg = get_settings()
    app = create_app(settings_override=cfg)

    quarantine_calls = 0
    original_quarantine = staging_svc.stream_upload_to_quarantine

    async def _spied_quarantine(*args: object, **kwargs: object) -> object:
        nonlocal quarantine_calls
        quarantine_calls += 1
        return await original_quarantine(*args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(staging_svc, "stream_upload_to_quarantine", _spied_quarantine)

    async def _run_raw_upload(
        *,
        headers: list[tuple[bytes, bytes]],
        chunks: list[bytes],
    ) -> tuple[int, dict[str, str], dict[str, object], int]:
        chunk_idx = 0
        reads_consumed = 0
        status_code = 0
        resp_headers: dict[str, str] = {}
        body_parts: list[bytes] = []

        async def receive() -> dict[str, object]:
            nonlocal chunk_idx, reads_consumed
            reads_consumed += 1
            if chunk_idx < len(chunks):
                chunk = chunks[chunk_idx]
                chunk_idx += 1
                more = chunk_idx < len(chunks)
                return {"type": "http.request", "body": chunk, "more_body": more}
            return {"type": "http.request", "body": b"", "more_body": False}

        async def send(message: dict[str, object]) -> None:
            nonlocal status_code, resp_headers
            if message["type"] == "http.response.start":
                status_code = int(message["status"])  # type: ignore[arg-type]
                resp_headers = {
                    k.decode("latin-1").lower(): v.decode("latin-1")
                    for k, v in message.get("headers", ())  # type: ignore[attr-defined]
                }
            elif message["type"] == "http.response.body":
                body_parts.append(bytes(message.get("body", b"")))  # type: ignore[arg-type]

        scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "path": "/api/v1/imports/upload",
            "raw_path": b"/api/v1/imports/upload",
            "query_string": b"",
            "headers": headers,
            "client": ("127.0.0.1", 12345),
            "server": ("testserver", 80),
        }
        await app(scope, receive, send)
        payload = json.loads(b"".join(body_parts).decode("utf-8"))
        return status_code, resp_headers, payload, reads_consumed

    boundary = "----PatchOpsTestBoundary"
    oversized_body = (
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="file"; filename="big.csv"\r\n'
        "Content-Type: text/csv\r\n\r\n"
        + ("A" * 1024)
        + f"\r\n--{boundary}--\r\n"
    ).encode("utf-8")
    split_chunks = [oversized_body[i : i + 128] for i in range(0, len(oversized_body), 128)]

    base_headers = [
        (b"host", b"testserver"),
        (b"origin", b"http://localhost:5173"),
        (b"x-organization-id", str(seeded_org_id).encode("ascii")),
        (b"content-type", f"multipart/form-data; boundary={boundary}".encode("ascii")),
    ]

    # 1. Missing Content-Length with chunked oversized body -> rejected mid-stream before full read or handler
    st_missing, hdr_missing, pay_missing, reads_missing = await _run_raw_upload(
        headers=base_headers,
        chunks=split_chunks,
    )
    assert st_missing == 413
    assert "detail" in pay_missing
    assert reads_missing < len(split_chunks)
    assert quarantine_calls == 0
    assert hdr_missing.get("access-control-allow-origin") == "http://localhost:5173"

    # 2. Forged tiny Content-Length ("10") with oversized streamed body -> still caught and aborted early
    st_forged, _, pay_forged, reads_forged = await _run_raw_upload(
        headers=base_headers + [(b"content-length", b"10")],
        chunks=split_chunks,
    )
    assert st_forged == 413
    assert "detail" in pay_forged
    assert reads_forged < len(split_chunks)
    assert quarantine_calls == 0

    # 3. Valid multipart upload within limit succeeds cleanly
    small_body = (
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="file"; filename="ok.csv"\r\n'
        "Content-Type: text/csv\r\n\r\n"
        "Device Name\nWIN11-01\n"
        f"\r\n--{boundary}--\r\n"
    ).encode("utf-8")
    st_ok, _, pay_ok, _ = await _run_raw_upload(
        headers=base_headers
        + [(b"content-length", str(len(small_body)).encode("ascii"))],
        chunks=[small_body],
    )
    assert st_ok == 201
    assert pay_ok["status"] == "staged"
    assert quarantine_calls == 1


async def test_concurrent_uploads_metadata_integrity_and_cleanup_lease_race(
    async_client: AsyncClient,
    seeded_org_id: uuid.UUID,
    test_settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify concurrent uploads, atomic metadata, corrupt/orphan cleanup, and lease vs cleanup race."""
    # 1. Concurrent multipart uploads produce isolated valid staged sessions
    async def _upload_one(idx: int) -> dict[str, object]:
        payload = f"Device Name,KB Number\nHOST-{idx},KB504400{idx}\n".encode("utf-8")
        resp = await async_client.post(
            "/api/v1/imports/upload",
            headers={"X-Organization-ID": str(seeded_org_id)},
            files={"file": (f"fleet_{idx}.csv", payload, "text/csv")},
        )
        assert resp.status_code == 201
        return resp.json()  # type: ignore[return-value]

    results = await asyncio.gather(*[_upload_one(i) for i in range(4)])
    import_ids = [uuid.UUID(str(r["import_id"])) for r in results]
    assert len(set(import_ids)) == 4

    org_dir = test_settings.staging_dir / str(seeded_org_id)
    assert list(org_dir.glob("*.meta.json.tmp*")) == []

    # 2. Cleanup racing with active column discovery must NOT delete an actively parsed session
    target_id = import_ids[0]
    meta_path = org_dir / f"{target_id}.meta.json"
    meta_json = json.loads(meta_path.read_text(encoding="utf-8"))
    # Expire only by a hair AFTER discovery enters parser, simulated cleanly via barrier inside parser:
    import app.services.import_staging_service as svc_mod

    entered_parser = threading.Event()
    cleanup_done = threading.Event()
    orig_csv_parser = svc_mod.parse_and_discover_csv

    def _barrier_csv_parser(*args: object, **kwargs: object) -> object:
        assert is_import_leased(seeded_org_id, target_id) is True
        entered_parser.set()
        assert cleanup_done.wait(timeout=5.0)
        return orig_csv_parser(*args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(svc_mod, "parse_and_discover_csv", _barrier_csv_parser)

    async def _trigger_race_cleanup() -> None:
        await asyncio.to_thread(entered_parser.wait, 5.0)
        # Force metadata timestamp expired while discovery is paused inside parser
        raw = json.loads(meta_path.read_text(encoding="utf-8"))
        raw["expires_at"] = (datetime.now(timezone.utc) - timedelta(seconds=10)).isoformat()
        meta_path.write_text(json.dumps(raw), encoding="utf-8")
        await asyncio.to_thread(cleanup_expired_org_sessions, test_settings, seeded_org_id)
        cleanup_done.set()

    cols_resp, _ = await asyncio.gather(
        async_client.get(
            f"/api/v1/imports/{target_id}/columns",
            headers={"X-Organization-ID": str(seeded_org_id)},
        ),
        _trigger_race_cleanup(),
    )
    assert cols_resp.status_code == 200
    assert cols_resp.json()["total_rows"] == 1
    assert (org_dir / f"{target_id}.csv").exists()
    assert not is_import_leased(seeded_org_id, target_id)

    # Once discovery completes and lease is released, cleanup deletes the expired session
    cleanup_expired_org_sessions(test_settings, seeded_org_id)
    assert not (org_dir / f"{target_id}.csv").exists()
    assert not meta_path.exists()

    # 3. Corrupt metadata + orphaned data file recovery
    corrupt_id = import_ids[1]
    corrupt_meta = org_dir / f"{corrupt_id}.meta.json"
    corrupt_csv = org_dir / f"{corrupt_id}.csv"
    corrupt_meta.write_text("{truncated-json", encoding="utf-8")
    assert corrupt_csv.exists()

    corrupt_resp = await async_client.get(
        f"/api/v1/imports/{corrupt_id}/columns",
        headers={"X-Organization-ID": str(seeded_org_id)},
    )
    assert corrupt_resp.status_code == 404
    assert not corrupt_meta.exists()
    assert not corrupt_csv.exists()

    # 4. Stale orphaned .part / unreferenced .csv files are swept while freshly pinned files remain
    stale_orphan = org_dir / f"{uuid.uuid4()}.csv.part"
    stale_orphan.write_text("partial", encoding="utf-8")
    old_mtime = time.time() - (test_settings.import_orphan_ttl_seconds + 60)
    os.utime(stale_orphan, (old_mtime, old_mtime))

    pinned_orphan_id = uuid.uuid4()
    pinned_orphan = org_dir / f"{pinned_orphan_id}.csv"
    pinned_orphan.write_text("Device Name\nACTIVE\n", encoding="utf-8")
    os.utime(pinned_orphan, (old_mtime, old_mtime))

    with pin_import_session(seeded_org_id, pinned_orphan_id):
        cleanup_expired_org_sessions(test_settings, seeded_org_id)
        assert not stale_orphan.exists()
        assert pinned_orphan.exists()

    cleanup_expired_org_sessions(test_settings, seeded_org_id)
    assert not pinned_orphan.exists()


def test_csv_parser_concurrent_thread_safety(tmp_path: Path) -> None:
    """Concurrent CSV parses with varying max_cell_length respect individual limits and restore baseline."""
    baseline = csv.field_size_limit()
    small_csv = tmp_path / "small.csv"
    medium_csv = tmp_path / "medium.csv"
    small_csv.write_text("Device Name\n" + ("S" * 40) + "\n", encoding="utf-8")
    medium_csv.write_text("Device Name\n" + ("M" * 150) + "\n", encoding="utf-8")

    def _run_parse(path: Path, max_len: int) -> int:
        res = parse_and_discover_csv(
            path,
            max_rows=50,
            max_columns=5,
            max_cell_length=max_len,
            max_samples_per_column=5,
            max_sample_length=120,
        )
        return res.total_rows

    with ThreadPoolExecutor(max_workers=4) as pool:
        f_ok_small = [pool.submit(_run_parse, small_csv, 60) for _ in range(4)]
        f_ok_med = [pool.submit(_run_parse, medium_csv, 200) for _ in range(4)]
        f_fail_med = [pool.submit(_run_parse, medium_csv, 100) for _ in range(4)]

        for fut in f_ok_small + f_ok_med:
            assert fut.result() == 1
        for fut in f_fail_med:
            with pytest.raises(ImportValidationError):
                fut.result()

    assert csv.field_size_limit() == baseline


def test_xlsx_nested_elements_strict_rels_and_uri_target_traversal(
    tmp_path: Path,
) -> None:
    """Reject nested <row>/<c>, bogus r:id namespaces, and URI-encoded traversal while allowing %20 URIs."""
    def _parse(xlsx_bytes: bytes) -> object:
        p = tmp_path / f"{uuid.uuid4()}.xlsx"
        p.write_bytes(xlsx_bytes)
        try:
            return parse_and_discover_xlsx(
                p,
                max_rows=50,
                max_columns=10,
                max_cell_length=100,
                max_samples_per_column=5,
                max_sample_length=120,
                max_zip_entries=250,
                max_uncompressed_bytes=50 * 1024 * 1024,
                max_compression_ratio=20.0,
                ratio_threshold_bytes=1 * 1024 * 1024,
            )
        finally:
            p.unlink(missing_ok=True)

    base = _build_simple_xlsx({"Endpoints": [["Device Name", "Notes"], ["WIN11-01", "ok"]]})

    def _patch_xlsx(
        edits: dict[str, tuple[str, str]],
        *,
        rename_entry: tuple[str, str] | None = None,
    ) -> bytes:
        out = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(base), "r") as src, zipfile.ZipFile(
            out, "w", compression=zipfile.ZIP_DEFLATED
        ) as dst:
            for item in src.infolist():
                data = src.read(item.filename)
                if item.filename in edits:
                    old, new = edits[item.filename]
                    txt = data.decode("utf-8")
                    assert old in txt
                    data = txt.replace(old, new).encode("utf-8")
                target_name = (
                    rename_entry[1]
                    if rename_entry and item.filename == rename_entry[0]
                    else item.filename
                )
                dst.writestr(target_name, data)
        return out.getvalue()

    # 1. Nested <c> trying to bypass state machine for trailing <f>
    nested_cell_xlsx = _patch_xlsx(
        {
            "xl/worksheets/sheet1.xml": (
                '<c r="B2" t="inlineStr"><is><t>ok</t></is></c>',
                '<c r="B2"><c r="C2"/><f>1+1</f><v>2</v></c>',
            )
        }
    )
    with pytest.raises(ImportValidationError, match="nested cell"):
        _parse(nested_cell_xlsx)

    # 2. Nested <row> element
    nested_row_buf = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(base), "r") as src, zipfile.ZipFile(
        nested_row_buf, "w"
    ) as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename == "xl/worksheets/sheet1.xml":
                txt = data.decode("utf-8").replace(
                    '<row r="2"><c r="A2"',
                    '<row r="2"><row r="3"><c r="A2"',
                ).replace("</sheetData>", "</row></sheetData>")
                data = txt.encode("utf-8")
            dst.writestr(item.filename, data)
    with pytest.raises(ImportValidationError, match="nested row"):
        _parse(nested_row_buf.getvalue())

    # 3. URI-escaped valid worksheet target (worksheets/My%20Sheet.xml -> xl/worksheets/My Sheet.xml)
    uri_ok_xlsx = _patch_xlsx(
        {
            "xl/_rels/workbook.xml.rels": (
                "worksheets/sheet1.xml",
                "worksheets/My%20Sheet.xml",
            )
        },
        rename_entry=("xl/worksheets/sheet1.xml", "xl/worksheets/My Sheet.xml"),
    )
    ok_res = _parse(uri_ok_xlsx)
    assert ok_res.headers == ["Device Name", "Notes"]  # type: ignore[attr-defined]
    assert ok_res.total_rows == 1  # type: ignore[attr-defined]

    # 4. URI-encoded traversal attempts (%2e%2e) rejected strictly
    for bad_target in (
        "%2e%2e/%2e%2e/outside.xml",
        "/%2e%2e/outside.xml",
        "worksheets/%2e%2e/outside.xml",
        "worksheets\\..%5coutside.xml",
    ):
        traversal_xlsx = _patch_xlsx(
            {
                "xl/_rels/workbook.xml.rels": (
                    "worksheets/sheet1.xml",
                    bad_target,
                )
            }
        )
        with pytest.raises(ImportValidationError):
            _parse(traversal_xlsx)

    # 5. Strict r:id relationship namespace rejects spoofed custom namespace id attribute
    spoof_ns_buf = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(base), "r") as src, zipfile.ZipFile(
        spoof_ns_buf, "w"
    ) as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename == "xl/workbook.xml":
                txt = (
                    data.decode("utf-8")
                    .replace(
                        "<workbook ",
                        '<workbook xmlns:foo="urn:spoof" ',
                    )
                    .replace("r:id=", "foo:id=")
                )
                data = txt.encode("utf-8")
            dst.writestr(item.filename, data)
    with pytest.raises(ImportValidationError, match="relationship"):
        _parse(spoof_ns_buf.getvalue())
