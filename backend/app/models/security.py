from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class UserVerificationRecord(Base, TimestampMixin):
    __tablename__ = "user_verification_records"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str] = mapped_column(String(50))
    role: Mapped[str] = mapped_column(String(20))
    student_id: Mapped[str] = mapped_column(String(20))
    campus_card_no: Mapped[str] = mapped_column(String(30))
    phone: Mapped[str] = mapped_column(String(20))
    dorm_building: Mapped[str | None] = mapped_column(String(30), nullable=True)
    dorm_room: Mapped[str | None] = mapped_column(String(30), nullable=True)
    verification_result: Mapped[str] = mapped_column(String(20), default="approved")
    remarks: Mapped[str | None] = mapped_column(Text, nullable=True)


class PickupCodeAccessLog(Base, TimestampMixin):
    __tablename__ = "pickup_code_access_logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), index=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    actor_role: Mapped[str] = mapped_column(String(20))
    visible_until: Mapped[datetime] = mapped_column(DateTime)
    action: Mapped[str] = mapped_column(String(30), default="decrypt")

    order: Mapped["Order"] = relationship(back_populates="pickup_logs")


from app.models.order import Order  # noqa: E402
