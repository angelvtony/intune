from collections.abc import AsyncIterator
from datetime import datetime, timezone
from pathlib import Path
import uuid

from alembic import command
from alembic.config import Config
from pydantic import ValidationError
import pytest
from sqlalchemy import create_engine, delete, inspect, select
from sqlalchemy.exc import IntegrityError

from app.core.config import Settings, get_settings
from app.db.base import Base
from app.db.session import dispose_engine, get_engine, get_session_factory
from app.ingestion import (
    CsvImportAdapter,
    ExcelImportAdapter,
    IngestionRequest,
    IntuneGraphAdapter,
)
from app.models import (
    BatchStatus,
    CorrelationConfidence,
    Device,
    DeviceComplianceState,
    DeviceManagementState,
    DeviceOwnershipType,
    DevicePatchStatus,
    DeviceSourceRecord,
    IdentityReviewStatus,
    IngestionBatch,
    Organization,
    PatchClassification,
    PatchInstallStatus,
    PatchSeverity,
    PatchUpdate,
    PatchUpdateSourceRecord,
    SourceType,
)
from app.schemas.fleet import (
    DevicePatchStatusRead,
    DeviceRead,
    DeviceSourceRecordRead,
    IngestionBatchRead,
    OrganizationRead,
    PatchUpdateRead,
    PatchUpdateSourceRecordRead,
)
from app.schemas.ingestion import (
    CsvDevicePatchStatusRowInput,
    CsvDeviceRowInput,
    CsvPatchRowInput,
    ExcelDeviceRowInput,
    IntuneDeviceRecordInput,
    IntunePatchStatusInput,
    derive_canonical_update_key,
    derive_patch_identity_status,
    neutralize_spreadsheet_cell,
)


@pytest.fixture
async def fleet_db(test_settings: Settings) -> AsyncIterator[None]:
    """Initialize all fleet tables on the isolated test SQLite database."""
    assert test_settings.environment == "test"
    await dispose_engine()
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await dispose_engine()


