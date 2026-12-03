from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import encrypt_pickup_code, generate_order_no, mask_pickup_code
from app.models.order import Order
from app.models.user import SavedAddress, User
from app.schemas.order import OrderCreate, OrderUpdate, SavedAddressCreate, SavedAddressUpdate
from app.utils.order_status import is_editable_order_status
from app.services.rule_service import get_positive_int_rule


def list_orders(db: Session, user_id: int | None = None) -> list[Order]:
    stmt = select(Order).order_by(Order.created_at.desc())
    if user_id is not None:
        stmt = stmt.where(Order.user_id == user_id)
    return list(db.scalars(stmt).all())


def create_order(db: Session, payload: OrderCreate) -> Order:
    user = db.get(User, payload.user_id)
    if user is None:
        raise ValueError("User does not exist")
    if not user.is_active:
        raise ValueError("User account is disabled")
    if not user.verified:
        raise ValueError("Identity verification is required before creating an order")

    order = Order(
        order_no=generate_order_no(),
        user_id=payload.user_id,
        pickup_point=payload.pickup_point,
        dorm_building=payload.dorm_building,
        dorm_room=payload.dorm_room,
        pickup_code_encrypted=encrypt_pickup_code(payload.pickup_code),
        pickup_code_masked=mask_pickup_code(payload.pickup_code),
        note=payload.note,
        expected_delivery_at=payload.expected_delivery_at,
        is_fragile=payload.is_fragile,
        is_large=payload.is_large,
        estimated_fee=get_positive_int_rule(db, "base_fee", 3) + (get_positive_int_rule(db, "large_fee_extra", 2, allow_zero=True) if payload.is_large else 0),
        status="待接单",
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


def get_order_or_404(db: Session, order_id: int) -> Order:
    order = db.get(Order, order_id)
    if not order:
        raise ValueError("Order does not exist")
    return order


def update_order(db: Session, order_id: int, payload: OrderUpdate) -> Order:
    order = get_order_or_404(db, order_id)
    if not is_editable_order_status(order.status):
        raise ValueError("Current order status does not allow updates")

    update_data = payload.model_dump(exclude_unset=True)
    pickup_code = update_data.pop("pickup_code", None)
    for field, value in update_data.items():
        setattr(order, field, value)

    if pickup_code:
        order.pickup_code_encrypted = encrypt_pickup_code(pickup_code)
        order.pickup_code_masked = mask_pickup_code(pickup_code)

    db.commit()
    db.refresh(order)
    return order


def cancel_order(db: Session, order_id: int) -> Order:
    order = get_order_or_404(db, order_id)
    if not is_editable_order_status(order.status):
        raise ValueError("Only unclaimed orders can be canceled; contact support after a runner claims the order")
    order.status = "已取消"
    order.canceled_at = datetime.utcnow()
    db.commit()
    db.refresh(order)
    return order


def list_addresses(db: Session, user_id: int) -> list[SavedAddress]:
    stmt = select(SavedAddress).where(SavedAddress.user_id == user_id).order_by(SavedAddress.is_default.desc())
    return list(db.scalars(stmt).all())


def create_address(db: Session, payload: SavedAddressCreate) -> SavedAddress:
    if payload.is_default:
        for address in list_addresses(db, payload.user_id):
            address.is_default = False

    address = SavedAddress(**payload.model_dump())
    db.add(address)
    db.commit()
    db.refresh(address)
    return address


def update_address(db: Session, address_id: int, user_id: int, payload: SavedAddressUpdate) -> SavedAddress:
    address = db.get(SavedAddress, address_id)
    if address is None or address.user_id != user_id:
        raise ValueError("Address does not belong to this account")
    if payload.is_default:
        for item in list_addresses(db, user_id):
            item.is_default = False
    for key, value in payload.model_dump().items():
        setattr(address, key, value)
    db.commit()
    db.refresh(address)
    return address


def delete_address(db: Session, address_id: int, user_id: int) -> None:
    address = db.get(SavedAddress, address_id)
    if address is None or address.user_id != user_id:
        raise ValueError("Address does not belong to this account")
    db.delete(address)
    db.commit()
