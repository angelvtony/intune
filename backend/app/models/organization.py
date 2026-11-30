from typing import TYPE_CHECKING

from sqlalchemy import Boolean, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.device import Device
    from app.models.device_patch_status import DevicePatchStatus
    from app.models.ingestion_batch import IngestionBatch
    from app.models.patch_update import PatchUpdate


class Organization(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Tenant and organizational ownership boundary for fleet records."""

    __tablename__ = "organizations"
    __table_args__ = (
        UniqueConstraint("slug", name="uq_organizations_slug"),
        UniqueConstraint("entra_tenant_id", name="uq_organizations_entra_tenant_id"),
    )

    slug: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    entra_tenant_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    ingestion_batches: Mapped[list["IngestionBatch"]] = relationship(
        back_populates="organization",
    )
    devices: Mapped[list["Device"]] = relationship(
        back_populates="organization",
    )
    patch_updates: Mapped[list["PatchUpdate"]] = relationship(
        back_populates="organization",
    )
    device_patch_statuses: Mapped[list["DevicePatchStatus"]] = relationship(
        back_populates="organization",
        overlaps="device,patch_statuses,patch_update,device_statuses,ingestion_batch,device_patch_statuses",
    )
