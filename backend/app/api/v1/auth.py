from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.auth import create_token, get_current_user, verify_password
from app.models.user import User

router = APIRouter()


class LoginRequest(BaseModel):
    account: str
    password: str


def user_payload(user: User) -> dict:
    return {"id": user.id, "name": user.name, "role": user.role.value,
            "student_id": user.student_id, "campus_card_no": user.campus_card_no,
            "phone": user.phone, "verified": user.verified}


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> dict:
    user = db.scalar(select(User).where(User.student_id == payload.account.strip()))
    if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Account or password is incorrect")
    return {"access_token": create_token(user.id), "user": user_payload(user)}


@router.get("/me")
def me(user: User = Depends(get_current_user)) -> dict:
    return user_payload(user)
