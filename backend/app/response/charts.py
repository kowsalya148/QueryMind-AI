from decimal import Decimal, InvalidOperation


def is_numeric(value) -> bool:

    if value is None or isinstance(value, bool):
        return False

    try:
        return Decimal(str(value)).is_finite()

    except (InvalidOperation, ValueError):
        return False


def recommend_chart(result: dict):

    columns = result.get("columns", [])

    rows = result.get("rows", [])

    if len(rows) < 2:
        return None

    if len(set(columns)) != len(columns):
        return None

    if len(columns) == 2 and "department" in columns:

        x_column = "department"

        y_column = next(
            column
            for column in columns
            if column != x_column
        )

        y_index = columns.index(y_column)

        x_index = columns.index(x_column)

        categories = [
            row[x_index]
            for row in rows
        ]

        if (
            all(isinstance(value, str) for value in categories)
            and len(set(categories)) == len(categories)
            and all(
                is_numeric(row[y_index])
                for row in rows
            )
        ):

            return {
                "type": "bar",
                "x": x_column,
                "y": y_column,
                "title": (
                    f"{y_column.replace('_', ' ').title()} "
                    "by Department"
                )
            }

    return None