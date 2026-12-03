from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.auth import get_current_user, require_roles, require_self
from app.models.order import Order
from app.models.user import User, UserRole
from app.schemas.common import MessageResponse
from app.schemas.order import OrderCreate, OrderRead, OrderUpdate, PricingRead, SavedAddressCreate, SavedAddressRead, SavedAddressUpdate
from app.services.rule_service import get_positive_int_rule
from app.schemas.delivery import DelegateReceiverCreate, DelegateReceiverRead, DeliveryProofRead
from app.services import delivery_service, order_service

router = APIRouter(dependencies=[Depends(require_roles(UserRole.student))])


@router.get("", response_model=list[OrderRead])
def get_orders(user_id: int | None = Query(default=None), db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> list[OrderRead]:
    if user_id is not None:
        require_self(user_id, current)
    return order_service.list_orders(db, current.id)


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> OrderRead:
    require_self(payload.user_id, current)
    try:
        return order_service.create_order(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/pricing", response_model=PricingRead)
def get_pricing(db: Session = Depends(get_db)) -> PricingRead:
    return PricingRead(base_fee=get_positive_int_rule(db, "base_fee", 3), large_fee_extra=get_positive_int_rule(db, "large_fee_extra", 2, allow_zero=True))


@router.get("/addresses", response_model=list[SavedAddressRead])
def get_addresses(user_id: int = Query(...), db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> list[SavedAddressRead]:
    require_self(user_id, current)
    return order_service.list_addresses(db, user_id)


@router.post("/addresses", response_model=SavedAddressRead, status_code=status.HTTP_201_CREATED)
def create_address(payload: SavedAddressCreate, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> SavedAddressRead:
    require_self(payload.user_id, current)
    return order_service.create_address(db, payload)


@router.put("/addresses/{address_id}", response_model=SavedAddressRead)
def update_address(address_id: int, payload: SavedAddressUpdate, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> SavedAddressRead:
    try:
        return order_service.update_address(db, address_id, current.id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.delete("/addresses/{address_id}", response_model=MessageResponse)
def delete_address(address_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> MessageResponse:
    try:
        order_service.delete_address(db, address_id, current.id)
    except ValueError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    return MessageResponse(message="address deleted")


@router.get("/{order_id}/delegates", response_model=list[DelegateReceiverRead])
def get_my_delegates(order_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> list[DelegateReceiverRead]:
    order = db.get(Order, order_id)
    if order is None or order.user_id != current.id:
        raise HTTPException(status_code=403, detail="Order does not belong to this account")
    return delivery_service.list_delegates(db, order_id)


@router.post("/{order_id}/delegates", response_model=DelegateReceiverRead, status_code=status.HTTP_201_CREATED)
def authorize_delegate(order_id: int, payload: DelegateReceiverCreate, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> DelegateReceiverRead:
    order = db.get(Order, order_id)
    if order is None or order.user_id != current.id or payload.order_id != order_id:
        raise HTTPException(status_code=403, detail="Order does not belong to this account")
    try:
        return delivery_service.create_delegate_receiver(db, order_id, payload.name, payload.relation, payload.phone, verified=True)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/ping", response_model=MessageResponse)
def ping() -> MessageResponse:
    return MessageResponse(message="order-management-ok")


@router.get("/{order_id}/proof", response_model=DeliveryProofRead | None)
def get_my_delivery_proof(order_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> DeliveryProofRead | None:
    order = db.get(Order, order_id)
    if order is None or order.user_id != current.id:
        raise HTTPException(status_code=403, detail="Order does not belong to this account")
    return delivery_service.get_delivery_proof(db, order_id)


@router.post("/{order_id}/confirm-receipt", response_model=OrderRead)
def confirm_receipt(order_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> OrderRead:
    try:
        return delivery_service.confirm_receipt(db, order_id, current.id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/{order_id}", response_model=OrderRead)
def update_order(order_id: int, payload: OrderUpdate, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> OrderRead:
    order = db.get(Order, order_id)
    if order is None or order.user_id != current.id:
        raise HTTPException(status_code=403, detail="Order does not belong to this account")
    try:
        return order_service.update_order(db, order_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/{order_id}/cancel", response_model=OrderRead)
def cancel_order(order_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> OrderRead:
    order = db.get(Order, order_id)
    if order is None or order.user_id != current.id:
        raise HTTPException(status_code=403, detail="Order does not belong to this account")
    try:
        return order_service.cancel_order(db, order_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
