# Informe técnico VoloBot — Evaluación (preguntas 1 a 4)

> Borrador para el informe de evaluación. Se irá completando con fotografías, capturas y resultados de la demostración.

## 1. Descripción del nodo

El nodo IoT de VoloBot utiliza un ESP32 como unidad de control. El usuario mantiene presionado un pulsador mientras habla; el micrófono digital captura la voz y el ESP32 la envía al backend. La pantalla TFT muestra el estado y las respuestas del sistema. En esta fase el nodo no incorpora un altavoz.

## 2. Componentes y función

| Componente | Función en el nodo | Interfaz o conexión | Estado en la configuración actual |
|---|---|---|---|
| ESP32 DevKit | Controla los periféricos, captura el audio y se comunica por Wi-Fi con el backend. | GPIO, SPI, I2S y Wi-Fi | Controlador principal. El diagrama de Fritzing lo representa con una placa ESP-WROOM-32. |
| Pantalla TFT ST7789, 240 × 240 | Presenta estados y respuestas visuales del tótem. | SPI; pines SCL, SDA, RES y DC; alimentación de 3,3 V | Incluida. El módulo documentado tiene siete pines y no expone CS. |
| Micrófono INMP441 | Convierte la voz en audio digital para el nodo. | I2S: SCK, WS y SD | Micrófono activo en el firmware (`MIC_TYPE = "i2s"`). |
| Pulsador | Activa el modo Push-to-Talk mientras se mantiene presionado. | GPIO13 y GND; pull-up interno | Incluido. |
| Protoboard y cables | Facilitan el montaje y las conexiones entre el ESP32 y los módulos. | Rieles comunes de 3V3 y GND | Una protoboard en el diagrama. |
| Micrófono MAX4466 | Alternativa analógica para capturar voz. | OUT a GPIO34, VCC a 3V3 y GND común | Alternativa opcional. El firmware actual no lo selecciona. |

## 3. Conexiones del circuito

La alimentación de los módulos se toma de 3V3 y todas las tierras comparten GND. La pantalla y el micrófono deben trabajar con la alimentación indicada en sus módulos; el INMP441 no debe conectarse a 5 V.

| Módulo | Pin del módulo | Conexión en el ESP32 | Función |
|---|---|---|---|
| ST7789 | GND | GND | Tierra común |
| ST7789 | VCC | 3V3 | Alimentación |
| ST7789 | SCL | GPIO18 | Reloj SPI (SCK) |
| ST7789 | SDA | GPIO23 | Datos SPI (MOSI) |
| ST7789 | RES | GPIO21 | Reinicio de la pantalla |
| ST7789 | DC | GPIO27 | Selección de datos o comandos |
| ST7789 | BLK | 3V3 | Retroiluminación fija |
| INMP441 | VDD | 3V3 | Alimentación del micrófono |
| INMP441 | GND | GND | Tierra común |
| INMP441 | L/R | GND | Selección del canal izquierdo |
| INMP441 | SCK | GPIO32 | Reloj I2S (BCLK) |
| INMP441 | WS | GPIO25 | Selección de palabra I2S (LRCLK) |
| INMP441 | SD | GPIO33 | Datos digitales del micrófono |
| Pulsador | Terminal 1 | GPIO13 | Entrada Push-to-Talk |
| Pulsador | Terminal 2 | GND | Al presionar, lleva GPIO13 a tierra |

El pulsador usa el pull-up interno del ESP32, por lo que no requiere una resistencia externa según el diseño actual. El módulo ST7789 documentado no tiene un pin CS expuesto.

### Micrófono alternativo MAX4466

Si se selecciona el micrófono analógico, sus conexiones son VCC → 3V3, GND → GND y OUT → GPIO34. La opción se selecciona en `firmware/config.py` con `MIC_TYPE = "adc"`. La configuración actual usa el INMP441 con `MIC_TYPE = "i2s"`.

## 4. Funcionamiento

