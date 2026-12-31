import httpx

from fastapi import APIRouter, Depends, HTTPException

from app.auth.dependencies import get_current_user
from app.models.user import User

from app.llm.health import (
    check_llm_availability,
    LLMUnavailableError
)


router = APIRouter(
    prefix="/api/v1/llm",
    tags=["LLM"]
)


@router.get("/health")
def llm_health_check(
    current_user: User = Depends(get_current_user)
):

    try:
        return check_llm_availability()

    except (
        httpx.HTTPError,
        LLMUnavailableError,
        ValueError
    ):
        raise HTTPException(
            status_code=503,
            detail="LLM service unavailable"
        ) from None