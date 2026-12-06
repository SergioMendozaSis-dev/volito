# Arquitectura actual de VoloBot

VoloBot combina un tótem ESP32, una API FastAPI, una interfaz web servida por esa API, una base PostgreSQL, Redis y un proceso de visión artificial que recibe video de una cámara IP.

```mermaid
flowchart LR
    subgraph DEVICE["Tótem ESP32"]
        BTN["Botón GPIO13"] --> FW["Firmware MicroPython"]
        MIC["INMP441: voz"] --> FW
        NOISE["MAX4466: referencia ambiente"] -.-> FW
        FW --> TFT["Pantalla ST7789"]
    end
    subgraph API["Backend FastAPI"]
        WS["WebSocket /ws/iot"]
        DASH["Dashboard HTML /iot/dashboard"]
        VOICE["Voz, productos y pedidos"]
        WS --> VOICE
        DASH --> VOICE
    end
    CAM["Cámara IP / RTSP"] -->|"video en LAN"| VISION["Visión: OpenCV + LiteRT"]
    VISION -->|"eventos HTTP"| API
    FW <-->|"audio PCM, eventos e imágenes"| WS
    API --> PG[("PostgreSQL + pgvector")]
    API --> REDIS[("Redis")]
```

## Componentes

- `firmware/`: cliente MicroPython, adaptadores de micrófono MAX4466/INMP441, pantalla y Push-to-Talk.
- `backend/`: API FastAPI, WebSocket para el ESP32, login y dashboard, servicios de voz/ventas, persistencia PostgreSQL y colas Redis.
- `vision_ai/`: detector de personas con OpenCV y LiteRT. Acepta una cámara local o una URL RTSP/HTTP de cámara IP; reporta conteo y presencia al backend por HTTP.
- `backend/db/init-local.sql`: esquema local compatible con los servicios del backend. El catálogo local inicia vacío.
- `docker-compose.local.yml`: PostgreSQL con pgvector, Redis y backend. El worker de WhatsApp se puede activar con el perfil `integrations`.

El dashboard está implementado en `backend/services/dashboard_html.py` y se sirve desde FastAPI. No hay una aplicación frontend separada.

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

Instala `vision_ai/requirements.txt`, exporta `DARKOSYNC_API_BASE_URL` e `IOT_DEVICE_TOKEN` desde `.env`, configura `VISION_CAMERA_SOURCE` con la URL RTSP/IP de la cámara y ejecuta `python vision_ai/run_camera.py`. También puede pasarse con `--camera`. La cámara transmite por la LAN al proceso VisionAI; el backend recibe eventos y no el video. OpenCV debe tener soporte para el protocolo/codec de la cámara. La fuente predeterminada `0` continúa disponible para una cámara local.

Ejemplo de configuración (reemplaza la dirección y no publiques credenciales reales):

```bash
export VISION_CAMERA_SOURCE='rtsp://usuario:clave@192.168.1.50:554/stream1'
python vision_ai/run_camera.py
```

El detector usa una línea virtual horizontal: un cruce hacia abajo se cuenta como entrada y uno hacia arriba como salida. El montaje de cámara IP y su precisión deben validarse en el lugar de instalación.
