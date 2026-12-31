import logging

from time import perf_counter
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session as DBSession

from app.core.database import get_app_db

from app.auth.dependencies import get_current_user
from app.models.user import User
from app.response.formatter import build_result_answer
from app.response.charts import recommend_chart

from app.schemas.query import (
    QueryRequest,
    QueryResponse,
    QueryHistoryResponse
)

from app.repositories.session import get_session_by_id

from app.repositories.query import (
    create_pending_query,
    complete_query_run,
    get_owned_query
)

from app.query_engine.pipeline import process_question


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/v1/queries",
    tags=["Queries"]
)


@router.post("", response_model=QueryResponse)
def submit_query(
    request: QueryRequest,
    db: DBSession = Depends(get_app_db),
    current_user: User = Depends(get_current_user)
):

    user_id = current_user.id

    session = get_session_by_id(
        db=db,
        session_id=request.session_id,
        user_id=user_id
    )

    if session is None:

        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    request_id = uuid4()

    query_id = create_pending_query(
        db=db,
        session_id=request.session_id,
        question=request.question
    )

    start_time = perf_counter()

    try:

        result = process_question(
            request.question
        )

    except Exception as error:

        elapsed_ms = int(
            (perf_counter() - start_time) * 1000
        )

        logger.warning(
            "Query pipeline failed: %s",
            type(error).__name__
        )

        complete_query_run(
            db=db,
            query_id=query_id,
            user_id=user_id,
            request_id=request_id,
            status="failed",
            approved_sql=None,
            answer="Query processing unavailable",
            row_count=0,
            elapsed_ms=elapsed_ms
        )

        raise HTTPException(
            status_code=503,
            detail={
                "message": "Query processing unavailable",
                "query_id": str(query_id),
                "request_id": str(request_id)
            }
        ) from None

    elapsed_ms = int(
        (perf_counter() - start_time) * 1000
    )

    query_status = result["status"]

    row_count = result.get("row_count", 0)

    chart = None

    if query_status == "succeeded":
        answer = build_result_answer(result)
        chart = recommend_chart(result)
    else:
        answer = result.get(
        "message",
        "Query was not executed."
    )
    saved = complete_query_run(
        db=db,
        query_id=query_id,
        user_id=user_id,
        request_id=request_id,
        status=query_status,
        approved_sql=result.get("sql"),
        answer=answer,
        row_count=row_count,
        elapsed_ms=elapsed_ms
    )

    if not saved:

        raise HTTPException(
            status_code=404,
            detail="Query or session no longer exists"
        )

    return QueryResponse(
        chart=chart,
        query_id=query_id,
        request_id=request_id,
        status=query_status,
        sql=result.get("sql"),
        answer=answer,
        columns=result.get("columns", []),
        rows=result.get("rows", []),
        row_count=row_count,
        row_limit_reached=result.get(
            "row_limit_reached", False
        ),
        elapsed_ms=elapsed_ms,
        execution_ms=result.get("elapsed_ms")
    )


@router.get(
    "/{query_id}",
    response_model=QueryHistoryResponse
)
def get_query_history(
    query_id: UUID,
    db: DBSession = Depends(get_app_db),
    current_user: User = Depends(get_current_user)
):

    query_run = get_owned_query(
        db,
        query_id,
        current_user.id
    )

    if query_run is None:

        raise HTTPException(
            status_code=404,
            detail="Query not found"
        )

    return query_run