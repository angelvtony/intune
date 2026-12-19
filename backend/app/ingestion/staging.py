from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import threading
import time
from typing import IO
import uuid

import anyio
from fastapi import UploadFile

from app.core.config import Settings
from app.ingestion.exceptions import (
    ImportBadRequestError,
    ImportExpiredError,
    ImportNotFoundError,
    ImportTooLargeError,
    ImportUnsupportedMediaError,
    ImportValidationError,
)
from app.models.enums import SourceType

_CONTROL_CHAR_RE = re.compile(r"[\x00-\x1f\x7f]")
_EXTENSION_SOURCE_MAP: dict[str, SourceType] = {
    ".csv": SourceType.CSV_IMPORT,
    ".xlsx": SourceType.EXCEL_IMPORT,
}
_UPLOAD_CHUNK_SIZE = 64 * 1024

# Single-process coordination for metadata writes, active upload/discovery leases, and cleanup.
# Limitation: these in-memory primitives do NOT synchronize across multiple worker processes
# or separate containers sharing a volume. Multi-worker production requires DB-backed sessions.
_STAGING_LOCK = threading.RLock()
_ACTIVE_IMPORT_LEASES: dict[tuple[uuid.UUID, uuid.UUID], int] = {}


@dataclass(slots=True)
class StagedImportMetadata:
    """Organization-scoped metadata for a quarantined staged upload."""

    import_id: uuid.UUID
    organization_id: uuid.UUID
    source_type: SourceType
    source_label: str
    file_size_bytes: int
    source_checksum: str
    storage_filename: str
    created_at: datetime
    expires_at: datetime


@dataclass(slots=True)
class QuarantinedUpload:
    """Handle to a streamed quarantined upload file before promotion/inspection."""

    import_id: uuid.UUID
    organization_id: uuid.UUID
    source_type: SourceType
    source_label: str
    file_size_bytes: int
    source_checksum: str
    storage_filename: str
    file_path: Path

    def cleanup(self) -> None:
        """Delete the quarantined file if it exists."""
        try:
            if self.file_path.exists() and not self.file_path.is_symlink():
                self.file_path.unlink(missing_ok=True)
        except OSError:
            pass


def acquire_import_lease(organization_id: uuid.UUID, import_id: uuid.UUID) -> None:
    """Pin an active staged import so cleanup cannot delete it mid-operation (single-process)."""
    key = (organization_id, import_id)
    with _STAGING_LOCK:
        _ACTIVE_IMPORT_LEASES[key] = _ACTIVE_IMPORT_LEASES.get(key, 0) + 1


def release_import_lease(organization_id: uuid.UUID, import_id: uuid.UUID) -> None:
    """Release an active in-process import lease."""
    key = (organization_id, import_id)
    with _STAGING_LOCK:
        count = _ACTIVE_IMPORT_LEASES.get(key, 0)
        if count <= 1:
            _ACTIVE_IMPORT_LEASES.pop(key, None)
        else:
            _ACTIVE_IMPORT_LEASES[key] = count - 1


def is_import_leased(organization_id: uuid.UUID, import_id: uuid.UUID) -> bool:
    """Return True while an in-process upload or discovery operation holds a lease."""
    with _STAGING_LOCK:
        return _ACTIVE_IMPORT_LEASES.get((organization_id, import_id), 0) > 0


@contextmanager
def pin_import_session(
    organization_id: uuid.UUID, import_id: uuid.UUID
) -> Iterator[None]:
    """Context manager pinning an import session for the duration of an operation."""
    acquire_import_lease(organization_id, import_id)
    try:
        yield
    finally:
        release_import_lease(organization_id, import_id)


