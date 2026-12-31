from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, SecretStr


class LoginRequest(BaseModel):

    email: str = Field(min_length=3, max_length=255)

    password: SecretStr = Field(
        min_length=1,
        max_length=256
    )


class TokenResponse(BaseModel):

    access_token: str
    token_type: str = "bearer"
    expires_in: int


class UserResponse(BaseModel):

    id: UUID
    email: str
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)