1. El ESP32 inicia el firmware, configura la pantalla, el micrófono y el pulsador, y se conecta a la red Wi-Fi.
2. El firmware establece una conexión WebSocket con el backend.
3. Mientras se mantiene presionado el pulsador, el INMP441 captura audio y el ESP32 lo envía al backend.
4. Al soltar el pulsador, el backend procesa la solicitud y devuelve estados o contenido para mostrar.
5. La pantalla ST7789 presenta la respuesta visual.

## 5. Justificación de los componentes

- **ESP32:** integra las entradas y salidas del nodo y ofrece Wi-Fi para comunicarse con el backend.
- **INMP441:** entrega audio digital por I2S y es el micrófono seleccionado por la configuración actual del firmware.
- **ST7789:** permite mostrar estados y respuestas en el propio tótem.
- **Pulsador:** da al usuario control explícito sobre cuándo comienza a hablar; el modo actual es Push-to-Talk.
- **Protoboard:** permite montar y revisar las conexiones durante el prototipado.

## 6. Diagrama y evidencia

**Figura 1. Diagrama de conexiones del nodo IoT elaborado en Fritzing.**

> Insertar aquí la imagen exportada desde Fritzing. Mantener visibles las etiquetas de los pines y, si es posible, usar colores distintos para alimentación, tierra y señales.

**Evidencia de funcionamiento por agregar:** fotografía del montaje físico y captura o breve registro de la demostración de Push-to-Talk, envío de audio y respuesta en pantalla.

## 7. Estado del punto 1

La selección de componentes y el pinout están documentados; el diagrama de Fritzing ya fue preparado. Para cerrar la sección del informe, falta incorporar la figura exportada y la evidencia de la demostración del nodo.

## 8. Referencias del proyecto

- [`docs/PINOUT.md`](PINOUT.md): componentes y conexiones documentadas.
- [`firmware/config.py`](../firmware/config.py): pines, micrófono seleccionado y modo Push-to-Talk.
- [`firmware/main.py`](../firmware/main.py): secuencia de captura, comunicación y presentación de respuestas.
- [`firmware/mic_i2s.py`](../firmware/mic_i2s.py): lectura del INMP441 mediante I2S.

---

# Pregunta 2 — Diseño de la red IoT

> Borrador para el informe. Esta sección describe la comunicación del nodo con VoloBot; se completará con la captura del diagrama y evidencia de conexión.

## 1. Cómo funciona la red de VoloBot

El ESP32 se conecta por Wi-Fi a la red local y abre un WebSocket con el backend FastAPI en la ruta `/ws/iot`. En Push-to-Talk, mientras se mantiene presionado el botón, el ESP32 envía bloques binarios de audio PCM; también envía mensajes JSON para iniciar y terminar el turno. FastAPI reúne el audio, lo transcribe y procesa la consulta con los servicios de voz del proyecto. Después devuelve al nodo estados, texto o datos de imagen para que se muestren en la pantalla ST7789.

La respuesta hablada no se reproduce en el tótem: esta fase del nodo no tiene un parlante conectado. El backend sí puede generar audio para otros destinos, pero el circuito actual presenta la respuesta del tótem en pantalla.

## 2. Componentes de la red

| Elemento | Qué hace en este proyecto | Comunicación real |
|---|---|---|
| ESP32 del tótem | Lee el pulsador y el INMP441; muestra estados, texto e imágenes en la TFT. | Se asocia a Wi-Fi y abre `/ws/iot` como `role=device`. Envía JSON y bloques binarios PCM. |
| Router o punto de acceso | Une el ESP32 y el equipo que ejecuta VoloBot en la red IP local. | Wi-Fi entre el ESP32 y la LAN; TCP como transporte. |
| Backend FastAPI | Valida el token del dispositivo, recibe audio, llama los servicios de voz y responde al tótem. | WebSocket `/ws/iot`; HTTP para endpoints del dashboard y de visión. |
| PostgreSQL + pgvector | Almacena datos de la aplicación y soporta funciones de catálogo/RAG que usa el backend. | Acceso interno desde FastAPI; no es una conexión directa del ESP32. |
| Redis | Servicio de apoyo usado por el backend para las funciones configuradas en el stack local. | Acceso interno desde FastAPI; no es una conexión directa del ESP32. |
| Dashboard en navegador | Presenta el panel IoT y observa eventos/dispositivos conectados. | HTTP para cargar el panel y WebSocket de monitor hacia FastAPI. |
| `vision_ai` (opcional) | Procesa localmente los cuadros de la cámara, detecta cercanía y cruces de entrada/salida. | Envía eventos JSON por HTTP con `X-IoT-Token`; no manda el video por el WebSocket del ESP32. |