async def test_canonical_device_with_multiple_source_records_and_utc_serialization(
    fleet_db: None,
) -> None:
    """Verify one canonical Device can hold Intune, CSV, and Excel source records and serialize UTC Z timestamps."""
    session_factory = get_session_factory()
    first_seen = datetime(2026, 11, 29, 9, 30, 0, tzinfo=timezone.utc)
    second_seen = datetime(2026, 11, 30, 14, 45, 0, tzinfo=timezone.utc)

    async with session_factory() as session:
        org = Organization(
            slug="contoso-prod",
            name="Contoso Corporation",
            entra_tenant_id="11111111-2222-3333-4444-555555555555",
        )
        csv_batch = IngestionBatch(
            organization=org,
            source_type=SourceType.CSV_IMPORT,
            status=BatchStatus.COMPLETED,
            source_label="onboarding-fleet.csv",
            source_checksum="a" * 64,
            started_at=first_seen,
            completed_at=first_seen,
            records_read=1,
            records_created=1,
        )
        intune_batch = IngestionBatch(
            organization=org,
            source_type=SourceType.INTUNE_GRAPH,
            status=BatchStatus.COMPLETED,
            source_label="intune-sync-01",
            started_at=second_seen,
            completed_at=second_seen,
            records_read=1,
            records_updated=1,
        )
        excel_batch = IngestionBatch(
            organization=org,
            source_type=SourceType.EXCEL_IMPORT,
            status=BatchStatus.COMPLETED,
            source_label="audit-sheet.xlsx",
            source_checksum="b" * 64,
            started_at=second_seen,
            completed_at=second_seen,
            records_read=1,
            records_updated=1,
        )
        session.add_all([org, csv_batch, intune_batch, excel_batch])
        await session.flush()

        device = Device(
            organization_id=org.id,
            first_ingestion_batch_id=csv_batch.id,
            last_ingestion_batch_id=intune_batch.id,
            primary_source_type=SourceType.INTUNE_GRAPH,
            identity_status=IdentityReviewStatus.VERIFIED,
            first_ingested_at=first_seen,
            last_ingested_at=second_seen,
            device_name="WIN11-FIN-01",
            azure_ad_device_id="aad-dev-001",
            serial_number="SN-10001",
            manufacturer="Lenovo",
            model="ThinkPad T14 Gen 4",
            os_name="Windows 11 Enterprise",
            os_version="23H2",
            os_build="22631.4317",
            os_architecture="x64",
            management_state=DeviceManagementState.MANAGED,
            compliance_state=DeviceComplianceState.COMPLIANT,
            ownership_type=DeviceOwnershipType.CORPORATE,
            update_ring="Broad-Ring",
            enrolled_at=first_seen,
            last_check_in_at=second_seen,
        )
        session.add(device)
        await session.flush()

        src_csv = DeviceSourceRecord(
            organization_id=org.id,
            device_id=device.id,
            ingestion_batch_id=csv_batch.id,
            source_type=SourceType.CSV_IMPORT,
            source_record_id="csv-row-001",
            first_ingested_at=first_seen,
            last_ingested_at=first_seen,
            source_updated_at=first_seen,
            source_device_name="WIN11-FIN-01-OLD",
            source_azure_ad_device_id="aad-dev-001",
            source_serial_number="SN-10001",
            correlation_confidence=CorrelationConfidence.HIGH,
        )
        src_intune = DeviceSourceRecord(
            organization_id=org.id,
            device_id=device.id,
            ingestion_batch_id=intune_batch.id,
            source_type=SourceType.INTUNE_GRAPH,
            source_record_id="intune-guid-001",
            first_ingested_at=second_seen,
            last_ingested_at=second_seen,
            source_updated_at=second_seen,
            source_device_name="WIN11-FIN-01",
            source_azure_ad_device_id="aad-dev-001",
            source_serial_number="SN-10001",
            correlation_confidence=CorrelationConfidence.AUTHORITATIVE,
        )
        src_excel = DeviceSourceRecord(
            organization_id=org.id,
            device_id=device.id,
            ingestion_batch_id=excel_batch.id,
            source_type=SourceType.EXCEL_IMPORT,
            source_record_id=None,
            first_ingested_at=second_seen,
            last_ingested_at=second_seen,
            source_device_name="WIN11-FIN-01",
            source_azure_ad_device_id="aad-dev-001",
            correlation_confidence=CorrelationConfidence.HIGH,
        )
        session.add_all([src_csv, src_intune, src_excel])
        await session.commit()

        # Re-read from SQLite (which strips tzinfo) and verify UTC ISO 8601 'Z' serialization.
        loaded_device = (
            await session.execute(select(Device).where(Device.id == device.id))
        ).scalar_one()
        loaded_sources = (
            await session.execute(
                select(DeviceSourceRecord).where(
                    DeviceSourceRecord.device_id == device.id
                )
            )
        ).scalars().all()

        assert len(loaded_sources) == 3
        org_json = OrganizationRead.model_validate(org).model_dump(mode="json")
        batch_json = IngestionBatchRead.model_validate(intune_batch).model_dump(
            mode="json"
        )
        device_dto = DeviceRead.model_validate(loaded_device)
        device_json = device_dto.model_dump(mode="json")
        src_json = DeviceSourceRecordRead.model_validate(loaded_sources[0]).model_dump(
            mode="json"
        )

        assert org_json["created_at"].endswith("Z")
        assert batch_json["started_at"] == "2026-11-30T14:45:00Z"
        assert device_dto.first_ingested_at.tzinfo == timezone.utc
        assert device_json["first_ingested_at"] == "2026-11-29T09:30:00Z"
        assert device_json["last_ingested_at"] == "2026-11-30T14:45:00Z"
        assert src_json["first_ingested_at"].endswith("Z")


async def test_duplicate_source_record_and_missing_source_identifiers(
    fleet_db: None,
) -> None:
    """Reject duplicate keyed source records while permitting multiple unkeyed CSV/Excel source records."""
    session_factory = get_session_factory()

    async with session_factory() as session:
        org = Organization(slug="fabrikam", name="Fabrikam Inc.")
        batch = IngestionBatch(
            organization=org,
            source_type=SourceType.CSV_IMPORT,
            status=BatchStatus.COMPLETED,
        )
        session.add_all([org, batch])
        await session.flush()

        d1 = Device(
            organization_id=org.id,
            first_ingestion_batch_id=batch.id,
            last_ingestion_batch_id=batch.id,
            primary_source_type=SourceType.CSV_IMPORT,
            device_name="CSV-HOST-A",
        )
        d2 = Device(
            organization_id=org.id,
            first_ingestion_batch_id=batch.id,
            last_ingestion_batch_id=batch.id,
            primary_source_type=SourceType.CSV_IMPORT,
            device_name="CSV-HOST-B",
        )
        session.add_all([d1, d2])
        await session.flush()

        # Multiple unkeyed source records (source_record_id=None) must be allowed.
        unkeyed_1 = DeviceSourceRecord(
            organization_id=org.id,
            device_id=d1.id,
            ingestion_batch_id=batch.id,
            source_type=SourceType.CSV_IMPORT,
            source_record_id=None,
            source_device_name="CSV-HOST-A",
            correlation_confidence=CorrelationConfidence.UNCORRELATED,
        )
        unkeyed_2 = DeviceSourceRecord(
            organization_id=org.id,
            device_id=d2.id,
            ingestion_batch_id=batch.id,
            source_type=SourceType.CSV_IMPORT,
            source_record_id=None,
            source_device_name="CSV-HOST-B",
            correlation_confidence=CorrelationConfidence.UNCORRELATED,
        )
        keyed_1 = DeviceSourceRecord(
            organization_id=org.id,
            device_id=d1.id,
            ingestion_batch_id=batch.id,
            source_type=SourceType.CSV_IMPORT,
            source_record_id="csv-key-100",
            source_device_name="CSV-HOST-A",
        )
        session.add_all([unkeyed_1, unkeyed_2, keyed_1])
        await session.commit()

        # Duplicate (organization_id, source_type, source_record_id) must fail.
        duplicate_keyed = DeviceSourceRecord(
            organization_id=org.id,
            device_id=d2.id,
            ingestion_batch_id=batch.id,
            source_type=SourceType.CSV_IMPORT,
            source_record_id="csv-key-100",
            source_device_name="CSV-HOST-B",
        )
        session.add(duplicate_keyed)
        with pytest.raises(IntegrityError):
            await session.commit()
        await session.rollback()


