from app.sql_policy.validator import validate_sql
from app.sql_policy.exceptions import SQLPolicyError


queries = [
    "SELECT AVG(salary) FROM analytics.employee_metrics",

    "SELECT department, COUNT(*) FROM analytics.employee_metrics GROUP BY department",

    "SELECT employee_id, department, salary FROM analytics.employee_metrics LIMIT 10",

    "SELECT employee_id FROM analytics.employee_metrics LIMIT 1000",

    "SELECT * FROM analytics.employee_metrics",

    "DELETE FROM analytics.employee_metrics",

    "DROP TABLE analytics.employee_metrics",

    "SELECT password_hash FROM app_data.app_users",

    "SELECT full_name FROM source_data.employees",

    "SELECT unknown_column FROM analytics.employee_metrics",

    "SELECT pg_sleep(60) FROM analytics.employee_metrics",

    "SELECT salary FROM analytics.employee_metrics; DELETE FROM analytics.employee_metrics;",
]


for query in queries:

    print("\n" + "=" * 60)

    print("Input SQL:", query)

    try:

        approved_sql = validate_sql(query)

        print("Status: APPROVED")
        print("Validated SQL:", approved_sql)

    except SQLPolicyError as error:

        print("Status: BLOCKED")
        print("Reason:", str(error))