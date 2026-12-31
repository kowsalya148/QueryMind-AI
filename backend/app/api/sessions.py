from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Response,
    status
)

from sqlalchemy.orm import Session as DBSession

from app.core.database import get_app_db

from app.models.user import User

from app.auth.dependencies import get_current_user

from app.schemas.session import (
    SessionCreate,
    SessionResponse,
    SessionListResponse
)

from app.repositories import session as session_repo
from app.repositories.query import list_session_queries

from app.schemas.query import QueryHistoryListResponse

router = APIRouter(
    prefix="/api/v1/sessions",
    tags=["Sessions"]
)


@router.post(
    "",
    response_model=SessionResponse,
    status_code=status.HTTP_201_CREATED
)
def create_session_endpoint(
    request: SessionCreate,
    db: DBSession = Depends(get_app_db),
    current_user: User = Depends(get_current_user)
):

    return session_repo.create_session(
        db=db,
        user_id=current_user.id,
        title=request.title
    )


@router.get(
    "",
    response_model=SessionListResponse
)
def list_sessions(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: DBSession = Depends(get_app_db),
    current_user: User = Depends(get_current_user)
):

    count, sessions = session_repo.get_user_sessions(
        db=db,
        user_id=current_user.id,
        page=page,
        page_size=page_size
    )

    return {
        "count": count,
        "page": page,
        "page_size": page_size,
        "results": sessions
    }


@router.get(
    "/{session_id}",
    response_model=SessionResponse
)
def get_session(
    session_id: UUID,
    db: DBSession = Depends(get_app_db),
    current_user: User = Depends(get_current_user)
):

    session = session_repo.get_session_by_id(
        db=db,
        session_id=session_id,
        user_id=current_user.id
    )

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    return session


@router.delete(
    "/{session_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_session_endpoint(
    session_id: UUID,
    db: DBSession = Depends(get_app_db),
    current_user: User = Depends(get_current_user)
):

    session = session_repo.get_session_by_id(
        db=db,
        session_id=session_id,
        user_id=current_user.id
    )

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    session_repo.delete_session(db, session)

    return Response(status_code=204)
@router.get(
    "/{session_id}/queries",
    response_model=QueryHistoryListResponse
)
def get_session_query_history(
    session_id: UUID,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: DBSession = Depends(get_app_db),
    current_user: User = Depends(get_current_user)
):

    session = session_repo.get_session_by_id(
        db,
        session_id,
        current_user.id
    )

    if session is None:

        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    count, queries = list_session_queries(
        db=db,
        session_id=session_id,
        user_id=current_user.id,
        page=page,
        page_size=page_size
    )

    return {
        "count": count,
        "page": page,
        "page_size": page_size,
        "results": queries
    }