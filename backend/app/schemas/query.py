from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.core.config import settings


class QueryRequest(BaseModel):

    session_id: UUID

    question: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=settings.MAX_QUESTION_LENGTH
        )
    ]
class ChartSpec(BaseModel):

    type: Literal["bar"]
    x: str
    y: str
    title: str

class QueryResponse(BaseModel):
    chart: ChartSpec | None = None

    query_id: UUID
    request_id: UUID

    status: Literal[
        "succeeded",
        "clarification",
        "blocked",
        "failed"
    ]

    sql: str | None = None
    answer: str

    columns: list[str]

    rows: list[list[str | int | float | bool | None]]

    row_count: int

    row_limit_reached: bool = False

    elapsed_ms: int

    execution_ms: int | None = None


class QueryHistoryResponse(BaseModel):

    id: UUID
    session_id: UUID
    question: str
    approved_sql: str | None
    answer: str | None
    status: str
    row_count: int | None
    elapsed_ms: int | None
    model_id: str | None
    schema_version: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
class QueryHistoryListResponse(BaseModel):

    count: int
    page: int
    page_size: int
    results: list[QueryHistoryResponse]