def sanitize_display_filename(raw_filename: str | None) -> tuple[str, SourceType]:
    """Extract a safe display filename and validate extension without using it for disk paths."""
    if not raw_filename:
        raise ImportBadRequestError("Uploaded file must include a filename.")

    cleaned = _CONTROL_CHAR_RE.sub("", raw_filename).strip()
    if not cleaned:
        raise ImportBadRequestError("Uploaded filename must not be empty.")

    # Extract basename across both POSIX and Windows separators to neutralize traversal segments.
    basename = cleaned.replace("\\", "/").split("/")[-1].strip()
    if not basename or basename in {".", ".."}:
        raise ImportBadRequestError("Invalid uploaded filename.")

    if len(basename) > 255:
        stem, dot, ext = basename.rpartition(".")
        if dot:
            basename = f"{stem[: max(1, 254 - len(ext))]}.{ext}"
        else:
            basename = basename[:255]

    extension = Path(basename).suffix.lower()
    source_type = _EXTENSION_SOURCE_MAP.get(extension)
    if source_type is None:
        raise ImportUnsupportedMediaError(
            "Unsupported file type. Only .csv and .xlsx files are accepted."
        )

    return basename, source_type


def _restrict_permissions(path: Path) -> None:
    """Apply restrictive 0o600 permissions where supported.

    Note: On POSIX systems this limits owner read/write mode bits. On Windows,
    os.chmod(0o600) only adjusts the legacy read-only attribute and does NOT
    configure NTFS ACLs; host directory NTFS ACLs must protect STAGING_DIR.
    """
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def _ensure_safe_org_staging_dir(
    staging_root: Path, organization_id: uuid.UUID
) -> Path:
    resolved_root = staging_root.resolve()
    if resolved_root.exists() and resolved_root.is_symlink():
        raise ImportValidationError("Staging root configuration is invalid.")
    resolved_root.mkdir(parents=True, exist_ok=True)

    org_dir = resolved_root / str(organization_id)
    if org_dir.exists() and org_dir.is_symlink():
        raise ImportValidationError("Organization staging directory is invalid.")
    org_dir.mkdir(parents=False, exist_ok=True)

    resolved_org_dir = org_dir.resolve()
    if resolved_org_dir.parent != resolved_root:
        raise ImportValidationError("Invalid staging directory containment.")
    return resolved_org_dir


def _assert_contained_file(org_dir: Path, filename: str) -> Path:
    candidate = org_dir / filename
    if candidate.is_symlink():
        raise ImportValidationError("Symlinks are not permitted inside staging.")
    resolved = candidate.resolve()
    if resolved.parent != org_dir.resolve():
        raise ImportValidationError("Staging path containment check failed.")
    return resolved


def _safe_unlink_if_regular(path: Path) -> None:
    try:
        if path.exists() and not path.is_symlink() and path.is_file():
            path.unlink(missing_ok=True)
    except OSError:
        pass


def _purge_session_artifacts(
    org_dir: Path,
    organization_id: uuid.UUID,
    import_id: uuid.UUID,
    *,
    storage_filename: str | None = None,
) -> bool:
    """Remove staged data and metadata files for import_id if not actively leased."""
    with _STAGING_LOCK:
        if is_import_leased(organization_id, import_id):
            return False

        candidates: list[Path] = [org_dir / f"{import_id}.meta.json"]
        if storage_filename:
            safe_name = Path(storage_filename.replace("\\", "/")).name
            if safe_name:
                candidates.append(org_dir / safe_name)
        candidates.extend(
            [
                org_dir / f"{import_id}.csv",
                org_dir / f"{import_id}.xlsx",
                org_dir / f"{import_id}.csv.part",
                org_dir / f"{import_id}.xlsx.part",
            ]
        )
        for candidate in candidates:
            try:
                contained = _assert_contained_file(org_dir, candidate.name)
            except ImportValidationError:
                continue
            _safe_unlink_if_regular(contained)
        return True


