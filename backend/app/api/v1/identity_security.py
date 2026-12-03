from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.auth import get_current_user, require_roles, require_self
from app.models.user import User, UserRole
from app.schemas.common import MessageResponse
from app.schemas.security import (
    AccessLogRead,
    IdentityVerifyRequest,
    IdentityVerifyResponse,
    RunnerProfileRequest,
    PickupCodeRevealRequest,
    PickupCodeRevealResponse,
    TempCodeConfirmRequest,
    TempCodeIssueRequest,
    TempCodeResponse,
)
from app.services import security_service

router = APIRouter()


@router.post("/verify", response_model=IdentityVerifyResponse, dependencies=[Depends(require_roles(UserRole.student))])
def verify_identity(payload: IdentityVerifyRequest, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> IdentityVerifyResponse:
    if payload.student_id != current.student_id:
        raise HTTPException(status_code=403, detail="Identity must match the signed-in account")
    try:
        user = security_service.verify_identity(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return IdentityVerifyResponse(user_id=user.id, verified=user.verified, message="profile submitted for review" if not user.verified else "profile already approved")


@router.post("/runner/profile", response_model=IdentityVerifyResponse, dependencies=[Depends(require_roles(UserRole.runner))])
def submit_runner_profile(payload: RunnerProfileRequest, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> IdentityVerifyResponse:
    try:
        user = security_service.submit_runner_profile(db, current, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return IdentityVerifyResponse(user_id=user.id, verified=user.verified, message="profile submitted for review" if not user.verified else "profile already approved")


@router.post("/orders/{order_id}/reveal-code", response_model=PickupCodeRevealResponse, dependencies=[Depends(require_roles(UserRole.student, UserRole.runner))])
def reveal_pickup_code(
    order_id: int,
    payload: PickupCodeRevealRequest,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> PickupCodeRevealResponse:
    require_self(payload.actor_id, current)
    if payload.actor_role != current.role.value:
        raise HTTPException(status_code=403, detail="Role does not match the signed-in account")
    try:
        code, visible_until = security_service.reveal_pickup_code(
            db,
            order_id,
            payload.actor_id,
            payload.actor_role,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    return PickupCodeRevealResponse(order_id=order_id, pickup_code=code, visible_until=visible_until)


@router.post("/orders/{order_id}/issue-temp-code", response_model=TempCodeResponse, dependencies=[Depends(require_roles(UserRole.runner))])
def issue_temp_code(
    order_id: int,
    payload: TempCodeIssueRequest,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> TempCodeResponse:
    require_self(payload.actor_id, current)
    if payload.actor_role != current.role.value:
        raise HTTPException(status_code=403, detail="Role does not match the signed-in account")
    try:
        code, expires_at = security_service.issue_temp_verification_code(
            db,
            order_id,
            payload.actor_id,
            payload.actor_role,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    return TempCodeResponse(
        order_id=order_id,
        verification_code=code,
        expires_at=expires_at,
        message="temp code issued",
    )


@router.post("/orders/{order_id}/confirm-temp-code", response_model=MessageResponse, dependencies=[Depends(require_roles(UserRole.student))])
def confirm_temp_code(
    order_id: int,
    payload: TempCodeConfirmRequest,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> MessageResponse:
    require_self(payload.actor_id, current)
    if payload.actor_role != current.role.value:
        raise HTTPException(status_code=403, detail="Role does not match the signed-in account")
    try:
        security_service.confirm_temp_verification_code(
            db,
            order_id,
            payload.actor_id,
            payload.actor_role,
            payload.code,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return MessageResponse(message="temp code confirmed")


@router.get("/orders/{order_id}/access-logs", response_model=list[AccessLogRead])
def get_access_logs(
    order_id: int,
    actor_id: int,
    actor_role: str,
    filter_actor_id: int | None = None,
    filter_actor_role: str | None = None,
    start_time: str | None = None,
    end_time: str | None = None,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> list[AccessLogRead]:
    require_self(actor_id, current)
    if actor_role != current.role.value:
        raise HTTPException(status_code=403, detail="Role does not match the signed-in account")
    try:
        parsed_start = None if start_time is None else datetime.fromisoformat(start_time)
        parsed_end = None if end_time is None else datetime.fromisoformat(end_time)
        return security_service.list_access_logs(
            db,
            order_id,
            actor_id,
            actor_role,
            filter_actor_id,
            filter_actor_role,
            parsed_start,
            parsed_end,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
