from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.auth import get_current_user, require_roles, require_self
from app.models.user import User, UserRole
from app.models.feedback import Review
from app.models.order import Order
from app.schemas.feedback import (
    ComplaintCreate,
    ComplaintRead,
    ComplaintUpdate,
    CreditSummary,
    CreditProfile,
    ReviewCreate,
    ReviewRead,
)
from app.services import feedback_service
from app.services.rule_service import get_positive_int_rule
from app.services.admin_service import record_audit

router = APIRouter()


def complaint_read(db: Session, complaint) -> ComplaintRead:
    deadline = complaint.created_at + timedelta(hours=get_positive_int_rule(db, "complaint_sla_hours", 24))
    order = db.get(Order, complaint.order_id)
    student = db.get(User, complaint.user_id)
    return ComplaintRead.model_validate(complaint).model_copy(update={
        "sla_deadline": deadline,
        "is_overdue": complaint.status != "已处理" and datetime.utcnow() > deadline,
        "order_no": order.order_no if order else None,
        "student_name": student.name if student else None,
    })


@router.get("/reviews", response_model=list[ReviewRead], dependencies=[Depends(require_roles(UserRole.student))])
def get_reviews(db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> list[ReviewRead]:
    return [review for review in feedback_service.list_reviews(db) if review.user_id == current.id]


@router.post("/reviews", response_model=ReviewRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_roles(UserRole.student))])
def create_review(payload: ReviewCreate, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> ReviewRead:
    require_self(payload.user_id, current)
    try:
        return feedback_service.create_review(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/complaints", response_model=list[ComplaintRead], dependencies=[Depends(require_roles(UserRole.student, UserRole.admin))])
def get_complaints(db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> list[ComplaintRead]:
    complaints = feedback_service.list_complaints(db)
    visible = complaints if current.role == UserRole.admin else [item for item in complaints if item.user_id == current.id]
    return [complaint_read(db, item) for item in visible]


@router.post("/complaints", response_model=ComplaintRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_roles(UserRole.student))])
def create_complaint(payload: ComplaintCreate, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> ComplaintRead:
    require_self(payload.user_id, current)
    try:
        return complaint_read(db, feedback_service.create_complaint(db, payload))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/complaints/{complaint_id}", response_model=ComplaintRead, dependencies=[Depends(require_roles(UserRole.admin))])
def update_complaint(complaint_id: int, payload: ComplaintUpdate, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> ComplaintRead:
    try:
        complaint = feedback_service.update_complaint(db, complaint_id, payload.status, payload.handler_note)
        record_audit(db, current.id, "complaint_update", "complaint", complaint_id, f"{payload.status}: {payload.handler_note or ''}")
        db.commit()
        return complaint_read(db, complaint)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/credit/me", response_model=CreditProfile)
def get_my_credit(db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> CreditProfile:
    if current.role == UserRole.runner:
        reviews = list(db.scalars(select(Review).where(Review.runner_id == current.id).order_by(Review.created_at.desc())).all())
        orders = list(db.scalars(select(Order).where(Order.runner_id == current.id, Order.status == "已送达")).all())
        scores = [(r.score_speed + r.score_attitude + r.score_integrity) / 3 for r in reviews]
    else:
        reviews = list(db.scalars(select(Review).where(Review.user_id == current.id).order_by(Review.created_at.desc())).all())
        orders = list(db.scalars(select(Order).where(Order.user_id == current.id, Order.status == "已送达")).all())
        scores = []
    return CreditProfile(
        credit_score=current.credit_score, completed_orders=len(orders),
        rating_count=len(reviews), rating_average=round(sum(scores) / len(scores), 2) if scores else None,
        reviews=[ReviewRead.model_validate(r) for r in reviews],
    )


@router.get("/credit-board", response_model=list[CreditSummary], dependencies=[Depends(require_roles(UserRole.admin))])
def get_credit_board(db: Session = Depends(get_db)) -> list[CreditSummary]:
    return [
        CreditSummary(
            user_id=user.id,
            name=user.name,
            role=user.role.value if hasattr(user.role, "value") else str(user.role),
            credit_score=user.credit_score,
        )
        for user in feedback_service.credit_board(db)
    ]