def _parse_metadata_dict(
    raw: object, expected_org_id: uuid.UUID
) -> StagedImportMetadata:
    if not isinstance(raw, dict):
        raise ValueError("Metadata payload must be a JSON object.")

    import_id = uuid.UUID(str(raw["import_id"]))
    org_id = uuid.UUID(str(raw["organization_id"]))
    if org_id != expected_org_id:
        raise ValueError("Metadata organization mismatch.")

    source_type = SourceType(str(raw["source_type"]))
    source_label = str(raw["source_label"])
    file_size_bytes = int(raw["file_size_bytes"])
    if file_size_bytes < 0:
        raise ValueError("Negative file size in metadata.")

    source_checksum = str(raw["source_checksum"])
    storage_filename = str(raw["storage_filename"])
    expected_ext = ".csv" if source_type == SourceType.CSV_IMPORT else ".xlsx"
    if storage_filename != f"{import_id}{expected_ext}":
        raise ValueError("Unexpected storage filename in metadata.")

    created_at = datetime.fromisoformat(str(raw["created_at"]))
    expires_at = datetime.fromisoformat(str(raw["expires_at"]))
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    return StagedImportMetadata(
        import_id=import_id,
        organization_id=org_id,
        source_type=source_type,
        source_label=source_label,
        file_size_bytes=file_size_bytes,
        source_checksum=source_checksum,
        storage_filename=storage_filename,
        created_at=created_at,
        expires_at=expires_at,
    )


def cleanup_expired_org_sessions(
    settings: Settings, organization_id: uuid.UUID
) -> None:
    """Remove expired, malformed, and stale orphaned staging files for an organization."""
    resolved_root = settings.staging_dir.resolve()
    org_dir = resolved_root / str(organization_id)
    if not org_dir.exists() or org_dir.is_symlink():
        return

    now = datetime.now(timezone.utc)
    now_ts = time.time()
    orphan_ttl = settings.import_orphan_ttl_seconds

    with _STAGING_LOCK:
        active_meta_ids: set[uuid.UUID] = set()

        for meta_path in list(org_dir.glob("*.meta.json")):
            if meta_path.is_symlink():
                continue

            stem_id_str = meta_path.name.removesuffix(".meta.json")
            try:
                stem_uuid = uuid.UUID(stem_id_str)
            except ValueError:
                stem_uuid = None

            try:
                payload = json.loads(meta_path.read_text(encoding="utf-8"))
                metadata = _parse_metadata_dict(payload, organization_id)
                if stem_uuid is not None and metadata.import_id != stem_uuid:
                    raise ValueError("Metadata filename/ID mismatch.")
            except Exception:
                # Corrupt, incomplete, or mismatched metadata: clean up artifacts unless leased.
                if stem_uuid is not None:
                    _purge_session_artifacts(org_dir, organization_id, stem_uuid)
                else:
                    _safe_unlink_if_regular(meta_path)
                continue

            if metadata.expires_at <= now:
                deleted = _purge_session_artifacts(
                    org_dir,
                    organization_id,
                    metadata.import_id,
                    storage_filename=metadata.storage_filename,
                )
                if not deleted:
                    active_meta_ids.add(metadata.import_id)
            else:
                active_meta_ids.add(metadata.import_id)

        # Sweep stale orphaned data, .part, and .tmp files with no corresponding metadata.
        for entry in list(org_dir.iterdir()):
            if entry.is_symlink() or not entry.is_file():
                continue
            if entry.name.endswith(".meta.json"):
                continue

            prefix = entry.name.split(".", 1)[0]
            try:
                file_uuid = uuid.UUID(prefix)
            except ValueError:
                file_uuid = None

            if file_uuid is not None and (
                file_uuid in active_meta_ids
                or is_import_leased(organization_id, file_uuid)
            ):
                continue

            try:
                age_seconds = now_ts - entry.stat().st_mtime
            except OSError:
                continue

            if age_seconds >= orphan_ttl:
                _safe_unlink_if_regular(entry)


