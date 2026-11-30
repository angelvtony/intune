from datetime import datetime
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import (
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, utc_now
from app.models.enums import (
    DeviceComplianceState,
    DeviceManagementState,
    DeviceOwnershipType,
    IdentityReviewStatus,
    SourceType,
)

if TYPE_CHECKING:
    from app.models.device_patch_status import DevicePatchStatus
    from app.models.device_source_record import DeviceSourceRecord
    from app.models.ingestion_batch import IngestionBatch
    from app.models.organization import Organization


class Device(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Canonical PatchOps managed Windows endpoint per organization."""

    __tablename__ = "devices"
    __table_args__ = (
        UniqueConstraint("id", "organization_id", name="uq_devices_id_org"),
        UniqueConstraint(
            "organization_id",
            "azure_ad_device_id",
            name="uq_devices_org_aad_device_id",
        ),
        ForeignKeyConstraint(
            ["first_ingestion_batch_id", "organization_id"],
            ["ingestion_batches.id", "ingestion_batches.organization_id"],
            name="fk_devices_first_batch_org",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["last_ingestion_batch_id", "organization_id"],
            ["ingestion_batches.id", "ingestion_batches.organization_id"],
            name="fk_devices_last_batch_org",
            ondelete="RESTRICT",
        ),
        Index("ix_devices_org_device_name", "organization_id", "device_name"),
        Index("ix_devices_org_serial", "organization_id", "serial_number"),
        Index("ix_devices_org_os_build", "organization_id", "os_build"),
        Index("ix_devices_org_identity_status", "organization_id", "identity_status"),
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("organizations.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    first_ingestion_batch_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
        index=True,
    )
    last_ingestion_batch_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
        index=True,
    )

    # Canonical provenance & identity status
    primary_source_type: Mapped[SourceType] = mapped_column(
        SAEnum(SourceType, native_enum=False, length=32),
        nullable=False,
        index=True,
    )
    identity_status: Mapped[IdentityReviewStatus] = mapped_column(
        SAEnum(IdentityReviewStatus, native_enum=False, length=32),
        default=IdentityReviewStatus.VERIFIED,
        nullable=False,
    )
    first_ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )
    last_ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

    # Canonical endpoint identity (device_name and serial_number are non-unique)
    device_name: Mapped[str] = mapped_column(String(255), nullable=False)
    azure_ad_device_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    serial_number: Mapped[str | None] = mapped_column(String(128), nullable=True)
    manufacturer: Mapped[str | None] = mapped_column(String(128), nullable=True)
    model: Mapped[str | None] = mapped_column(String(128), nullable=True)

    # Operating system information
    os_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    os_version: Mapped[str | None] = mapped_column(String(64), nullable=True)
    os_build: Mapped[str | None] = mapped_column(String(64), nullable=True)
    os_architecture: Mapped[str | None] = mapped_column(String(32), nullable=True)

    # Enrollment and management metadata
    management_state: Mapped[DeviceManagementState] = mapped_column(
        SAEnum(DeviceManagementState, native_enum=False, length=32),
        default=DeviceManagementState.UNKNOWN,
        nullable=False,
    )
    compliance_state: Mapped[DeviceComplianceState] = mapped_column(
        SAEnum(DeviceComplianceState, native_enum=False, length=32),
        default=DeviceComplianceState.UNKNOWN,
        nullable=False,
    )
    ownership_type: Mapped[DeviceOwnershipType] = mapped_column(
        SAEnum(DeviceOwnershipType, native_enum=False, length=32),
        default=DeviceOwnershipType.UNKNOWN,
        nullable=False,
    )
    update_ring: Mapped[str | None] = mapped_column(String(128), nullable=True)
    enrolled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    last_check_in_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    organization: Mapped["Organization"] = relationship(
        back_populates="devices",
    )
    first_ingestion_batch: Mapped["IngestionBatch"] = relationship(
        foreign_keys=[first_ingestion_batch_id],
        overlaps="last_ingestion_batch",
    )
    last_ingestion_batch: Mapped["IngestionBatch"] = relationship(
        foreign_keys=[last_ingestion_batch_id],
        overlaps="first_ingestion_batch",
    )
    source_records: Mapped[list["DeviceSourceRecord"]] = relationship(
        back_populates="device",
        cascade="all, delete-orphan",
        overlaps="organization",
    )
    patch_statuses: Mapped[list["DevicePatchStatus"]] = relationship(
        back_populates="device",
        cascade="all, delete-orphan",
        overlaps="organization",
    )
