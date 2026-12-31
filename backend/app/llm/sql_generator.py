import json

from app.core.config import settings
from app.llm.provider import get_llm
from app.llm.prompts import SQL_GENERATION_PROMPT
from app.schemas.llm import SQLIntent

from app.schema_catalog.service import get_schema_catalog


def generate_sql(question: str) -> SQLIntent:

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty")

    if len(question) > settings.MAX_QUESTION_LENGTH:
        raise ValueError("Question exceeds maximum length")

    schema = get_schema_catalog()

    schema_text = json.dumps(
        schema,
        indent=2
    )

    llm = get_llm()

    structured_llm = llm.with_structured_output(
        SQLIntent,
        method="json_schema"
    )

    chain = SQL_GENERATION_PROMPT | structured_llm

    result = chain.invoke(
        {
            "schema": schema_text,
            "question": question
        }
    )

    if not isinstance(result, SQLIntent):
        raise ValueError("Invalid structured LLM response")

    if result.intent == "refuse":

        return SQLIntent(
            intent="refuse",
            sql=None,
            message=(
                "This request is not permitted. "
                "QueryMind AI supports read-only analytics."
            )
        )

    if result.intent == "clarify":

        return SQLIntent(
            intent="clarify",
            sql=None,
            message=(
                "Please provide more details about "
                "the analysis or metric you require."
            )
        )

    return result