def _prepare_quarantine_paths(
    settings: Settings, organization_id: uuid.UUID, source_type: SourceType
) -> tuple[uuid.UUID, Path, Path, Path, IO[bytes]]:
    org_dir = _ensure_safe_org_staging_dir(settings.staging_dir, organization_id)
    cleanup_expired_org_sessions(settings, organization_id)

    import_id = uuid.uuid4()
    acquire_import_lease(organization_id, import_id)
    extension = ".csv" if source_type == SourceType.CSV_IMPORT else ".xlsx"
    part_filename = f"{import_id}{extension}.part"
    final_filename = f"{import_id}{extension}"

    try:
        part_path = _assert_contained_file(org_dir, part_filename)
        final_path = _assert_contained_file(org_dir, final_filename)
        out_file = part_path.open("wb")
        _restrict_permissions(part_path)
    except Exception:
        release_import_lease(organization_id, import_id)
        raise

    return import_id, part_path, final_path, org_dir, out_file


def _finalize_quarantine_file(
    out_file: IO[bytes] | None, part_path: Path, final_path: Path
) -> None:
    if out_file is not None and not out_file.closed:
        out_file.close()
    part_path.replace(final_path)
    _restrict_permissions(final_path)


def _cleanup_failed_quarantine(
    out_file: IO[bytes] | None, part_path: Path, final_path: Path
) -> None:
    try:
        if out_file is not None and not out_file.closed:
            out_file.close()
    except OSError:
        pass
    _safe_unlink_if_regular(part_path)
    _safe_unlink_if_regular(final_path)


async def stream_upload_to_quarantine(
    upload_file: UploadFile,
    organization_id: uuid.UUID,
    settings: Settings,
    *,
    limiter: anyio.CapacityLimiter | None = None,
) -> QuarantinedUpload:
    """Stream an UploadFile to a UUID-named quarantine file with byte limits and SHA-256.

    Acquires an in-process lease on the returned import_id; callers must release it
    via release_import_lease(organization_id, import_id) after staging/parsing completes.
    """
    source_label, source_type = sanitize_display_filename(upload_file.filename)
    import_id, part_path, final_path, _, out_file = await anyio.to_thread.run_sync(
        _prepare_quarantine_paths,
        settings,
        organization_id,
        source_type,
        limiter=limiter,
    )

    digest = hashlib.sha256()
    total_bytes = 0
    max_bytes = settings.import_max_upload_bytes
    promoted = False

    try:
        while True:
            chunk = await upload_file.read(_UPLOAD_CHUNK_SIZE)
            if not chunk:
                break
            total_bytes += len(chunk)
            if total_bytes > max_bytes:
                raise ImportTooLargeError(
                    f"Uploaded file exceeds maximum allowed size ({max_bytes} bytes)."
                )
            digest.update(chunk)
            await anyio.to_thread.run_sync(out_file.write, chunk, limiter=limiter)

        if total_bytes == 0:
            raise ImportValidationError("Uploaded file is empty.")

        await anyio.to_thread.run_sync(
            _finalize_quarantine_file,
            out_file,
            part_path,
            final_path,
            limiter=limiter,
        )
        promoted = True
    except BaseException:
        try:
            with anyio.CancelScope(shield=True):
                await anyio.to_thread.run_sync(
                    _cleanup_failed_quarantine,
                    out_file,
                    part_path,
                    final_path,
                    limiter=limiter,
                )
        finally:
            release_import_lease(organization_id, import_id)
        raise

    assert promoted
    return QuarantinedUpload(
        import_id=import_id,
        organization_id=organization_id,
        source_type=source_type,
        source_label=source_label,
        file_size_bytes=total_bytes,
        source_checksum=digest.hexdigest(),
        storage_filename=final_path.name,
        file_path=final_path,
    )


