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
from app.models.enums import SourceType

if TYPE_CHECKING:
    from app.models.ingestion_batch import IngestionBatch
    from app.models.organization import Organization
    from app.models.patch_update import PatchUpdate


class PatchUpdateSourceRecord(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Per-source provenance and metadata linked to a canonical PatchUpdate."""

    __tablename__ = "patch_update_source_records"
    __table_args__ = (
        UniqueConstraint(
            "organization_id",
            "source_type",
            "source_record_id",
            name="uq_patch_source_records_org_source_id",
        ),
        ForeignKeyConstraint(
            ["patch_update_id", "organization_id"],
            ["patch_updates.id", "patch_updates.organization_id"],
            name="fk_patch_source_records_patch_org",
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(
            ["ingestion_batch_id", "organization_id"],
            ["ingestion_batches.id", "ingestion_batches.organization_id"],
            name="fk_patch_source_records_batch_org",
            ondelete="RESTRICT",
        ),
        Index(
            "ix_patch_source_records_org_patch_source",
            "organization_id",
            "patch_update_id",
            "source_type",
        ),
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("organizations.id", ondelete="RESTRICT"),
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

    source_kb_number: Mapped[str | None] = mapped_column(String(32), nullable=True)
    source_title: Mapped[str] = mapped_column(String(500), nullable=False)

    organization: Mapped["Organization"] = relationship(
        overlaps="patch_source_records,patch_update,source_records",
    )
    patch_update: Mapped["PatchUpdate"] = relationship(
        back_populates="source_records",
        overlaps="organization,patch_source_records",
    )
    ingestion_batch: Mapped["IngestionBatch"] = relationship(
        back_populates="patch_source_records",
        overlaps="organization,patch_update,source_records",
    )
