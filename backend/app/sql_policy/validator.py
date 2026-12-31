import sqlglot

from sqlglot import exp
from sqlglot.errors import ParseError, TokenError

from app.core.config import settings
from app.schema_catalog.catalog import APPROVED_SCHEMA

from app.sql_policy.exceptions import SQLPolicyError


ALLOWED_SCHEMA = APPROVED_SCHEMA["schema_name"]

ALLOWED_TABLE = APPROVED_SCHEMA["table_name"]

ALLOWED_COLUMNS = {
    column["name"]
    for column in APPROVED_SCHEMA["columns"]
}


ALLOWED_NODE_TYPES = {
    exp.Select,
    exp.From,
    exp.Table,
    exp.Column,
    exp.Identifier,
    exp.Literal,
    exp.Alias,
    exp.Where,
    exp.Group,
    exp.Having,
    exp.Order,
    exp.Ordered,
    exp.Limit,
    exp.Distinct,
    exp.Count,
    exp.Sum,
    exp.Avg,
    exp.Min,
    exp.Max,
    exp.Round,
    exp.EQ,
    exp.NEQ,
    exp.GT,
    exp.GTE,
    exp.LT,
    exp.LTE,
    exp.And,
    exp.Or,
    exp.Not,
    exp.Paren,
    exp.In,
    exp.Between,
    exp.Like,
    exp.ILike,
    exp.Is,
    exp.Null,
    exp.Boolean,
    exp.Add,
    exp.Sub,
    exp.Mul,
    exp.Div,
    exp.Neg,
    exp.Star
}


ALLOWED_SELECT_ARGS = {
    "expressions",
    "from_",
    "where",
    "group",
    "having",
    "order",
    "limit",
    "distinct"
}


def active_args(node):

    return {
        key
        for key, value in node.args.items()
        if value is not None
        and value is not False
        and value != []
    }


def validate_sql(sql: str) -> str:

    # Validate SQL input
    if not sql or not sql.strip():
        raise SQLPolicyError("SQL cannot be empty")

    if len(sql) > 8000:
        raise SQLPolicyError("SQL exceeds maximum length")

    # Parse PostgreSQL syntax
    try:
        statements = sqlglot.parse(
            sql,
            read="postgres"
        )

    except (ParseError, TokenError):
        raise SQLPolicyError(
            "Invalid SQL syntax"
        ) from None

    # Allow only one SQL statement
    if len(statements) != 1:
        raise SQLPolicyError(
            "Only one SQL statement is allowed"
        )

    statement = statements[0]

    if type(statement) is not exp.Select:
        raise SQLPolicyError(
            "Only SELECT queries are allowed"
        )

    # Reject unsupported query clauses
    if active_args(statement) - ALLOWED_SELECT_ARGS:
        raise SQLPolicyError(
            "Unsupported SELECT clause"
        )

    # Validate every node in the SQL AST
    for node in statement.walk():

        if type(node) not in ALLOWED_NODE_TYPES:
            raise SQLPolicyError(
                f"Unsupported SQL expression: {type(node).__name__}"
            )

        if isinstance(node, exp.Star):

            # COUNT(*) is permitted, SELECT * is not
            if not isinstance(node.parent, exp.Count):
                raise SQLPolicyError(
                    "SELECT * is not allowed"
                )

    # Verify that exactly one approved table is used
    tables = list(statement.find_all(exp.Table))

    if len(tables) != 1:
        raise SQLPolicyError(
            "Exactly one approved analytics view is required"
        )

    table = tables[0]

    if (
        table.db != ALLOWED_SCHEMA
        or table.name != ALLOWED_TABLE
        or table.catalog
    ):
        raise SQLPolicyError(
            "Access to this table is not allowed"
        )

    if active_args(table) - {"this", "db"}:
        raise SQLPolicyError(
            "Unsupported table reference"
        )

    from_clause = statement.args.get("from_")

    if from_clause is None or from_clause.this is not table:
        raise SQLPolicyError(
            "Invalid data source"
        )

    # Collect output aliases for ORDER BY
    aliases = {
        item.alias
        for item in statement.expressions
        if isinstance(item, exp.Alias)
    }

    # Validate column references
    for column in statement.find_all(exp.Column):

        if column.db or column.catalog:
            raise SQLPolicyError(
                "Unsupported column qualification"
            )

        if column.table and column.table != ALLOWED_TABLE:
            raise SQLPolicyError(
                "Invalid column table reference"
            )

        if column.name in ALLOWED_COLUMNS:
            continue

        if (
            not column.table
            and column.name in aliases
            and isinstance(column.parent, exp.Ordered)
            and isinstance(column.parent.parent, exp.Order)
        ):
            continue

        raise SQLPolicyError(
            f"Column not allowed: {column.name}"
        )

    # Enforce maximum returned rows
    max_rows = settings.MAX_QUERY_ROWS

    if max_rows < 1:
        raise SQLPolicyError(
            "Invalid maximum row configuration"
        )

    limit = statement.args.get("limit")

    if limit is not None:

        limit_value = limit.expression

        if (
            not isinstance(limit_value, exp.Literal)
            or limit_value.is_string
            or not str(limit_value.this).isdigit()
        ):
            raise SQLPolicyError(
                "LIMIT must be a positive integer"
            )

        requested_limit = int(limit_value.this)

        if requested_limit < 1:
            raise SQLPolicyError(
                "LIMIT must be greater than zero"
            )

        statement = statement.limit(
            min(requested_limit, max_rows)
        )

    else:

        statement = statement.limit(max_rows)

    return statement.sql(
        dialect="postgres",
        comments=False
    )