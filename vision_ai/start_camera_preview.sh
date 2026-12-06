#!/usr/bin/env bash
set -euo pipefail

VISION_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "${VISION_DIR}/.." && pwd)"
ENV_FILE="${PROJECT_DIR}/.env"
VENV_DIR="${VISION_DIR}/.venv"

# This launcher opts into dashboard previews; the backend sends frames only while the view is enabled.
export VISION_PREVIEW_ENABLED="${VISION_PREVIEW_ENABLED:-true}"

if [[ ! -f "${ENV_FILE}" ]]; then
    echo "No existe .env. Ejecuta ./start-local.sh una vez para preparar la configuración local." >&2
    exit 1
fi

if ! grep -Eq '^VISION_CAMERA_SOURCE=.+$' "${ENV_FILE}"; then
    echo "Configura VISION_CAMERA_SOURCE en .env con la URL RTSP/HTTP de tu celular." >&2
    exit 1
fi

if ! grep -Eq '^IOT_DEVICE_TOKEN=.{48,}$' "${ENV_FILE}"; then
    echo "IOT_DEVICE_TOKEN no está configurado. Ejecuta ./start-local.sh para preparar el token local." >&2
    exit 1
fi

if [[ -n "${PYTHON_BIN:-}" ]]; then
    PYTHON="${PYTHON_BIN}"
elif command -v python3.12 >/dev/null 2>&1; then
    PYTHON="python3.12"
elif command -v python3.11 >/dev/null 2>&1; then
    PYTHON="python3.11"
else
    echo "Necesitas Python 3.11 o 3.12. También puedes indicar otro ejecutable con PYTHON_BIN." >&2
    exit 1
fi

if [[ ! -x "${VENV_DIR}/bin/python" ]]; then
    "${PYTHON}" -m venv "${VENV_DIR}"
fi

VENV_PYTHON="${VENV_DIR}/bin/python"
if ! "${VENV_PYTHON}" -c 'import cv2, httpx, numpy; from dotenv import load_dotenv; from ai_edge_litert.interpreter import Interpreter' >/dev/null 2>&1; then
    echo "Instalando dependencias de VisionAI en su entorno aislado..."
    "${VENV_PYTHON}" -m pip install -r "${VISION_DIR}/requirements.txt"
fi

echo "Abriendo VisionAI con la línea virtual. Presiona Q o Esc en la ventana para salir."
cd "${VISION_DIR}"
exec "${VENV_PYTHON}" run_camera.py
