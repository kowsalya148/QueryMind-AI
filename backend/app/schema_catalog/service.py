from sqlalchemy import text

from app.core.database import analytics_engine

from app.schema_catalog.catalog import (
    APPROVED_SCHEMA,
    SCHEMA_VERSION
)


class SchemaMismatchError(Exception):
    pass


def get_schema_catalog():

    query = text("""
        SELECT column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = :schema_name
          AND table_name = :table_name
        ORDER BY ordinal_position
    """)

    with analytics_engine.connect() as connection:

        rows = connection.execute(
            query,
            {
                "schema_name": APPROVED_SCHEMA["schema_name"],
                "table_name": APPROVED_SCHEMA["table_name"]
            }
        ).mappings().all()

    actual_columns = [
        (row["column_name"], row["data_type"])
        for row in rows
    ]

    expected_columns = [
        (column["name"], column["data_type"])
        for column in APPROVED_SCHEMA["columns"]
    ]

    if actual_columns != expected_columns:
        raise SchemaMismatchError(
            "Database schema does not match approved catalog"
        )

    return {
        "schema_version": SCHEMA_VERSION,
        "tables": [APPROVED_SCHEMA]
    }