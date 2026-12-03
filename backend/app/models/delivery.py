from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class DelegateReceiver(Base, TimestampMixin):
    __tablename__ = "delegate_receivers"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), index=True)
    name: Mapped[str] = mapped_column(String(30))
    relation: Mapped[str] = mapped_column(String(30))
    phone: Mapped[str] = mapped_column(String(20))
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)

    order: Mapped["Order"] = relationship(back_populates="delegate_receivers")


class DeliveryProof(Base, TimestampMixin):
    __tablename__ = "delivery_proofs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), unique=True, index=True)
    proof_type: Mapped[str] = mapped_column(String(20), default="线上签收")
    photo_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    recipient_name: Mapped[str | None] = mapped_column(String(30), nullable=True)
    location_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    signed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    sign_status: Mapped[str] = mapped_column(String(20), default="待签收")

    order: Mapped["Order"] = relationship(back_populates="delivery_proof")


from app.models.order import Order  # noqa: E402

