\set ON_ERROR_STOP on

REVOKE ALL PRIVILEGES
ON TABLE app_data.alembic_version
FROM querymind_app;

REVOKE UPDATE, DELETE
ON TABLE app_data.audit_events
FROM querymind_app;