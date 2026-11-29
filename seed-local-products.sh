#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

COMPOSE=(docker compose -f docker-compose.local.yml)

# Rebuild the app image so the RAG CLI includes product-variant details.
"${COMPOSE[@]}" up -d --build app

"${COMPOSE[@]}" exec -T postgres sh -ec \
    'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d ecommerce_db' \
    < backend/db/seed-local.sql

"${COMPOSE[@]}" exec -T app python -m cli.sync_products_cli

printf '\nCatálogo local cargado y productos sincronizados con RAG.\n'