## 3. Diagrama de arquitectura

```mermaid
flowchart TB
    subgraph NODE["Nodo IoT VoloBot"]
        BTN["Pulsador Push-to-Talk"] -->|"GPIO13"| ESP["ESP32"]
        MIC["INMP441 activo"] -->|"I2S: GPIO32, GPIO25, GPIO33"| ESP
        MAX["MAX4466 alternativo"] -.->|"ADC: GPIO34; MIC_TYPE=adc"| ESP
        ESP -->|"SPI: GPIO18, GPIO23, GPIO21, GPIO27"| TFT["Pantalla ST7789"]
    end
    ESP <-->|"Wi-Fi / TCP-IP"| AP["Router o punto de acceso"]
    AP <-->|"WebSocket /ws/iot: header X-Device-Token + device_id; WS local :8001, WSS remoto :443"| API["Backend FastAPI: procesa voz y envía respuestas"]
    API -->|"SQL / consultas RAG"| PG[("PostgreSQL + pgvector")]
    API <-->|"Servicio interno"| REDIS[("Redis")]
    WEB["Dashboard en navegador"] <-->|"HTTP + WebSocket monitor"| API
    CAM["vision_ai + cámara opcional"] -->|"HTTP: saludo y conteo; envía eventos, no video"| API
```

## 4. Flujo de comunicación del tótem

1. El ESP32 se asocia a la Wi-Fi indicada en `firmware/config.py`. En la configuración local actual el backend figura como `192.168.0.8:8001`; la dirección debe corresponder a la IP vigente del equipo que ejecuta FastAPI.
2. El cliente abre `ws://<host>:8001/ws/iot`, se identifica con `role=device` y `device_id`, y presenta el token en el header `X-Device-Token`. Si se configura el puerto 443, el cliente activa TLS y usa `wss://`.
3. Al presionar el botón, el ESP32 envía `START_SPEECH`; mientras se habla, transmite bloques de audio PCM binario. Al soltarlo, envía `END_SPEECH`.
4. FastAPI acumula el audio del turno, lo transcribe y ejecuta el procesamiento de conversación de VoloBot. Ese procesamiento puede consultar los datos del catálogo y las funciones RAG del backend.
5. El backend notifica estados como `LISTENING` y `THINKING`; según la respuesta, también envía texto `DISPLAY` o una imagen en un mensaje `IMAGE_BEGIN` seguido de bloques binarios. El ESP32 actualiza la pantalla con esos mensajes.
6. El navegador inicia sesión y recibe una cookie protegida; el dashboard se conecta al mismo gateway como monitor (`role=monitor`) y su WebSocket se autoriza mediante esa sesión.
7. Si se inicia `vision_ai`, ese proceso analiza los cuadros localmente. Cuando detecta una llegada cercana, hace un POST autenticado a `/iot/proactive-greeting`; cuando detecta un cruce, envía `IN` o `OUT` a `/iot/events/people-count`. FastAPI guarda cada cruce en PostgreSQL y difunde el total calculado desde los eventos al dashboard por WebSocket.

## 5. Protocolos y seguridad documentados

