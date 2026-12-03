from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import TimestampedORMModel


class DelegateReceiverCreate(BaseModel):
    order_id: int
    name: str
    relation: str
    phone: str


class DelegateReceiverRead(TimestampedORMModel):
    id: int
    order_id: int
    name: str
    relation: str
    phone: str
    is_verified: bool


class DeliveryConfirmRequest(BaseModel):
    runner_id: int
    proof_type: str = "线上签收"
    photo_url: str | None = None
    recipient_name: str | None = None
    location_note: str | None = None


class DeliveryConfirmByRunnerRequest(DeliveryConfirmRequest):
    pass


class DeliveryProofRead(TimestampedORMModel):
    id: int
    order_id: int
    proof_type: str
    photo_url: str | None
    recipient_name: str | None
    location_note: str | None
    signed_at: datetime | None
    sign_status: str
