import enum

from sqlalchemy import Boolean, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin


class UserRole(str, enum.Enum):
    student = "student"
    runner = "runner"
    admin = "admin"


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50))
    student_id: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    campus_card_no: Mapped[str] = mapped_column(String(30), unique=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    role: Mapped[UserRole] = mapped_column(default=UserRole.student)
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    dorm_building: Mapped[str | None] = mapped_column(String(30), nullable=True)
    dorm_room: Mapped[str | None] = mapped_column(String(30), nullable=True)
    credit_score: Mapped[float] = mapped_column(Float, default=100.0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    password_hash: Mapped[str | None] = mapped_column(String(200), nullable=True)

    addresses: Mapped[list["SavedAddress"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    created_orders: Mapped[list["Order"]] = relationship(
        back_populates="user",
        foreign_keys="Order.user_id",
    )
    runner_orders: Mapped[list["Order"]] = relationship(
        back_populates="runner",
        foreign_keys="Order.runner_id",
    )


class SavedAddress(Base, TimestampMixin):
    __tablename__ = "saved_addresses"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    label: Mapped[str] = mapped_column(String(30))
    campus_zone: Mapped[str] = mapped_column(String(50), default="主校区")
    dorm_building: Mapped[str] = mapped_column(String(30))
    dorm_room: Mapped[str] = mapped_column(String(30))
    detail: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)

    user: Mapped["User"] = relationship(back_populates="addresses")


from app.models.order import Order  # noqa: E402

