from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.common import TimestampedORMModel


class IdentityVerifyRequest(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    student_id: str = Field(min_length=6, max_length=20)
    campus_card_no: str = Field(min_length=6, max_length=30)
    phone: str = Field(min_length=11, max_length=20)
    role: str = Field(default="student", min_length=1)
    dorm_building: str | None = Field(default=None, min_length=1, max_length=30)
    dorm_room: str | None = Field(default=None, min_length=1, max_length=30)


class IdentityVerifyResponse(BaseModel):
    user_id: int
    verified: bool
    message: str


class RunnerProfileRequest(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    campus_card_no: str = Field(min_length=6, max_length=30)
    phone: str = Field(min_length=11, max_length=20)


class PickupCodeRevealRequest(BaseModel):
    actor_id: int
    actor_role: str


class TempCodeIssueRequest(BaseModel):
    actor_id: int
    actor_role: str


class PickupCodeRevealResponse(BaseModel):
    order_id: int
    pickup_code: str
    visible_until: datetime


class TempCodeResponse(BaseModel):
    order_id: int
    verification_code: str
    expires_at: datetime
    message: str


class TempCodeConfirmRequest(BaseModel):
    actor_id: int
    actor_role: str
    code: str = Field(min_length=6, max_length=6)


class AccessLogRead(TimestampedORMModel):
    id: int
    order_id: int
    actor_id: int
    actor_role: str
    visible_until: datetime
    action: str
