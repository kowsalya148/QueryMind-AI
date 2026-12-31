from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.exc import SQLAlchemyError

from app.models.user import User
from app.auth.dependencies import get_current_user

from app.schema_catalog.service import (
    get_schema_catalog,
    SchemaMismatchError
)


router = APIRouter(
    prefix="/api/v1",
    tags=["Schema"]
)


@router.get("/schema")
def get_schema(
    current_user: User = Depends(get_current_user)
):

    try:
        return get_schema_catalog()

    except SchemaMismatchError:
        raise HTTPException(
            status_code=503,
            detail="Database schema verification failed"
        ) from None

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Schema service unavailable"
        ) from None