from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import String, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class AuditEvent(Base):

    __tablename__ = "audit_events"
    __table_args__ = {"schema": "app_data"}

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4
    )

    run_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(
            "app_data.query_runs.id",
            ondelete="SET NULL"
        )
    )

    actor_id: Mapped[UUID | None] = mapped_column(
        ForeignKey(
            "app_data.app_users.id",
            ondelete="SET NULL"
        )
    )

    event_type: Mapped[str] = mapped_column(
        String(80),
        nullable=False
    )

    outcome: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    request_id: Mapped[UUID] = mapped_column(
        nullable=False,
        index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )