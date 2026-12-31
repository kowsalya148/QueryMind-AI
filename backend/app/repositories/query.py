from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session as DBSession

from app.models.query_run import QueryRun
from app.models.session import Session
from app.models.audit_event import AuditEvent
from sqlalchemy import select, func
from app.core.config import settings
from app.schema_catalog.catalog import SCHEMA_VERSION


def create_pending_query(
    db: DBSession,
    session_id: UUID,
    question: str
) -> UUID:

    query_run = QueryRun(
        session_id=session_id,
        question=question,
        status="pending",
        model_id=settings.LLM_MODEL,
        schema_version=SCHEMA_VERSION
    )

    db.add(query_run)
    db.commit()

    return query_run.id


def get_owned_query(
    db: DBSession,
    query_id: UUID,
    user_id: UUID
) -> QueryRun | None:

    return db.scalar(
        select(QueryRun)
        .join(
            Session,
            QueryRun.session_id == Session.id
        )
        .where(
            QueryRun.id == query_id,
            Session.user_id == user_id
        )
    )


def complete_query_run(
    db: DBSession,
    query_id: UUID,
    user_id: UUID,
    request_id: UUID,
    status: str,
    approved_sql: str | None,
    answer: str,
    row_count: int,
    elapsed_ms: int
):

    query_run = get_owned_query(
        db,
        query_id,
        user_id
    )

    if query_run is None:
        return False

    query_run.status = status
    query_run.approved_sql = approved_sql
    query_run.answer = answer
    query_run.row_count = row_count
    query_run.elapsed_ms = elapsed_ms

    audit_event = AuditEvent(
        run_id=query_id,
        actor_id=user_id,
        event_type="QUERY_EXECUTION",
        outcome=status,
        request_id=request_id
    )

    db.add(audit_event)
    db.commit()

    return True
def list_session_queries(
    db: DBSession,
    session_id: UUID,
    user_id: UUID,
    page: int,
    page_size: int
):

    filters = (
        QueryRun.session_id == session_id,
        Session.user_id == user_id
    )

    count = db.scalar(
        select(func.count())
        .select_from(QueryRun)
        .join(
            Session,
            QueryRun.session_id == Session.id
        )
        .where(*filters)
    ) or 0

    queries = db.scalars(
        select(QueryRun)
        .join(
            Session,
            QueryRun.session_id == Session.id
        )
        .where(*filters)
        .order_by(
            QueryRun.created_at.desc(),
            QueryRun.id.desc()
        )
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    return count, queries