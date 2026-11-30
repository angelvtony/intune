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
from app.models.enums import PatchInstallStatus, SourceType

if TYPE_CHECKING:
    from app.models.device import Device
    from app.models.ingestion_batch import IngestionBatch
    from app.models.organization import Organization
    from app.models.patch_update import PatchUpdate


class DevicePatchStatus(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Canonical device-to-update installation status with org-isolated composite FKs."""

    __tablename__ = "device_patch_statuses"
    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "device_id",
            "patch_update_id",
            name="uq_device_patch_statuses_org_device_update",
        ),
        ForeignKeyConstraint(
            ["device_id", "organization_id"],
            ["devices.id", "devices.organization_id"],
            name="fk_device_patch_statuses_device_org",
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(
            ["patch_update_id", "organization_id"],
            ["patch_updates.id", "patch_updates.organization_id"],
            name="fk_device_patch_statuses_patch_org",
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(
            ["ingestion_batch_id", "organization_id"],
            ["ingestion_batches.id", "ingestion_batches.organization_id"],
            name="fk_device_patch_statuses_batch_org",
            ondelete="RESTRICT",
        ),
        Index(
            "ix_device_patch_statuses_org_status",
            "organization_id",
            "status",
        ),
        Index(
            "ix_device_patch_statuses_update_status",
            "patch_update_id",
            "status",
        ),
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("organizations.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    device_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
        index=True,
    )
    patch_update_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
        index=True,
    )
    ingestion_batch_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
        index=True,
    )

    # Provenance
    source_type: Mapped[SourceType] = mapped_column(
        SAEnum(SourceType, native_enum=False, length=32),
        nullable=False,
        index=True,
    )
    source_record_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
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
    source_updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Installation state
    status: Mapped[PatchInstallStatus] = mapped_column(
        SAEnum(PatchInstallStatus, native_enum=False, length=32),
        default=PatchInstallStatus.UNKNOWN,
        nullable=False,
    )
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    error_message: Mapped[str | None] = mapped_column(String(500), nullable=True)
    detected_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    installed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    organization: Mapped["Organization"] = relationship(
        back_populates="device_patch_statuses",
        overlaps="device,patch_statuses,patch_update,device_statuses,ingestion_batch",
    )
    device: Mapped["Device"] = relationship(
        back_populates="patch_statuses",
        overlaps="device_patch_statuses,organization,patch_update,device_statuses,ingestion_batch",
    )
    patch_update: Mapped["PatchUpdate"] = relationship(
        back_populates="device_statuses",
        overlaps="device,device_patch_statuses,organization,patch_statuses,ingestion_batch",
    )
    ingestion_batch: Mapped["IngestionBatch"] = relationship(
        back_populates="device_patch_statuses",
        overlaps="device,device_patch_statuses,organization,patch_statuses,patch_update,device_statuses",
    )
