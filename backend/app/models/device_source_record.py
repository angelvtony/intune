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
from app.models.enums import CorrelationConfidence, SourceType

if TYPE_CHECKING:
    from app.models.device import Device
    from app.models.ingestion_batch import IngestionBatch
    from app.models.organization import Organization


class DeviceSourceRecord(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Per-source provenance and raw identity metadata linked to a canonical Device."""

    __tablename__ = "device_source_records"
    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "source_type",
            "source_record_id",
            name="uq_device_source_records_org_source_id",
        ),
        ForeignKeyConstraint(
            ["device_id", "organization_id"],
            ["devices.id", "devices.organization_id"],
            name="fk_device_source_records_device_org",
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(
            ["ingestion_batch_id", "organization_id"],
            ["ingestion_batches.id", "ingestion_batches.organization_id"],
            name="fk_device_source_records_batch_org",
            ondelete="RESTRICT",
        ),
        Index(
            "ix_device_source_records_org_device_source",
            "organization_id",
            "device_id",
            "source_type",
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
    ingestion_batch_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        nullable=False,
        index=True,
    )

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

    # Source-reported identity metadata preserved across sources
    source_device_name: Mapped[str] = mapped_column(String(255), nullable=False)
    source_azure_ad_device_id: Mapped[str | None] = mapped_column(
        String(64), nullable=True
    )
    source_serial_number: Mapped[str | None] = mapped_column(
        String(128), nullable=True
    )
    correlation_confidence: Mapped[CorrelationConfidence] = mapped_column(
        SAEnum(CorrelationConfidence, native_enum=False, length=32),
        default=CorrelationConfidence.AUTHORITATIVE,
        nullable=False,
    )
    correlation_note: Mapped[str | None] = mapped_column(String(255), nullable=True)

    organization: Mapped["Organization"] = relationship(
        overlaps="device,source_records",
    )
    device: Mapped["Device"] = relationship(
        back_populates="source_records",
        overlaps="organization",
    )
    ingestion_batch: Mapped["IngestionBatch"] = relationship(
        back_populates="device_source_records",
        overlaps="device,organization,source_records",
    )
