from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.orm import Session as DBSession

from app.models.session import Session


def create_session(
    db: DBSession,
    user_id: UUID,
    title: str
) -> Session:

    session = Session(
        user_id=user_id,
        title=title
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    return session


def get_user_sessions(
    db: DBSession,
    user_id: UUID,
    page: int,
    page_size: int
):

    count = db.scalar(
        select(func.count())
        .select_from(Session)
        .where(Session.user_id == user_id)
    ) or 0

    offset = (page - 1) * page_size

    sessions = db.scalars(
        select(Session)
        .where(Session.user_id == user_id)
        .order_by(
            Session.created_at.desc(),
            Session.id.desc()
        )
        .offset(offset)
        .limit(page_size)
    ).all()

    return count, sessions


def get_session_by_id(
    db: DBSession,
    session_id: UUID,
    user_id: UUID
) -> Session | None:

    return db.scalar(
        select(Session).where(
            Session.id == session_id,
            Session.user_id == user_id
        )
    )


def delete_session(
    db: DBSession,
    session: Session
):

    db.delete(session)
    db.commit()