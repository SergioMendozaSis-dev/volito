"""Configuración del firmware MicroPython. Editar antes de flashear."""

WIFI_NETWORKS = [
    ("Dk", "d1a2r3k4"),
]
WIFI_SSID = "DK"
WIFI_PASSWORD = "d1a2r3k4"

# Backend FastAPI local. Para pruebas remotas, usar "bot.darkosync.com" y puerto 443.
WS_HOST = "192.168.0.151"
WS_PORT = 8001
WS_PATH = "/ws/iot"

try:
    from device_secrets import DEVICE_TOKEN
except ImportError:
    DEVICE_TOKEN = ""

if len(DEVICE_TOKEN) < 48:
    raise RuntimeError("Falta el token IoT local. Ejecuta ./start-local.sh antes de cargar el firmware.")
DEVICE_ID = "ESP32-TOTEM-01"

# Pantalla ST7789 240x240 (ver ../docs/PINOUT.md)
TFT_SCK_PIN = 18
TFT_MOSI_PIN = 23
# Velocidad SPI conservadora para cableado Dupont/protoboard.
TFT_SPI_BAUD = 4000000
TFT_RST_PIN = 21   # como en el prototipo (VoloBot-IA)
TFT_DC_PIN = 27    # como en el prototipo (VoloBot-IA)
TFT_BLK_PIN = None   # BLK cableado fijo a 3V3

# El INMP441 captura la voz por I2S. El MAX4466 se usa en paralelo como referencia
# del ruido ambiente para el filtro adaptativo por bloques.
MIC_TYPE = "i2s"

# Micrófono MAX4466 (analógico, ADC1). OUT -> GPIO34, VCC -> 3V3, GND -> GND
MIC_ADC_PIN = 34
MIC_SAMPLE_RATE = 8000

# MAX4466 como medidor de ruido ambiente. Se muestrea solo en reposo y su
# umbral calculado se reporta al dashboard; no se aplica al audio del INMP441.
AMBIENT_NOISE_FILTER_ENABLED = True
# Puerta de ruido desactivada: el MAX4466 no debe silenciar ni modificar el INMP441.
AMBIENT_NOISE_GATE_ENABLED = False
AMBIENT_NOISE_PIN = 34
AMBIENT_NOISE_SAMPLE_INTERVAL_MS = 1000
AMBIENT_NOISE_SAMPLES = 64
AMBIENT_NOISE_GATE_RATIO = 0.005
AMBIENT_NOISE_GATE_MIN_PEAK = 20
AMBIENT_NOISE_GATE_MAX_PEAK = 80

# Micrófono INMP441 (I2S) — solo lo usa mic_i2s.py (MIC_TYPE = "i2s").
# VDD->3V3, GND->GND, L/R->GND, SCK->GPIO32, WS->GPIO25, SD->GPIO33
MIC_I2S_SHIFT = 18    # Atenúa 4x respecto a 16 bits para evitar saturación del PCM enviado al STT.
MIC_SCK_PIN = 32
MIC_WS_PIN = 25
MIC_SD_PIN = 33

# Cada cuántos ms se imprime en el repl el nivel del micrófono (0..65535), hables o no. 0 = no imprimir.
MIC_LEVEL_INTERVAL_MS = 2000

# Intervalo para enviar métricas reales del ESP32 al backend por WebSocket.
IOT_TELEMETRY_INTERVAL_MS = 15000

# Muestreo del sensor térmico interno del chip. Se muestra en el dashboard en vivo;
# la lectura se incluye en la telemetría persistida cada IOT_TELEMETRY_INTERVAL_MS.
MCU_TEMPERATURE_SAMPLE_INTERVAL_MS = 5000

# True: mantén el botón pulsado y habla; al soltarlo se manda al backend (sin "Hey VoloBot").
# False: audio continuo + "Hey VoloBot" (necesita WAKE_WORD_ENABLED=true en backend/.env).
PUSH_TO_TALK = True

# Botón TEMPORAL (equivale a decir "Hey VoloBot"). Un pie a GPIO13 y el
# otro a GND; usa el pull-up interno. Poner USE_BUTTON = False para desactivarlo.
USE_BUTTON = True
BUTTON_PIN = 13

AUDIO_SAMPLE_RATE = 16000
MIC_CHUNK_SAMPLES = 512  # 1024 bytes por bloque (cabe en 1 paquete MTU WiFi sin fragmentar)