async def test_ambiguous_identity_correlation_kept_separate(
    fleet_db: None,
) -> None:
    """Devices sharing non-unique device_name or unverified serial remain separate when flagged for review."""
    session_factory = get_session_factory()

    async with session_factory() as session:
        org = Organization(slug="northwind", name="Northwind Traders")
        batch = IngestionBatch(
            organization=org,
            source_type=SourceType.EXCEL_IMPORT,
            status=BatchStatus.COMPLETED_WITH_ERRORS,
            records_read=2,
            records_created=2,
            records_conflicted=1,
            error_summary="Ambiguous serial/hostname correlation flagged for review.",
        )
        session.add_all([org, batch])
        await session.flush()

        dev_a = Device(
            organization_id=org.id,
            first_ingestion_batch_id=batch.id,
            last_ingestion_batch_id=batch.id,
            primary_source_type=SourceType.EXCEL_IMPORT,
            identity_status=IdentityReviewStatus.AMBIGUOUS,
            device_name="SHARED-VM-01",
            serial_number="VM-SHARED-SN",
        )
        dev_b = Device(
            organization_id=org.id,
            first_ingestion_batch_id=batch.id,
            last_ingestion_batch_id=batch.id,
            primary_source_type=SourceType.EXCEL_IMPORT,
            identity_status=IdentityReviewStatus.NEEDS_REVIEW,
            device_name="SHARED-VM-01",
            serial_number="VM-SHARED-SN",
        )
        session.add_all([dev_a, dev_b])
        await session.flush()

        src_a = DeviceSourceRecord(
            organization_id=org.id,
            device_id=dev_a.id,
            ingestion_batch_id=batch.id,
            source_type=SourceType.EXCEL_IMPORT,
            source_record_id="row-1",
            source_device_name="SHARED-VM-01",
            source_serial_number="VM-SHARED-SN",
            correlation_confidence=CorrelationConfidence.AMBIGUOUS,
            correlation_note="Duplicate hostname and unverified VM serial.",
        )
        src_b = DeviceSourceRecord(
            organization_id=org.id,
            device_id=dev_b.id,
            ingestion_batch_id=batch.id,
            source_type=SourceType.EXCEL_IMPORT,
            source_record_id="row-2",
            source_device_name="SHARED-VM-01",
            source_serial_number="VM-SHARED-SN",
            correlation_confidence=CorrelationConfidence.AMBIGUOUS,
            correlation_note="Kept separate pending operator review.",
        )
        session.add_all([src_a, src_b])
        await session.commit()

        devices = (
            await session.execute(select(Device).where(Device.organization_id == org.id))
        ).scalars().all()
        assert len(devices) == 2
        assert {d.identity_status for d in devices} == {
            IdentityReviewStatus.AMBIGUOUS,
            IdentityReviewStatus.NEEDS_REVIEW,
        }


