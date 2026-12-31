from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_app_db

from app.models.user import User

from app.schemas.auth import (
    LoginRequest,
    TokenResponse,
    UserResponse
)

from app.auth.security import (
    hash_password,
    verify_password,
    create_access_token
)

from app.auth.dependencies import get_current_user


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


# Dummy hash for unknown-user authentication attempts
DUMMY_PASSWORD_HASH = hash_password(
    "unused-dummy-password-for-verification"
)


@router.post("/login", response_model=TokenResponse)
def login(
    request: LoginRequest,
    db: Session = Depends(get_app_db)
):

    email = request.email.strip().lower()

    user = db.scalar(
        select(User).where(User.email == email)
    )

    stored_hash = (
        user.password_hash if user else DUMMY_PASSWORD_HASH
    )

    valid_password = verify_password(
        request.password.get_secret_value(),
        stored_hash
    )

    if user is None or not valid_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    access_token = create_access_token(user.id)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):

    return current_user