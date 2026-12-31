\set ON_ERROR_STOP on
\getenv app_password QUERYMIND_APP_PASSWORD

BEGIN;

CREATE ROLE querymind_app
WITH LOGIN
PASSWORD :'app_password'
NOSUPERUSER
NOCREATEDB
NOCREATEROLE;

REVOKE ALL ON DATABASE querymind_app FROM PUBLIC;

REVOKE ALL ON SCHEMA public FROM PUBLIC;

GRANT CONNECT ON DATABASE querymind_app
TO querymind_app;

CREATE SCHEMA app_data
AUTHORIZATION querymind_app_admin;

GRANT USAGE ON SCHEMA app_data TO querymind_app;

ALTER DEFAULT PRIVILEGES
FOR ROLE querymind_app_admin
IN SCHEMA app_data
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES
TO querymind_app;

ALTER DEFAULT PRIVILEGES
FOR ROLE querymind_app_admin
IN SCHEMA app_data
GRANT USAGE, SELECT ON SEQUENCES
TO querymind_app;

ALTER ROLE querymind_app
IN DATABASE querymind_app
SET search_path TO app_data, pg_catalog;

COMMIT;