import json

from app.query_engine.executor import (
    execute_analytics_query
)

from app.sql_policy.exceptions import SQLPolicyError

from app.query_engine.exceptions import QueryExecutionError


queries = [
    """
    SELECT department, COUNT(employee_id) AS employee_count
    FROM analytics.employee_metrics
    GROUP BY department
    ORDER BY department
    """,

    """
    SELECT AVG(salary) AS average_salary
    FROM analytics.employee_metrics
    """,

    """
    SELECT employee_id, department, salary
    FROM analytics.employee_metrics
    WHERE department = 'IT'
    """,

    """
    DELETE FROM analytics.employee_metrics
    """
]


for query in queries:

    print("\n" + "=" * 60)

    print("Input SQL:", query.strip())

    try:

        result = execute_analytics_query(query)

        print("Status: SUCCESS")
        print(json.dumps(result, indent=2))

    except SQLPolicyError as error:

        print("Status: BLOCKED")
        print("Reason:", str(error))

    except QueryExecutionError as error:

        print("Status: FAILED")
        print("Reason:", str(error))