async def test_canonical_patch_across_sources_and_non_kb_updates(
    fleet_db: None,
) -> None:
    """Verify same KB update converges onto one canonical PatchUpdate with multiple source records."""
    session_factory = get_session_factory()
    now = datetime(2026, 11, 30, 15, 0, 0, tzinfo=timezone.utc)

    async with session_factory() as session:
        org = Organization(slug="adventure", name="Adventure Works")
        csv_batch = IngestionBatch(
            organization=org,
            source_type=SourceType.CSV_IMPORT,
            status=BatchStatus.COMPLETED,
        )
        intune_batch = IngestionBatch(
            organization=org,
            source_type=SourceType.INTUNE_GRAPH,
            status=BatchStatus.COMPLETED,
        )
        session.add_all([org, csv_batch, intune_batch])
        await session.flush()

        kb_key = derive_canonical_update_key(
            "kb5044285", SourceType.CSV_IMPORT, None
        )
        assert kb_key == "kb:KB5044285"
        assert (
            derive_canonical_update_key("KB5044285", SourceType.INTUNE_GRAPH, "graph-id")
            == kb_key
        )
        assert (
            derive_patch_identity_status("kb5044285", None)
            == IdentityReviewStatus.VERIFIED
        )

        patch = PatchUpdate(
            organization_id=org.id,
            first_ingestion_batch_id=csv_batch.id,
            last_ingestion_batch_id=intune_batch.id,
            primary_source_type=SourceType.INTUNE_GRAPH,
            identity_status=derive_patch_identity_status("kb5044285", None),
            canonical_update_key=kb_key,
            kb_number="KB5044285",
            title="2024-10 Cumulative Update for Windows 11",
            classification=PatchClassification.CUMULATIVE,
            severity=PatchSeverity.CRITICAL,
            first_ingested_at=now,
            last_ingested_at=now,
        )
        # Keyed non-KB update retains deterministic source-scoped ext key.
        non_kb_key_1 = derive_canonical_update_key(
            None, SourceType.INTUNE_GRAPH, "drv-intel-01"
        )
        assert non_kb_key_1 == "ext:intune_graph:drv-intel-01"
        assert (
            derive_patch_identity_status(None, "drv-intel-01")
            == IdentityReviewStatus.VERIFIED
        )

        # Unkeyed non-KB update receives a conservative provisional key.
        non_kb_key_2 = derive_canonical_update_key(None, SourceType.CSV_IMPORT, None)
        assert non_kb_key_2.startswith("provisional:csv_import:")
        assert derive_patch_identity_status(None, None) == IdentityReviewStatus.NEEDS_REVIEW

        patch_no_kb_1 = PatchUpdate(
            organization_id=org.id,
            first_ingestion_batch_id=intune_batch.id,
            last_ingestion_batch_id=intune_batch.id,
            primary_source_type=SourceType.INTUNE_GRAPH,
            identity_status=IdentityReviewStatus.VERIFIED,
            canonical_update_key=non_kb_key_1,
            kb_number=None,
            title="Intel Display Driver",
        )
        patch_no_kb_2 = PatchUpdate(
            organization_id=org.id,
            first_ingestion_batch_id=csv_batch.id,
            last_ingestion_batch_id=csv_batch.id,
            primary_source_type=SourceType.CSV_IMPORT,
            identity_status=IdentityReviewStatus.NEEDS_REVIEW,
            canonical_update_key=non_kb_key_2,
            kb_number=None,
            title="Realtek Audio Driver",
        )
        session.add_all([patch, patch_no_kb_1, patch_no_kb_2])
        await session.flush()

        patch_src_csv = PatchUpdateSourceRecord(
            organization_id=org.id,
            patch_update_id=patch.id,
            ingestion_batch_id=csv_batch.id,
            source_type=SourceType.CSV_IMPORT,
            source_record_id="csv-kb-5044285",
            source_kb_number="KB5044285",
            source_title="Oct Cumulative Update (CSV)",
            first_ingested_at=now,
            last_ingested_at=now,
        )
        patch_src_intune = PatchUpdateSourceRecord(
            organization_id=org.id,
            patch_update_id=patch.id,
            ingestion_batch_id=intune_batch.id,
            source_type=SourceType.INTUNE_GRAPH,
            source_record_id="graph-wu-5044285",
            source_kb_number="KB5044285",
            source_title="2024-10 Cumulative Update for Windows 11",
            first_ingested_at=now,
            last_ingested_at=now,
        )
        session.add_all([patch_src_csv, patch_src_intune])
        await session.commit()

        patch_dto = PatchUpdateRead.model_validate(patch).model_dump(mode="json")
        src_dto = PatchUpdateSourceRecordRead.model_validate(patch_src_csv).model_dump(
            mode="json"
        )
        assert patch_dto["kb_number"] == "KB5044285"
        assert patch_dto["identity_status"] == IdentityReviewStatus.VERIFIED.value
        assert patch_dto["first_ingested_at"] == "2026-11-30T15:00:00Z"
        assert src_dto["source_kb_number"] == "KB5044285"

        # Duplicate KB within the same organization must fail.
        dup_kb = PatchUpdate(
            organization_id=org.id,
            first_ingestion_batch_id=intune_batch.id,
            last_ingestion_batch_id=intune_batch.id,
            primary_source_type=SourceType.INTUNE_GRAPH,
            canonical_update_key="kb:KB5044285-alt",
            kb_number="KB5044285",
            title="Duplicate KB",
        )
        session.add(dup_kb)
        with pytest.raises(IntegrityError):
            await session.commit()
        await session.rollback()


