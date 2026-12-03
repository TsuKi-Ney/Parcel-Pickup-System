from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.auth import get_current_user, require_roles, require_self
from app.models.order import Order
from app.models.user import User, UserRole
from app.schemas.common import MessageResponse
from app.schemas.delivery import (
    DelegateReceiverRead,
    DeliveryConfirmByRunnerRequest,
    DeliveryConfirmRequest,
    DeliveryProofRead,
)
from app.services import delivery_service

router = APIRouter(dependencies=[Depends(require_roles(UserRole.runner))])


@router.get("/orders/{order_id}/delegates", response_model=list[DelegateReceiverRead])
def get_delegates(order_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> list[DelegateReceiverRead]:
    order = db.get(Order, order_id)
    if order is None or order.runner_id != current.id:
        raise HTTPException(status_code=403, detail="Order is not assigned to this runner")
    return delivery_service.list_delegates(db, order_id)


@router.post("/orders/{order_id}/confirm", response_model=DeliveryProofRead)
def confirm_delivery(
    order_id: int,
    payload: DeliveryConfirmRequest,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> DeliveryProofRead:
    require_self(payload.runner_id, current)
    try:
        return delivery_service.confirm_delivery(
            db,
            order_id,
            payload.runner_id,
            payload.proof_type,
            payload.photo_url,
            payload.recipient_name,
            payload.location_note,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/confirm", response_model=DeliveryProofRead)
def confirm_delivery_by_runner(
    payload: DeliveryConfirmByRunnerRequest,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> DeliveryProofRead:
    require_self(payload.runner_id, current)
    try:
        return delivery_service.confirm_delivery_by_runner(
            db,
            payload.runner_id,
            payload.proof_type,
            payload.photo_url,
            payload.recipient_name,
            payload.location_note,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/orders/{order_id}/proof", response_model=DeliveryProofRead | None)
def get_delivery_proof(order_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> DeliveryProofRead | None:
    order = db.get(Order, order_id)
    if order is None or order.runner_id != current.id:
        raise HTTPException(status_code=403, detail="Order is not assigned to this runner")
    return delivery_service.get_delivery_proof(db, order_id)


@router.get("/reminder-template", response_model=MessageResponse)
def reminder_template() -> MessageResponse:
    return MessageResponse(message="请与收件人确认交接时间；无人接收时联系收件人，不要擅自放置包裹。")
