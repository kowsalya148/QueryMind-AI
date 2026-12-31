from decimal import Decimal

from sqlalchemy import text

from app.core.database import (
    app_engine,
    analytics_engine
)

from app.query_engine.executor import (
    execute_analytics_query
)


def test_application_database():

    with app_engine.connect() as connection:

        result = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()

        assert result == "querymind_app"


def test_analytics_read_only_connection():

    with analytics_engine.connect() as connection:

        user = connection.execute(
            text("SELECT current_user")
        ).scalar_one()

        read_only = connection.execute(
            text("SHOW transaction_read_only")
        ).scalar_one()

        assert user == "querymind_reader"
        assert read_only == "on"


def test_live_employee_count():

    result = execute_analytics_query(
        "SELECT COUNT(*) AS employee_count "
        "FROM analytics.employee_metrics"
    )

    assert result["row_count"] == 1
    assert result["rows"][0][0] == 5


def test_live_average_salary():

    result = execute_analytics_query(
        "SELECT AVG(salary) AS average_salary "
        "FROM analytics.employee_metrics"
    )

    salary = Decimal(result["rows"][0][0])

    assert salary == Decimal("45000")