async def test_provisional_non_kb_updates_never_merge_by_title_and_reject_duplicate_ext_ids(
    fleet_db: None,
) -> None:
    """Identical or similar non-KB titles across sources stay separate provisional records, while duplicate source IDs fail."""
    session_factory = get_session_factory()

    async with session_factory() as session:
        org = Organization(slug="contoso-patches", name="Contoso Patches")
        csv_batch = IngestionBatch(
            organization=org,
            source_type=SourceType.CSV_IMPORT,
            status=BatchStatus.COMPLETED,
        )
        excel_batch = IngestionBatch(
            organization=org,
            source_type=SourceType.EXCEL_IMPORT,
            status=BatchStatus.COMPLETED,
        )
        intune_batch = IngestionBatch(
            organization=org,
            source_type=SourceType.INTUNE_GRAPH,
            status=BatchStatus.COMPLETED,
        )
        session.add_all([org, csv_batch, excel_batch, intune_batch])
        await session.flush()

        # 1. Identical titles from different sources without KB/ID get distinct provisional keys.
        shared_title = "Intel Corporation - Display - 31.0.101.5186"
        key_csv = derive_canonical_update_key(None, SourceType.CSV_IMPORT, None)
        key_excel = derive_canonical_update_key(None, SourceType.EXCEL_IMPORT, None)
        key_intune_unkeyed = derive_canonical_update_key(
            None, SourceType.INTUNE_GRAPH, None
        )
        # 2. Slightly different title for the same conceptual update also stays separate.
        variant_title = "Intel Corp Display Driver 31.0.101.5186"
        key_csv_variant = derive_canonical_update_key(None, SourceType.CSV_IMPORT, None)

        assert len({key_csv, key_excel, key_intune_unkeyed, key_csv_variant}) == 4
        assert not key_csv.startswith("title:")

        prov_csv = PatchUpdate(
            organization_id=org.id,
            first_ingestion_batch_id=csv_batch.id,
            last_ingestion_batch_id=csv_batch.id,
            primary_source_type=SourceType.CSV_IMPORT,
            identity_status=derive_patch_identity_status(None, None),
            canonical_update_key=key_csv,
            kb_number=None,
            title=shared_title,
        )
        prov_excel = PatchUpdate(
            organization_id=org.id,
            first_ingestion_batch_id=excel_batch.id,
            last_ingestion_batch_id=excel_batch.id,
            primary_source_type=SourceType.EXCEL_IMPORT,
            identity_status=derive_patch_identity_status(None, None),
            canonical_update_key=key_excel,
            kb_number=None,
            title=shared_title,
        )
        prov_variant = PatchUpdate(
            organization_id=org.id,
            first_ingestion_batch_id=csv_batch.id,
            last_ingestion_batch_id=csv_batch.id,
            primary_source_type=SourceType.CSV_IMPORT,
            identity_status=derive_patch_identity_status(None, None),
            canonical_update_key=key_csv_variant,
            kb_number=None,
            title=variant_title,
        )
        # 3. Reliable external ID stays isolated per source_type.
        ext_intune = PatchUpdate(
            organization_id=org.id,
            first_ingestion_batch_id=intune_batch.id,
            last_ingestion_batch_id=intune_batch.id,
            primary_source_type=SourceType.INTUNE_GRAPH,
            identity_status=derive_patch_identity_status(None, "wu-drv-5186"),
            canonical_update_key=derive_canonical_update_key(
                None, SourceType.INTUNE_GRAPH, "wu-drv-5186"
            ),
            kb_number=None,
            title=shared_title,
        )
        ext_csv_same_id = PatchUpdate(
            organization_id=org.id,
            first_ingestion_batch_id=csv_batch.id,
            last_ingestion_batch_id=csv_batch.id,
            primary_source_type=SourceType.CSV_IMPORT,
            identity_status=derive_patch_identity_status(None, "wu-drv-5186"),
            canonical_update_key=derive_canonical_update_key(
                None, SourceType.CSV_IMPORT, "wu-drv-5186"
            ),
            kb_number=None,
            title=shared_title,
        )
        session.add_all(
            [prov_csv, prov_excel, prov_variant, ext_intune, ext_csv_same_id]
        )
        await session.flush()

        src_prov_csv = PatchUpdateSourceRecord(
            organization_id=org.id,
            patch_update_id=prov_csv.id,
            ingestion_batch_id=csv_batch.id,
            source_type=SourceType.CSV_IMPORT,
            source_record_id=None,
            source_kb_number=None,
            source_title=shared_title,
        )
        src_prov_excel = PatchUpdateSourceRecord(
            organization_id=org.id,
            patch_update_id=prov_excel.id,
            ingestion_batch_id=excel_batch.id,
            source_type=SourceType.EXCEL_IMPORT,
            source_record_id=None,
            source_kb_number=None,
            source_title=shared_title,
        )
        src_ext_intune = PatchUpdateSourceRecord(
            organization_id=org.id,
            patch_update_id=ext_intune.id,
            ingestion_batch_id=intune_batch.id,
            source_type=SourceType.INTUNE_GRAPH,
            source_record_id="wu-drv-5186",
            source_kb_number=None,
            source_title=shared_title,
        )
        session.add_all([src_prov_csv, src_prov_excel, src_ext_intune])
        await session.commit()

        org_id = org.id
        intune_batch_id = intune_batch.id
        ext_intune_id = ext_intune.id

        all_patches = (
            await session.execute(
                select(PatchUpdate).where(PatchUpdate.organization_id == org_id)
            )
        ).scalars().all()
        assert len(all_patches) == 5
        assert {p.identity_status for p in [prov_csv, prov_excel, prov_variant]} == {
            IdentityReviewStatus.NEEDS_REVIEW
        }

        # 4. Duplicate source external identifier in PatchUpdateSourceRecord must fail.
        dup_src_record = PatchUpdateSourceRecord(
            organization_id=org_id,
            patch_update_id=ext_intune_id,
            ingestion_batch_id=intune_batch_id,
            source_type=SourceType.INTUNE_GRAPH,
            source_record_id="wu-drv-5186",
            source_title="Duplicate External ID",
        )
        session.add(dup_src_record)
        with pytest.raises(IntegrityError):
            await session.commit()
        await session.rollback()

        # 5. Duplicate canonical ext key in PatchUpdate must fail.
        dup_ext_patch = PatchUpdate(
            organization_id=org_id,
            first_ingestion_batch_id=intune_batch_id,
            last_ingestion_batch_id=intune_batch_id,
            primary_source_type=SourceType.INTUNE_GRAPH,
            canonical_update_key=derive_canonical_update_key(
                None, SourceType.INTUNE_GRAPH, "wu-drv-5186"
            ),
            kb_number=None,
            title="Duplicate Canonical Ext Key",
        )
        session.add(dup_ext_patch)
        with pytest.raises(IntegrityError):
            await session.commit()
        await session.rollback()


