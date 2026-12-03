from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

engine = create_engine(settings.sqlite_url, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def ensure_sqlite_schema() -> None:
    with engine.begin() as connection:
        table_columns = {
            "users": {
                "password_hash": "ALTER TABLE users ADD COLUMN password_hash VARCHAR(200)",
            },
            "orders": {
                "estimated_fee": "ALTER TABLE orders ADD COLUMN estimated_fee INTEGER NOT NULL DEFAULT 3",
                "verification_code_issued_at": "ALTER TABLE orders ADD COLUMN verification_code_issued_at DATETIME",
                "verification_code_expires_at": "ALTER TABLE orders ADD COLUMN verification_code_expires_at DATETIME",
                "verification_confirmed_by": "ALTER TABLE orders ADD COLUMN verification_confirmed_by INTEGER",
            },
            "user_verification_records": {
                "name": "ALTER TABLE user_verification_records ADD COLUMN name VARCHAR(50) DEFAULT ''",
                "role": "ALTER TABLE user_verification_records ADD COLUMN role VARCHAR(20) DEFAULT 'student'",
                "phone": "ALTER TABLE user_verification_records ADD COLUMN phone VARCHAR(20) DEFAULT ''",
                "dorm_building": "ALTER TABLE user_verification_records ADD COLUMN dorm_building VARCHAR(30)",
                "dorm_room": "ALTER TABLE user_verification_records ADD COLUMN dorm_room VARCHAR(30)",
            },
        }

        for table_name, expected_columns in table_columns.items():
            result = connection.execute(text(f"PRAGMA table_info({table_name})"))
            existing_columns = {row[1] for row in result.fetchall()}
            for column_name, ddl in expected_columns.items():
                if column_name not in existing_columns:
                    connection.execute(text(ddl))
