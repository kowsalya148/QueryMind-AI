SCHEMA_VERSION = "1.0.0"


APPROVED_SCHEMA = {
    "schema_name": "analytics",
    "table_name": "employee_metrics",
    "description": (
        "Approved synthetic employee analytics view"
    ),
    "columns": [
        {
            "name": "employee_id",
            "data_type": "integer",
            "description": "Unique employee identifier"
        },
        {
            "name": "department",
            "data_type": "character varying",
            "description": "Employee department name"
        },
        {
            "name": "salary",
            "data_type": "numeric",
            "description": "Monthly employee salary in INR"
        },
        {
            "name": "hired_on",
            "data_type": "date",
            "description": "Employee joining date"
        }
    ]
}