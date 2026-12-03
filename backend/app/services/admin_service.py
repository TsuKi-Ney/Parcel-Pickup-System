from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.admin import AuditLog, RuleConfig
from app.models.feedback import Complaint
from app.models.security import UserVerificationRecord
from app.models.order import Order
from app.models.user import User
from app.schemas.admin import DashboardStats, HotspotStat
from app.services.rule_service import get_positive_int_rule
from app.utils.order_status import is_claimable_order_status, normalize_order_status


def record_audit(db: Session, actor_id: int, action: str, target_type: str, target_id: int | None, detail: str) -> None:
    db.add(AuditLog(actor_id=actor_id, actor_role="admin", action=action, target_type=target_type, target_id=target_id, detail=detail))


def list_audit_logs(db: Session) -> list[AuditLog]:
    return list(db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc(), AuditLog.id.desc()).limit(100)).all())


def dashboard_stats(db: Session) -> DashboardStats:
    orders = list(db.scalars(select(Order)).all())
    total_orders = len(orders)
    pending_orders = sum(1 for order in orders if is_claimable_order_status(order.status))
    delivering_orders = sum(1 for order in orders if normalize_order_status(order.status) == "配送中")
    complaint_count = db.scalar(select(func.count(Complaint.id))) or 0
    avg_credit = db.scalar(select(func.avg(User.credit_score)).where(User.role.in_(["student", "runner"]))) or 100.0
    now = datetime.utcnow()
    timeout_minutes = get_positive_int_rule(db, "timeout_minutes", 45)
    sla_hours = get_positive_int_rule(db, "complaint_sla_hours", 24)
    overdue_orders = sum(1 for order in orders if order.expected_delivery_at and order.status not in {"已送达", "已取消"} and order.expected_delivery_at + timedelta(minutes=timeout_minutes) < now)
    complaints = list(db.scalars(select(Complaint)).all())
    overdue_complaints = sum(1 for item in complaints if item.status != "已处理" and item.created_at + timedelta(hours=sla_hours) < now)

    complaint_rate = round((complaint_count / total_orders) * 100, 2) if total_orders else 0.0
    return DashboardStats(
        total_orders=total_orders,
        pending_orders=pending_orders,
        delivering_orders=delivering_orders,
        complaint_rate=complaint_rate,
        average_credit_score=round(float(avg_credit), 2),
        overdue_orders=overdue_orders,
        overdue_complaints=overdue_complaints,
    )


def hotspot_stats(db: Session) -> list[HotspotStat]:
    stmt = (
        select(Order.pickup_point, Order.dorm_building, func.count(Order.id))
        .group_by(Order.pickup_point, Order.dorm_building)
        .order_by(func.count(Order.id).desc(), Order.pickup_point.asc())
        .limit(10)
    )
    return [
        HotspotStat(pickup_point=row[0], dorm_building=row[1], order_count=row[2])
        for row in db.execute(stmt).all()
    ]


def list_all_orders(db: Session) -> list[Order]:
    return list(db.scalars(select(Order).order_by(Order.created_at.desc())).all())


def update_order_admin(
    db: Session,
    order_id: int,
    action: str,
    reason: str,
    actor_id: int,
) -> Order:
    order = db.get(Order, order_id)
    if order is None:
        raise ValueError("Order does not exist")
    if action == "reopen" and order.status == "待取件":
        order.status = "待接单"
        order.runner_id = None
        order.claimed_at = None
        order.verification_code = None
        order.verification_code_issued_at = None
        order.verification_code_expires_at = None
        order.verification_confirmed_by = None
        order.verified_at = None
        order.picked_at = None
    elif action == "cancel" and order.status in {"待接单", "待取件"}:
        order.status = "已取消"
        order.canceled_at = datetime.utcnow()
        order.verification_code = None
        order.verification_code_issued_at = None
        order.verification_code_expires_at = None
    else:
        raise ValueError("Only unpicked orders can be reopened or canceled as an exception")
    record_audit(db, actor_id, f"order_{action}", "order", order_id, reason.strip())
    db.commit()
    db.refresh(order)
    return order


def list_all_users(db: Session) -> list[User]:
    return list(db.scalars(select(User).order_by(User.created_at.desc())).all())


def update_user_admin(
    db: Session,
    user_id: int,
    verified: bool | None = None,
    is_active: bool | None = None,
    credit_score: float | None = None,
    actor_id: int | None = None,
) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise ValueError("User does not exist")
    if user.role.value == "admin" and is_active is False:
        raise ValueError("Administrator accounts cannot be disabled here")
    if verified is not None:
        user.verified = verified
        pending = db.scalar(select(UserVerificationRecord).where(
            UserVerificationRecord.user_id == user_id,
            UserVerificationRecord.verification_result == "pending",
        ).order_by(UserVerificationRecord.created_at.desc(), UserVerificationRecord.id.desc()))
        if pending is not None:
            pending.verification_result = "approved" if verified else "rejected"
    if is_active is not None:
        user.is_active = is_active
    if credit_score is not None:
        user.credit_score = credit_score
    if actor_id is not None:
        record_audit(db, actor_id, "user_update", "user", user_id, f"verified={verified}, active={is_active}, credit={credit_score}")
    db.commit()
    db.refresh(user)
    return user


def list_rules(db: Session) -> list[RuleConfig]:
    return list(db.scalars(select(RuleConfig).order_by(RuleConfig.key.asc())).all())


def upsert_rule(db: Session, key: str, value: str, description: str | None, actor_id: int | None = None) -> RuleConfig:
    if key not in {"timeout_minutes", "complaint_sla_hours", "base_fee", "large_fee_extra"}:
        raise ValueError("Unsupported operational rule")
    if key in {"timeout_minutes", "complaint_sla_hours", "base_fee", "large_fee_extra"} and (not value.isdigit() or not 0 <= int(value) <= 10080 or (key != "large_fee_extra" and int(value) == 0)):
        raise ValueError("Rule value must be a number in the allowed range")
    rule = db.scalar(select(RuleConfig).where(RuleConfig.key == key))
    if rule is None:
        rule = RuleConfig(key=key, value=value, description=description)
        db.add(rule)
    else:
        rule.value = value
        rule.description = description
    if actor_id is not None:
        db.flush()
        record_audit(db, actor_id, "rule_update", "rule", rule.id, f"{key}={value}")
    db.commit()
    db.refresh(rule)
    return rule
