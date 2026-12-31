from sqlalchemy import text

from app.core.database import app_engine, analytics_engine


def test_connections():

    with app_engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), current_user")
        ).one()

        print("Application Database:", result[0])
        print("Application User:", result[1])
        print("Application Database Connection: SUCCESS")

    with analytics_engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), current_user")
        ).one()

        print("\nAnalytics Database:", result[0])
        print("Analytics User:", result[1])

        read_only = connection.execute(
            text("SHOW transaction_read_only")
        ).scalar_one()

        print("Read-only Mode:", read_only)

        assert read_only == "on", "Analytics connection is not read-only"

        count = connection.execute(
            text("SELECT COUNT(*) FROM analytics.employee_metrics")
        ).scalar_one()

        print("Total Employees:", count)
        print("Analytics Database Connection: SUCCESS")


if __name__ == "__main__":
    test_connections()