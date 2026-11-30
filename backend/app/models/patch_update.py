from datetime import datetime
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import (
    Boolean,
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
    IdentityReviewStatus,
    PatchClassification,
    PatchSeverity,
    SourceType,
)

if TYPE_CHECKING:
    from app.models.device_patch_status import DevicePatchStatus
    from app.models.ingestion_batch import IngestionBatch
    from app.models.organization import Organization
    from app.models.patch_update_source_record import PatchUpdateSourceRecord


class PatchUpdate(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Canonical organization-scoped Windows patch or update catalog entry."""

    __tablename__ = "patch_updates"
    __table_args__ = (
        UniqueConstraint("id", "organization_id", name="uq_patch_updates_id_org"),
        UniqueConstraint(
            "organization_id",
            "canonical_update_key",
            name="uq_patch_updates_org_canonical_key",
        ),
        UniqueConstraint(
            "organization_id",
            "kb_number",
            name="uq_patch_updates_org_kb",
        ),
        ForeignKeyConstraint(
            ["first_ingestion_batch_id", "organization_id"],
            ["ingestion_batches.id", "ingestion_batches.organization_id"],
            name="fk_patch_updates_first_batch_org",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["last_ingestion_batch_id", "organization_id"],
            ["ingestion_batches.id", "ingestion_batches.organization_id"],
            name="fk_patch_updates_last_batch_org",
            ondelete="RESTRICT",
        ),
        Index(
            "ix_patch_updates_org_classification",
            "organization_id",
            "classification",
        ),
        Index(
            "ix_patch_updates_org_identity_status",
            "organization_id",
            "identity_status",
        ),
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

    # Canonical provenance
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

    # Canonical update identity & attributes
    canonical_update_key: Mapped[str] = mapped_column(String(160), nullable=False)
    kb_number: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    classification: Mapped[PatchClassification] = mapped_column(
        SAEnum(PatchClassification, native_enum=False, length=32),
        default=PatchClassification.OTHER,
        nullable=False,
    )
    severity: Mapped[PatchSeverity] = mapped_column(
        SAEnum(PatchSeverity, native_enum=False, length=32),
        default=PatchSeverity.UNSPECIFIED,
        nullable=False,
    )
    target_os_build: Mapped[str | None] = mapped_column(String(64), nullable=True)
    requires_reboot: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    released_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    organization: Mapped["Organization"] = relationship(
        back_populates="patch_updates",
    )
    first_ingestion_batch: Mapped["IngestionBatch"] = relationship(
        foreign_keys=[first_ingestion_batch_id],
        overlaps="last_ingestion_batch",
    )
    last_ingestion_batch: Mapped["IngestionBatch"] = relationship(
        foreign_keys=[last_ingestion_batch_id],
        overlaps="first_ingestion_batch",
    )
    source_records: Mapped[list["PatchUpdateSourceRecord"]] = relationship(
        back_populates="patch_update",
        cascade="all, delete-orphan",
        overlaps="organization,patch_source_records",
    )
    device_statuses: Mapped[list["DevicePatchStatus"]] = relationship(
        back_populates="patch_update",
        cascade="all, delete-orphan",
        overlaps="device,device_patch_statuses,organization,patch_statuses",
    )
