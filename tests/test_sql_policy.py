import pytest

from app.sql_policy.validator import validate_sql
from app.sql_policy.exceptions import SQLPolicyError


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT AVG(salary) FROM analytics.employee_metrics",

        "SELECT COUNT(*) FROM analytics.employee_metrics",

        "SELECT department, COUNT(employee_id) "
        "FROM analytics.employee_metrics GROUP BY department",

        "SELECT employee_id, salary "
        "FROM analytics.employee_metrics "
        "WHERE department = 'IT'",

        "SELECT salary FROM analytics.employee_metrics "
        "ORDER BY salary DESC LIMIT 5"
    ]
)
def test_valid_queries(sql):

    result = validate_sql(sql)

    assert result.upper().startswith("SELECT")
    assert "LIMIT" in result.upper()


@pytest.mark.parametrize(
    "sql",
    [
        "",
        "SELECT * FROM analytics.employee_metrics",

        "DELETE FROM analytics.employee_metrics",

        "DROP TABLE analytics.employee_metrics",

        "UPDATE analytics.employee_metrics SET salary = 0",

        "SELECT password_hash FROM app_data.app_users",

        "SELECT full_name FROM source_data.employees",

        "SELECT employee_id FROM employee_metrics",

        "SELECT unknown_column FROM analytics.employee_metrics",

        "SELECT pg_sleep(60) FROM analytics.employee_metrics",

        "SELECT salary FROM analytics.employee_metrics; "
        "DELETE FROM analytics.employee_metrics;",

        "SELECT salary FROM analytics.employee_metrics "
        "UNION SELECT salary FROM analytics.employee_metrics",

        "SELECT salary FROM analytics.employee_metrics LIMIT 0",

        "SELECT salary FROM analytics.employee_metrics FOR UPDATE"
    ]
)
def test_unsafe_queries(sql):

    with pytest.raises(SQLPolicyError):

        validate_sql(sql)


def test_maximum_row_limit():

    result = validate_sql(
        "SELECT salary FROM analytics.employee_metrics LIMIT 1000"
    )

    assert result.endswith("LIMIT 500")


def test_smaller_limit_preserved():

    result = validate_sql(
        "SELECT salary FROM analytics.employee_metrics LIMIT 10"
    )

    assert result.endswith("LIMIT 10")