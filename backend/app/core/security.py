import base64
import os

from cryptography.fernet import Fernet

from app.core.config import settings


def _fernet() -> Fernet:
    key_material = settings.secret_key.encode("utf-8")
    normalized = base64.urlsafe_b64encode(key_material.ljust(32, b"_")[:32])
    return Fernet(normalized)


def encrypt_pickup_code(raw_code: str) -> str:
    return _fernet().encrypt(raw_code.encode("utf-8")).decode("utf-8")


def decrypt_pickup_code(encrypted_code: str) -> str:
    return _fernet().decrypt(encrypted_code.encode("utf-8")).decode("utf-8")


def mask_pickup_code(raw_code: str) -> str:
    if len(raw_code) <= 2:
        return "*" * len(raw_code)
    return f"{raw_code[:1]}{'*' * max(len(raw_code) - 2, 1)}{raw_code[-1:]}"


def generate_order_no() -> str:
    return f"ORD{int.from_bytes(os.urandom(4), 'big') % 900000 + 100000}"


def generate_temp_code(length: int = 6) -> str:
    digits = "0123456789"
    return "".join(digits[b % len(digits)] for b in os.urandom(length))

