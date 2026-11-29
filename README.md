# VoloBot AI — Tótem Inteligente de Atención al Cliente, Visión Artificial y Cobros QR

Sistema ciberfísico (IoT + Edge AI) diseñado para atención al cliente automatizada, interacción por voz natural, reconocimiento visual con control de aforo y pasarela de cobros en pantalla mediante códigos QR bancarios (BNB Simple).

---

## 🏗️ Arquitectura General del Sistema

```mermaid
flowchart TD
    subgraph Edge ["Hardware ESP32 (Tótem Físico)"]
        BTN["Pulsador Push-to-Talk (GPIO 13)"]
        MIC["Micrófono I2S INMP441"]
        TFT["Pantalla ST7789 240x240"]
        ESP["Firmware MicroPython (main.py)"]
        BTN --> ESP
        MIC --> ESP
        ESP --> TFT
    end

    subgraph Vision ["Módulo de Visión Artificial"]
        CAM["Cámara USB / WebCam"]
        SSD["SSD MobileNet + Centroid Tracker"]
        CAM --> SSD
    end

    subgraph Core ["Backend Inteligente (FastAPI - Puerto 8001)"]
        WS["WebSocket Bidireccional /ws/iot"]
        NLP["Embeddings Locales (all-MiniLM-L6-v2)"]
        LLM["Motor IA (DeepSeek / Gemini RAG)"]
        TTS["Síntesis de Voz (ElevenLabs / Edge-TTS)"]
        QR["Motor QR Simple BNB (231x231 px RGB565)"]
        DASH["Dashboard en Vivo (/iot/dashboard)"]
    end

    ESP <-->|Audio PCM 8kHz / Frames RGB565| WS
    SSD -->|Eventos de Aforo y Saludo Proactivo| Core
    WS --> LLM
    LLM --> TTS
    TTS --> WS
    QR --> WS
```

---

## 🔌 Hardware y Conexiones (PINOUT)

El tótem utiliza un microcontrolador **ESP32** conectado a una pantalla IPS **ST7789 de 240×240**, un micrófono digital **INMP441 (I2S)** y un botón pulsador con debounce por software:

### 1. Pantalla ST7789 (SPI)
| Pin Pantalla | Pin ESP32 | Descripción |
| :--- | :--- | :--- |
| **GND** | GND | Tierra común |
| **VCC** | 3V3 | Alimentación 3.3V |
| **SCL / SCK** | **GPIO 18** | Reloj SPI (20 MHz) |
| **SDA / MOSI** | **GPIO 23** | Datos SPI |
| **RES / RST** | **GPIO 21** | Reset de pantalla |
| **DC** | **GPIO 27** | Selección Datos / Comando |
| **BLK** | 3V3 | Retroiluminación fija |

### 2. Micrófono INMP441 (I2S Digital)
| Pin Micrófono | Pin ESP32 | Descripción |
| :--- | :--- | :--- |
| **VDD** | 3V3 | Alimentación |
| **GND** | GND | Tierra |
| **L/R** | GND | Canal izquierdo seleccionado |
| **SCK / BCLK**| **GPIO 32** | Bit Clock I2S |
| **WS / LRCK** | **GPIO 25** | Word Select (8 kHz) |
| **SD / DOUT** | **GPIO 33** | Salida digital de audio |

### 3. Pulsador Push-to-Talk
- **Pulsador**: Conectado entre **GPIO 13** y **GND** (utiliza resistencia interna pull-up). Al mantenerlo presionado graba audio; al soltar procesa la consulta.

---

## 📁 Estructura del Repositorio

- `firmware/`: Código fuente MicroPython para el ESP32:
  - `main.py`: Bucle principal de estados (`IDLE`, `LISTENING`, `THINKING`, `SPEAKING`, `SHOW_PRODUCT`, `SHOW_QR`).
  - `display.py`: Driver ST7789 y renderizado de expresiones faciales vectoriales y frames binarios RGB565.
  - `mic_i2s.py`: Captura y amplificación digital de audio a 8 kHz.
  - `ws_client.py`: Cliente WebSocket con reconexión automática y heartbeat.
  - `config.py`: Parámetros de red WiFi y endpoint del servidor.
- `backend/`: Servidor FastAPI de alta concurrencia:
  - `routers/iot_router.py`: Manejador de WebSockets, telemetría y endpoints de eventos.
  - `services/voice_service.py`: Pipeline completo de procesamiento de audio, STT y síntesis con alineación de precios.
  - `services/image_optimizer.py`: Optimizador que escala el QR bancario a $3\times 3$ px por módulo (231×231 px, 96.3% de cobertura) para escaneo instantáneo con apps bancarias.
  - `services/bnb_qr_service.py`: Generador de payloads estándar EMVCo Bolivia (Tag 63 CRC16-CCITT) y cliente API BNB.
  - `services/dashboard_html.py`: Interfaz web interactiva en `/iot/dashboard` con métricas en tiempo real, aforo y estado del hardware.
  - `static/products/`: Catálogo de imágenes de hardware y productos optimizados en 240×240.
