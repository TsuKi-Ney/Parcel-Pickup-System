from datetime import datetime

from pydantic import BaseModel, ConfigDict



class PendingOrderSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    order_no: str
    pickup_point: str
    dorm_building: str
    status: str
    expected_delivery_at: datetime | None
    is_fragile: bool
    is_large: bool


class RunnerClaimRequest(BaseModel):
    runner_id: int


class RunnerStatusUpdateRequest(BaseModel):
    runner_id: int
    status: str


class RunnerStatusByRunnerRequest(BaseModel):
    runner_id: int
    status: str


class RouteBoardItem(BaseModel):
    dorm_building: str
    order_count: int
    latest_expected_delivery_at: datetime | None = None


class RunnerOverview(BaseModel):
    pending_orders: list[PendingOrderSummary]
    route_board: list[RouteBoardItem]
