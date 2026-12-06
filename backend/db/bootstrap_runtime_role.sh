#!/bin/sh
set -eu

: "${POSTGRES_USER:?POSTGRES_USER is required for database bootstrap}"
: "${POSTGRES_PASSWORD:?POSTGRES_PASSWORD is required for database bootstrap}"
: "${APP_DB_USER:?APP_DB_USER is required}"
: "${APP_DB_PASSWORD:?APP_DB_PASSWORD is required}"

case "$APP_DB_USER" in
    *[!A-Za-z0-9_]*|"")
        echo "APP_DB_USER must contain only letters, digits, and underscores." >&2
        exit 1
        ;;
esac

if [ "${#APP_DB_PASSWORD}" -lt 64 ]; then
    echo "APP_DB_PASSWORD must be a generated password of at least 64 characters." >&2
    exit 1
fi
case "$APP_DB_PASSWORD" in
    *[!A-Fa-f0-9]*)
        echo "APP_DB_PASSWORD must be hexadecimal (generate it with start-local.sh)." >&2
        exit 1
        ;;
esac

export PGPASSWORD="$POSTGRES_PASSWORD"
psql \
    --host "${POSTGRES_HOST:-postgres}" \
    --username "$POSTGRES_USER" \
    --dbname postgres \
    --set ON_ERROR_STOP=1 \
    --set app_user="$APP_DB_USER" \
    --set app_password="$APP_DB_PASSWORD" \
    --set owner_user="$POSTGRES_USER" \
    --file /bootstrap/bootstrap_runtime_role.sql

echo "Database schema migrated; least-privilege roles and IoT RLS policies are ready."
