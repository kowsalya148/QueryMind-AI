from app.response.formatter import (
    format_value,
    build_result_answer
)

from app.response.charts import recommend_chart


def test_decimal_formatting():

    assert format_value(
        "45000.000000"
    ) == "45,000"


def test_single_value_answer():

    result = {
        "columns": ["average_salary"],
        "rows": [["45000.00"]],
        "row_count": 1
    }

    answer = build_result_answer(result)

    assert "45,000" in answer


def test_empty_result():

    result = {
        "columns": ["salary"],
        "rows": [],
        "row_count": 0
    }

    assert build_result_answer(result) == (
        "No records were found for your question."
    )


def test_bar_chart_recommendation():

    result = {
        "columns": [
            "department",
            "employee_count"
        ],
        "rows": [
            ["IT", 2],
            ["HR", 1]
        ],
        "row_count": 2
    }

    chart = recommend_chart(result)

    assert chart["type"] == "bar"
    assert chart["x"] == "department"
    assert chart["y"] == "employee_count"


def test_single_value_no_chart():

    result = {
        "columns": ["average_salary"],
        "rows": [["45000.00"]],
        "row_count": 1
    }

    assert recommend_chart(result) is None


def test_duplicate_categories_no_chart():

    result = {
        "columns": ["department", "salary"],
        "rows": [
            ["IT", "45000"],
            ["IT", "55000"]
        ],
        "row_count": 2
    }

    assert recommend_chart(result) is None