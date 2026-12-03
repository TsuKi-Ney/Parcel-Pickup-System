from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.admin import (
    AdminOrderUpdate,
    AuditLogRead,
    DashboardStats,
    HotspotStat,
    RuleConfigRead,
    RuleConfigUpdate,
    UserAdminRead,
    UserAdminUpdate,
)
from app.schemas.order import OrderRead
from app.services import admin_service
from app.core.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.get("/dashboard", response_model=DashboardStats)
def get_dashboard(db: Session = Depends(get_db)) -> DashboardStats:
    return admin_service.dashboard_stats(db)


@router.get("/hotspots", response_model=list[HotspotStat])
def get_hotspots(db: Session = Depends(get_db)) -> list[HotspotStat]:
    return admin_service.hotspot_stats(db)


@router.get("/orders", response_model=list[OrderRead])
def get_all_orders(db: Session = Depends(get_db)) -> list[OrderRead]:
    return admin_service.list_all_orders(db)


@router.patch("/orders/{order_id}", response_model=OrderRead)
def update_order(order_id: int, payload: AdminOrderUpdate, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> OrderRead:
    try:
        return admin_service.update_order_admin(db, order_id, payload.action, payload.reason, current.id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/users", response_model=list[UserAdminRead])
def get_all_users(db: Session = Depends(get_db)) -> list[UserAdminRead]:
    return admin_service.list_all_users(db)


@router.patch("/users/{user_id}", response_model=UserAdminRead)
def update_user(user_id: int, payload: UserAdminUpdate, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> UserAdminRead:
    try:
        return admin_service.update_user_admin(db, user_id, payload.verified, payload.is_active, payload.credit_score, current.id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/rules", response_model=list[RuleConfigRead])
def get_rules(db: Session = Depends(get_db)) -> list[RuleConfigRead]:
    return admin_service.list_rules(db)


@router.put("/rules/{key}", response_model=RuleConfigRead)
def update_rule(key: str, payload: RuleConfigUpdate, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> RuleConfigRead:
    try:
        return admin_service.upsert_rule(db, key, payload.value, payload.description, current.id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/audit-logs", response_model=list[AuditLogRead])
def get_audit_logs(db: Session = Depends(get_db)) -> list[AuditLogRead]:
    return admin_service.list_audit_logs(db)
