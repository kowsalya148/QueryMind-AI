from app.llm.sql_generator import generate_sql

from app.query_engine.executor import (
    execute_analytics_query
)

from app.sql_policy.exceptions import SQLPolicyError


def process_question(question: str):

    intent = generate_sql(question)

    if intent.intent == "clarify":

        return {
            "status": "clarification",
            "message": intent.message,
            "sql": None,
            "columns": [],
            "rows": [],
            "row_count": 0
        }

    if intent.intent == "refuse":

        return {
            "status": "blocked",
            "message": intent.message,
            "sql": None,
            "columns": [],
            "rows": [],
            "row_count": 0
        }

    try:

        result = execute_analytics_query(intent.sql)

    except SQLPolicyError:

        return {
            "status": "blocked",
            "message": (
                "The generated query does not meet "
                "the approved SQL security policy."
            ),
            "sql": None,
            "columns": [],
            "rows": [],
            "row_count": 0
        }

    return {
        "status": "succeeded",
        **result
    }