- **Wi-Fi y TCP/IP:** conectan el ESP32 a la LAN donde está disponible FastAPI.
- **WebSocket:** canal bidireccional `/ws/iot`; el firmware transporta JSON de control y audio PCM binario, y recibe estados, texto e imágenes.
- **HTTP:** carga el dashboard y permite a `vision_ai` notificar saludos proactivos y conteos de personas.
- **Identificación y autenticación:** el ESP32 envía `device_id` en la ruta y el token en el header `X-Device-Token`; FastAPI compara el valor de forma segura antes de aceptar el WebSocket. El navegador usa una sesión con cookie `HttpOnly` y `SameSite=Strict`. El token no se inserta en el HTML ni en URLs.
- **Cifrado:** el despliegue remoto usa TLS mediante WSS en el puerto 443. En el entorno local configurado en el puerto 8001 se usa WS sin TLS, dentro de la red de pruebas.
- **Persistencia de visión:** se almacenan los eventos de entrada y salida y su fecha; el proceso de cámara analiza los cuadros localmente y no envía video a FastAPI.

No incluir el valor real del token en el diagrama ni en capturas del informe; basta con indicar que se usa un token de dispositivo.

## 6. Parámetros de conexión del proyecto

| Parámetro | Configuración del firmware |
|---|---|
| Host del backend local | `192.168.0.8` actualmente; reemplazar por la IP LAN vigente si cambia |
| Puerto local | `8001` |
| Ruta WebSocket | `/ws/iot` |
| Identificador del nodo | `ESP32-TOTEM-01` |
| Rol del cliente del tótem | `device` |
| Rol del navegador de monitoreo | `monitor` |
| Transporte remoto con TLS | WSS por el puerto `443` |



## 7. Diagrama y evidencia

**Figura 2. Arquitectura de comunicación de la red IoT de VoloBot.**

El diagrama Mermaid incluido arriba representa la arquitectura. Si el formato final del informe no renderiza Mermaid, exportarlo como imagen e insertarlo aquí. La cámara está marcada como opcional.

**Evidencia complementaria opcional:** captura del dashboard con el dispositivo conectado o registro de consola donde se vea la asociación Wi-Fi y el establecimiento del WebSocket.

## 8. Estado del punto 2

La arquitectura, el flujo de voz, los mensajes del WebSocket, los protocolos y la ruta opcional de visión ya están descritos según el código actual; el diagrama Mermaid está incluido. La autenticación del nodo usa `X-Device-Token`, el dashboard usa sesión de navegador y el conteo de personas queda respaldado en PostgreSQL. La red local sigue usando HTTP/WS sin TLS; para una instalación fuera de la LAN de pruebas se debe desplegar detrás de HTTPS/WSS.

## 9. Referencias del proyecto

- [`docs/ARQUITECTURA.md`](ARQUITECTURA.md): componentes y relaciones entre servicios.
- [`firmware/config.py`](../firmware/config.py): host, puerto, ruta WebSocket e identificador del nodo.
- [`firmware/main.py`](../firmware/main.py): conexión Wi-Fi y flujo de Push-to-Talk.
- [`firmware/ws_client.py`](../firmware/ws_client.py): cliente WebSocket del ESP32.
- [`backend/routers/iot_router.py`](../backend/routers/iot_router.py): endpoint WebSocket y procesamiento de conexiones IoT.

---
# Pregunta 3 — Diseño de la base de datos

> Respuesta basada en el esquema de VoloBot y en la persistencia IoT añadida para esta evaluación.

## 1. Objetivo y organización

VoloBot separa la información de comercio de los datos que alimentan la búsqueda semántica. `ecommerce_db` guarda el catálogo, variantes, clientes potenciales, mensajes, pedidos y pagos QR. `bot_rag_db` conserva embeddings de productos, historial conversacional y la cola de sincronización del RAG. Para que el proyecto también conserve actividad del nodo IoT, se añadieron a `ecommerce_db` tres tablas relacionadas: `iot_devices`, `iot_events` e `iot_measurements`.

| Base de datos | Tablas existentes relevantes | Relaciones principales |
|---|---|---|
| `ecommerce_db` | `products`, `product_variants`, `leads`, `whatsapp_messages`, `orders`, `order_items`, `bnb_qr_payments` | Un producto tiene variantes; los mensajes pueden asociarse a un lead; una orden puede asociarse a un lead y contiene ítems vinculados con productos. |
| `bot_rag_db` | `product_embeddings`, `chat_history`, `orders_sync`, `product_sync_queue` | Conserva embeddings y colas de sincronización. `product_id` vincula lógicamente registros con `ecommerce_db`; al ser bases distintas, no hay una clave foránea entre ellas. |

