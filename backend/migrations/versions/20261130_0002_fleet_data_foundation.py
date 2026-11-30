"""Create normalized PatchOps fleet data foundation tables.

Revision ID: 20261130_0002
Revises: 20261130_0001
Create Date: 2026-11-30 22:00:00.000000

"""
from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "20261130_0002"
down_revision: str | Sequence[str] | None = "20261130_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create canonical fleet, source-record, batch, and status tables with org-scoped FKs."""
    op.create_table(
        "organizations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("slug", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("entra_tenant_id", sa.String(length=64), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug", name="uq_organizations_slug"),
        sa.UniqueConstraint("entra_tenant_id", name="uq_organizations_entra_tenant_id"),
    )

    op.create_table(
        "ingestion_batches",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column(
            "source_type",
            sa.Enum("intune_graph", "csv_import", "excel_import", name="sourcetype", native_enum=False, length=32),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.Enum(
                "pending",
                "processing",
                "completed",
                "completed_with_errors",
                "failed",
                name="batchstatus",
                native_enum=False,
                length=32,
            ),
            nullable=False,
        ),
        sa.Column("source_label", sa.String(length=255), nullable=True),
        sa.Column("source_checksum", sa.String(length=64), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("records_read", sa.Integer(), nullable=False),
        sa.Column("records_created", sa.Integer(), nullable=False),
        sa.Column("records_updated", sa.Integer(), nullable=False),
        sa.Column("records_skipped", sa.Integer(), nullable=False),
        sa.Column("records_conflicted", sa.Integer(), nullable=False),
        sa.Column("error_summary", sa.Text(), nullable=True),
        sa.CheckConstraint("records_read >= 0", name="ck_ingestion_batches_read_nonneg"),
        sa.CheckConstraint("records_created >= 0", name="ck_ingestion_batches_created_nonneg"),
        sa.CheckConstraint("records_updated >= 0", name="ck_ingestion_batches_updated_nonneg"),
        sa.CheckConstraint("records_skipped >= 0", name="ck_ingestion_batches_skipped_nonneg"),
        sa.CheckConstraint("records_conflicted >= 0", name="ck_ingestion_batches_conflicted_nonneg"),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("id", "organization_id", name="uq_ingestion_batches_id_org"),
    )
    op.create_index(op.f("ix_ingestion_batches_organization_id"), "ingestion_batches", ["organization_id"], unique=False)
    op.create_index(op.f("ix_ingestion_batches_source_type"), "ingestion_batches", ["source_type"], unique=False)
    op.create_index(op.f("ix_ingestion_batches_status"), "ingestion_batches", ["status"], unique=False)
    op.create_index(
        "ix_ingestion_batches_org_source_started",
        "ingestion_batches",
        ["organization_id", "source_type", "started_at"],
        unique=False,
    )
    op.create_index(
        "ix_ingestion_batches_org_source_checksum",
        "ingestion_batches",
        ["organization_id", "source_type", "source_checksum"],
        unique=False,
    )

    op.create_table(
        "devices",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("first_ingestion_batch_id", sa.Uuid(), nullable=False),
        sa.Column("last_ingestion_batch_id", sa.Uuid(), nullable=False),
        sa.Column(
            "primary_source_type",
            sa.Enum("intune_graph", "csv_import", "excel_import", name="sourcetype", native_enum=False, length=32),
            nullable=False,
        ),
        sa.Column(
            "identity_status",
            sa.Enum("verified", "needs_review", "ambiguous", name="identityreviewstatus", native_enum=False, length=32),
            nullable=False,
        ),
        sa.Column("first_ingested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_ingested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("device_name", sa.String(length=255), nullable=False),
        sa.Column("azure_ad_device_id", sa.String(length=64), nullable=True),
        sa.Column("serial_number", sa.String(length=128), nullable=True),
        sa.Column("manufacturer", sa.String(length=128), nullable=True),
        sa.Column("model", sa.String(length=128), nullable=True),
        sa.Column("os_name", sa.String(length=128), nullable=True),
        sa.Column("os_version", sa.String(length=64), nullable=True),
        sa.Column("os_build", sa.String(length=64), nullable=True),
        sa.Column("os_architecture", sa.String(length=32), nullable=True),
        sa.Column(
            "management_state",
            sa.Enum("managed", "retired", "wiped", "unmanaged", "unknown", name="devicemanagementstate", native_enum=False, length=32),
            nullable=False,
        ),
        sa.Column(
            "compliance_state",
            sa.Enum(
                "compliant",
                "noncompliant",
                "in_grace_period",
                "config_manager",
                "unknown",
                name="devicecompliancestate",
                native_enum=False,
                length=32,
            ),
            nullable=False,
        ),
        sa.Column(
            "ownership_type",
            sa.Enum("corporate", "personal", "unknown", name="deviceownershiptype", native_enum=False, length=32),
            nullable=False,
        ),
        sa.Column("update_ring", sa.String(length=128), nullable=True),
        sa.Column("enrolled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_check_in_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["first_ingestion_batch_id", "organization_id"],
            ["ingestion_batches.id", "ingestion_batches.organization_id"],
            name="fk_devices_first_batch_org",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["last_ingestion_batch_id", "organization_id"],
            ["ingestion_batches.id", "ingestion_batches.organization_id"],
            name="fk_devices_last_batch_org",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("id", "organization_id", name="uq_devices_id_org"),
        sa.UniqueConstraint("organization_id", "azure_ad_device_id", name="uq_devices_org_aad_device_id"),
    )
    op.create_index(op.f("ix_devices_first_ingestion_batch_id"), "devices", ["first_ingestion_batch_id"], unique=False)
    op.create_index(op.f("ix_devices_last_ingestion_batch_id"), "devices", ["last_ingestion_batch_id"], unique=False)
    op.create_index(op.f("ix_devices_organization_id"), "devices", ["organization_id"], unique=False)
    op.create_index(op.f("ix_devices_primary_source_type"), "devices", ["primary_source_type"], unique=False)
    op.create_index("ix_devices_org_device_name", "devices", ["organization_id", "device_name"], unique=False)
    op.create_index("ix_devices_org_identity_status", "devices", ["organization_id", "identity_status"], unique=False)
    op.create_index("ix_devices_org_os_build", "devices", ["organization_id", "os_build"], unique=False)
    op.create_index("ix_devices_org_serial", "devices", ["organization_id", "serial_number"], unique=False)

    op.create_table(
        "device_source_records",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("device_id", sa.Uuid(), nullable=False),
        sa.Column("ingestion_batch_id", sa.Uuid(), nullable=False),
        sa.Column(
            "source_type",
            sa.Enum("intune_graph", "csv_import", "excel_import", name="sourcetype", native_enum=False, length=32),
            nullable=False,
        ),
        sa.Column("source_record_id", sa.String(length=128), nullable=True),
        sa.Column("first_ingested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_ingested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("source_updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("source_device_name", sa.String(length=255), nullable=False),
        sa.Column("source_azure_ad_device_id", sa.String(length=64), nullable=True),
        sa.Column("source_serial_number", sa.String(length=128), nullable=True),
        sa.Column(
            "correlation_confidence",
            sa.Enum("authoritative", "high", "ambiguous", "uncorrelated", name="correlationconfidence", native_enum=False, length=32),
            nullable=False,
        ),
        sa.Column("correlation_note", sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(
            ["device_id", "organization_id"],
            ["devices.id", "devices.organization_id"],
            name="fk_device_source_records_device_org",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["ingestion_batch_id", "organization_id"],
            ["ingestion_batches.id", "ingestion_batches.organization_id"],
            name="fk_device_source_records_batch_org",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("organization_id", "source_type", "source_record_id", name="uq_device_source_records_org_source_id"),
    )
    op.create_index(op.f("ix_device_source_records_device_id"), "device_source_records", ["device_id"], unique=False)
    op.create_index(op.f("ix_device_source_records_ingestion_batch_id"), "device_source_records", ["ingestion_batch_id"], unique=False)
    op.create_index(op.f("ix_device_source_records_organization_id"), "device_source_records", ["organization_id"], unique=False)
    op.create_index(op.f("ix_device_source_records_source_type"), "device_source_records", ["source_type"], unique=False)
    op.create_index(
        "ix_device_source_records_org_device_source",
        "device_source_records",
        ["organization_id", "device_id", "source_type"],
        unique=False,
    )

    op.create_table(
        "patch_updates",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("first_ingestion_batch_id", sa.Uuid(), nullable=False),
        sa.Column("last_ingestion_batch_id", sa.Uuid(), nullable=False),
        sa.Column(
            "primary_source_type",
            sa.Enum("intune_graph", "csv_import", "excel_import", name="sourcetype", native_enum=False, length=32),
            nullable=False,
        ),
        sa.Column(
            "identity_status",
            sa.Enum("verified", "needs_review", "ambiguous", name="identityreviewstatus", native_enum=False, length=32),
            nullable=False,
        ),
        sa.Column("first_ingested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_ingested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("canonical_update_key", sa.String(length=160), nullable=False),
        sa.Column("kb_number", sa.String(length=32), nullable=True),
        sa.Column("title", sa.String(length=500), nullable=False),
        sa.Column(
            "classification",
            sa.Enum(
                "security",
                "cumulative",
                "critical",
                "feature",
                "driver",
                "other",
                name="patchclassification",
                native_enum=False,
                length=32,
            ),
            nullable=False,
        ),
        sa.Column(
            "severity",
            sa.Enum(
                "critical",
                "important",
                "moderate",
                "low",
                "unspecified",
                name="patchseverity",
                native_enum=False,
                length=32,
            ),
            nullable=False,
        ),
        sa.Column("target_os_build", sa.String(length=64), nullable=True),
        sa.Column("requires_reboot", sa.Boolean(), nullable=True),
        sa.Column("released_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["first_ingestion_batch_id", "organization_id"],
            ["ingestion_batches.id", "ingestion_batches.organization_id"],
            name="fk_patch_updates_first_batch_org",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["last_ingestion_batch_id", "organization_id"],
            ["ingestion_batches.id", "ingestion_batches.organization_id"],
            name="fk_patch_updates_last_batch_org",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("id", "organization_id", name="uq_patch_updates_id_org"),
        sa.UniqueConstraint("organization_id", "canonical_update_key", name="uq_patch_updates_org_canonical_key"),
        sa.UniqueConstraint("organization_id", "kb_number", name="uq_patch_updates_org_kb"),
    )
    op.create_index(op.f("ix_patch_updates_first_ingestion_batch_id"), "patch_updates", ["first_ingestion_batch_id"], unique=False)
    op.create_index(op.f("ix_patch_updates_kb_number"), "patch_updates", ["kb_number"], unique=False)
    op.create_index(op.f("ix_patch_updates_last_ingestion_batch_id"), "patch_updates", ["last_ingestion_batch_id"], unique=False)
    op.create_index(op.f("ix_patch_updates_organization_id"), "patch_updates", ["organization_id"], unique=False)
    op.create_index(op.f("ix_patch_updates_primary_source_type"), "patch_updates", ["primary_source_type"], unique=False)
    op.create_index("ix_patch_updates_org_classification", "patch_updates", ["organization_id", "classification"], unique=False)
    op.create_index("ix_patch_updates_org_identity_status", "patch_updates", ["organization_id", "identity_status"], unique=False)

    op.create_table(
        "patch_update_source_records",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("patch_update_id", sa.Uuid(), nullable=False),
        sa.Column("ingestion_batch_id", sa.Uuid(), nullable=False),
        sa.Column(
            "source_type",
            sa.Enum("intune_graph", "csv_import", "excel_import", name="sourcetype", native_enum=False, length=32),
            nullable=False,
        ),
        sa.Column("source_record_id", sa.String(length=128), nullable=True),
        sa.Column("first_ingested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_ingested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("source_updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("source_kb_number", sa.String(length=32), nullable=True),
        sa.Column("source_title", sa.String(length=500), nullable=False),
        sa.ForeignKeyConstraint(
            ["ingestion_batch_id", "organization_id"],
            ["ingestion_batches.id", "ingestion_batches.organization_id"],
            name="fk_patch_source_records_batch_org",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["patch_update_id", "organization_id"],
            ["patch_updates.id", "patch_updates.organization_id"],
            name="fk_patch_source_records_patch_org",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("organization_id", "source_type", "source_record_id", name="uq_patch_source_records_org_source_id"),
    )
    op.create_index(op.f("ix_patch_update_source_records_ingestion_batch_id"), "patch_update_source_records", ["ingestion_batch_id"], unique=False)
    op.create_index(op.f("ix_patch_update_source_records_organization_id"), "patch_update_source_records", ["organization_id"], unique=False)
    op.create_index(op.f("ix_patch_update_source_records_patch_update_id"), "patch_update_source_records", ["patch_update_id"], unique=False)
    op.create_index(op.f("ix_patch_update_source_records_source_type"), "patch_update_source_records", ["source_type"], unique=False)
    op.create_index(
        "ix_patch_source_records_org_patch_source",
        "patch_update_source_records",
        ["organization_id", "patch_update_id", "source_type"],
        unique=False,
    )

    op.create_table(
        "device_patch_statuses",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("device_id", sa.Uuid(), nullable=False),
        sa.Column("patch_update_id", sa.Uuid(), nullable=False),
        sa.Column("ingestion_batch_id", sa.Uuid(), nullable=False),
        sa.Column(
            "source_type",
            sa.Enum("intune_graph", "csv_import", "excel_import", name="sourcetype", native_enum=False, length=32),
            nullable=False,
        ),
        sa.Column("source_record_id", sa.String(length=128), nullable=True),
        sa.Column("first_ingested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_ingested_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("source_updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "status",
            sa.Enum(
                "installed",
                "pending",
                "downloading",
                "failed",
                "not_applicable",
                "unknown",
                name="patchinstallstatus",
                native_enum=False,
                length=32,
            ),
            nullable=False,
        ),
        sa.Column("error_code", sa.String(length=64), nullable=True),
        sa.Column("error_message", sa.String(length=500), nullable=True),
        sa.Column("detected_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("installed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["device_id", "organization_id"],
            ["devices.id", "devices.organization_id"],
            name="fk_device_patch_statuses_device_org",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["ingestion_batch_id", "organization_id"],
            ["ingestion_batches.id", "ingestion_batches.organization_id"],
            name="fk_device_patch_statuses_batch_org",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(
            ["patch_update_id", "organization_id"],
            ["patch_updates.id", "patch_updates.organization_id"],
            name="fk_device_patch_statuses_patch_org",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("organization_id", "device_id", "patch_update_id", name="uq_device_patch_statuses_org_device_update"),
    )
    op.create_index(op.f("ix_device_patch_statuses_device_id"), "device_patch_statuses", ["device_id"], unique=False)
    op.create_index(op.f("ix_device_patch_statuses_ingestion_batch_id"), "device_patch_statuses", ["ingestion_batch_id"], unique=False)
    op.create_index(op.f("ix_device_patch_statuses_organization_id"), "device_patch_statuses", ["organization_id"], unique=False)
    op.create_index(op.f("ix_device_patch_statuses_patch_update_id"), "device_patch_statuses", ["patch_update_id"], unique=False)
    op.create_index(op.f("ix_device_patch_statuses_source_type"), "device_patch_statuses", ["source_type"], unique=False)
    op.create_index("ix_device_patch_statuses_org_status", "device_patch_statuses", ["organization_id", "status"], unique=False)
    op.create_index("ix_device_patch_statuses_update_status", "device_patch_statuses", ["patch_update_id", "status"], unique=False)


def downgrade() -> None:
    """Drop fleet data foundation tables in reverse dependency order."""
    op.drop_index("ix_device_patch_statuses_update_status", table_name="device_patch_statuses")
    op.drop_index("ix_device_patch_statuses_org_status", table_name="device_patch_statuses")
    op.drop_index(op.f("ix_device_patch_statuses_source_type"), table_name="device_patch_statuses")
    op.drop_index(op.f("ix_device_patch_statuses_patch_update_id"), table_name="device_patch_statuses")
    op.drop_index(op.f("ix_device_patch_statuses_organization_id"), table_name="device_patch_statuses")
    op.drop_index(op.f("ix_device_patch_statuses_ingestion_batch_id"), table_name="device_patch_statuses")
    op.drop_index(op.f("ix_device_patch_statuses_device_id"), table_name="device_patch_statuses")
    op.drop_table("device_patch_statuses")

    op.drop_index("ix_patch_source_records_org_patch_source", table_name="patch_update_source_records")
    op.drop_index(op.f("ix_patch_update_source_records_source_type"), table_name="patch_update_source_records")
    op.drop_index(op.f("ix_patch_update_source_records_patch_update_id"), table_name="patch_update_source_records")
    op.drop_index(op.f("ix_patch_update_source_records_organization_id"), table_name="patch_update_source_records")
    op.drop_index(op.f("ix_patch_update_source_records_ingestion_batch_id"), table_name="patch_update_source_records")
    op.drop_table("patch_update_source_records")

    op.drop_index("ix_patch_updates_org_identity_status", table_name="patch_updates")
    op.drop_index("ix_patch_updates_org_classification", table_name="patch_updates")
    op.drop_index(op.f("ix_patch_updates_primary_source_type"), table_name="patch_updates")
    op.drop_index(op.f("ix_patch_updates_organization_id"), table_name="patch_updates")
    op.drop_index(op.f("ix_patch_updates_last_ingestion_batch_id"), table_name="patch_updates")
    op.drop_index(op.f("ix_patch_updates_kb_number"), table_name="patch_updates")
    op.drop_index(op.f("ix_patch_updates_first_ingestion_batch_id"), table_name="patch_updates")
    op.drop_table("patch_updates")

    op.drop_index("ix_device_source_records_org_device_source", table_name="device_source_records")
    op.drop_index(op.f("ix_device_source_records_source_type"), table_name="device_source_records")
    op.drop_index(op.f("ix_device_source_records_organization_id"), table_name="device_source_records")
    op.drop_index(op.f("ix_device_source_records_ingestion_batch_id"), table_name="device_source_records")
    op.drop_index(op.f("ix_device_source_records_device_id"), table_name="device_source_records")
    op.drop_table("device_source_records")

    op.drop_index("ix_devices_org_serial", table_name="devices")
    op.drop_index("ix_devices_org_os_build", table_name="devices")
    op.drop_index("ix_devices_org_identity_status", table_name="devices")
    op.drop_index("ix_devices_org_device_name", table_name="devices")
    op.drop_index(op.f("ix_devices_primary_source_type"), table_name="devices")
    op.drop_index(op.f("ix_devices_organization_id"), table_name="devices")
    op.drop_index(op.f("ix_devices_last_ingestion_batch_id"), table_name="devices")
    op.drop_index(op.f("ix_devices_first_ingestion_batch_id"), table_name="devices")
    op.drop_table("devices")

    op.drop_index("ix_ingestion_batches_org_source_checksum", table_name="ingestion_batches")
    op.drop_index("ix_ingestion_batches_org_source_started", table_name="ingestion_batches")
    op.drop_index(op.f("ix_ingestion_batches_status"), table_name="ingestion_batches")
    op.drop_index(op.f("ix_ingestion_batches_source_type"), table_name="ingestion_batches")
    op.drop_index(op.f("ix_ingestion_batches_organization_id"), table_name="ingestion_batches")
    op.drop_table("ingestion_batches")

    op.drop_table("organizations")