- `vision_ai/`: Visión artificial y control de aforo por cámara:
  - `run_camera.py`: Procesamiento de video en vivo con SSD MobileNet, tracking de centroides para aforo (entradas/salidas) y disparo de saludo proactivo al detectar presencia.
  - `models/`: Modelo ligero `ssd_mobilenet.tflite` para inferencia en CPU.
- `tools/`:
  - `flash_esp32.py`: Script para flashear todos los módulos MicroPython al ESP32 por USB en un solo paso.
  - `monitor_serial.py`: Monitor serie en tiempo real para diagnóstico de hardware.

---

## 🚀 Guía de Puesta en Marcha

### Requisitos Previos
- Docker Desktop o Colima iniciado.
- Para visión: Python 3.10–3.12 y una cámara compatible.
- Para el tótem: ESP32 con MicroPython, pantalla ST7789, micrófono y pulsador.

---

### Paso 1: Arrancar el entorno local

Desde la carpeta `VoloFinal`, inicia Docker Desktop o Colima y ejecuta:

```bash
./start-local.sh
```

El primer arranque construye la imagen del backend y descarga el modelo local de embeddings, por lo que puede tardar varios minutos. El script inicia PostgreSQL con pgvector, Redis y FastAPI. Las bases se crean automáticamente y los datos se conservan en un volumen de Docker.

Abre `http://localhost:8001/iot/login`. El usuario local es `admin`; la contraseña aleatoria se genera en `.env` y puedes consultarla con `sed -n 's/^DASHBOARD_PASSWORD=//p' .env`. El token del nodo también se genera localmente y no se copia al HTML ni a las URLs.

El catálogo local empieza vacío. Para cargar el catálogo de desarrollo con doce modelos comerciales reales, variantes, imágenes locales disponibles y stock de prueba, ejecuta `./seed-local-products.sh` después de arrancar el entorno. El seed es idempotente: puedes volver a ejecutarlo sin duplicar filas. Los precios son referencias públicas para pruebas locales, no una promesa de precio o disponibilidad actual; el stock es ficticio. Los cobros usan QR simulado (`BNB_MOCK_MODE=true`); añade claves de Gemini/DeepSeek/ElevenLabs para habilitar esas integraciones externas. Para incluir el worker de WhatsApp, ejecuta `./start-local.sh --profile integrations` y configura antes sus credenciales en `.env`.

---

### Paso 2: Flashear el ESP32

1. Conectar el ESP32 a la PC por cable USB.
2. Abrir `firmware/config.py` y configurar tu red WiFi y la IP local de tu Mac. El token se sincroniza automáticamente desde `.env` al archivo local ignorado `firmware/device_secrets.py`:
   ```python
   WIFI_NETWORKS = [("TU_RED_WIFI", "TU_PASSWORD")]
   WS_HOST = "192.168.0.X"  # IP del Mac en la misma red WiFi que el ESP32
   WS_PORT = 8001
   ```
3. Instalar el flasheador y ejecutarlo con el puerto serie del ESP32:
   ```bash
   python3 -m pip install -r tools/requirements.txt
   python3 flash_esp32.py /dev/cu.usbserial-XXXX
   ```
   En macOS, identifica el puerto con `ls /dev/cu.*`. El script carga también los adaptadores de micrófono que `main.py` importa y reinicia el dispositivo.

La versión de hardware descrita aquí muestra texto, estados, productos y QR en pantalla. El firmware actual no reproduce audio porque el tótem todavía no tiene un parlante conectado.

---

### Paso 3: Iniciar la Visión Artificial (Opcional pero recomendado)

1. Abrir otra terminal desde `VoloFinal/`:
   ```bash
   python3.12 -m venv vision_ai/.venv
   source vision_ai/.venv/bin/activate
   python -m pip install -r vision_ai/requirements.txt
   ```
2. Pasar el token del `.env` y ejecutar el detector:
   ```bash
   export IOT_DEVICE_TOKEN="$(sed -n 's/^IOT_DEVICE_TOKEN=//p' .env)"
   export DARKOSYNC_API_BASE_URL=http://127.0.0.1:8001
   python vision_ai/run_camera.py
   ```
3. Cada vez que una persona cruce la línea de conteo, el dashboard actualizará el aforo. El saludo proactivo se activa cuando el tótem está conectado.

---

## 💳 Verificación de Cobros QR
Cuando el usuario solicita comprar un producto por voz (ej. *"Quiero comprar el Ryzen 7"*), el sistema:
1. Localiza el producto en el catálogo RAG y valida el precio.
2. Solicita el código de pago a la pasarela BNB.
3. Despliega en pantalla el QR binario exacto en **231×231 px** con escala de módulos 3×3, permitiendo el escaneo inmediato desde la aplicación de banca móvil (BNB Móvil / Simple QR).