async def test_cross_organization_fk_rejection_and_batch_restrict(
    fleet_db: None,
) -> None:
    """Database composite FKs reject all cross-organization links and invalid batch references."""
    session_factory = get_session_factory()

    async with session_factory() as session:
        org_a = Organization(slug="org-a", name="Org A")
        org_b = Organization(slug="org-b", name="Org B")
        batch_a = IngestionBatch(
            organization=org_a,
            source_type=SourceType.INTUNE_GRAPH,
            status=BatchStatus.COMPLETED,
        )
        batch_b = IngestionBatch(
            organization=org_b,
            source_type=SourceType.INTUNE_GRAPH,
            status=BatchStatus.COMPLETED,
        )
        session.add_all([org_a, org_b, batch_a, batch_b])
        await session.flush()

        dev_a = Device(
            organization_id=org_a.id,
            first_ingestion_batch_id=batch_a.id,
            last_ingestion_batch_id=batch_a.id,
            primary_source_type=SourceType.INTUNE_GRAPH,
            device_name="ORG-A-DEV",
        )
        patch_b = PatchUpdate(
            organization_id=org_b.id,
            first_ingestion_batch_id=batch_b.id,
            last_ingestion_batch_id=batch_b.id,
            primary_source_type=SourceType.INTUNE_GRAPH,
            canonical_update_key="kb:KB5034441",
            kb_number="KB5034441",
            title="WinRE Update",
        )
        session.add_all([dev_a, patch_b])
        await session.commit()

        org_a_id = org_a.id
        org_b_id = org_b.id
        batch_a_id = batch_a.id
        batch_b_id = batch_b.id
        dev_a_id = dev_a.id
        patch_b_id = patch_b.id

        # 1. Device in Org A referencing IngestionBatch in Org B must fail.
        cross_org_device = Device(
            organization_id=org_a_id,
            first_ingestion_batch_id=batch_b_id,
            last_ingestion_batch_id=batch_a_id,
            primary_source_type=SourceType.CSV_IMPORT,
            device_name="CROSS-ORG-DEV",
        )
        session.add(cross_org_device)
        with pytest.raises(IntegrityError):
            await session.commit()
        await session.rollback()

        # 2. PatchUpdate in Org A referencing IngestionBatch in Org B must fail.
        cross_org_patch = PatchUpdate(
            organization_id=org_a_id,
            first_ingestion_batch_id=batch_b_id,
            last_ingestion_batch_id=batch_b_id,
            primary_source_type=SourceType.INTUNE_GRAPH,
            canonical_update_key="kb:KB5000001",
            kb_number="KB5000001",
            title="Cross Org Patch",
        )
        session.add(cross_org_patch)
        with pytest.raises(IntegrityError):
            await session.commit()
        await session.rollback()

        # 3. DevicePatchStatus linking Device (Org A) and PatchUpdate (Org B) must fail.
        cross_org_status = DevicePatchStatus(
            organization_id=org_a_id,
            device_id=dev_a_id,
            patch_update_id=patch_b_id,
            ingestion_batch_id=batch_a_id,
            source_type=SourceType.INTUNE_GRAPH,
            status=PatchInstallStatus.FAILED,
        )
        session.add(cross_org_status)
        with pytest.raises(IntegrityError):
            await session.commit()
        await session.rollback()

        # 4. DeviceSourceRecord linking Device (Org A) and IngestionBatch (Org B) must fail.
        cross_org_source = DeviceSourceRecord(
            organization_id=org_a_id,
            device_id=dev_a_id,
            ingestion_batch_id=batch_b_id,
            source_type=SourceType.CSV_IMPORT,
            source_device_name="ORG-A-DEV",
        )
        session.add(cross_org_source)
        with pytest.raises(IntegrityError):
            await session.commit()
        await session.rollback()

        # 5. Invalid nonexistent ingestion_batch_id must fail.
        invalid_batch_device = Device(
            organization_id=org_a_id,
            first_ingestion_batch_id=uuid.uuid4(),
            last_ingestion_batch_id=batch_a_id,
            primary_source_type=SourceType.CSV_IMPORT,
            device_name="INVALID-BATCH",
        )
        session.add(invalid_batch_device)
        with pytest.raises(IntegrityError):
            await session.commit()
        await session.rollback()

        # 6. Deleting an IngestionBatch referenced by a Device must fail (RESTRICT).
        with pytest.raises(IntegrityError):
            await session.execute(
                delete(IngestionBatch).where(IngestionBatch.id == batch_a_id)
            )
            await session.commit()
        await session.rollback()


