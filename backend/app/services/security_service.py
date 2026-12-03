import re
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import decrypt_pickup_code, generate_temp_code
from app.models.security import PickupCodeAccessLog, UserVerificationRecord
from app.models.user import User
from app.schemas.security import IdentityVerifyRequest
from app.schemas.security import RunnerProfileRequest
from app.services.order_service import get_order_or_404
from app.utils.order_status import is_closed_order_status, is_pending_pickup_status

TEMP_CODE_TTL_MINUTES = 10
PICKUP_CODE_TTL_MINUTES = 15


def _normalize_role(role: str) -> str:
    return role.strip().lower()


def _validate_identity_payload(payload: IdentityVerifyRequest) -> None:
    if not payload.name.strip():
        raise ValueError("Name is required")
    if not re.fullmatch(r"[A-Za-z0-9]{6,20}", payload.student_id):
        raise ValueError("Student ID must be 6-20 letters or digits")
    if not re.fullmatch(r"[A-Za-z0-9]{6,30}", payload.campus_card_no):
        raise ValueError("Campus card number must be 6-30 letters or digits")
    if not re.fullmatch(r"1\d{10}", payload.phone):
        raise ValueError("Phone number format is invalid")

    normalized_role = _normalize_role(payload.role)
    if normalized_role != "student":
        raise ValueError("Public verification only supports students; runner and admin roles require staff approval")
    if normalized_role == "student" and (not payload.dorm_building or not payload.dorm_room):
        raise ValueError("Student verification must include dorm building and dorm room")


def _get_user_or_raise(db: Session, actor_id: int, actor_role: str) -> User:
    user = db.get(User, actor_id)
    if user is None:
        raise ValueError("User does not exist")
    if not user.is_active:
        raise ValueError("Account is disabled")
    if user.role.value != _normalize_role(actor_role):
        raise ValueError("Role does not match the current user")
    if user.role.value != "admin" and not user.verified:
        raise ValueError("Identity verification is required first")
    return user


def _append_access_log(
    db: Session,
    order_id: int,
    actor_id: int,
    actor_role: str,
    action: str,
    visible_until: datetime | None = None,
) -> None:
    db.add(
        PickupCodeAccessLog(
            order_id=order_id,
            actor_id=actor_id,
            actor_role=_normalize_role(actor_role),
            visible_until=visible_until or datetime.utcnow(),
            action=action,
        )
    )


def verify_identity(db: Session, payload: IdentityVerifyRequest) -> User:
    _validate_identity_payload(payload)

    user = db.scalar(select(User).where(User.student_id == payload.student_id))
    campus_card_owner = db.scalar(select(User).where(User.campus_card_no == payload.campus_card_no))
    if campus_card_owner is not None and (user is None or campus_card_owner.id != user.id):
        raise ValueError("Campus card number is already bound to another user")

    normalized_role = _normalize_role(payload.role)
    if user is None:
        raise ValueError("An existing signed-in student account is required")
    else:
        if user.role.value != "student" or not user.is_active:
            raise ValueError("This account cannot be verified through the public form")
        if user.campus_card_no != payload.campus_card_no or user.phone != payload.phone:
            raise ValueError("Existing account details do not match")
        changed = (user.name != payload.name.strip() or user.dorm_building != payload.dorm_building or user.dorm_room != payload.dorm_room)
        user.name = payload.name.strip()
        user.campus_card_no = payload.campus_card_no
        user.phone = payload.phone
        if changed:
            user.verified = False
        user.dorm_building = payload.dorm_building
        user.dorm_room = payload.dorm_room

    verification = UserVerificationRecord(
        user_id=user.id,
        name=user.name,
        role=user.role.value if hasattr(user.role, "value") else str(user.role),
        student_id=payload.student_id,
        campus_card_no=payload.campus_card_no,
        phone=payload.phone,
        dorm_building=payload.dorm_building,
        dorm_room=payload.dorm_room,
        verification_result="approved" if user.verified else "pending",
    )
    db.add(verification)
    db.commit()
    db.refresh(user)
    return user


def submit_runner_profile(db: Session, user: User, payload: RunnerProfileRequest) -> User:
    if user.role.value != "runner" or not user.is_active:
        raise ValueError("Only active runners can submit runner profiles")
    if not re.fullmatch(r"1\d{10}", payload.phone):
        raise ValueError("Phone number format is invalid")
    if user.campus_card_no != payload.campus_card_no or user.phone != payload.phone:
        raise ValueError("Account card and phone must match the existing runner account")
    if user.name != payload.name.strip():
        user.name = payload.name.strip()
        user.verified = False
    db.add(UserVerificationRecord(
        user_id=user.id, name=user.name, role="runner", student_id=user.student_id,
        campus_card_no=user.campus_card_no, phone=user.phone,
        verification_result="approved" if user.verified else "pending",
    ))
    db.commit()
    db.refresh(user)
    return user