La cámara opcional transmite únicamente eventos de entrada/salida; el backend registra también conexiones y metadatos del ciclo de voz. El audio se procesa temporalmente para la conversación: no se guarda como archivo ni se registra la transcripción en estas tablas IoT. El esquema permite guardar telemetría numérica, pero el firmware actual todavía debe emitir mensajes `TELEMETRY` para que haya mediciones del ESP32.

## 2. Tablas, campos y relaciones IoT

| Tabla | Campos principales y tipos | Propósito |
|---|---|---|
| `iot_devices` | `device_id VARCHAR(80)` PK; `display_name`, `location`, `hardware_model`, `firmware_version`; `status`; `first_seen_at`, `last_seen_at`, `created_at`, `updated_at` (`TIMESTAMPTZ`) | Identifica cada nodo y mantiene su estado más reciente. El identificador se valida con una expresión regular y el estado solo acepta `online` u `offline`. |
| `iot_events` | `id BIGSERIAL` PK; `device_id VARCHAR(80)` FK; `event_type VARCHAR(32)`; `value NUMERIC(14,3)`; `unit VARCHAR(24)`; `metadata JSONB`; `occurred_at TIMESTAMPTZ` | Historial de eventos de conexión, desconexión, voz e ingreso/salida de personas. Cada evento queda ligado a un dispositivo. |
| `iot_measurements` | `id BIGSERIAL` PK; `device_id VARCHAR(80)` FK; `metric VARCHAR(24)`; `value NUMERIC(14,3)`; `unit VARCHAR(12)`; `metadata JSONB`; `measured_at TIMESTAMPTZ` | Serie temporal numérica para temperatura, señal Wi-Fi, memoria libre y nivel de audio. La base valida métrica, unidad y rango permitido. |

```mermaid
erDiagram
    IOT_DEVICES ||--o{ IOT_EVENTS : registra
    IOT_DEVICES ||--o{ IOT_MEASUREMENTS : reporta
    IOT_DEVICES {
        varchar device_id PK
        varchar status
        timestamptz first_seen_at
        timestamptz last_seen_at
    }
    IOT_EVENTS {
        bigserial id PK
        varchar device_id FK
        varchar event_type
        jsonb metadata
        timestamptz occurred_at
    }
    IOT_MEASUREMENTS {
        bigserial id PK
        varchar device_id FK
        varchar metric
        numeric value
        varchar unit
        timestamptz measured_at
    }
```

La relación es uno a muchos: un nodo puede tener numerosos eventos y mediciones. Las claves foráneas impiden guardar actividad de un dispositivo inexistente y usan `ON DELETE RESTRICT` para no borrar accidentalmente un nodo con historial.

Los tipos de evento permitidos son `device_connected`, `device_disconnected`, `person_in`, `person_out`, `speech_started` y `speech_ended`. Las métricas admitidas son `temperature` (°C), `wifi_rssi` (dBm), `free_heap` (bytes) y `audio_peak` (nivel). Cada una tiene rango y unidad fija para rechazar valores inconsistentes.

| Métrica | Unidad | Rango aceptado |
|---|---|---:|
| `temperature` | `C` | −40 a 125 |
| `wifi_rssi` | `dBm` | −127 a 0 |
| `free_heap` | `bytes` | 0 a 4 294 967 295 |
| `audio_peak` | `level` | 0 a 65 535 |

## 3. Justificación y optimización

- `TIMESTAMPTZ` permite ordenar y comparar hechos con zona horaria; `NUMERIC` evita errores de precisión en cantidades y métricas; `JSONB` admite metadatos acotados sin modificar el esquema por cada detalle opcional.
- Separar eventos de mediciones evita mezclar registros narrativos con series numéricas y facilita agregar métricas temporales.
- Los índices `(device_id, occurred_at DESC)` y `(event_type, occurred_at DESC)` aceleran historial por nodo y agregaciones de entradas/salidas. `(device_id, metric, measured_at DESC)` acelera gráficas de una métrica. El índice de estado y última conexión apoya el panel de dispositivos.
- El backend usa consultas parametrizadas (`$1`, `$2`, …), no concatena valores recibidos en SQL.

