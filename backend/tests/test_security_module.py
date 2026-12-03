from datetime import datetime, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.security import encrypt_pickup_code
from app.db.base import Base
from app.models.order import Order
from app.models.user import User, UserRole
from app.schemas.order import OrderCreate
from app.schemas.security import IdentityVerifyRequest
from app.services import order_service, security_service


def make_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    testing_session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    return testing_session_local()


def seed_entities(db):
    student = User(
        name="Test Student",
        student_id="20230001",
        campus_card_no="CARD20230001",
        phone="13800000001",
        role=UserRole.student,
        verified=True,
        is_active=True,
        dorm_building="A3",
        dorm_room="406",
    )
    runner = User(
        name="Test Runner",
        student_id="20230002",
        campus_card_no="CARD20230002",
        phone="13800000002",
        role=UserRole.runner,
        verified=True,
        is_active=True,
    )
    outsider = User(
        name="Outsider",
        student_id="20230003",
        campus_card_no="CARD20230003",
        phone="13800000003",
        role=UserRole.student,
        verified=True,
        is_active=True,
        dorm_building="A4",
        dorm_room="505",
    )
    admin = User(
        name="Admin",
        student_id="ADMIN001",
        campus_card_no="ADMIN001",
        phone="13800009999",
        role=UserRole.admin,
        verified=True,
        is_active=True,
    )
    db.add_all([student, runner, outsider, admin])
    db.flush()

    order = Order(
        order_no="ORD100001",
        user_id=student.id,
        runner_id=runner.id,
        pickup_point="Campus Station",
        dorm_building="A3",
        dorm_room="406",
        pickup_code_encrypted=encrypt_pickup_code("832611"),
        pickup_code_masked="8****1",
        claimed_at=datetime.utcnow(),
        status="待取件",
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return student, runner, outsider, admin, order


def test_only_related_verified_users_can_reveal_pickup_code():
    db = make_session()
    _, runner, outsider, _, order = seed_entities(db)

    try:
        security_service.reveal_pickup_code(db, order.id, outsider.id, "student")
        assert False, "outsider should not reveal pickup code"
    except ValueError as exc:
        assert "order owner" in str(exc)

    _, visible_until = security_service.reveal_pickup_code(db, order.id, runner.id, "runner")
    assert visible_until > datetime.utcnow() + timedelta(minutes=14)


def test_issue_and_confirm_temp_code_closes_the_loop():
    db = make_session()
    student, runner, _, _, order = seed_entities(db)

    code, expires_at = security_service.issue_temp_verification_code(db, order.id, runner.id, "runner")
    assert len(code) == 6
    assert expires_at > datetime.utcnow()

    security_service.confirm_temp_verification_code(db, order.id, student.id, "student", code)
    db.refresh(order)
    assert order.status == "已取件"
    assert order.verified_at is not None
    assert order.verification_code is None


def test_expired_temp_code_is_rejected():
    db = make_session()
    student, runner, _, _, order = seed_entities(db)
    code, _ = security_service.issue_temp_verification_code(db, order.id, runner.id, "runner")
    order.verification_code_expires_at = datetime.utcnow() - timedelta(minutes=1)
    db.commit()

    try:
        security_service.confirm_temp_verification_code(db, order.id, student.id, "student", code)
        assert False, "expired code should fail"
    except ValueError as exc:
        assert "expired" in str(exc)


def test_unverified_user_cannot_create_order():
    db = make_session()
    student = User(
        name="Pending Student",
        student_id="20230004",
        campus_card_no="CARD20230004",
        phone="13800000004",
        role=UserRole.student,
        verified=False,
        is_active=True,
        dorm_building="A5",
        dorm_room="602",
    )
    db.add(student)
    db.commit()
    db.refresh(student)

    try:
        order_service.create_order(
            db,
            OrderCreate(
                user_id=student.id,
                pickup_point="Campus Station",
                dorm_building="A3",
                dorm_room="406",
                pickup_code="832611",
            ),
        )
        assert False, "unverified user should not create orders"
    except ValueError as exc:
        assert "verification" in str(exc).lower()


def test_student_verification_requires_dorm_fields():
    db = make_session()
    try:
        security_service.verify_identity(
            db,
            IdentityVerifyRequest(
                name="No Dorm",
                student_id="20230005",
                campus_card_no="CARD20230005",
                phone="13800000005",
                role="student",
            ),
        )
        assert False, "student verification should require dorm info"
    except ValueError as exc:
        assert "dorm" in str(exc).lower()


def test_admin_can_filter_access_logs():
    db = make_session()
    student, runner, _, admin, order = seed_entities(db)
    security_service.reveal_pickup_code(db, order.id, student.id, "student")
    security_service.reveal_pickup_code(db, order.id, runner.id, "runner")

    logs = security_service.list_access_logs(
        db,
        order.id,
        admin.id,
        "admin",
        filter_actor_id=runner.id,
        filter_actor_role="runner",
    )
    assert len(logs) == 1
    assert logs[0].actor_id == runner.id
