from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.admin import RuleConfig


def get_positive_int_rule(db: Session, key: str, default: int, allow_zero: bool = False) -> int:
    rule = db.scalar(select(RuleConfig).where(RuleConfig.key == key))
    try:
        value = int(rule.value) if rule else default
        return value if value > 0 or (allow_zero and value == 0) else default
    except ValueError:
        return default
