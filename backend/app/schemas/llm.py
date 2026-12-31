from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator
)


class SQLIntent(BaseModel):

    model_config = ConfigDict(extra="forbid")

    intent: Literal["query", "clarify", "refuse"]

    sql: str | None = Field(
        description="PostgreSQL SELECT candidate or null",
        max_length=8000
    )

    message: str | None = Field(
        description="Clarification or refusal message",
        max_length=1000
    )

    @model_validator(mode="after")
    def validate_intent(self):

        if self.intent == "query":

            if not self.sql or not self.sql.strip():
                raise ValueError(
                    "Query intent requires SQL"
                )

        else:

            if self.sql is not None:
                raise ValueError(
                    "Non-query intent must not contain SQL"
                )

            if not self.message or not self.message.strip():
                raise ValueError(
                    "Clarification or refusal requires a message"
                )

        return self