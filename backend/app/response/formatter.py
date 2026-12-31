from decimal import Decimal, InvalidOperation


def format_value(value):

    if value is None:
        return "NULL"

    if isinstance(value, bool):
        return str(value)

    try:

        number = Decimal(str(value))

        if number.is_finite():

            formatted = format(number, ",f")

            if "." in formatted:
                formatted = formatted.rstrip("0").rstrip(".")

            return formatted

    except (InvalidOperation, ValueError):
        pass

    return str(value)


def build_result_answer(result: dict) -> str:

    columns = result.get("columns", [])

    rows = result.get("rows", [])

    row_count = result.get("row_count", 0)

    if not rows:

        return "No records were found for your question."

    # Single value result
    if len(columns) == 1 and len(rows) == 1:

        label = columns[0].replace("_", " ")

        value = format_value(rows[0][0])

        answer = f"The query result for {label} is {value}."

    # Multiple records
    else:

        summaries = []

        for row in rows[:5]:

            details = [
                f"{column.replace('_', ' ')}: {format_value(value)}"
                for column, value in zip(columns, row)
            ]

            summaries.append(", ".join(details))

        answer = (
            f"The query returned {row_count} record(s). "
            + "; ".join(summaries)
            + "."
        )

        if row_count > 5:

            answer += " Showing the first five records in this summary."

    if result.get("row_limit_reached"):

        answer += " The configured maximum row limit was reached."

    return answer