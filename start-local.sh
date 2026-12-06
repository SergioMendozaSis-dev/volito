#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

NEW_ENV=0
if ! command -v docker >/dev/null 2>&1; then
    echo "Docker no está instalado. Instala Docker Desktop o Colima y vuelve a ejecutar este script." >&2
    exit 1
fi

if [[ ! -f .env ]]; then
    cp .env.example .env
    NEW_ENV=1
    echo "Creé .env con valores locales. Añade tus claves de API ahí cuando quieras activar esas integraciones."
fi

if [[ "$NEW_ENV" == "1" ]]; then
    python3 tools/prepare_local_secrets.py --new-env
else
    python3 tools/prepare_local_secrets.py
fi

if ! docker info >/dev/null 2>&1; then
    echo "Docker está instalado, pero el motor no está iniciado. Inicia Docker Desktop o ejecuta 'colima start'." >&2
    exit 1
fi

DOCKER_COMPOSE_PROFILE_ARGS=()
if grep -Eq '^VISION_CAMERA_SOURCE=[^[:space:]]' .env; then
    DOCKER_COMPOSE_PROFILE_ARGS+=(--profile camera)
    echo "Cámara IP configurada; iniciaré VisionAI junto con VoloBot."
else
    echo "Cámara IP sin configurar; VisionAI no se iniciará."
fi

docker compose -f docker-compose.local.yml "${DOCKER_COMPOSE_PROFILE_ARGS[@]}" "$@" up -d --build

APP_PORT_VALUE="$(sed -n 's/^APP_PORT=//p' .env | tail -n 1)"
APP_PORT_VALUE="${APP_PORT_VALUE:-8001}"
printf '\nVoloBot está iniciando. Dashboard: http://localhost:%s/iot/login\n' "$APP_PORT_VALUE"
if [[ ${#DOCKER_COMPOSE_PROFILE_ARGS[@]} -gt 0 ]]; then
    printf '%s\n' "Vista de cámara: en el dashboard abre «Visión y aforo» y pulsa «Iniciar vista en vivo»."
fi
printf '%s\n' "Usuario del dashboard: admin. Consulta la contraseña generada con: sed -n 's/^DASHBOARD_PASSWORD=//p' .env"
printf 'Si cambió el token del ESP32, vuelve a cargar el firmware con: python3 flash_esp32.py <puerto-serie>\n'
printf 'Logs: docker compose -f docker-compose.local.yml logs -f app\n'