async def test_batch_failure_partial_completion_and_non_negative_counters(
    fleet_db: None,
) -> None:
    """Enforce non-negative batch counters and verify failed/partial batch states."""
    session_factory = get_session_factory()

    async with session_factory() as session:
        org = Organization(slug="tailspin", name="Tailspin Toys")
        failed_batch = IngestionBatch(
            organization=org,
            source_type=SourceType.CSV_IMPORT,
            status=BatchStatus.FAILED,
            source_label="corrupt.csv",
            records_read=5,
            records_skipped=5,
            error_summary="CSV header missing required 'device_name' column.",
        )
        partial_batch = IngestionBatch(
            organization=org,
            source_type=SourceType.EXCEL_IMPORT,
            status=BatchStatus.COMPLETED_WITH_ERRORS,
            source_label="partial.xlsx",
            records_read=10,
            records_created=7,
            records_updated=1,
            records_skipped=1,
            records_conflicted=1,
            error_summary="1 row skipped due to invalid KB; 1 conflict flagged.",
        )
        session.add_all([org, failed_batch, partial_batch])
        await session.commit()

        assert IngestionBatchRead.model_validate(failed_batch).status == BatchStatus.FAILED
        assert (
            IngestionBatchRead.model_validate(partial_batch).status
            == BatchStatus.COMPLETED_WITH_ERRORS
        )

        # Negative counter must be rejected by database CHECK constraint.
        bad_batch = IngestionBatch(
            organization_id=org.id,
            source_type=SourceType.CSV_IMPORT,
            status=BatchStatus.PENDING,
            records_read=-1,
        )
        session.add(bad_batch)
        with pytest.raises(IntegrityError):
            await session.commit()
        await session.rollback()


async def test_device_patch_status_utc_round_trip(fleet_db: None) -> None:
    """Verify DevicePatchStatus serializes naive SQLite timestamps as UTC ISO 8601 Z."""
    session_factory = get_session_factory()
    detected = datetime(2026, 11, 30, 8, 15, 30, tzinfo=timezone.utc)

    async with session_factory() as session:
        org = Organization(slug="wingtip", name="Wingtip Toys")
        batch = IngestionBatch(
            organization=org,
            source_type=SourceType.INTUNE_GRAPH,
            status=BatchStatus.COMPLETED,
        )
        session.add_all([org, batch])
        await session.flush()

        dev = Device(
            organization_id=org.id,
            first_ingestion_batch_id=batch.id,
            last_ingestion_batch_id=batch.id,
            primary_source_type=SourceType.INTUNE_GRAPH,
            device_name="WT-LAPTOP-01",
        )
        patch = PatchUpdate(
            organization_id=org.id,
            first_ingestion_batch_id=batch.id,
            last_ingestion_batch_id=batch.id,
            primary_source_type=SourceType.INTUNE_GRAPH,
            canonical_update_key="kb:KB5044284",
            kb_number="KB5044284",
            title="Security Update",
        )
        session.add_all([dev, patch])
        await session.flush()

        status_row = DevicePatchStatus(
            organization_id=org.id,
            device_id=dev.id,
            patch_update_id=patch.id,
            ingestion_batch_id=batch.id,
            source_type=SourceType.INTUNE_GRAPH,
            status=PatchInstallStatus.FAILED,
            error_code="0x80070643",
            detected_at=detected,
        )
        session.add(status_row)
        await session.commit()

        loaded = (
            await session.execute(
                select(DevicePatchStatus).where(DevicePatchStatus.id == status_row.id)
            )
        ).scalar_one()
        dto_json = DevicePatchStatusRead.model_validate(loaded).model_dump(mode="json")
        assert dto_json["detected_at"] == "2026-11-30T08:15:30Z"
        assert dto_json["first_ingested_at"].endswith("Z")