Ejemplo de resumen diario de flujo de personas:

```sql
SELECT date_trunc('day', occurred_at) AS dia,
       count(*) FILTER (WHERE event_type = 'person_in') AS entradas,
       count(*) FILTER (WHERE event_type = 'person_out') AS salidas
FROM iot_events
WHERE occurred_at >= now() - interval '7 days'
GROUP BY dia
ORDER BY dia;
```

Ejemplo parametrizado para consultar las últimas mediciones de una métrica:

```sql
SELECT measured_at, value, unit
FROM iot_measurements
WHERE device_id = $1 AND metric = $2
ORDER BY measured_at DESC
LIMIT 100;
```

## 4. Seguridad aplicada

1. **Mínimo privilegio:** FastAPI se conecta con el rol `volito_app`, separado del administrador/propietario de PostgreSQL. El rol de aplicación no es superusuario ni puede crear bases, roles o tablas; las migraciones se ejecutan durante el inicio con el rol de bootstrap. En el historial IoT la aplicación puede leer e insertar, pero no modificar, borrar ni truncar eventos o mediciones.
2. **Separación de permisos y autenticación sin secretos en URL:** el ESP32 y `vision_ai` usan el token en `X-Device-Token` o `X-IoT-Token`; los endpoints de administración, pagos, configuración, imágenes y control exigen una sesión del dashboard y no aceptan el token del nodo. Se quitaron los tokens de los enlaces generados y de la URL del WebSocket. El navegador usa una cookie de sesión firmada, `HttpOnly`, `SameSite=Strict`, `Secure` cuando hay HTTPS y de 12 horas; las operaciones de escritura con cookie validan el origen. El inicio de sesión limita intentos a cinco por minuto y dirección IP en el proceso local.
3. **Secretos locales:** el arranque genera credenciales aleatorias de aplicación, dispositivo y dashboard. `.env` y `firmware/device_secrets.py` tienen permisos restringidos y están excluidos de Git. El ESP32 recibe el token al cargar el firmware; si se rota, hay que volver a cargarlo.
4. **Validación en capas:** Pydantic valida el cuerpo HTTP; el repositorio valida identificadores, tipos, límites y metadatos; PostgreSQL aplica claves foráneas, `CHECK` y tipos de columna.
5. **Reducción de superficie:** PostgreSQL y Redis se publican solo en `127.0.0.1`; el dashboard y las API exigen sesión o header de dispositivo. El servicio local queda expuesto a la LAN para que se conecte el ESP32, por lo que se debe usar únicamente en una red confiable.
6. **Protección de recursos:** el backend limita el buffer temporal de audio a 1 MiB (aproximadamente 32 segundos de PCM a 16 kHz/16 bits); si se supera, cierra la conexión para descartar el audio parcial y liberar memoria.
7. **Minimización:** no se almacenan audio crudo, video, token del dispositivo ni transcripciones en las tablas IoT. El conteo de visión conserva el tipo de evento y la fecha, no las imágenes ni el identificador de seguimiento.

En HTTP/WS local no hay cifrado de transporte y el rate limit local vive en memoria por proceso; una instalación remota debe usar HTTPS/WSS, limitación compartida en el proxy y secretos en un gestor de secretos. El motor tampoco cifra los datos almacenados a nivel de aplicación: hay que proteger el disco y las copias de seguridad. La aplicación todavía requiere definir y aplicar una política de retención para mensajes de clientes, eventos y mediciones antes de operar con datos reales.

## 5. Estado del punto 3 y evidencia

El esquema comercial/RAG existente está documentado y el cambio añade el registro persistente de dispositivos, eventos y mediciones IoT. Los conteos `IN`/`OUT` ya se calculan consultando el historial en PostgreSQL en vez de depender de memoria del proceso. El esquema de mediciones queda listo para cuando el firmware reporte `TELEMETRY`; no se afirma que el prototipo ya esté enviando esas muestras.

Para la defensa, mostrar una consulta de `iot_events`, el resultado del conteo en el dashboard y —cuando se implemente el envío— una gráfica de `iot_measurements`. La validación del SQL y la migración en el contenedor aún debe ejecutarse en el entorno local antes de presentar resultados como verificados.

## 6. Archivos de implementación

- [`backend/db/init-local.sql`](../backend/db/init-local.sql): tablas existentes de comercio y RAG.
- [`backend/db/002_iot_schema.sql`](../backend/db/002_iot_schema.sql): tablas, restricciones e índices IoT.
- [`backend/db/bootstrap_runtime_role.sql`](../backend/db/bootstrap_runtime_role.sql): permisos mínimos del rol de aplicación.
- [`backend/repositories/iot_data_repository.py`](../backend/repositories/iot_data_repository.py): validación e inserción parametrizada.
- [`backend/routers/iot_router.py`](../backend/routers/iot_router.py): autenticación y endpoints IoT.
- [`backend/core/rate_limit.py`](../backend/core/rate_limit.py): límite de intentos de inicio de sesión.
- [`backend/services/iot_manager.py`](../backend/services/iot_manager.py): buffer de voz limitado para evitar crecimiento ilimitado en memoria.
- [`tools/prepare_local_secrets.py`](../tools/prepare_local_secrets.py): generación de secretos locales sin imprimir sus valores.


---

# Pregunta 4 — Diseño del Front End

> Esta sección describe la interfaz que ya está implementada en VoloBot y los cambios realizados para documentarla, organizarla y reducir riesgos al mostrar datos del backend.

## 1. Arquitectura de la interfaz

El front end es una aplicación web de una sola página construida con HTML, CSS y JavaScript nativo. FastAPI entrega la plantilla autenticada en `/iot/dashboard` y publica los recursos del panel bajo `/static`. El navegador consulta la API del mismo servidor, por lo que envía la cookie de sesión del dashboard en las solicitudes protegidas. No es una aplicación React ni una SPA compilada: es una interfaz ligera servida por el backend.

La vista se separó en tres archivos para que cada responsabilidad sea más fácil de revisar y modificar:

| Archivo | Responsabilidad |
|---|---|
| [`backend/templates/dashboard.html`](../backend/templates/dashboard.html) | Estructura semántica, navegación, secciones, formularios, tablas y modales. |
| [`backend/static/css/dashboard.css`](../backend/static/css/dashboard.css) | Tema visual, distribución, componentes y adaptación a diferentes anchos de pantalla. |
| [`backend/static/js/dashboard.js`](../backend/static/js/dashboard.js) | Navegación, llamadas a la API, actualización de métricas e interacciones del panel. |
| [`backend/services/dashboard_html.py`](../backend/services/dashboard_html.py) | Lectura y entrega de la plantilla; no inserta credenciales o tokens en el HTML. |

## 2. Navegación y funcionalidades

| Vista | Qué permite hacer | Integración principal |
|---|---|---|
| **Inicio** | Ver resumen de ventas, productos consultados, actividad de clientes, estado de tótems y eventos recientes. Las métricas se refrescan cada ocho segundos. | `GET /iot/dashboard/metrics`; el conteo de personas se consulta desde `/iot/events/people-count`. |
| **Control del bot** | Observar el tótem simulado, probar eventos visuales, conversación de voz y flujo de QR. La consola se conecta al canal WebSocket del backend. | `POST /iot/simulate/...`, `/iot/voice-turn`, `/iot/confirm-payment` y WebSocket `/ws/iot?role=monitor`. |
| **Dispositivos IoT** | Consultar dispositivos conectados y mostrar señal Wi-Fi, temperatura, memoria disponible y pantalla. | Datos consolidados entregados por las métricas del dashboard. |
| **Ventas & QR** | Buscar y filtrar órdenes, abrir su detalle, consultar el QR y cambiar su estado. | API administrativa de órdenes: listado, detalle, estado y generación de QR. |
| **Productos** | Buscar productos, consultar precios, variantes y existencias; crear, editar o eliminar productos; cargar imágenes y sincronizar el conocimiento RAG. | API administrativa de productos, configuración pública de Cloudinary y sincronización RAG. |
| **Alertas** | Ver eventos recientes y su módulo, fecha y nivel. | Alertas incluidas en la respuesta de métricas. |

Las vistas se cambian desde el menú lateral. El panel incluye estados de carga, resultados vacíos, mensajes de error y notificaciones de las operaciones. El menú ahora usa botones accesibles con teclado y señala la sección actual. Las llamadas a la API usan `fetch` desde el mismo origen; el navegador adjunta la cookie `HttpOnly` de la sesión sin exponerla al código JavaScript.

## 3. Seguridad y usabilidad aplicadas al Front End

1. **Separación de credenciales:** la plantilla ya no inserta el token del dispositivo. La sesión del administrador se mantiene en cookie firmada y las rutas de administración validan esa sesión en FastAPI.
2. **Protección de escrituras:** el backend valida el origen de las operaciones con sesión para reducir solicitudes cross-site. El front end no reemplaza esa validación del servidor.
3. **Escape de datos dinámicos:** nombres, descripciones, alertas, órdenes, clientes y variantes recibidos de la API se escapan antes de incorporarse a tablas o tarjetas HTML. Los valores usados en acciones se codifican como argumentos JavaScript; las clases CSS se restringen a estados permitidos.
4. **URLs de imágenes:** se admiten URLs HTTP/HTTPS y rutas del mismo servidor; protocolos ejecutables se sustituyen por una imagen de respaldo. Las rutas con slug se codifican antes de enviarse.
5. **Navegación accesible:** las opciones laterales son botones reales, admiten foco del teclado y exponen la sección seleccionada. La notificación global usa `role="status"` y `aria-live="polite"`.
6. **Validación visual de números:** el front end convierte métricas a números finitos y evita interpolar cadenas arbitrarias en la geometría del gráfico. La validación definitiva de precios, estados y permisos permanece en el backend y la base de datos.

La protección de autorización reside en FastAPI, no en ocultar elementos de la interfaz. En la red local el transporte aún puede usar HTTP/WS; una publicación remota requiere HTTPS/WSS. La integración de Cloudinary usa una configuración de carga sin firma para el navegador, por lo que el preset debe tener permisos limitados a carga y tipos de archivo autorizados.

## 4. Evidencia y estado del punto 4

El panel existente ya integra las pantallas principales con FastAPI, PostgreSQL, el flujo IoT y las operaciones de catálogo y órdenes. El trabajo de este punto separó la vista en plantilla, hoja de estilos y archivo JavaScript, mejoró la navegación por teclado y añadió controles para mostrar contenido dinámico sin interpretarlo como HTML ejecutable.

Para la defensa, conviene capturar: (1) Inicio con métricas, (2) catálogo con productos y variantes, (3) detalle de una orden/QR y (4) estado de un dispositivo. La comprobación realizada en el código fue estática: `node --check` para el JavaScript y `py_compile` para el servicio que carga la plantilla. Falta ejecutar el stack local y tomar capturas de la interfaz funcionando; no se presenta esa ejecución como verificada en este informe.

## 5. Archivos y endpoints relacionados

- [`backend/routers/iot_router.py`](../backend/routers/iot_router.py): entrega el dashboard, métricas, simulador, imágenes y endpoints IoT.
- [`backend/routers/admin_router.py`](../backend/routers/admin_router.py): API administrativa de catálogo, pedidos y sincronización RAG.
- [`backend/services/dashboard_service.py`](../backend/services/dashboard_service.py): agrega datos para la pantalla de inicio.
- [`backend/services/dashboard_html.py`](../backend/services/dashboard_html.py): carga la plantilla HTML y conserva la pantalla de inicio de sesión.
