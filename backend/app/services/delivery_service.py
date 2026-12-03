from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.delivery import DelegateReceiver, DeliveryProof
from app.models.order import Order
from app.models.user import User
from app.services.order_service import get_order_or_404
from app.utils.order_status import is_closed_order_status


def create_delegate_receiver(
    db: Session,
    order_id: int,
    name: str,
    relation: str,
    phone: str,
    verified: bool = False,
) -> DelegateReceiver:
    order = get_order_or_404(db, order_id)
    if is_closed_order_status(order.status):
        raise ValueError("Cannot add delegates to a closed order")

    delegate = DelegateReceiver(
        order_id=order_id,
        name=name,
        relation=relation,
        phone=phone,
        is_verified=verified,
    )
    db.add(delegate)
    db.commit()
    db.refresh(delegate)
    return delegate


def confirm_delivery(
    db: Session,
    order_id: int,
    runner_id: int,
    proof_type: str,
    photo_url: str | None,
    recipient_name: str | None,
    location_note: str | None,
) -> DeliveryProof:
    order = get_order_or_404(db, order_id)
    runner = db.get(User, runner_id)
    if runner is None or not runner.is_active or runner.role.value != "runner" or order.runner_id != runner_id:
        raise ValueError("Only the assigned active runner can submit delivery proof")
    if order.status != "配送中":
        raise ValueError("Delivery proof requires an order in transit")
    if proof_type not in {"线上签收", "拍照签收", "当面交接", "拍照留证", "授权代收"}:
        raise ValueError("Unsupported delivery proof type")
    if not recipient_name or not recipient_name.strip():
        raise ValueError("Recipient name is required")
    if proof_type in {"拍照签收", "拍照留证"} and not photo_url:
        raise ValueError("Photo signing requires a photo URL")
    if proof_type == "授权代收":
        delegate = db.scalar(select(DelegateReceiver).where(
            DelegateReceiver.order_id == order_id,
            DelegateReceiver.name == recipient_name.strip(),
            DelegateReceiver.is_verified.is_(True),
        ))
        if delegate is None:
            raise ValueError("Recipient must be authorized by the order owner")

    proof = db.scalar(select(DeliveryProof).where(DeliveryProof.order_id == order_id))
    if proof is None:
        proof = DeliveryProof(order_id=order_id)
        db.add(proof)

    proof.proof_type = proof_type
    proof.photo_url = photo_url
    proof.recipient_name = recipient_name
    proof.location_note = location_note
    proof.signed_at = None
    proof.sign_status = "待收件人确认"

    order.status = "待确认收货"
    db.commit()
    db.refresh(proof)
    return proof


def confirm_receipt(db: Session, order_id: int, student_id: int) -> Order:
    order = get_order_or_404(db, order_id)
    if order.user_id != student_id:
        raise ValueError("Only the order owner can confirm receipt")
    if order.status != "待确认收货":
        raise ValueError("Delivery evidence must be submitted before receipt confirmation")
    proof = get_delivery_proof(db, order_id)
    if proof is None or proof.sign_status != "待收件人确认":
        raise ValueError("Delivery evidence is missing")
    now = datetime.utcnow()
    proof.sign_status = "已签收"
    proof.signed_at = now
    order.status = "已送达"
    order.delivered_at = now
    db.commit()
    db.refresh(order)
    return order


def confirm_delivery_by_runner(
    db: Session,
    runner_id: int,
    proof_type: str,
    photo_url: str | None,
    recipient_name: str | None,
    location_note: str | None,
) -> DeliveryProof:
    stmt = select(Order).where(Order.runner_id == runner_id).order_by(Order.claimed_at.desc(), Order.created_at.desc())
    order = next((item for item in db.scalars(stmt).all() if item.status == "配送中"), None)
    if order is None:
        raise ValueError("Runner has no order available for delivery confirmation")

    return confirm_delivery(
        db,
        order.id,
        runner_id,
        proof_type,
        photo_url,
        recipient_name,
        location_note,
    )


def get_delivery_proof(db: Session, order_id: int) -> DeliveryProof | None:
    return db.scalar(select(DeliveryProof).where(DeliveryProof.order_id == order_id))


def list_delegates(db: Session, order_id: int) -> list[DelegateReceiver]:
    stmt = select(DelegateReceiver).where(DelegateReceiver.order_id == order_id)
    return list(db.scalars(stmt).all())
