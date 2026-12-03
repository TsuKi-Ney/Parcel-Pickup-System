from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class Order(Base, TimestampMixin):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    order_no: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    runner_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True, index=True)
    pickup_point: Mapped[str] = mapped_column(String(50))
    dorm_building: Mapped[str] = mapped_column(String(30))
    dorm_room: Mapped[str] = mapped_column(String(30))
    pickup_code_encrypted: Mapped[str] = mapped_column(Text)
    pickup_code_masked: Mapped[str] = mapped_column(String(20))
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    expected_delivery_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="待接单")
    is_fragile: Mapped[bool] = mapped_column(Boolean, default=False)
    is_large: Mapped[bool] = mapped_column(Boolean, default=False)
    estimated_fee: Mapped[int] = mapped_column(Integer, default=3)
    verification_code: Mapped[str | None] = mapped_column(String(10), nullable=True)
    verification_code_issued_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    verification_code_expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    verification_confirmed_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    claimed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    picked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    delivered_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    canceled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    user: Mapped["User"] = relationship(back_populates="created_orders", foreign_keys=[user_id])
    runner: Mapped["User | None"] = relationship(back_populates="runner_orders", foreign_keys=[runner_id])
    delivery_proof: Mapped["DeliveryProof | None"] = relationship(back_populates="order", uselist=False)
    delegate_receivers: Mapped[list["DelegateReceiver"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
    )
    reviews: Mapped[list["Review"]] = relationship(back_populates="order", cascade="all, delete-orphan")
    complaints: Mapped[list["Complaint"]] = relationship(back_populates="order", cascade="all, delete-orphan")
    pickup_logs: Mapped[list["PickupCodeAccessLog"]] = relationship(back_populates="order", cascade="all, delete-orphan")

    @property
    def recipient_name(self) -> str:
        return self.user.name

    @property
    def recipient_phone(self) -> str | None:
        return self.user.phone


from app.models.delivery import DelegateReceiver, DeliveryProof  # noqa: E402
from app.models.feedback import Complaint, Review  # noqa: E402
from app.models.security import PickupCodeAccessLog  # noqa: E402
from app.models.user import User  # noqa: E402
