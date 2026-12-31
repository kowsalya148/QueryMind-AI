from datetime import date, datetime
from decimal import Decimal
from time import perf_counter

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.core.database import analytics_engine
from app.sql_policy.validator import validate_sql

from app.query_engine.exceptions import QueryExecutionError


def serialize_value(value):

    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, (date, datetime)):
        return value.isoformat()

    if value is None or isinstance(
        value, (str, int, float, bool)
    ):
        return value

    raise QueryExecutionError(
        "Unsupported result data type"
    )


def execute_analytics_query(sql: str):

    # Always validate before execution
    approved_sql = validate_sql(sql)

    start_time = perf_counter()

    try:

        with analytics_engine.begin() as connection:

            # Enforce transaction-level read-only mode
            connection.execute(
                text("SET TRANSACTION READ ONLY")
            )

            # Restrict schema search path
            connection.execute(
                text(
                    "SET LOCAL search_path "
                    "TO pg_catalog, analytics"
                )
            )

            # Enforce query execution timeout
            connection.execute(
                text("""
                    SELECT set_config(
                        'statement_timeout',
                        :timeout,
                        true
                    )
                """),
                {
                    "timeout": (
                        f"{settings.QUERY_TIMEOUT_SECONDS}s"
                    )
                }
            )

            # Verify actual database user
            current_user = connection.execute(
                text("SELECT current_user")
            ).scalar_one()

            if current_user != "querymind_reader":

                raise QueryExecutionError(
                    "Invalid analytics database user"
                )

            # Verify read-only transaction
            read_only = connection.execute(
                text("SHOW transaction_read_only")
            ).scalar_one()

            if read_only != "on":

                raise QueryExecutionError(
                    "Read-only mode is required"
                )

            # Execute only the validated SQL
            result = connection.exec_driver_sql(
                approved_sql,
                execution_options={
                    "no_parameters": True
                }
            )

            if not result.returns_rows:

                raise QueryExecutionError(
                    "Query did not return data"
                )

            columns = list(result.keys())

            raw_rows = result.fetchmany(
                settings.MAX_QUERY_ROWS
            )

            rows = [
                [
                    serialize_value(value)
                    for value in row
                ]
                for row in raw_rows
            ]

        elapsed_ms = int(
            (perf_counter() - start_time) * 1000
        )

        return {
            "sql": approved_sql,
            "columns": columns,
            "rows": rows,
            "row_count": len(rows),
            "row_limit_reached": (
                len(rows) >= settings.MAX_QUERY_ROWS
            ),
            "elapsed_ms": elapsed_ms
        }

    except SQLAlchemyError:

        raise QueryExecutionError(
            "Analytics query execution failed"
        ) from None