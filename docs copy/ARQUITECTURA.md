# Arquitectura actual de VoloBot

VoloBot combina un tótem ESP32, una API FastAPI, un panel Angular compilado y servido por esa API, PostgreSQL, Redis y un proceso opcional de visión artificial.

```mermaid
flowchart LR
    subgraph DEVICE["Tótem ESP32"]
        BTN["Botón GPIO13"] --> FW["Firmware MicroPython"]
        MIC["Micrófono"] --> FW
        FW --> TFT["Pantalla ST7789"]
    end
    subgraph API["Backend FastAPI"]
        WS["WebSocket /ws/iot"]
        DASH["SPA Angular /iot/dashboard"]
        VOICE["Voz, productos y pedidos"]
        WS --> VOICE
        DASH --> VOICE
    end
    VISION["Visión: OpenCV + LiteRT"] -->|"eventos HTTP"| API
    FW <-->|"audio PCM, eventos e imágenes"| WS
    API --> PG[("PostgreSQL + pgvector")]
    API --> REDIS[("Redis")]
```

## Componentes

- `firmware/`: cliente MicroPython, adaptadores de micrófono MAX4466/INMP441, pantalla y Push-to-Talk.
- `frontend/`: panel Angular con TypeScript, rutas, formularios y servicios para las API y el monitor WebSocket.
- `backend/`: API FastAPI, WebSocket para el ESP32, autenticación y API del dashboard, servicios de voz/ventas, persistencia PostgreSQL y colas Redis.
- `vision_ai/`: detector de personas con OpenCV y LiteRT. Reporta conteo y presencia al backend por HTTP.
- `backend/db/init-local.sql`: esquema local compatible con los servicios del backend. El catálogo local inicia vacío.
- `docker-compose.local.yml`: PostgreSQL con pgvector, Redis y backend. El worker de WhatsApp se puede activar con el perfil `integrations`.

El panel Angular vive en `frontend/`. `backend/Dockerfile` lo compila en una etapa Node y copia los archivos estáticos generados a `backend/static/dashboard/` dentro de la imagen final. FastAPI entrega el shell de la SPA para `/iot/login` y las rutas `/iot/dashboard/...`, y sirve sus assets con hash desde `/static/dashboard/`. La API y el panel comparten origen para que la cookie de sesión `HttpOnly` no tenga que exponerse al JavaScript del navegador.

La seguridad del panel combina sesión firmada en cookie `HttpOnly` y `SameSite=Strict`, token CSRF ligado a la sesión, validación de `Origin`, rutas de navegación protegidas, CSP y cabeceras de seguridad. La autorización real se aplica en FastAPI por endpoint; la guarda Angular solo controla la navegación y no reemplaza la validación del servidor.

## Arranque local

Desde `VoloFinal/`, con Docker Desktop o Colima iniciado:

```bash
./start-local.sh
```

La primera construcción descarga el modelo `all-MiniLM-L6-v2` y puede tardar varios minutos. El entorno conserva PostgreSQL en un volumen Docker. La interfaz se abre en `http://localhost:8001/iot/login`.

Para iniciar también el worker de WhatsApp, configura las credenciales en `.env` y ejecuta:

```bash
./start-local.sh --profile integrations
```

En el entorno local, los pagos están en modo simulado. Las APIs Gemini, DeepSeek, ElevenLabs y WhatsApp solo se activan cuando se añaden sus claves válidas.

## Conexión del ESP32

Configura `firmware/config.py` con la WiFi y la IP del Mac en esa red. `./start-local.sh` genera `IOT_DEVICE_TOKEN` y el flasheador carga el archivo local ignorado `firmware/device_secrets.py`; instala el flasheador con `python3 -m pip install -r tools/requirements.txt` y ejecuta `python3 flash_esp32.py <puerto-serie>`.

La placa actual muestra estados, texto, imágenes de productos y QR. No reproduce voz: el tótem todavía no tiene un parlante conectado y el firmware no implementa salida de audio.

## Cámara

Instala `vision_ai/requirements.txt`, exporta `DARKOSYNC_API_BASE_URL` e `IOT_DEVICE_TOKEN` desde `.env`, y ejecuta `python vision_ai/run_camera.py`. La cámara debe estar disponible para el proceso local; Docker Desktop en macOS no comparte directamente la cámara del Mac con el contenedor.
