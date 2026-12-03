from fastapi import APIRouter, Depends

from app.core.auth import require_roles
from app.models.user import UserRole

from app.api.v1 import (
    admin_dashboard,
    auth,
    session,
    delivery_confirmation,
    identity_security,
    order_management,
    review_complaint,
    runner_delivery,
)

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["登录"])
api_router.include_router(session.router, prefix="/session", tags=["会话上下文"])
api_router.include_router(order_management.router, prefix="/orders", tags=["订单管理"], dependencies=[Depends(require_roles(UserRole.student))])
api_router.include_router(identity_security.router, prefix="/security", tags=["身份验证与取件安全"])
api_router.include_router(runner_delivery.router, prefix="/runner", tags=["跑腿接单与配送"], dependencies=[Depends(require_roles(UserRole.runner))])
api_router.include_router(delivery_confirmation.router, prefix="/delivery", tags=["送达签收"], dependencies=[Depends(require_roles(UserRole.runner))])
api_router.include_router(review_complaint.router, prefix="/feedback", tags=["评价投诉"])
api_router.include_router(admin_dashboard.router, prefix="/admin", tags=["后台管理"], dependencies=[Depends(require_roles(UserRole.admin))])