def save_staged_metadata(
    quarantined: QuarantinedUpload,
    settings: Settings,
) -> StagedImportMetadata:
    """Atomically persist organization-scoped staging metadata after parsing passes."""
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(seconds=settings.import_session_ttl_seconds)

    metadata = StagedImportMetadata(
        import_id=quarantined.import_id,
        organization_id=quarantined.organization_id,
        source_type=quarantined.source_type,
        source_label=quarantined.source_label,
        file_size_bytes=quarantined.file_size_bytes,
        source_checksum=quarantined.source_checksum,
        storage_filename=quarantined.storage_filename,
        created_at=now,
        expires_at=expires_at,
    )
    serialized = {
        "import_id": str(metadata.import_id),
        "organization_id": str(metadata.organization_id),
        "source_type": metadata.source_type.value,
        "source_label": metadata.source_label,
        "file_size_bytes": metadata.file_size_bytes,
        "source_checksum": metadata.source_checksum,
        "storage_filename": metadata.storage_filename,
        "created_at": metadata.created_at.isoformat(),
        "expires_at": metadata.expires_at.isoformat(),
    }
    payload_bytes = json.dumps(serialized).encode("utf-8")

    with _STAGING_LOCK:
        org_dir = _ensure_safe_org_staging_dir(
            settings.staging_dir, quarantined.organization_id
        )
        meta_path = _assert_contained_file(org_dir, f"{quarantined.import_id}.meta.json")
        tmp_meta_path = _assert_contained_file(
            org_dir, f"{quarantined.import_id}.meta.json.tmp.{uuid.uuid4().hex[:8]}"
        )
        try:
            with tmp_meta_path.open("wb") as tmp_file:
                _restrict_permissions(tmp_meta_path)
                tmp_file.write(payload_bytes)
                tmp_file.flush()
                os.fsync(tmp_file.fileno())
            tmp_meta_path.replace(meta_path)
            _restrict_permissions(meta_path)
        except Exception:
            _safe_unlink_if_regular(tmp_meta_path)
            raise

    return metadata


def load_staged_import(
    import_id: uuid.UUID,
    organization_id: uuid.UUID,
    settings: Settings,
    *,
    acquire_lease: bool = False,
) -> tuple[StagedImportMetadata, Path]:
    """Load organization-scoped staged import metadata and optional active lease atomically."""
    resolved_root = settings.staging_dir.resolve()
    org_dir = resolved_root / str(organization_id)
    if not org_dir.exists() or org_dir.is_symlink():
        raise ImportNotFoundError("Import session was not found.")

    resolved_org_dir = org_dir.resolve()
    if resolved_org_dir.parent != resolved_root:
        raise ImportNotFoundError("Import session was not found.")

    with _STAGING_LOCK:
        meta_path = _assert_contained_file(resolved_org_dir, f"{import_id}.meta.json")
        if not meta_path.exists():
            raise ImportNotFoundError("Import session was not found.")

        try:
            raw = json.loads(meta_path.read_text(encoding="utf-8"))
            metadata = _parse_metadata_dict(raw, organization_id)
            if metadata.import_id != import_id:
                raise ValueError("Metadata import_id mismatch.")
        except Exception as exc:
            _purge_session_artifacts(resolved_org_dir, organization_id, import_id)
            raise ImportNotFoundError("Import session metadata is unreadable.") from exc

        data_path = _assert_contained_file(resolved_org_dir, metadata.storage_filename)

        if metadata.expires_at <= datetime.now(timezone.utc):
            _purge_session_artifacts(
                resolved_org_dir,
                organization_id,
                import_id,
                storage_filename=metadata.storage_filename,
            )
            raise ImportExpiredError("Import session has expired.")

        if not data_path.exists():
            _purge_session_artifacts(
                resolved_org_dir,
                organization_id,
                import_id,
                storage_filename=metadata.storage_filename,
            )
            raise ImportNotFoundError("Import session data is no longer available.")

        if acquire_lease:
            acquire_import_lease(organization_id, import_id)

        return metadata, data_path
