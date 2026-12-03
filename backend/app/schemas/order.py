from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import TimestampedORMModel


class SavedAddressCreate(BaseModel):
    user_id: int
    label: str
    campus_zone: str = "主校区"
    dorm_building: str
    dorm_room: str
    detail: str | None = None
    is_default: bool = False


class SavedAddressRead(TimestampedORMModel):
    id: int
    user_id: int
    label: str
    campus_zone: str
    dorm_building: str
    dorm_room: str
    detail: str | None
    is_default: bool


class SavedAddressUpdate(BaseModel):
    label: str
    campus_zone: str
    dorm_building: str
    dorm_room: str
    detail: str | None = None
    is_default: bool = False


class OrderCreate(BaseModel):
    user_id: int
    pickup_point: str
    dorm_building: str
    dorm_room: str
    pickup_code: str = Field(min_length=3, max_length=12)
    note: str | None = None
    expected_delivery_at: datetime | None = None
    is_fragile: bool = False
    is_large: bool = False


class OrderUpdate(BaseModel):
    pickup_point: str | None = None
    dorm_building: str | None = None
    dorm_room: str | None = None
    pickup_code: str | None = Field(default=None, min_length=3, max_length=12)
    note: str | None = None
    expected_delivery_at: datetime | None = None


class OrderRead(TimestampedORMModel):
    id: int
    order_no: str
    user_id: int
    recipient_name: str
    recipient_phone: str | None
    runner_id: int | None
    pickup_point: str
    dorm_building: str
    dorm_room: str
    pickup_code_masked: str
    note: str | None
    expected_delivery_at: datetime | None
    status: str
    is_fragile: bool
    is_large: bool
    estimated_fee: int
    verification_code_expires_at: datetime | None
    verified_at: datetime | None
    claimed_at: datetime | None
    picked_at: datetime | None
    delivered_at: datetime | None
    canceled_at: datetime | None


class PricingRead(BaseModel):
    base_fee: int
    large_fee_extra: int