def reveal_pickup_code(db: Session, order_id: int, actor_id: int, actor_role: str) -> tuple[str, datetime]:
    actor = _get_user_or_raise(db, actor_id, actor_role)
    order = get_order_or_404(db, order_id)

    if is_closed_order_status(order.status):
        raise ValueError("Pickup code cannot be viewed for closed orders")
    if actor.id not in {order.user_id, order.runner_id}:
        raise ValueError("Only the order owner and assigned runner can view the pickup code")
    if actor.role.value == "runner" and (order.runner_id != actor.id or order.claimed_at is None):
        raise ValueError("Runner must claim the order before the pickup code can be revealed")

    visible_until = datetime.utcnow() + timedelta(minutes=PICKUP_CODE_TTL_MINUTES)
    _append_access_log(db, order.id, actor.id, actor.role.value, "reveal_pickup_code", visible_until)
    db.commit()
    return decrypt_pickup_code(order.pickup_code_encrypted), visible_until


def issue_temp_verification_code(
    db: Session,
    order_id: int,
    actor_id: int,
    actor_role: str,
) -> tuple[str, datetime]:
    actor = _get_user_or_raise(db, actor_id, actor_role)
    order = get_order_or_404(db, order_id)

    if actor.role.value != "runner":
        raise ValueError("Only the assigned runner can issue a temp verification code")
    if order.runner_id != actor.id or order.claimed_at is None:
        raise ValueError("Runner must claim the order before issuing a temp verification code")
    if is_closed_order_status(order.status):
        raise ValueError("Temp verification code cannot be issued for closed orders")
    if not is_pending_pickup_status(order.status):
        raise ValueError("Temp verification code can only be issued while the order is waiting for pickup")

    now = datetime.utcnow()
    expires_at = now + timedelta(minutes=TEMP_CODE_TTL_MINUTES)
    order.verification_code = generate_temp_code(6)
    order.verification_code_issued_at = now
    order.verification_code_expires_at = expires_at
    order.verification_confirmed_by = None
    order.verified_at = None

    _append_access_log(db, order.id, actor.id, actor.role.value, "issue_temp_code", expires_at)
    db.commit()
    return order.verification_code, expires_at


def confirm_temp_verification_code(
    db: Session,
    order_id: int,
    actor_id: int,
    actor_role: str,
    code: str,
) -> None:
    actor = _get_user_or_raise(db, actor_id, actor_role)
    order = get_order_or_404(db, order_id)

    if is_closed_order_status(order.status):
        raise ValueError("Temp verification is not allowed for closed orders")
    if actor.role.value != "student" or actor.id != order.user_id:
        raise ValueError("Only the order owner can confirm the temp verification code")
    if not is_pending_pickup_status(order.status):
        raise ValueError("Temp verification is only allowed before the order is marked as picked up")
    if not order.verification_code:
        raise ValueError("Temp verification code has not been issued yet")
    if order.verification_code != code:
        _append_access_log(db, order.id, actor.id, actor.role.value, "confirm_temp_code_failed")
        db.commit()
        raise ValueError("Temp verification code is incorrect")
    if order.verification_code_expires_at and datetime.utcnow() > order.verification_code_expires_at:
        _append_access_log(db, order.id, actor.id, actor.role.value, "confirm_temp_code_expired")
        db.commit()
        raise ValueError("Temp verification code has expired")

    order.verified_at = datetime.utcnow()
    order.verification_confirmed_by = actor.id
    order.picked_at = order.picked_at or datetime.utcnow()
    order.status = "已取件"
    order.verification_code = None
    order.verification_code_issued_at = None
    order.verification_code_expires_at = None

    _append_access_log(db, order.id, actor.id, actor.role.value, "confirm_temp_code")
    db.commit()


def list_access_logs(
    db: Session,
    order_id: int,
    actor_id: int,
    actor_role: str,
    filter_actor_id: int | None = None,
    filter_actor_role: str | None = None,
    start_time: datetime | None = None,
    end_time: datetime | None = None,
) -> list[PickupCodeAccessLog]:
    actor = _get_user_or_raise(db, actor_id, actor_role)
    order = get_order_or_404(db, order_id)
    if actor.role.value != "admin" and actor.id not in {order.user_id, order.runner_id}:
        raise ValueError("Only the order owner, assigned runner, or admin can view access logs")

    stmt = select(PickupCodeAccessLog).where(PickupCodeAccessLog.order_id == order_id)
    if filter_actor_id is not None:
        stmt = stmt.where(PickupCodeAccessLog.actor_id == filter_actor_id)
    if filter_actor_role:
        stmt = stmt.where(PickupCodeAccessLog.actor_role == _normalize_role(filter_actor_role))
    if start_time is not None:
        stmt = stmt.where(PickupCodeAccessLog.created_at >= start_time)
    if end_time is not None:
        stmt = stmt.where(PickupCodeAccessLog.created_at <= end_time)
    stmt = stmt.order_by(PickupCodeAccessLog.created_at.desc())
    return list(db.scalars(stmt).all())
