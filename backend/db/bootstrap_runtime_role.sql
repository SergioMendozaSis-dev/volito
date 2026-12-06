\set ON_ERROR_STOP on

-- Never print generated SQL: it contains the runtime role password.
\o /dev/null
SELECT format(
    'CREATE ROLE %I LOGIN PASSWORD %L NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT',
    :'app_user', :'app_password'
)
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'app_user')
\gexec
SELECT format(
    'ALTER ROLE %I WITH LOGIN PASSWORD %L NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT',
    :'app_user', :'app_password'
)
\gexec
\o

SELECT format(
    'CREATE ROLE volito_iot_node NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT'
)
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'volito_iot_node')
\gexec
ALTER ROLE volito_iot_node NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
SELECT format(
    'CREATE ROLE volito_iot_dashboard NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT'
)
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'volito_iot_dashboard')
\gexec
ALTER ROLE volito_iot_dashboard NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
GRANT volito_iot_node, volito_iot_dashboard TO :"app_user" WITH INHERIT FALSE, SET TRUE;

GRANT CONNECT ON DATABASE ecommerce_db TO :"app_user";
GRANT CONNECT ON DATABASE bot_rag_db TO :"app_user";

\connect ecommerce_db
\i /migrations/002_iot_schema.sql
\i /migrations/003_iot_rls.sql
\i /migrations/004_ambient_noise_measurement.sql
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO :"app_user";
GRANT USAGE ON SCHEMA public TO volito_iot_node, volito_iot_dashboard;
ALTER DEFAULT PRIVILEGES FOR ROLE :"owner_user" IN SCHEMA public
    REVOKE ALL ON TABLES FROM :"app_user";
ALTER DEFAULT PRIVILEGES FOR ROLE :"owner_user" IN SCHEMA public
    REVOKE ALL ON SEQUENCES FROM :"app_user";

SELECT format(
    'REVOKE ALL ON TABLE %I.%I FROM %I',
    schemaname,
    tablename,
    :'app_user'
)
FROM pg_tables
WHERE schemaname = 'public'
  AND tablename ~ '^iot_'
\gexec

SELECT format(
    'REVOKE ALL ON SEQUENCE %I.%I FROM %I',
    schemaname,
    sequencename,
    :'app_user'
)
FROM pg_sequences
WHERE schemaname = 'public'
  AND sequencename ~ '^iot_'
\gexec

SELECT format(
    'GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE %I.%I TO %I',
    schemaname,
    tablename,
    :'app_user'
)
FROM pg_tables
WHERE schemaname = 'public'
  AND tablename !~ '^iot_'
\gexec

SELECT format(
    'GRANT USAGE, SELECT, UPDATE ON SEQUENCE %I.%I TO %I',
    schemaname,
    sequencename,
    :'app_user'
)
FROM pg_sequences
WHERE schemaname = 'public'
  AND sequencename !~ '^iot_'
\gexec

GRANT SELECT (device_id, status, last_seen_at, updated_at) ON iot_devices TO volito_iot_node;
GRANT INSERT (device_id, status, last_seen_at, updated_at),
      UPDATE (status, last_seen_at, updated_at)
    ON iot_devices TO volito_iot_node;
GRANT INSERT (device_id, event_type, value, unit, metadata)
    ON iot_events TO volito_iot_node;
GRANT INSERT (device_id, metric, value, unit)
    ON iot_measurements TO volito_iot_node;
GRANT USAGE ON SEQUENCE iot_events_id_seq, iot_measurements_id_seq TO volito_iot_node;

GRANT SELECT ON iot_devices, iot_events, iot_measurements TO volito_iot_dashboard;

\connect bot_rag_db
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO :"app_user";
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO :"app_user";
GRANT USAGE, SELECT, UPDATE ON ALL SEQUENCES IN SCHEMA public TO :"app_user";
GRANT USAGE ON TYPE vector TO :"app_user";
ALTER DEFAULT PRIVILEGES FOR ROLE :"owner_user" IN SCHEMA public
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO :"app_user";
ALTER DEFAULT PRIVILEGES FOR ROLE :"owner_user" IN SCHEMA public
    GRANT USAGE, SELECT, UPDATE ON SEQUENCES TO :"app_user";
