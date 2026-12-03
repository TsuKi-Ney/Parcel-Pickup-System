from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.auth import get_current_user, require_roles, require_self
from app.models.user import User, UserRole
from app.schemas.order import OrderRead
from app.schemas.runner import (
    RunnerClaimRequest,
    RunnerOverview,
    RunnerStatusByRunnerRequest,
    RunnerStatusUpdateRequest,
)
from app.services import runner_service

router = APIRouter(dependencies=[Depends(require_roles(UserRole.runner))])


@router.get("/overview", response_model=RunnerOverview)
def get_runner_overview(dorm_building: str | None = None, db: Session = Depends(get_db)) -> RunnerOverview:
    return RunnerOverview(
        pending_orders=runner_service.list_order_pool(db, dorm_building),
        route_board=runner_service.route_board(db),
    )


@router.post("/orders/{order_id}/claim", response_model=OrderRead)
def claim_order(order_id: int, payload: RunnerClaimRequest, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> OrderRead:
    require_self(payload.runner_id, current)
    try:
        return runner_service.claim_order(db, order_id, payload.runner_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/orders/{order_id}/status", response_model=OrderRead)
def update_status(order_id: int, payload: RunnerStatusUpdateRequest, db: Session = Depends(get_db), current: User = Depends(get_current_user)) -> OrderRead:
    require_self(payload.runner_id, current)
    try:
        return runner_service.update_runner_status(db, order_id, payload.runner_id, payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/status", response_model=OrderRead)
def update_status_by_runner(
    payload: RunnerStatusByRunnerRequest,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user),
) -> OrderRead:
    require_self(payload.runner_id, current)
    try:
        return runner_service.update_runner_status_by_runner(db, payload.runner_id, payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
