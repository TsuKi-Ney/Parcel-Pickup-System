from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.feedback import Complaint, Review
from app.models.order import Order
from app.models.user import User
from app.schemas.feedback import ComplaintCreate, ReviewCreate
from app.utils.order_status import is_delivered_order_status, normalize_complaint_status, canonical_complaint_statuses


def list_reviews(db: Session) -> list[Review]:
    return list(db.scalars(select(Review).order_by(Review.created_at.desc())).all())


def create_review(db: Session, payload: ReviewCreate) -> Review:
    order = db.get(Order, payload.order_id)
    if order is None:
        raise ValueError("Order does not exist")
    if order.user_id != payload.user_id or order.runner_id != payload.runner_id:
        raise ValueError("Review user or runner does not match the order")
    if not is_delivered_order_status(order.status):
        raise ValueError("Reviews can only be submitted after delivery is complete")

    existing_review = db.scalar(select(Review).where(Review.order_id == payload.order_id))
    if existing_review is not None:
        raise ValueError("This order has already been reviewed")

    review = Review(**payload.model_dump())
    db.add(review)

    runner = db.get(User, payload.runner_id)
    if runner:
        average = (payload.score_speed + payload.score_attitude + payload.score_integrity) / 3
        runner.credit_score = max(60.0, min(100.0, runner.credit_score * 0.9 + average * 2))

    db.commit()
    db.refresh(review)
    return review


def list_complaints(db: Session) -> list[Complaint]:
    return list(db.scalars(select(Complaint).order_by(Complaint.created_at.desc())).all())


def create_complaint(db: Session, payload: ComplaintCreate) -> Complaint:
    order = db.get(Order, payload.order_id)
    if order is None:
        raise ValueError("Order does not exist")
    if order.user_id != payload.user_id:
        raise ValueError("Only the order owner can file a complaint")

    complaint = Complaint(**payload.model_dump(), status="待处理")
    db.add(complaint)

    db.commit()
    db.refresh(complaint)
    return complaint


def update_complaint(db: Session, complaint_id: int, status: str, handler_note: str | None) -> Complaint:
    complaint = db.get(Complaint, complaint_id)
    if complaint is None:
        raise ValueError("Complaint does not exist")
    normalized = normalize_complaint_status(status)
    if normalized not in canonical_complaint_statuses():
        raise ValueError("Unsupported complaint status")
    if complaint.status == "已处理" and normalized != "已处理":
        raise ValueError("Processed complaints cannot be reopened")
    complaint.status = normalized
    complaint.handler_note = handler_note
    db.commit()
    db.refresh(complaint)
    return complaint


def credit_board(db: Session) -> list[User]:
    stmt = select(User).where(User.role.in_(["student", "runner"])).order_by(User.credit_score.desc())
    return list(db.scalars(stmt).all())
