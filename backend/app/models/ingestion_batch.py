from datetime import datetime
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin, utc_now
from app.models.enums import BatchStatus, SourceType

if TYPE_CHECKING:
    from app.models.device_patch_status import DevicePatchStatus
    from app.models.device_source_record import DeviceSourceRecord
    from app.models.organization import Organization
    from app.models.patch_update_source_record import PatchUpdateSourceRecord


class IngestionBatch(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Audit record for a single Intune sync or CSV/Excel import batch."""

    __tablename__ = "ingestion_batches"
    __table_args__ = (
        UniqueConstraint(
            "id",
            "organization_id",
            name="uq_ingestion_batches_id_org",
        ),
        CheckConstraint("records_read >= 0", name="ck_ingestion_batches_read_nonneg"),
        CheckConstraint(
            "records_created >= 0", name="ck_ingestion_batches_created_nonneg"
        ),
        CheckConstraint(
            "records_updated >= 0", name="ck_ingestion_batches_updated_nonneg"
        ),
        CheckConstraint(
            "records_skipped >= 0", name="ck_ingestion_batches_skipped_nonneg"
        ),
        CheckConstraint(
            "records_conflicted >= 0", name="ck_ingestion_batches_conflicted_nonneg"
        ),
        Index(
            "ix_ingestion_batches_org_source_started",
            "organization_id",
            "source_type",
            "started_at",
        ),
        Index(
            "ix_ingestion_batches_org_source_checksum",
            "organization_id",
            "source_type",
            "source_checksum",
        ),
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("organizations.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    source_type: Mapped[SourceType] = mapped_column(
        SAEnum(SourceType, native_enum=False, length=32),
        nullable=False,
        index=True,
    )
    status: Mapped[BatchStatus] = mapped_column(
        SAEnum(BatchStatus, native_enum=False, length=32),
        default=BatchStatus.PENDING,
        nullable=False,
        index=True,
    )
    source_label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source_checksum: Mapped[str | None] = mapped_column(String(64), nullable=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    records_read: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    records_created: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    records_updated: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    records_skipped: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    records_conflicted: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    organization: Mapped["Organization"] = relationship(
        back_populates="ingestion_batches",
    )
    device_source_records: Mapped[list["DeviceSourceRecord"]] = relationship(
        back_populates="ingestion_batch",
        overlaps="device,organization,source_records",
    )
    patch_source_records: Mapped[list["PatchUpdateSourceRecord"]] = relationship(
        back_populates="ingestion_batch",
        overlaps="organization,patch_update,source_records",
    )
    device_patch_statuses: Mapped[list["DevicePatchStatus"]] = relationship(
        back_populates="ingestion_batch",
        overlaps="device,device_patch_statuses,organization,patch_statuses,patch_update,device_statuses",
    )
