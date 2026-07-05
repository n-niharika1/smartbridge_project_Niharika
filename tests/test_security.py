"""Security/session tests: password hashing and JWT session policy."""
from __future__ import annotations

from datetime import datetime, timezone

from app.core.config import settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_token_expiry_is_120_minutes():
    """SRS Epic 5 requires a 120-minute secure session."""
    assert settings.ACCESS_TOKEN_EXPIRE_MINUTES == 120

    token = create_access_token(subject=1)
    claims = decode_access_token(token)
    assert claims is not None

    exp = datetime.fromtimestamp(claims["exp"], tz=timezone.utc)
    remaining_minutes = (exp - datetime.now(timezone.utc)).total_seconds() / 60
    # Allow a small delta for execution time.
    assert 119 <= remaining_minutes <= 120


def test_bcrypt_hash_roundtrip():
    hashed = hash_password("secret123")
    assert hashed != "secret123"
    assert verify_password("secret123", hashed) is True
    assert verify_password("wrong", hashed) is False
