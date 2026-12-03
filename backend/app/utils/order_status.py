from __future__ import annotations

from app.utils.enums import COMPLAINT_STATUS, ORDER_STATUS


ORDER_STATUS_ALIASES = {
    "待接单": {"待接单", "寰呮帴鍗?"},
    "待取件": {"待取件", "寰呭彇浠?"},
    "已取件": {"已取件", "宸插彇浠?"},
    "配送中": {"配送中", "閰嶉€佷腑"},
    "待确认收货": {"待确认收货"},
    "已送达": {"已送达", "宸查€佽揪"},
    "已取消": {"已取消", "宸插彇娑?"},
}

COMPLAINT_STATUS_ALIASES = {
    "待处理": {"待处理", "寰呭鐞?"},
    "处理中": {"处理中", "澶勭悊涓?"},
    "已处理": {"已处理", "宸插畬鎴?"},
}

EDITABLE_ORDER_STATUSES = {"待接单"}
CLOSED_ORDER_STATUSES = {"已送达", "已取消"}
CLAIMABLE_ORDER_STATUSES = {"待接单"}
PENDING_PICKUP_STATUSES = {"待取件"}
ACTIVE_DELIVERY_STATUSES = {"待取件", "已取件", "配送中", "待确认收货"}
DELIVERED_ORDER_STATUSES = {"已送达"}


def normalize_order_status(status: str | None) -> str:
    if not status:
        return ""
    value = status.strip()
    for canonical, aliases in ORDER_STATUS_ALIASES.items():
        if value in aliases:
            return canonical
    return value


def normalize_complaint_status(status: str | None) -> str:
    if not status:
        return COMPLAINT_STATUS[0]
    value = status.strip()
    for canonical, aliases in COMPLAINT_STATUS_ALIASES.items():
        if value in aliases:
            return canonical
    return value


def is_editable_order_status(status: str | None) -> bool:
    return normalize_order_status(status) in EDITABLE_ORDER_STATUSES


def is_closed_order_status(status: str | None) -> bool:
    return normalize_order_status(status) in CLOSED_ORDER_STATUSES


def is_claimable_order_status(status: str | None) -> bool:
    return normalize_order_status(status) in CLAIMABLE_ORDER_STATUSES


def is_pending_pickup_status(status: str | None) -> bool:
    return normalize_order_status(status) in PENDING_PICKUP_STATUSES


def is_active_delivery_status(status: str | None) -> bool:
    return normalize_order_status(status) in ACTIVE_DELIVERY_STATUSES


def is_delivered_order_status(status: str | None) -> bool:
    return normalize_order_status(status) in DELIVERED_ORDER_STATUSES


def canonical_order_statuses() -> list[str]:
    return ORDER_STATUS.copy()


def canonical_complaint_statuses() -> list[str]:
    return COMPLAINT_STATUS.copy()
