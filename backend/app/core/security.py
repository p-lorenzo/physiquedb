"""
PhysiqueDB — Security & Authentication core

Provides password hashing (bcrypt) and JWT signing/verification.
"""

from __future__ import annotations

import os
import secrets
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext

# ── Configuration ───────────────────────────────────────
# In production, these MUST be loaded securely via environment variables
SECRET_KEY = os.getenv("JWT_SECRET_KEY")

if not SECRET_KEY:
    # If not set, require explicit 'local' environment to use fallback
    if os.getenv("ENVIRONMENT") != "local" and os.getenv("ENVIRONMENT") != "test":
        raise ValueError("JWT_SECRET_KEY environment variable MUST be set in production/staging environments")
    SECRET_KEY = "super_secret_physiquedb_development_key_change_me"

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days for a seamless UX in the MVP
PASSWORD_RESET_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ── Password Hashing ────────────────────────────────────


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check if the plain password matches the hashed version."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Generate a secure bcrypt hash of a plain-text password."""
    return pwd_context.hash(password)


def create_password_reset_token() -> str:
    """Generate an opaque token suitable for password recovery links."""
    return secrets.token_urlsafe(32)


def get_password_reset_expiry() -> datetime:
    """Return the expiration timestamp for a new password recovery token."""
    return datetime.now(timezone.utc) + timedelta(
        minutes=PASSWORD_RESET_TOKEN_EXPIRE_MINUTES
    )


# ── JWT Utility Functions ───────────────────────────────


def create_access_token(
    data: dict[str, object], expires_delta: timedelta | None = None
) -> str:
    """
    Generate a signed JWT token containing user details.
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return str(encoded_jwt)


def decode_access_token(token: str) -> dict[str, object] | None:
    """
    Decode and validate a JWT access token.
    Returns the token payload if valid, or None if invalid/expired.
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
