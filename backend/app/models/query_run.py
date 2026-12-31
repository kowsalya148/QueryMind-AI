from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    String,
    Text,
    Integer,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class QueryRun(Base):

    __tablename__ = "query_runs"

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'succeeded', "
            "'clarification', 'blocked', 'failed')",
            name="ck_query_status"
        ),
        CheckConstraint(
            "row_count >= 0",
            name="ck_query_row_count"
        ),
        CheckConstraint(
            "elapsed_ms >= 0",
            name="ck_query_elapsed_ms"
        ),
        {"schema": "app_data"}
    )

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4
    )

    session_id: Mapped[UUID] = mapped_column(
        ForeignKey(
            "app_data.sessions.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    question: Mapped[str] = mapped_column(Text, nullable=False)

    approved_sql: Mapped[str | None] = mapped_column(Text)

    answer: Mapped[str | None] = mapped_column(Text)

    status: Mapped[str] = mapped_column(
        String(30),
        server_default="pending"
    )

    row_count: Mapped[int | None] = mapped_column(Integer)

    elapsed_ms: Mapped[int | None] = mapped_column(Integer)

    model_id: Mapped[str | None] = mapped_column(String(100))

    schema_version: Mapped[str | None] = mapped_column(String(30))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )