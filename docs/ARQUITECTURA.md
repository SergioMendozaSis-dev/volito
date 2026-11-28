# VoloBot AI: cómo está hecho

Agente de voz con botón sobre un ESP32 (MicroPython). Se mantiene un botón, se habla, y la respuesta
del servidor se muestra en una pantallita de 240×240. **No hay parlante**: todo se ve en pantalla.

## 1. Vista general

```mermaid
flowchart LR
    subgraph ESP32["ESP32 (MicroPython)"]
        BTN["Botón GPIO13"]
        MIC["Micrófono\nMAX4466 o INMP441"]
        FW["main.py"]
        DSP["display.py\ncara + imágenes"]
        TFT["Pantalla ST7789 240x240"]
        BTN --> FW
        MIC --> FW
        FW --> DSP --> TFT
    end

    subgraph BACK["Backend en tu Mac (Docker + FastAPI)"]
        SES["session.py\nuna sesión por ESP32"]
        IMG["images.py\nficha, QR y texto a RGB565"]
        STT["stt.py\nWhisper local (solo verificación)"]
        UP["upstream.py\ncliente WSS"]
        MOCK["rag_client + mock_rag\nmodo local de pruebas"]
        SES --> IMG
        SES --> STT
        SES --> UP
        SES -.-> MOCK
    end

    SRV[("bot.darkosync.com\nSTT + IA + TTS + pagos")]

    FW <-->|"WebSocket ws:// (WiFi)"| SES
    UP <-->|"WebSocket wss:// (Cloudflare)"| SRV
```

## 2. Qué pasa en una pregunta

```mermaid
sequenceDiagram
    actor U as Usuario
    participant E as ESP32
    participant B as Backend
    participant S as Servidor real

    U->>E: mantiene el botón
    E->>E: dibuja la cara de escuchando
    E->>B: START_SPEECH
    U->>E: habla
    E->>B: audio PCM (bloques binarios)
    U->>E: suelta el botón
    E->>B: END_SPEECH
    B->>B: normaliza, guarda ultimo_enviado.wav
    B->>S: START_SPEECH, audio 16 kHz, END_SPEECH
    B-->>B: Whisper local imprime lo que se dijo
    S-->>B: STATE THINKING, SPEECH_RECEIVED
    S-->>B: SHOW_PRODUCT (nombre, precio, image_url)
    B->>B: baja la foto y dibuja nombre y precio
    B->>E: IMAGE_BEGIN + 115200 bytes RGB565
    E->>E: vuelca la imagen a la pantalla
    S-->>B: audio de voz (se ignora)
    S-->>B: STATE IDLE
    B->>E: STATE IDLE (vuelve la cara)
```

## 3. Eventos del servidor y qué se hace con cada uno

Todo se decide por el campo `type` del mensaje (ver `especificacion_equipo_iot_esp32.md`).

| `type` del servidor | Qué hace el backend | Lo que ve el ESP32 |
| --- | --- | --- |
| `STATE` `THINKING` / `SPEAKING` | los junta | cara pensando ("PENSANDO...") |
| `STATE` `IDLE` | vuelve a la cara, salvo que ya haya una respuesta en pantalla | cara en reposo |
| `SHOW_PRODUCT` | baja la foto y dibuja nombre y precio encima | imagen 240×240 durante 8 s |
| `SHOW_QR` | baja el QR y le pone "TOTAL: Bs. XX" | imagen con el QR durante 60 s |
| `PAYMENT_CONFIRMED` | **se ignora** (`SHOW_PAYMENT_CONFIRMED=false`) | nada |
| audio binario (voz del bot) | **se ignora**: no hay parlante | nada |
| `SPEECH_RECEIVED`, `PONG` | acuses, sin contenido | nada |
| cualquier otro con campo `text`, `reply`, `message`... | lo muestra como texto en pantalla | pantalla de texto |

Por ahora **solo se muestra información**. El backend nunca crea pedidos ni pagos: lo único que sale hacia el
servidor es el audio de la pregunta y `PING`.

## 4. Protocolo entre el ESP32 y el backend

ESP32 → backend:

| Mensaje | Cuándo |
| --- | --- |
| `{"action":"START_SPEECH"}` | se pulsa el botón |
| frames binarios PCM 16-bit mono | mientras se mantiene |
| `{"action":"END_SPEECH","device_id":"..."}` | se suelta el botón |
| `{"action":"PING"}` | cada ~25 s |

Backend → ESP32:

| Mensaje | Qué hace el ESP32 |
| --- | --- |
| `{"type":"STATE","state":"IDLE\|LISTENING\|THINKING"}` | dibuja la cara de ese estado |
| `{"type":"DISPLAY","text":"..."}` | muestra texto (modo local) |
| `{"type":"IMAGE_BEGIN","kind":"product\|qr\|text","size":115200}` + frames binarios | vuelca los bytes RGB565 a la pantalla |
| `{"type":"PONG"}` | nada |

## 5. Archivos

```
firmware/                          (va al ESP32)
├── main.py          bucle principal: botón, micrófono, red, pantalla
├── config.py        WiFi, IP del backend, pines, tipo de micrófono, velocidad SPI
├── display.py       driver ST7789, fuente, cara animada, volcado de imágenes
├── ws_client.py     cliente WebSocket escrito a mano
├── mic.py           fábrica: elige el micrófono según MIC_TYPE
├── mic_base.py      interfaz común Microphone (el "Target" del Adapter)
├── mic_adc.py       adaptador del MAX4466 analógico (ADC, GPIO34)
├── mic_i2s.py       adaptador del INMP441 digital (I2S)
├── mic_test.py      prueba del nivel del micrófono activo
└── mic_compare.py   compara los dos micrófonos a la vez

backend/app/                       (corre en Docker)
├── main.py          WebSocket /ws/iot y /health
├── session.py       máquina de estados, botón, proxy al servidor, logs
├── upstream.py      cliente del servidor real (wss)
├── images.py        ficha de producto, QR y texto a RGB565 con Pillow
├── stt.py           Whisper local
├── rag_client.py    RAG local por HTTP o simulado
├── mock_rag.py      catálogo de prueba
├── protocol.py      mensajes hacia el ESP32
└── config.py        ajustes leídos de backend/.env

docs/    PINOUT.md · ARQUITECTURA.md · caras_del_bot.png
```

### Micrófonos: patrón Adapter

`main.py` solo conoce la interfaz `Microphone`; cada hardware tiene su adaptador y una fábrica elige cuál
crear. Cambiar de micrófono es cambiar una opción, sin tocar el resto del firmware.

```mermaid
classDiagram
    class Microphone {
        <<interfaz>>
        +name
        +sample_rate
        +last_peak
        +init()
        +read_chunk() bytes
        +flush()
        +measure_level() int
    }
    class AdcMicrophone {
        MAX4466 analogico
        ADC GPIO34, 8 kHz por software
    }
    class I2sMicrophone {
        INMP441 digital
        I2S 32 bits a 16 kHz por DMA
    }
    class main_py["main.py"]
    class create_microphone["mic.create_microphone()"]

    Microphone <|-- AdcMicrophone
    Microphone <|-- I2sMicrophone
    main_py --> Microphone : usa
    create_microphone ..> AdcMicrophone : MIC_TYPE adc
    create_microphone ..> I2sMicrophone : MIC_TYPE i2s
    main_py --> create_microphone : pide el micrófono
```

Todos devuelven lo mismo: bloques de PCM 16-bit con signo, mono, a `sample_rate`; y la misma escala de
nivel 0..65535. Para sumar un tercer micrófono basta una clase nueva que herede de `Microphone` y una
línea en `mic.py`.

## 6. Opciones que cambian el comportamiento

| Opción | Dónde | Efecto |
| --- | --- | --- |
| `MIC_TYPE` | `firmware/config.py` | `"adc"` MAX4466, `"i2s"` INMP441 (elige el adaptador) |
| `TFT_SPI_BAUD` | `firmware/config.py` | velocidad de la pantalla (1 MHz probado; 8 MHz más rápido) |
| `MIC_LEVEL_INTERVAL_MS` | `firmware/config.py` | cada cuánto imprime el nivel del micrófono (0 = nunca) |
| `WS_HOST` | `firmware/config.py` | IP del Mac; cambia si cambia la red |
| `DARKOSYNC_WS_URL` | `backend/.env` | con valor usa el servidor real; vacío usa el RAG local |
| `TRANSCRIBE_SENT_AUDIO` | `backend/.env` | Whisper local imprime lo que se dijo |
| `SAVE_SENT_AUDIO` | `backend/.env` | guarda `backend/debug/ultimo_enviado.wav` |
| `SHOW_PAYMENT_CONFIRMED` | `backend/.env` | mostrar o no la pantalla de pago confirmado |

## 7. Dónde mirar cuando algo falla

| Qué | Cómo |
| --- | --- |
| El ESP32 (WiFi, botón, nivel del micrófono) | `python3 -m mpremote connect /dev/cu.usbserial-0001 repl` |
| El backend | `docker compose logs -f` (`══>` enviado, `<══` recibido, `══ LO QUE SE DIJO`) |
| El audio que se mandó | `backend/debug/ultimo_enviado.wav` |
| Si el servidor está arriba | `curl https://bot.darkosync.com/health` |

## 8. Decisiones tomadas

1. **Todo en Python** (backend y firmware); se descartó C++ y PlatformIO.
2. **Sin parlante por ahora**: no se reproduce el audio del servidor, todo se ve en la pantalla.
3. **El backend es intermediario** porque el ESP32 en MicroPython no puede hablar `wss://` con comodidad,
   ni decodificar JPEG, ni dibujar texto con acentos.
4. **Solo lectura**: no se manejan compras ni pagos desde este proyecto.
5. **`VoloBot-IA/`** (carpeta hermana) es el prototipo original y no se toca.
