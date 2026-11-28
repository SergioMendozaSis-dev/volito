# VoloBot AI — Tótem Inteligente de Atención al Cliente, Visión Artificial y Cobros QR

Sistema ciberfísico (IoT + Edge AI) diseñado para atención al cliente automatizada, interacción por voz natural, reconocimiento visual con control de aforo y pasarela de cobros en pantalla mediante códigos QR bancarios (BNB Simple).

---

## 🏗️ Arquitectura General del Sistema

```mermaid
flowchart TD
    subgraph Edge ["Hardware ESP32 (Tótem Físico)"]
        BTN["Pulsador Push-to-Talk (GPIO 0)"]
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
- **Pulsador**: Conectado entre **GPIO 0** y **GND** (utiliza resistencia interna pull-up). Al mantener presionado graba audio; al soltar procesa la consulta con la IA.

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
- Python 3.10 o superior.
- PostgreSQL y Redis (para persistencia de sesiones y memoria de carrito).
- ESP32 con firmware oficial de MicroPython flasheado.

---

### Paso 1: Configurar y Ejecutar el Backend

1. Entrar a la carpeta `backend/` y crear un entorno virtual:
   ```bash
   cd backend
   python -m venv venv
   # En Windows:
   .\venv\Scripts\activate
   # En Linux/Mac:
   source venv/bin/activate
   ```
2. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. Copiar el archivo `.env.example` a `.env` y configurar las claves de BD y APIs (DeepSeek, Gemini, ElevenLabs):
   ```bash
   copy .env.example .env
   ```
4. Iniciar el servidor:
   ```bash
   python -m uvicorn main:app --host 0.0.0.0 --port 8001
   ```
5. Abrir el Dashboard en el navegador:
   ```
   http://localhost:8001/iot/dashboard
   ```
   *(Usuario por defecto: `admin` | Contraseña: `volobot2026`)*

---

### Paso 2: Flashear el ESP32

1. Conectar el ESP32 a la PC por cable USB.
2. Abrir `firmware/config.py` y configurar tu red WiFi y la IP local de tu PC:
   ```python
   WIFI_NETWORKS = [("TU_RED_WIFI", "TU_PASSWORD")]
   WS_HOST = "192.168.0.X"  # IP local de tu PC corriendo el backend
   WS_PORT = 8001
   ```
3. Desde la raíz del proyecto, ejecutar el instalador (ajustando el puerto COM):
   ```bash
   python flash_esp32.py COM7
   ```
4. El script cargará todos los módulos al microcontrolador y reiniciará el dispositivo. La pantalla mostrará la cara de saludo y se conectará al servidor.

---

### Paso 3: Iniciar la Visión Artificial (Opcional pero recomendado)

1. Abrir otra terminal y entrar a `vision_ai/`:
   ```bash
   cd vision_ai
   pip install -r requirements.txt
   ```
2. Ejecutar el detector de cámara:
   ```bash
   python run_camera.py
   ```
3. Cada vez que una persona ingrese en el cuadro, el sistema actualizará el aforo en el dashboard y ordenará al tótem saludar de forma proactiva.

---

## 💳 Verificación de Cobros QR
Cuando el usuario solicita comprar un producto por voz (ej. *"Quiero comprar el Ryzen 7"*), el sistema:
1. Localiza el producto en el catálogo RAG y valida el precio.
2. Solicita el código de pago a la pasarela BNB.
3. Despliega en pantalla el QR binario exacto en **231×231 px** con escala de módulos 3×3, permitiendo el escaneo inmediato desde la aplicación de banca móvil (BNB Móvil / Simple QR).
