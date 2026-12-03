from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import TimestampedORMModel


class ReviewCreate(BaseModel):
    order_id: int
    user_id: int
    runner_id: int
    score_speed: int = Field(ge=1, le=5)
    score_attitude: int = Field(ge=1, le=5)
    score_integrity: int = Field(ge=1, le=5)
    content: str | None = None


class ReviewRead(TimestampedORMModel):
    id: int
    order_id: int
    user_id: int
    runner_id: int
    score_speed: int
    score_attitude: int
    score_integrity: int
    content: str | None


class ComplaintCreate(BaseModel):
    order_id: int
    user_id: int
    complaint_type: str
    description: str


class ComplaintUpdate(BaseModel):
    status: str
    handler_note: str | None = None


class ComplaintRead(TimestampedORMModel):
    id: int
    order_id: int
    user_id: int
    complaint_type: str
    description: str
    status: str
    handler_note: str | None
    sla_deadline: datetime | None = None
    is_overdue: bool = False
    order_no: str | None = None
    student_name: str | None = None


class CreditSummary(BaseModel):
    user_id: int
    name: str
    role: str
    credit_score: float


class CreditProfile(BaseModel):
    credit_score: float
    completed_orders: int
    rating_count: int
    rating_average: float | None
    reviews: list[ReviewRead]
