from app.services import delivery_service, order_service, runner_service, security_service
from app.schemas.order import OrderUpdate
from tests.test_security_module import make_session, seed_entities


def test_pickup_verification_is_required_before_delivery():
    db = make_session()
    student, runner, _, _, order = seed_entities(db)
    try:
        try:
            runner_service.update_runner_status(db, order.id, runner.id, "配送中")
            assert False, "delivery must wait for pickup verification"
        except ValueError as exc:
            assert "Pickup verification" in str(exc)

        code, _ = security_service.issue_temp_verification_code(db, order.id, runner.id, "runner")
        security_service.confirm_temp_verification_code(db, order.id, student.id, "student", code)
        runner_service.update_runner_status(db, order.id, runner.id, "配送中")
        db.refresh(order)
        assert order.status == "配送中"

        try:
            runner_service.update_runner_status(db, order.id, runner.id, "已送达")
            assert False, "runner status endpoint must not skip delivery proof"
        except ValueError as exc:
            assert "Unsupported" in str(exc)

        proof = delivery_service.confirm_delivery(db, order.id, runner.id, "线上签收", None, "收件人", "楼门口")
        assert proof.sign_status == "待收件人确认"
        db.refresh(order)
        assert order.status == "待确认收货"
        delivery_service.confirm_receipt(db, order.id, student.id)
        db.refresh(order)
        assert order.status == "已送达"
    finally:
        db.close()


def test_claimed_order_cannot_be_edited_or_canceled_directly():
    db = make_session()
    _, _, _, _, order = seed_entities(db)
    try:
        for action in (lambda: order_service.cancel_order(db, order.id),
                       lambda: order_service.update_order(db, order.id, OrderUpdate(note="changed"))):
            try:
                action()
                assert False, "claimed order must enter exception handling"
            except ValueError:
                pass
    finally:
        db.close()
