from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.api.v1.auth import user_payload
from app.core.auth import get_current_user
from app.models.feedback import Complaint, Review
from app.models.order import Order
from app.models.user import User, UserRole
from app.schemas.order import OrderRead

router = APIRouter()


def session_context(db: Session, user: User) -> dict:
    if user.role == UserRole.student:
        orders = list(db.scalars(select(Order).where(Order.user_id == user.id).order_by(Order.created_at.desc())).all())
    elif user.role == UserRole.runner:
        orders = list(db.scalars(select(Order).where(Order.runner_id == user.id).order_by(Order.created_at.desc())).all())
    else:
        orders = list(db.scalars(select(Order).order_by(Order.created_at.desc())).all())
    reviewed = list(db.scalars(select(Review.order_id).where(Review.user_id == user.id)).all()) if user.role == UserRole.student else []
    complained = list(db.scalars(select(Complaint.order_id).where(Complaint.user_id == user.id)).all()) if user.role == UserRole.student else []
    return {
        "user": user_payload(user),
        "orders": [OrderRead.model_validate(order).model_dump(mode="json") for order in orders],
        "reviewed_order_ids": reviewed,
        "complained_order_ids": complained,
    }


@router.get("/context")
def get_context(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> dict:
    return session_context(db, user)
