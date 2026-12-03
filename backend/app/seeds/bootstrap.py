from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import encrypt_pickup_code, generate_order_no, mask_pickup_code
from app.core.auth import hash_password
from app.models.admin import RuleConfig
from app.models.order import Order
from app.models.user import SavedAddress, User, UserRole


def seed_demo_data(db: Session) -> None:
    existing_user = db.scalar(select(User).limit(1))
    if existing_user is not None:
        return

    student = User(
        name="张同学",
        student_id="20230001",
        campus_card_no="CARD20230001",
        phone="13800000001",
        role=UserRole.student,
        verified=True,
        dorm_building="A3",
        dorm_room="406",
        credit_score=98,
    )
    runner = User(
        name="李跑腿",
        student_id="20230099",
        campus_card_no="CARD20230099",
        phone="13800000099",
        role=UserRole.runner,
        verified=True,
        dorm_building="B1",
        dorm_room="201",
        credit_score=95,
    )
    admin = User(
        name="管理员",
        student_id="ADMIN001",
        campus_card_no="ADMINCARD001",
        phone="13800000999",
        role=UserRole.admin,
        verified=True,
        credit_score=100,
    )
    db.add_all([student, runner, admin])
    db.flush()

    address = SavedAddress(
        user_id=student.id,
        label="本人宿舍",
        campus_zone="主校区",
        dorm_building="A3",
        dorm_room="406",
        detail="6 楼东侧靠楼梯口",
        is_default=True,
    )
    db.add(address)

    sample_orders = [
        Order(
            order_no=generate_order_no(),
            user_id=student.id,
            pickup_point="菜鸟驿站东区",
            dorm_building="A3",
            dorm_room="406",
            pickup_code_encrypted=encrypt_pickup_code("832611"),
            pickup_code_masked=mask_pickup_code("832611"),
            note="轻拿轻放，内有显示器支架",
            expected_delivery_at=datetime.utcnow() + timedelta(hours=2),
            is_large=True,
            status="待接单",
        ),
        Order(
            order_no=generate_order_no(),
            user_id=student.id,
            runner_id=runner.id,
            pickup_point="顺丰校园点",
            dorm_building="A3",
            dorm_room="406",
            pickup_code_encrypted=encrypt_pickup_code("665288"),
            pickup_code_masked=mask_pickup_code("665288"),
            note="易碎品，禁止挤压",
            expected_delivery_at=datetime.utcnow() + timedelta(hours=1),
            is_fragile=True,
            status="配送中",
        ),
    ]
    db.add_all(sample_orders)

    rules = [
        RuleConfig(key="delivery_scope", value="校园内", description="配送范围仅限校园内"),
        RuleConfig(key="timeout_minutes", value="45", description="默认超时判定时间"),
        RuleConfig(key="complaint_sla_hours", value="24", description="投诉受理时限"),
        RuleConfig(key="base_fee", value="3", description="普通件预估服务费（元）"),
        RuleConfig(key="large_fee_extra", value="2", description="大件附加费（元）"),
    ]
    db.add_all(rules)
    db.commit()


def seed_login_accounts(db: Session) -> None:
    """Provision local sign-in accounts without changing existing records."""
    accounts = (
        ("2026120301", "林同学", "CARD2026120301", "13800000018", UserRole.student, "A3", "406", "Student@123"),
        ("20230099", "李跑腿", "CARD20230099", "13800000099", UserRole.runner, "B1", "201", "Runner@123"),
        ("ADMIN001", "管理员", "ADMINCARD001", "13800000999", UserRole.admin, None, None, "Admin@123"),
    )
    for student_id, name, card, phone, role, building, room, password in accounts:
        user = db.scalar(select(User).where(User.student_id == student_id))
        if user is None:
            user = User(
                name=name, student_id=student_id, campus_card_no=card, phone=phone,
                role=role, verified=True, is_active=True,
                dorm_building=building, dorm_room=room,
            )
            db.add(user)
        if not user.password_hash:
            user.password_hash = hash_password(password)
    db.commit()


def seed_missing_rules(db: Session) -> None:
    for key, value, description in (
        ("base_fee", "3", "普通件预估服务费（元）"),
        ("large_fee_extra", "2", "大件附加费（元）"),
    ):
        if db.scalar(select(RuleConfig).where(RuleConfig.key == key)) is None:
            db.add(RuleConfig(key=key, value=value, description=description))
    db.commit()
