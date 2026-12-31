\set ON_ERROR_STOP on
\getenv reader_password QUERYMIND_READER_PASSWORD

BEGIN;

CREATE ROLE querymind_data_owner NOLOGIN;

CREATE ROLE querymind_reader
WITH LOGIN
PASSWORD :'reader_password'
NOSUPERUSER
NOCREATEDB
NOCREATEROLE;

REVOKE ALL ON DATABASE querymind_analytics FROM PUBLIC;

REVOKE ALL ON SCHEMA public FROM PUBLIC;

GRANT CONNECT ON DATABASE querymind_analytics
TO querymind_reader;

CREATE SCHEMA source_data
AUTHORIZATION querymind_data_owner;

CREATE SCHEMA analytics
AUTHORIZATION querymind_data_owner;

SET ROLE querymind_data_owner;

CREATE TABLE source_data.departments (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE source_data.employees (
    id INTEGER PRIMARY KEY,
    department_id INTEGER NOT NULL
        REFERENCES source_data.departments(id),
    full_name VARCHAR(150) NOT NULL,
    salary NUMERIC(12, 2) NOT NULL
        CHECK (salary >= 0),
    hired_on DATE NOT NULL
);

INSERT INTO source_data.departments (id, name)
VALUES
    (1, 'IT'),
    (2, 'HR'),
    (3, 'Finance'),
    (4, 'Sales');

INSERT INTO source_data.employees
    (id, department_id, full_name, salary, hired_on)
VALUES
    (101, 1, 'Kumar', 45000, '2024-01-15'),
    (102, 2, 'Priya', 40000, '2024-03-01'),
    (103, 3, 'Arun', 50000, '2023-08-10'),
    (104, 1, 'Divya', 55000, '2024-06-20'),
    (105, 4, 'Ravi', 35000, '2025-01-05');

CREATE VIEW analytics.employee_metrics AS
SELECT
    e.id AS employee_id,
    d.name AS department,
    e.salary,
    e.hired_on
FROM source_data.employees e
JOIN source_data.departments d
    ON e.department_id = d.id;

RESET ROLE;

GRANT USAGE ON SCHEMA analytics
TO querymind_reader;

GRANT SELECT ON analytics.employee_metrics
TO querymind_reader;

ALTER ROLE querymind_reader
IN DATABASE querymind_analytics
SET default_transaction_read_only = on;

ALTER ROLE querymind_reader
IN DATABASE querymind_analytics
SET statement_timeout = '5s';

ALTER ROLE querymind_reader
IN DATABASE querymind_analytics
SET search_path TO pg_catalog, analytics;

COMMIT;