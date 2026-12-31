from types import SimpleNamespace

import pytest

from app.schemas.llm import SQLIntent

from app.query_engine import pipeline, executor


def forbidden_execution(*args, **kwargs):

    pytest.fail(
        "Database execution should not occur"
    )


@pytest.mark.parametrize(
    "intent, expected_status",
    [
        ("clarify", "clarification"),
        ("refuse", "blocked")
    ]
)
def test_non_executing_intents(
    monkeypatch,
    intent,
    expected_status
):

    monkeypatch.setattr(
        pipeline,
        "generate_sql",
        lambda question: SQLIntent(
            intent=intent,
            sql=None,
            message="Test response"
        )
    )

    monkeypatch.setattr(
        pipeline,
        "execute_analytics_query",
        forbidden_execution
    )

    result = pipeline.process_question(
        "Test question"
    )

    assert result["status"] == expected_status
    assert result["sql"] is None
    assert result["rows"] == []


def test_unsafe_generated_sql(monkeypatch):

    monkeypatch.setattr(
        pipeline,
        "generate_sql",
        lambda question: SQLIntent(
            intent="query",
            sql="DELETE FROM analytics.employee_metrics",
            message=None
        )
    )

    monkeypatch.setattr(
        executor,
        "analytics_engine",
        SimpleNamespace(
            begin=forbidden_execution
        )
    )

    result = pipeline.process_question(
        "Test unsafe request"
    )

    assert result["status"] == "blocked"
    assert result["sql"] is None


def test_successful_query_pipeline(monkeypatch):

    monkeypatch.setattr(
        pipeline,
        "generate_sql",
        lambda question: SQLIntent(
            intent="query",
            sql=(
                "SELECT AVG(salary) "
                "FROM analytics.employee_metrics"
            ),
            message=None
        )
    )

    monkeypatch.setattr(
        pipeline,
        "execute_analytics_query",
        lambda sql: {
            "sql": sql,
            "columns": ["average_salary"],
            "rows": [["45000.00"]],
            "row_count": 1,
            "elapsed_ms": 20,
            "row_limit_reached": False
        }
    )

    result = pipeline.process_question(
        "What is the average salary?"
    )

    assert result["status"] == "succeeded"
    assert result["row_count"] == 1
    assert result["rows"][0][0] == "45000.00"