async def test_input_hardening_and_stateless_adapter_contracts() -> None:
    """Validate input sanitization, placeholder serials, KB normalization, formula neutralization, and adapter requests."""
    # Placeholder serial numbers normalize to None
    for placeholder in ("Default string", "To be filled by O.E.M.", "N/A", "00000000"):
        row = CsvDeviceRowInput(device_name="  WIN11-HOST-01  ", serial_number=placeholder)
        assert row.device_name == "WIN11-HOST-01"
        assert row.serial_number is None

    # Whitespace-only required device_name or control chars must be rejected
    with pytest.raises(ValidationError):
        CsvDeviceRowInput(device_name="   ")
    with pytest.raises(ValidationError):
        ExcelDeviceRowInput(device_name="BAD\x00HOST")

    # KB normalization & invalid KB rejection
    patch_row = CsvPatchRowInput(kb_number=" kb5044285 ", title="Cumulative Update")
    assert patch_row.kb_number == "KB5044285"
    with pytest.raises(ValidationError):
        CsvPatchRowInput(kb_number="KB-INVALID", title="Bad KB")

    # Source-specific patch status schemas validate cleanly
    intune_status = IntunePatchStatusInput(
        source_record_id="rec-1",
        intune_device_id="dev-1",
        kb_number="kb5034441",
        update_title="WinRE Update",
        status="failed",
    )
    csv_status = CsvDevicePatchStatusRowInput(
        device_name="HOST-1",
        kb_number="KB5034441",
        patch_title="WinRE Update",
        status="pending",
    )
    assert intune_status.kb_number == "KB5034441"
    assert csv_status.status == "pending"

    # Legitimate values are not corrupted; export helper neutralizes formula triggers
    intune_dev = IntuneDeviceRecordInput(
        id="guid-1",
        device_name="DEV-01",
        model="ThinkPad + Dock",
    )
    assert intune_dev.model == "ThinkPad + Dock"
    assert neutralize_spreadsheet_cell("=CMD|'/C calc'!A0") == "'=CMD|'/C calc'!A0"
    assert neutralize_spreadsheet_cell("ThinkPad T14") == "ThinkPad T14"

    # Adapters accept explicit IngestionRequest and raise NotImplementedError
    request = IngestionRequest(
        organization_id=uuid.uuid4(),
        source_label="test.csv",
        payload_bytes=b"device_name\nHOST-1\n",
    )
    for adapter in (IntuneGraphAdapter(), CsvImportAdapter(), ExcelImportAdapter()):
        with pytest.raises(NotImplementedError):
            await adapter.fetch_normalized_batch(request)


def test_alembic_upgrade_downgrade_cycle(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Verify Alembic migrations upgrade cleanly, reverse cleanly, and re-upgrade."""
    backend_dir = Path(__file__).resolve().parents[1]
    db_path = tmp_path / "alembic_cycle.db"
    async_url = f"sqlite+aiosqlite:///{db_path.as_posix()}"
    sync_url = f"sqlite:///{db_path.as_posix()}"

    monkeypatch.setenv("DATABASE_URL", async_url)
    get_settings.cache_clear()

    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(backend_dir / "migrations"))

    try:
        command.upgrade(alembic_cfg, "head")
        sync_engine = create_engine(sync_url)
        try:
            tables_after_upgrade = set(inspect(sync_engine).get_table_names())
        finally:
            sync_engine.dispose()

        assert {
            "alembic_version",
            "organizations",
            "ingestion_batches",
            "devices",
            "device_source_records",
            "patch_updates",
            "patch_update_source_records",
            "device_patch_statuses",
        }.issubset(tables_after_upgrade)

        command.downgrade(alembic_cfg, "20261130_0001")
        sync_engine = create_engine(sync_url)
        try:
            tables_after_downgrade = set(inspect(sync_engine).get_table_names())
        finally:
            sync_engine.dispose()

        assert tables_after_downgrade == {"alembic_version"}

        command.upgrade(alembic_cfg, "head")
        sync_engine = create_engine(sync_url)
        try:
            tables_after_reupgrade = set(inspect(sync_engine).get_table_names())
        finally:
            sync_engine.dispose()

        assert "device_source_records" in tables_after_reupgrade
        assert "patch_update_source_records" in tables_after_reupgrade
    finally:
        get_settings.cache_clear()
