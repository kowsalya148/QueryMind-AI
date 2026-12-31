from datetime import datetime
from uuid import UUID
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints


class SessionCreate(BaseModel):

    title: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=150
        )
    ] = "New Session"


class SessionResponse(BaseModel):

    id: UUID
    user_id: UUID
    title: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SessionListResponse(BaseModel):

    count: int
    page: int
    page_size: int
    results: list[SessionResponse]