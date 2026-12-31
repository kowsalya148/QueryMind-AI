from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt

from pwdlib import PasswordHash

from app.core.config import settings


password_hasher = PasswordHash.recommended()


# Hash a plain-text password
def hash_password(password: str) -> str:
    return password_hasher.hash(password)


# Verify password against its stored hash
def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:

    return password_hasher.verify(
        plain_password,
        hashed_password
    )


# Validate JWT configuration
def validate_token_config():

    if (
        settings.TOKEN_SECRET == "CHANGE_ME"
        or len(settings.TOKEN_SECRET) < 32
    ):
        raise RuntimeError("Invalid JWT secret configuration")

    if settings.ALGORITHM != "HS256":
        raise RuntimeError("Unsupported JWT algorithm")


# Generate JWT access token
def create_access_token(user_id: UUID) -> str:

    validate_token_config()

    now = datetime.now(timezone.utc)

    expiration = now + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expiration,
        "type": "access"
    }

    return jwt.encode(
        payload,
        settings.TOKEN_SECRET,
        algorithm="HS256"
    )


# Decode and validate JWT
def decode_access_token(token: str) -> UUID:

    validate_token_config()

    payload = jwt.decode(
        token,
        settings.TOKEN_SECRET,
        algorithms=["HS256"],
        options={
            "require": ["sub", "iat", "exp"]
        }
    )

    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Invalid token type")

    try:
        return UUID(payload["sub"])

    except (ValueError, TypeError) as error:
        raise jwt.InvalidTokenError(
            "Invalid token subject"
        ) from error