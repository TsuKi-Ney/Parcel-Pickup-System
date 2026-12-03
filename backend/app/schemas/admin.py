from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import TimestampedORMModel


class DashboardStats(BaseModel):
    total_orders: int
    pending_orders: int
    delivering_orders: int
    complaint_rate: float
    average_credit_score: float
    overdue_orders: int
    overdue_complaints: int


class HotspotStat(BaseModel):
    pickup_point: str
    dorm_building: str
    order_count: int


class RuleConfigRead(TimestampedORMModel):
    id: int
    key: str
    value: str
    description: str | None


class RuleConfigUpdate(BaseModel):
    value: str
    description: str | None = None


class UserAdminRead(TimestampedORMModel):
    id: int
    name: str
    student_id: str
    campus_card_no: str
    role: str
    verified: bool
    dorm_building: str | None
    dorm_room: str | None
    credit_score: float
    is_active: bool


class UserAdminUpdate(BaseModel):
    verified: bool | None = None
    is_active: bool | None = None
    credit_score: float | None = None


class AdminOrderUpdate(BaseModel):
    action: Literal["reopen", "cancel"]
    reason: str = Field(min_length=5, max_length=300)


class AuditLogRead(TimestampedORMModel):
    id: int
    actor_id: int | None
    actor_role: str | None
    action: str
    target_type: str
    target_id: int | None
    detail: str | None
