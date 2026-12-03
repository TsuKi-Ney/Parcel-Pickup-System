from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.user import User
from app.schemas.runner import RouteBoardItem
from app.services.order_service import get_order_or_404
from app.utils.order_status import (
    is_active_delivery_status,
    is_claimable_order_status,
)


VALID_STATUS_UPDATES = {"配送中"}


def list_order_pool(db: Session, dorm_building: str | None = None) -> list[Order]:
    stmt = select(Order).order_by(Order.created_at.desc())
    orders = [order for order in db.scalars(stmt).all() if is_claimable_order_status(order.status)]
    if dorm_building:
        orders = [order for order in orders if order.dorm_building == dorm_building]
    return orders


def claim_order(db: Session, order_id: int, runner_id: int) -> Order:
    runner = db.get(User, runner_id)
    if runner is None:
        raise ValueError("Runner does not exist")
    if not runner.is_active:
        raise ValueError("Runner account is disabled")
    if not runner.verified:
        raise ValueError("Runner must complete identity verification before claiming orders")
    if runner.role.value != "runner":
        raise ValueError("Only runner accounts can claim orders")

    result = db.execute(update(Order).where(
        Order.id == order_id, Order.status == "待接单", Order.runner_id.is_(None),
    ).values(runner_id=runner_id, status="待取件", claimed_at=datetime.utcnow()))
    if result.rowcount != 1:
        db.rollback()
        raise ValueError("Current order has already been claimed")
    db.commit()
    return get_order_or_404(db, order_id)


def update_runner_status(db: Session, order_id: int, runner_id: int, status: str) -> Order:
    if status not in VALID_STATUS_UPDATES:
        raise ValueError("Unsupported delivery status; only 配送中 is allowed here")

    order = get_order_or_404(db, order_id)
    runner = db.get(User, runner_id)
    if runner is None or not runner.is_active or runner.role.value != "runner":
        raise ValueError("An active runner account is required")
    if order.runner_id != runner_id:
        raise ValueError("Only the assigned runner can update this order")
    if order.status != "已取件":
        raise ValueError("Pickup verification must finish before delivery starts")
    order.status = status
    db.commit()
    db.refresh(order)
    return order


def update_runner_status_by_runner(db: Session, runner_id: int, status: str) -> Order:
    if status not in VALID_STATUS_UPDATES:
        raise ValueError("Unsupported delivery status; only 配送中 is allowed here")

    stmt = select(Order).where(Order.runner_id == runner_id).order_by(Order.claimed_at.desc(), Order.created_at.desc())
    order = next((item for item in db.scalars(stmt).all() if item.status == "已取件"), None)
    if order is None:
        raise ValueError("Runner has no active order to update")

    return update_runner_status(db, order.id, runner_id, status)


def route_board(db: Session) -> list[RouteBoardItem]:
    stmt = select(Order).order_by(Order.expected_delivery_at.asc().nullslast(), Order.created_at.desc())
    board: dict[str, RouteBoardItem] = {}
    for order in db.scalars(stmt).all():
        if not is_active_delivery_status(order.status):
            continue
        item = board.get(order.dorm_building)
        if item is None:
            board[order.dorm_building] = RouteBoardItem(
                dorm_building=order.dorm_building,
                order_count=1,
                latest_expected_delivery_at=order.expected_delivery_at,
            )
        else:
            item.order_count += 1
            if order.expected_delivery_at and (
                item.latest_expected_delivery_at is None or order.expected_delivery_at > item.latest_expected_delivery_at
            ):
                item.latest_expected_delivery_at = order.expected_delivery_at
    return sorted(board.values(), key=lambda item: (-item.order_count, item.dorm_building))
