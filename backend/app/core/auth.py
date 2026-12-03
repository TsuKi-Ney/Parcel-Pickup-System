"""Small local account authentication layer for the three app roles."""

import base64
import hashlib
import hmac
import os
import time

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.config import settings
from app.models.user import User, UserRole

bearer = HTTPBearer(auto_error=False)
PASSWORD_ITERATIONS = 150_000
TOKEN_SECONDS = 12 * 60 * 60


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PASSWORD_ITERATIONS)
    return f"pbkdf2${PASSWORD_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, encoded: str | None) -> bool:
    if not encoded:
        return False
    try:
        scheme, iterations, salt, expected = encoded.split("$")
        if scheme != "pbkdf2":
            return False
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(iterations))
        return hmac.compare_digest(digest, bytes.fromhex(expected))
    except (ValueError, TypeError):
        return False


def create_token(user_id: int) -> str:
    data = f"{user_id}:{int(time.time()) + TOKEN_SECONDS}"
    signature = hmac.new(settings.secret_key.encode(), data.encode(), hashlib.sha256).hexdigest()
    return base64.urlsafe_b64encode(f"{data}:{signature}".encode()).decode().rstrip("=")


def token_user_id(token: str) -> int | None:
    try:
        raw = base64.urlsafe_b64decode(token + "=" * (-len(token) % 4)).decode()
        user_id, expiry, signature = raw.split(":")
        data = f"{user_id}:{expiry}"
        expected = hmac.new(settings.secret_key.encode(), data.encode(), hashlib.sha256).hexdigest()
        if int(expiry) < time.time() or not hmac.compare_digest(signature, expected):
            return None
        return int(user_id)
    except (ValueError, TypeError, UnicodeDecodeError):
        return None


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    user_id = token_user_id(credentials.credentials) if credentials else None
    user = db.get(User, user_id) if user_id else None
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="Please sign in")
    return user


def require_roles(*roles: UserRole):
    def check(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="This account cannot access this module")
        return user
    return check


def require_self(user_id: int, current_user: User) -> None:
    if user_id != current_user.id:
        raise HTTPException(status_code=403, detail="This account cannot act for another user")
