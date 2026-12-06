# Informe técnico VoloBot — Evaluación (preguntas 1 a 8)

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
| Dashboard Angular en navegador | Presenta el panel IoT y observa eventos/dispositivos conectados. | HTTP para cargar el panel y WebSocket de monitor hacia FastAPI. |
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
    WEB["Dashboard Angular en navegador"] <-->|"HTTP + WebSocket monitor"| API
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

## 1. Arquitectura Angular

El panel se migró a una SPA de Angular con TypeScript, componentes independientes y rutas protegidas. FastAPI sigue siendo el backend y entrega el `index.html` compilado en `/iot/login` y en las rutas `/iot/dashboard/...`; los archivos con hash se sirven desde `/static/dashboard/`. La aplicación se construye en una etapa Node del Dockerfile y se copia a la imagen Python final. Así el navegador y la API comparten origen y la sesión no necesita exponerse al código Angular.

| Archivo | Responsabilidad |
|---|---|
| [`frontend/src/app/app.routes.ts`](../frontend/src/app/app.routes.ts) | Rutas de login, resumen, simulador, dispositivos, ventas, productos y alertas. |
| [`frontend/src/app/layout/dashboard-layout.component.ts`](../frontend/src/app/layout/dashboard-layout.component.ts) | Navegación, cabecera, cierre de sesión, actualización periódica y conexión de monitor WebSocket. |
| [`frontend/src/app/core/api.service.ts`](../frontend/src/app/core/api.service.ts) | Acceso same-origin a FastAPI con credenciales de sesión. |
| [`frontend/src/app/core/dashboard-store.service.ts`](../frontend/src/app/core/dashboard-store.service.ts) | Métricas, conteo de personas y actualización cada ocho segundos. |
| [`frontend/src/app/core/realtime.service.ts`](../frontend/src/app/core/realtime.service.ts) | Reconexión WebSocket, eventos visuales del tótem, audio PCM y consola en vivo. |
| [`frontend/src/styles.css`](../frontend/src/styles.css) | Tema, estilos globales y adaptación de las vistas a móvil y escritorio. |
| [`backend/services/dashboard_html.py`](../backend/services/dashboard_html.py) | Lectura del `index.html` Angular compilado que se empaqueta en el contenedor. |

La configuración Angular aplica TypeScript estricto, compilación de producción y comprobaciones de tamaño de los bundles. El backend entrega el mismo shell para las rutas internas para que la navegación del navegador pueda recargar una vista sin perderla.

## 2. Navegación y funcionalidades

| Vista | Qué permite hacer | Integración principal |
|---|---|---|
| **Inicio** | Ver ventas, conversión, tótems, entradas/salidas, embudo, ingresos semanales, productos y actividad reciente. | `GET /iot/dashboard/metrics` y `/iot/events/people-count`; refresco cada ocho segundos. |
| **Control del bot** | Enviar consultas, dictar por micrófono, escuchar PCM, probar estados, proyectar productos y QR, y administrar el proveedor BYOK. | `/iot/simulate/...`, `/iot/voice-turn`, `/iot/confirm-payment`, `/iot/llm-config` y `/ws/iot?role=monitor`. |
| **Dispositivos IoT** | Consultar ESP32 y monitores conectados, señal Wi-Fi, temperatura, memoria y periféricos; ejecutar prueba de pantalla o audio. | `/iot/dashboard/metrics`, `/iot/status` y eventos simulados. |
| **Ventas y QR** | Filtrar órdenes, consultar cliente y productos, cambiar estado, ver el QR y proyectar el QR real en los dispositivos conectados. | API de órdenes y `POST /iot/project/order-qr`. |
| **Productos** | Buscar, crear, editar y eliminar productos; mantener variantes, stock e imágenes; ver una previsualización 240×240, probar el producto en el tótem y forzar sincronización RAG. | API administrativa de productos, Cloudinary y sincronización RAG. |
| **Alertas** | Consultar eventos operativos recientes, nivel, tiempo y módulo. | Alertas reales incluidas en las métricas. |

Angular muestra los datos con interpolación y plantillas tipadas; no construye tablas con HTML recibido del servidor. Incluye estados de carga y vacío, notificaciones, búsqueda, formularios con variantes y modales de órdenes/QR. El diseño se adapta a pantallas pequeñas y mantiene controles accesibles por teclado.

## 3. Capas de seguridad del Front End

1. **Autenticación de servidor:** la sesión firmada se almacena en cookie `HttpOnly`, `SameSite=Strict` y `Secure` cuando se usa HTTPS. La API valida la sesión en cada endpoint protegido; Angular agrega una guarda de navegación como segunda protección de experiencia, no como autorización.
2. **CSRF y origen:** Angular `HttpClient` lee `XSRF-TOKEN` y envía `X-XSRF-TOKEN` en escrituras. FastAPI comprueba la firma del token ligado a la sesión, la cookie, el encabezado y el `Origin` exacto. El login usa un token anónimo que se rota al crear la sesión. El logout cambió a `POST` protegido.
3. **Política de contenido:** la SPA usa CSP sin `unsafe-inline` ni `unsafe-eval`, limita scripts y estilos al mismo origen, restringe las conexiones al backend/WebSocket y a la carga de Cloudinary, y desactiva objetos y formularios externos. Se añaden `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy` y políticas de aislamiento del origen.
4. **WebSocket:** el monitor del navegador necesita la cookie de sesión y un `Origin` con esquema y host coincidentes. El nodo ESP32 mantiene su autenticación separada mediante el token del dispositivo.
5. **CORS:** se quitó la política `*`; el panel trabaja en el mismo origen. Cloudinary recibe la imagen sin cookies ni credenciales del dashboard.
6. **Manejo de datos:** Angular escapa los textos interpolados y sanitiza las vinculaciones de URL. La interfaz valida datos de formulario y aplica una comprobación inicial de tipo y tamaño de imagen; la configuración del preset de Cloudinary también debe limitar formatos y tamaño porque una validación del navegador se puede omitir. Las reglas de negocio y permisos se vuelven a validar en FastAPI y PostgreSQL.

El despliegue local continúa usando HTTP/WS para facilitar la conexión del dispositivo en la LAN; una publicación pública debe usar HTTPS/WSS. La directiva CSP permite HTTPS para imágenes del catálogo porque el proyecto admite direcciones de imagen guardadas en productos; no habilita esas direcciones como scripts ni como destinos de conexión.

## 4. Evidencia y estado del punto 4

El código Angular, la integración same-origin, la etapa Docker de compilación, la entrega de rutas SPA y las capas de sesión/CSRF/CSP quedaron implementadas. La compilación final todavía no se pudo ejecutar en este entorno porque el registro npm no respondió y Docker no tiene un motor accesible aquí; por tanto, el resultado del build y las capturas con el stack levantado quedan pendientes de validación en la máquina local.

Para la defensa, captura: (1) resumen del negocio, (2) simulador con un evento en vivo, (3) ventas con detalle/QR, (4) catálogo con variantes y estado RAG, y (5) dispositivos conectados. Para completar esa evidencia, reconstruye el contenedor con `./start-local.sh` cuando npm y Docker estén disponibles y revisa `http://localhost:8001/iot/login`.

## 5. Archivos y endpoints relacionados

- [`frontend/`](../frontend/): aplicación Angular, rutas, componentes, servicios, configuración de compilación y estilos.
- [`backend/Dockerfile`](../backend/Dockerfile): construcción Angular y empaquetado de sus assets en el runtime FastAPI.
- [`backend/routers/iot_router.py`](../backend/routers/iot_router.py): autenticación, CSRF, SPA, métricas, simulador, imágenes y endpoints IoT.
- [`backend/routers/admin_router.py`](../backend/routers/admin_router.py): API administrativa de catálogo, pedidos y sincronización RAG.
- [`backend/services/dashboard_service.py`](../backend/services/dashboard_service.py): agrega datos reales para el resumen.
- [`backend/services/dashboard_html.py`](../backend/services/dashboard_html.py): carga el shell Angular compilado.

---

# Pregunta 5 — Desarrollo del firmware en MicroPython

## 1. Objetivo del firmware

El firmware ejecutado en el ESP32 implementa el nodo físico de VoloBot. Su función es capturar una consulta hablada cuando el usuario mantiene presionado el pulsador, transmitir el audio al backend y presentar en la pantalla los estados y la respuesta recibida. Para este proyecto, la lectura del sensor corresponde a la captura de voz mediante el micrófono; el nodo no mide temperatura, humedad ni otras variables ambientales.

El firmware está escrito en **MicroPython** y se organiza en módulos pequeños para separar la configuración, la lectura de audio, la comunicación de red y el control de la pantalla. La configuración activa selecciona el micrófono digital **INMP441** y el modo **Push-to-Talk**. También existe un adaptador para el micrófono analógico MAX4466, pero es una opción alternativa y no la utilizada por la configuración actual.

## 2. Correspondencia con los criterios de evaluación

| Criterio de la rúbrica | Implementación en VoloBot | Evidencia que se incorporará |
|---|---|---|
| **Lectura de sensores (30%)** | El INMP441 captura voz mediante I2S. El adaptador convierte las muestras de 32 bits recibidas del micrófono a audio PCM mono de 16 bits. | Explicación del INMP441 y sus señales I2S; registro del nivel del micrófono y demostración hablando frente al nodo. |
| **Envío de datos (30%)** | El ESP32 envía bloques binarios PCM y mensajes JSON de control al WebSocket `/ws/iot` del backend FastAPI. | Registro serial de conexión Wi-Fi/WebSocket y evidencia de una consulta que llega al backend y produce respuesta. |
| **Adaptación al proyecto (20%)** | La captura de voz activa el flujo conversacional del tótem. El backend procesa la consulta y devuelve estados, texto o imágenes que se muestran en la ST7789. | Demostración completa de Push-to-Talk y fotografías o video de la pantalla durante la interacción. |
| **Documentación (20%)** | El código separa configuración, micrófonos, WebSocket, lógica principal y pantalla; los módulos incluyen comentarios y descripciones de sus interfaces. | Tabla de archivos, flujo explicado en esta sección y evidencia del código y del montaje físico. |

## 3. Lectura y preparación del audio

El adaptador activo es `I2sMicrophone`, seleccionado por `MIC_TYPE = "i2s"` en `firmware/config.py`. El INMP441 entrega audio digital por I2S; el firmware configura el bus como entrada, mono y a **16 000 muestras por segundo**. Lee muestras de 32 bits, aplica el desplazamiento definido por `MIC_I2S_SHIFT`, limita los valores al rango de 16 bits con signo y entrega bytes PCM al ciclo principal.

| Parámetro | Valor del modo activo | Función |
|---|---:|---|
| Sensor de voz | INMP441 | Convierte la voz en muestras digitales. |
| Interfaz | I2S, mono | Transporta reloj, selección de palabra y datos hacia el ESP32. |
| Frecuencia de muestreo | 16 kHz | Proporciona 16 000 muestras por segundo. |
| Formato enviado | PCM, 16 bits con signo, mono | Formato binario que procesa el backend para transcribir la voz. |
| Tamaño de bloque | 512 muestras / 1 024 bytes | Cada bloque representa aproximadamente 32 ms de audio. |
| Micrófono alternativo | MAX4466 por ADC, 8 kHz | Adaptador opcional; no está seleccionado en la configuración activa. El backend remuestrea el flujo alternativo. |

Al comenzar una consulta, el firmware vacía las muestras antiguas del búfer I2S para no incluir audio anterior. Mientras se mantiene pulsado el botón, captura y envía bloques. Al confirmar que se soltó el botón, envía el último bloque y finaliza el turno.

## 4. Secuencia de ejecución

1. El ESP32 inicializa la pantalla ST7789 y muestra el estado de espera.
2. Se conecta a una red Wi-Fi configurada en `firmware/config.py`.
3. Abre el WebSocket `/ws/iot` con el rol `device`, el identificador del nodo y la frecuencia de audio. Envía el token IoT en la cabecera `X-Device-Token`.
4. Al presionar el botón de GPIO13, muestra el estado de escucha, descarta audio anterior y envía el mensaje JSON `START_SPEECH`.
5. Mientras el botón permanece presionado, lee bloques del micrófono y los manda como frames binarios PCM.
6. Al soltar el botón, envía el último bloque y `END_SPEECH`. El backend procesa la consulta y responde con mensajes JSON de estado o texto; las imágenes se reciben en bloques binarios.
7. El firmware actualiza la pantalla según los mensajes `STATE`, `DISPLAY` e `IMAGE_BEGIN` y vuelve a esperar otra consulta.

```mermaid
sequenceDiagram
    participant U as Usuario
    participant E as ESP32 MicroPython
    participant F as FastAPI
    participant T as Pantalla ST7789
    U->>E: Mantiene pulsado GPIO13 y habla
    E->>T: Muestra LISTENING
    E->>F: START_SPEECH por WebSocket
    E->>F: Bloques binarios PCM del INMP441
    U->>E: Suelta el pulsador
    E->>F: Último bloque y END_SPEECH
    F->>E: STATE y DISPLAY (o imagen)
    E->>T: Muestra estado y respuesta
```

## 5. Organización del código

| Archivo | Responsabilidad dentro del firmware |
|---|---|
| [`firmware/main.py`](../firmware/main.py) | Inicializa periféricos y red; aplica Push-to-Talk; coordina captura, envío, reconexión y mensajes recibidos. |
| [`firmware/config.py`](../firmware/config.py) | Define red, host y ruta WebSocket, identificador, pines, micrófono seleccionado, frecuencia y modo de interacción. |
| [`firmware/mic_base.py`](../firmware/mic_base.py) | Declara la interfaz común que deben implementar los adaptadores de micrófono. |
| [`firmware/mic.py`](../firmware/mic.py) | Crea el adaptador seleccionado (`i2s` o `adc`) sin acoplar `main.py` al modelo de micrófono. |
| [`firmware/mic_i2s.py`](../firmware/mic_i2s.py) | Configura I2S y convierte las muestras del INMP441 en bloques PCM. |
| [`firmware/mic_adc.py`](../firmware/mic_adc.py) | Implementa la lectura analógica alternativa del MAX4466. |
| [`firmware/ws_client.py`](../firmware/ws_client.py) | Implementa el cliente WebSocket para MicroPython, incluyendo handshake, frames y envío/recepción. |
| [`firmware/display.py`](../firmware/display.py) | Controla la pantalla ST7789 y dibuja estados, texto e imágenes. |
| [`docs/PINOUT.md`](PINOUT.md) | Documenta el cableado y los pines del nodo. |

## 6. Comunicación y controles de seguridad

- **Autenticación del nodo:** el firmware carga `DEVICE_TOKEN` desde `device_secrets.py`, no desde una URL. El backend valida la cabecera `X-Device-Token` antes de aceptar el WebSocket del dispositivo.
- **Privacidad de la captura:** el modo activo es Push-to-Talk. El firmware transmite audio cuando el usuario mantiene presionado el pulsador; al soltarlo termina la captura. La duración de una consulta está limitada a 25 segundos.
- **Transporte:** el cliente habilita TLS cuando se configura el puerto 443. La configuración local del proyecto utiliza `WS_PORT = 8001`, por lo que usa WebSocket sin cifrado dentro de la red local de pruebas. Para acceso fuera de esa LAN se requiere HTTPS/WSS mediante un proxy TLS.
- **Resiliencia:** intenta conectar el WebSocket al iniciar, envía pings mientras opera y vuelve a conectar si se pierde el canal. Si la conexión cae durante una grabación, descarta ese audio parcial en lugar de continuar como si el envío hubiera sido completo.
- **Control de entrada:** el botón usa pull-up interno y una espera inicial contra rebote; la liberación se confirma con lecturas consecutivas para evitar terminar la consulta por una transición breve.
- **Gestión de memoria:** el firmware libera memoria antes de operaciones de red y durante la recepción de imágenes; los bloques de audio se envían incrementalmente en lugar de acumular una grabación completa en RAM.

El token y las contraseñas Wi-Fi son configuración privada del dispositivo. No deben aparecer en capturas del informe ni compartirse al mostrar el código. Las medidas de seguridad del firmware complementan la autenticación, límites y controles de sesión implementados en FastAPI.

## 7. Demostración y evidencia pendiente

Para demostrar el punto 5 en el nodo físico:

1. Encender el ESP32 y mostrar en el monitor serial que se asoció al Wi-Fi y conectó al WebSocket.
2. Mantener presionado el pulsador, hablar una consulta breve y soltarlo.
3. Mostrar en el registro los eventos de inicio y fin de voz y la recepción de la respuesta.
4. Mostrar la respuesta en la pantalla ST7789.
5. Adjuntar una fotografía del montaje y una captura del registro serial; un video corto puede mostrar el recorrido completo.

**Estado actual:** el firmware descrito existe en el repositorio y sus parámetros se documentan según la configuración activa. La evidencia de lectura y envío en el ESP32 físico debe añadirse después de realizar la demostración; no se afirma aquí una prueba de hardware que todavía no se haya registrado.

## 8. Referencias del punto 5

- [`firmware/main.py`](../firmware/main.py): ciclo Push-to-Talk, conexión y recepción de respuestas.
- [`firmware/config.py`](../firmware/config.py): micrófono activo, parámetros de captura, pines y WebSocket.
- [`firmware/mic_i2s.py`](../firmware/mic_i2s.py): captura de audio del INMP441.
- [`firmware/mic_adc.py`](../firmware/mic_adc.py): alternativa MAX4466.
- [`firmware/ws_client.py`](../firmware/ws_client.py): transporte WebSocket para MicroPython.
- [`firmware/display.py`](../firmware/display.py): pantalla ST7789.
- [`backend/routers/iot_router.py`](../backend/routers/iot_router.py): autenticación del dispositivo y protocolo del WebSocket.

---

# Pregunta 6 — Dashboard de VoloBot

## 1. Objetivo y arquitectura

El dashboard de VoloBot presenta en una sola interfaz el rendimiento comercial, la actividad de clientes y el estado de los dispositivos IoT. La interfaz visual está implementada en **Angular con TypeScript**; el backend **FastAPI, escrito en Python**, consulta y consolida los datos para la aplicación. El navegador utiliza las API del mismo servidor y recibe actualizaciones en vivo por WebSocket.

```mermaid
flowchart TD
    UI["Dashboard Angular"] -->|"HTTP: métricas cada 8 s"| API["FastAPI: API y agregación"]
    UI <-->|"WebSocket: eventos en vivo"| API
    API --> DB["PostgreSQL: ventas, leads, mensajes y eventos"]
    API --> IOT["Gestor IoT: conexiones y telemetría activa"]
```

El dashboard se protege con la sesión autenticada del panel. FastAPI comprueba la sesión en las rutas de métricas; el WebSocket del monitor requiere una sesión válida y un origen coincidente. Angular maneja la presentación y no sustituye la autorización del servidor.

## 2. Respuesta a los criterios de evaluación

| Criterio de la rúbrica | Cómo lo cubre VoloBot | Evidencia para la exposición |
|---|---|---|
| **Funcionalidad (30%)** | El panel carga los indicadores desde FastAPI, consulta el conteo de personas y mantiene una conexión WebSocket para observar eventos del tótem. Las métricas se vuelven a consultar cada ocho segundos. | Mostrar el panel autenticado, los datos cargados, el estado del tótem y un evento recibido en la consola en vivo. |
| **Visualización (30%)** | Presenta tarjetas KPI, gráfico SVG de ingresos de siete días, embudo de conversión, flujo de personas, lista de productos destacados, alertas y órdenes recientes. | Capturar la vista completa del resumen y explicar al menos el gráfico de ingresos y el embudo. |
| **Relevancia (20%)** | Muestra indicadores relacionados con ventas, conversión, interacción con el bot, ocupación y disponibilidad de los tótems. | Explicar qué decisión ayuda a tomar cada indicador: revisar ventas, detectar caída de conversión o comprobar si un nodo está conectado. |
| **Código modular y documentado (20%)** | Angular separa páginas, componentes y servicios; FastAPI concentra la agregación de métricas en `DashboardService`. Los modelos tipados describen la respuesta que consume la interfaz. | Recorrer brevemente la vista, el servicio que consulta datos y el endpoint que devuelve las métricas. |

## 3. Indicadores y visualizaciones

| Indicador o vista | Dato que representa | Fuente y utilidad |
|---|---|---|
| **Ventas completadas** | Cantidad de órdenes pagadas. | `orders` en `ecommerce_db`; permite observar compras concluidas. |
| **Ingresos cobrados** | Suma del total de órdenes pagadas. | `orders` en PostgreSQL; resume el ingreso registrado por la aplicación. |
| **Mensajes por venta** | Mensajes registrados en relación con órdenes pagadas. | `whatsapp_messages` y `orders`; aproxima la interacción comercial necesaria para concretar una venta. |
| **Conversión de compra** | Órdenes pagadas respecto a los leads registrados, en porcentaje. | Tablas de leads y órdenes; ayuda a observar qué parte de los contactos termina comprando. |
| **Tótems operativos** | Conexiones de dispositivos físicos activas en el gestor IoT. | Estado de las conexiones WebSocket; permite advertir si el nodo está conectado. |
| **Entradas, salidas y ocupación estimada** | Conteo de personas que entraron, salieron y diferencia entre ambos conteos. | Eventos de conteo registrados por el flujo de visión IoT; facilita observar el flujo del local. |
| **Ingresos de los últimos siete días** | Serie diaria de ventas cobradas representada como gráfico de línea SVG. | Órdenes pagadas en PostgreSQL; permite comparar visualmente los días del período. |
| **Embudo de conversión** | Leads/conversaciones, mensajes, órdenes y ventas pagadas. | Agregación de leads, mensajes y órdenes; muestra las etapas del proceso comercial. |
| **Productos destacados** | Productos ordenados por unidades vendidas y órdenes asociadas. | Catálogo y `order_items`; ayuda a identificar productos con actividad comercial. |
| **Órdenes recientes y alertas** | Últimas compras y avisos como pagos pendientes o ausencia de dispositivos conectados. | Órdenes de PostgreSQL y estado operativo del backend/gestor IoT. |

La configuración local establece `DEMO_ENRICHED_METRICS=false`, por lo que los KPI principales no se incrementan con los totales de demostración enriquecida. La aplicación necesita registros en la base de datos para que las cifras representen actividad del sistema. Si aún no existen productos, el servicio devuelve una tarjeta de catálogo general; el informe y la exposición deben identificarla como estado vacío y no como una venta real. La telemetría de conexión del dispositivo se mantiene en memoria mientras el proceso está activo; no debe confundirse con los registros comerciales almacenados en PostgreSQL.

## 4. Actualización de datos y comportamiento en vivo

Al abrir el resumen, `DashboardStore` ejecuta de inmediato dos consultas protegidas: `GET /iot/dashboard/metrics` y `GET /iot/events/people-count`. Después repite la consulta cada **ocho segundos**. La conexión WebSocket separada del dashboard permite observar eventos y cambios del tótem sin esperar al siguiente sondeo de métricas.

```mermaid
sequenceDiagram
    participant B as Dashboard Angular
    participant F as FastAPI
    participant P as PostgreSQL
    participant W as WebSocket IoT
    B->>F: GET /iot/dashboard/metrics
    F->>P: Consultar ventas, leads, mensajes y catálogo
    P-->>F: Filas agregadas
    F-->>B: KPI, serie semanal, embudo y alertas
    B->>F: GET /iot/events/people-count
    F-->>B: Entradas, salidas y ocupación
    W-->>B: Evento en vivo del tótem
    Note over B,F: El sondeo de métricas se repite cada 8 segundos
```

Las cifras agregadas de negocio provienen de PostgreSQL cuando el pool de base de datos está disponible. El estado de conexiones y parte de la telemetría IoT se obtiene del gestor de conexiones en memoria. Por ello, el panel combina datos persistidos y estado operativo actual, según la métrica mostrada.

## 5. Organización del código

| Archivo | Responsabilidad |
|---|---|
| [`frontend/src/app/pages/overview.component.html`](../frontend/src/app/pages/overview.component.html) | Estructura visual del resumen: KPI, gráfico, embudo, productos, alertas y órdenes. |
| [`frontend/src/app/pages/overview.component.ts`](../frontend/src/app/pages/overview.component.ts) | Lógica de presentación y generación de puntos del gráfico SVG. |
| [`frontend/src/app/core/dashboard-store.service.ts`](../frontend/src/app/core/dashboard-store.service.ts) | Consulta de métricas y conteo de personas; refresco cada ocho segundos y estado compartido con las páginas. |
| [`frontend/src/app/core/realtime.service.ts`](../frontend/src/app/core/realtime.service.ts) | Conexión WebSocket del monitor, recepción de eventos y estado de conexión. |
| [`frontend/src/app/core/models.ts`](../frontend/src/app/core/models.ts) | Modelos TypeScript para KPI, métricas, productos, alertas y órdenes. |
| [`frontend/src/app/layout/dashboard-layout.component.ts`](../frontend/src/app/layout/dashboard-layout.component.ts) | Inicia y detiene el sondeo de métricas y la conexión WebSocket al entrar y salir del panel. |
| [`backend/routers/iot_router.py`](../backend/routers/iot_router.py) | Endpoint de métricas y endpoint del conteo de personas, protegidos por sesión del dashboard. |
| [`backend/services/dashboard_service.py`](../backend/services/dashboard_service.py) | Consultas y agregación de KPI, embudo, ventas por día, productos, telemetría y alertas. |
| [`backend/services/iot_manager.py`](../backend/services/iot_manager.py) | Estado de conexiones activas y telemetría temporal de los dispositivos IoT. |

La plantilla Angular usa interpolación de valores y SVG para la línea de ingresos; no requiere una biblioteca de gráficos externa para esa visualización. Los servicios y modelos separan las consultas HTTP, el estado compartido, la comunicación WebSocket y la presentación de la vista.

## 6. Demostración y evidencia pendiente

Para presentar el punto 6:

1. Iniciar sesión y abrir el resumen del dashboard.
2. Mostrar los KPI y explicar ventas, ingresos, conversión y estado de los tótems.
3. Explicar el gráfico de siete días y el embudo comercial.
4. Mostrar entradas/salidas y un evento en vivo del WebSocket, si hay un dispositivo o simulador conectado.
5. Adjuntar capturas del resumen y de la vista de dispositivos o consola en vivo.

**Estado:** el código de la interfaz, la consulta periódica, las métricas agregadas y la conexión WebSocket están implementados. La validación visual con el stack levantado y las capturas de evidencia quedan pendientes; el último intento de reconstrucción Docker se detuvo durante la escritura de una capa de imagen, así que este informe no afirma que la ejecución posterior a la migración Angular haya sido comprobada.

## 7. Referencias del punto 6

- [`frontend/src/app/pages/overview.component.html`](../frontend/src/app/pages/overview.component.html): tarjetas, gráfico SVG, embudo y secciones del resumen.
- [`frontend/src/app/core/dashboard-store.service.ts`](../frontend/src/app/core/dashboard-store.service.ts): sondeo de datos cada ocho segundos.
- [`frontend/src/app/core/realtime.service.ts`](../frontend/src/app/core/realtime.service.ts): WebSocket del monitor y eventos IoT.
- [`backend/routers/iot_router.py`](../backend/routers/iot_router.py): rutas de métricas y conteo de personas.
- [`backend/services/dashboard_service.py`](../backend/services/dashboard_service.py): métricas de negocio y composición de la respuesta.
- [`backend/services/iot_manager.py`](../backend/services/iot_manager.py): conexiones y telemetría IoT activa.

---

# Pregunta 7 — Maquetado del proyecto

## 1. Propósito de la maqueta

La maqueta de VoloBot representa cómo interactúan las personas con el tótem físico y cómo el personal administra el sistema desde el panel web. En el estado actual, la interfaz administrativa ya está implementada como una aplicación Angular; por ello, el maquetado puede explicarse y evidenciarse con sus pantallas reales. El circuito físico se documenta aparte en la Pregunta 1.

El diseño usa un tema oscuro con acentos verdes, navegación lateral, tarjetas de indicadores, gráficos, tablas, formularios y estados de conexión. Se distinguen dos usos: el cliente realiza consultas por voz en el tótem; el administrador accede al panel autenticado para revisar métricas y gestionar la operación.

## 2. Mapa de navegación y usuarios

```mermaid
flowchart TD
    LOGIN["Inicio de sesión del administrador"] --> HOME["Resumen del dashboard"]
    HOME --> BOT["Control del bot y simulador"]
    HOME --> DEVICES["Dispositivos IoT"]
    HOME --> SALES["Ventas y códigos QR"]
    HOME --> PRODUCTS["Catálogo de productos"]
    HOME --> ALERTS["Alertas operativas"]
    CUSTOMER["Cliente frente al tótem"] --> VOICE["Botón, micrófono y consulta"]
    VOICE --> SCREEN["Respuesta en pantalla ST7789"]
```

| Usuario | Interacción prevista | Resultado |
|---|---|---|
| **Administrador** | Inicia sesión y navega por el panel. | Consulta rendimiento, dispositivos, órdenes, catálogo y alertas. |
| **Cliente del tótem** | Mantiene presionado el botón, habla y lo suelta. | VoloBot procesa la consulta y presenta texto, estado o producto en la pantalla. |
| **Operador de cámara, opcional** | Inicia `vision_ai` localmente con una cámara autorizada. | El sistema cuenta cruces y envía eventos de entrada/salida al backend. |

## 3. Maqueta de pantallas implementadas

| Pantalla | Composición de la maqueta | Acción principal | Implementación actual |
|---|---|---|---|
| **Inicio de sesión** | Tarjeta centrada con identidad DarkoSync, campos de usuario/contraseña y aviso de cookie de sesión. | Acceder al panel. | `frontend/src/app/pages/login.component.html`. |
| **Resumen** | Menú lateral y área principal con tarjetas KPI, gráfico de ingresos, embudo, conteo de personas, productos, alertas y órdenes recientes. | Interpretar la actividad comercial y operativa. | `frontend/src/app/pages/overview.component.html`. |
| **Control del bot** | Estado del WebSocket, simulador de pantalla del tótem, formulario de consulta, dictado por micrófono, controles de eventos y consola. | Probar conversaciones y observar eventos del tótem. | `frontend/src/app/pages/simulator.component.html`. |
| **Dispositivos IoT** | Tarjetas/listado de nodos, conectividad, telemetría disponible y controles de prueba. | Comprobar el estado del ESP32 y enviar eventos de prueba. | `frontend/src/app/pages/devices.component.html`. |
| **Ventas y QR** | Indicadores de órdenes e ingresos, búsqueda, tabla de ventas, detalle y acciones de estado/proyección de QR. | Revisar una orden y operar su flujo de pago. | `frontend/src/app/pages/sales.component.html`. |
| **Productos** | Indicadores del catálogo y RAG, búsqueda, tabla de productos, formulario de edición, variantes e imagen. | Administrar productos y proyectarlos en el tótem. | `frontend/src/app/pages/products.component.html`. |
| **Alertas** | Lista de avisos operativos con nivel, hora y módulo. | Identificar situaciones que requieren revisión. | `frontend/src/app/pages/alerts.component.html`. |
| **Tótem físico** | ESP32, botón Push-to-Talk, micrófono INMP441 y pantalla ST7789. | Consultar por voz y ver la respuesta. | Firmware en `firmware/` y conexiones en `docs/PINOUT.md`. |

## 4. Flujo de uso representado

1. El administrador entra por la pantalla de login y abre el resumen.
2. Desde el menú lateral cambia entre resumen, simulador, dispositivos, ventas, productos y alertas.
3. Para una consulta física, el cliente presiona el botón del ESP32 y habla; el sistema muestra los estados de escucha y procesamiento.
4. El backend devuelve texto o contenido visual; la respuesta aparece en la pantalla del tótem y los eventos disponibles se reflejan en el panel.
5. Si hay una compra, el personal puede revisar la orden y el QR desde la vista de ventas.

## 5. Adaptación, accesibilidad y seguridad del diseño

- La navegación se mantiene visible en escritorio y se adapta a una navegación compacta en pantallas pequeñas.
- Las vistas presentan estados de carga, vacío, error y conexión; los formularios incluyen etiquetas, validación inicial y mensajes de resultado.
- El contenido dinámico se muestra mediante plantillas Angular; la autorización se comprueba en FastAPI, no solo ocultando controles del menú.
- La sesión del administrador se conserva en cookie protegida; el panel incluye CSRF y cabeceras CSP descritas en la Pregunta 4.
- El simulador del navegador activa el dictado por micrófono solo cuando el usuario elige esa acción.

## 6. Evidencia que se adjuntará

Para completar la presentación visual, incorporar capturas del proyecto en funcionamiento:

1. Login y resumen general.
2. Control del bot mostrando el estado del WebSocket y un evento.
3. Vista de dispositivos con un nodo conectado, cuando se realice esa prueba.
4. Catálogo con productos y variantes.
5. Ventas con el detalle de una orden y su QR.
6. Fotografía del tótem físico y diagrama Fritzing de la Pregunta 1.

**Estado:** el maquetado de las pantallas está reflejado en componentes Angular existentes y en el layout físico del tótem. La selección de capturas finales y la validación visual del dashboard con el stack levantado siguen pendientes; el informe no presenta una ejecución reciente como evidencia verificada.

## 7. Archivos de referencia

- [`frontend/src/app/app.routes.ts`](../frontend/src/app/app.routes.ts): mapa de rutas del login y las pantallas del panel.
- [`frontend/src/app/layout/dashboard-layout.component.html`](../frontend/src/app/layout/dashboard-layout.component.html): navegación y estructura general del dashboard.
- [`frontend/src/styles.css`](../frontend/src/styles.css): tema visual y estilos adaptables.
- [`docs/PINOUT.md`](PINOUT.md): distribución física de pines del tótem.
- [`docs/ARQUITECTURA.md`](ARQUITECTURA.md): componentes y comunicación general de VoloBot.

---

# Pregunta 8 — Política de privacidad web

> **Borrador para el informe y futura página del panel.** Describe el tratamiento observado en el código actual y señala las decisiones que aún deben implementarse antes de publicar esta política como compromiso operativo.

## 1. Responsable y alcance

VoloBot/DarkoSync es un sistema académico de asistencia comercial con un tótem IoT y un panel web administrativo. El responsable del tratamiento debe identificarse con el nombre legal o institucional del equipo que opere la instalación. **El proyecto todavía no define un responsable legal ni un correo de contacto público**; esos datos deben completarse antes de publicar la política en el sitio.

Esta política cubriría el panel administrativo, las consultas por voz del tótem, el catálogo y las órdenes, el conteo opcional de personas y las integraciones externas activadas por la instalación. No se debe presentar como publicada: actualmente no se encontró una ruta o enlace de política en el login Angular.

## 2. Datos que trata el proyecto y para qué

| Categoría | Datos que aparecen en la implementación | Finalidad |
|---|---|---|
| **Cuenta del panel** | Usuario de administración y cookie de sesión firmada; cookie CSRF del navegador. | Autenticar al personal y proteger las operaciones del dashboard. |
| **Voz del tótem** | Audio PCM durante la consulta; texto transcrito; respuesta del asistente; identificador del dispositivo y tamaño/duración del audio del turno. | Atender la consulta, consultar productos y devolver una respuesta al tótem. |
| **Conversaciones por WhatsApp, si se habilitan** | Número de WhatsApp, nombre cuando se recibe, contenido del mensaje, respuesta del asistente y conteo de interacciones. | Responder consultas y conservar el contexto operativo de atención. |
| **Compras y pagos** | Productos, cantidades, total, estado, método, vínculo con un lead, datos de invitado cuando existan y referencias/metadatos del QR o pago. | Crear y gestionar órdenes, mostrar el QR y actualizar el estado del pago. El esquema no incluye campos para almacenar número de tarjeta o contraseña bancaria. |
| **Eventos IoT y aforo** | Identificador del nodo, conexión/desconexión, inicio/fin de voz, cantidad/tipo de evento y fecha; entradas y salidas detectadas por la cámara opcional. | Operar dispositivos, calcular conteos y mostrar actividad en el dashboard. |
| **Telemetría técnica opcional** | Señal Wi-Fi, memoria libre, pico de audio y temperatura, si un dispositivo envía esos campos. | Diagnosticar el estado del nodo. El esquema acepta estos valores, pero el firmware actual no envía un mensaje `TELEMETRY` de forma periódica. |
| **Imagen de productos** | Archivo de imagen que el administrador carga para el catálogo. | Mostrar y optimizar imágenes de productos. La carga se realiza a Cloudinary si la integración está configurada. |
| **Datos de navegación del navegador** | Solicitudes HTTP, dirección IP y datos técnicos que puedan registrar el servidor o el proxy. | Entregar el panel, prevenir abusos y diagnosticar errores. La retención de logs depende de la configuración del entorno. |

## 3. Micrófono, audio y cámara

El tótem opera por defecto en modo Push-to-Talk. El firmware empieza a capturar mientras se mantiene presionado el botón y termina el turno al soltarlo, con un máximo de 25 segundos. El backend acumula temporalmente el audio en memoria, con un límite de 1 MiB, vacía el búfer al finalizar la captura y lo usa para solicitar transcripción a Gemini. El audio crudo no se escribe como archivo ni en las tablas de eventos IoT.

La transcripción y la respuesta del asistente sí se registran en `whatsapp_messages` para el flujo del tótem. Además, el servicio registra actualmente la transcripción completa en el log de la aplicación. Por ello, la política no debe afirmar que las conversaciones son completamente efímeras o que no aparecen en logs.

La cámara pertenece a un proceso opcional `vision_ai`. Según el código revisado, los cuadros se leen y procesan localmente; no se envía el video a FastAPI ni se encontró una operación que guarde imágenes o clips. El backend recibe eventos de entrada/salida con identificador de dispositivo, dirección del cruce y fecha, no el video ni el ID interno de seguimiento de cada persona. Si la cámara se instala en un local, se debe informar visiblemente a las personas antes de activar el conteo.

En el simulador del panel, el dictado del navegador solo se inicia cuando el operador elige “Dictar por micrófono”. El navegador produce texto para la consulta; el proyecto no debe prometer que el audio del dictado se procesa solo localmente, porque el proveedor del reconocimiento lo determina el navegador.

## 4. Almacenamiento, proveedores y conservación

| Información | Dónde se procesa o guarda actualmente | Conservación observada |
|---|---|---|
| Audio crudo del tótem | Búfer temporal en memoria del backend; después se envía al servicio de transcripción configurado. | El búfer se vacía al cerrar el turno; no hay archivo de audio guardado por el backend. La retención del proveedor de transcripción depende de sus condiciones y no está controlada por este repositorio. |
| Texto de la conversación | PostgreSQL (`whatsapp_messages`); contexto reciente en Redis; copia limitada en memoria del proceso. | Redis conserva hasta seis mensajes por 24 horas; la memoria se pierde al reiniciar el proceso. PostgreSQL y los logs no tienen una tarea automática de eliminación configurada en el proyecto. |
| Leads, órdenes y pagos | PostgreSQL (`ecommerce_db`). | No se encontró una política de borrado automático en el repositorio. Se mantienen hasta una eliminación manual o una política de base de datos que se defina. |
| Eventos y dispositivos IoT | PostgreSQL (`iot_devices`, `iot_events` y `iot_measurements`). | No se encontró una tarea de purga o vencimiento; los eventos permanecen hasta su eliminación manual o política futura. El esquema IoT no almacena audio, video ni transcripciones. |
| Sesión administrativa | Cookie de sesión del navegador. | La sesión tiene duración máxima de 12 horas; cerrar sesión elimina las cookies. |
| Logs del servidor | Salida del proceso y del entorno de despliegue. | El proyecto no fija un plazo; depende del host o sistema de logging. Actualmente puede incluir transcripciones y datos de contacto en algunas rutas. |

El audio transcrito puede enviarse a Google Gemini para reconocimiento de voz. El texto de consulta y el contexto necesario para responder pueden enviarse a DeepSeek o Gemini, según la configuración y el proveedor alternativo activado. La síntesis de voz puede usar ElevenLabs y mecanismos de respaldo de voz configurados por el proyecto. Si están habilitados los módulos correspondientes, WhatsApp/Meta recibe mensajes para su entrega, BNB procesa la solicitud de QR/pago y Cloudinary recibe imágenes de productos. Antes de una operación real, se deben informar los proveedores efectivamente activos y revisar sus condiciones de tratamiento y retención; el proyecto no puede garantizar las políticas internas de esos terceros.

## 5. Seguridad y acceso

- El dashboard requiere inicio de sesión. La cookie de sesión es `HttpOnly`, `SameSite=Strict` y se marca `Secure` cuando la solicitud llega por HTTPS; vence a las 12 horas.
- Las operaciones de escritura comprueban token CSRF y origen. FastAPI vuelve a autorizar las rutas administrativas; una guarda de Angular solo controla la navegación.
- El token del nodo se transmite en cabecera y no en la URL. Las credenciales del backend se configuran mediante secretos de entorno.
- La aplicación incorpora CSP y cabeceras de seguridad. PostgreSQL separa el rol de ejecución de la cuenta propietaria del esquema.
- La configuración local usa HTTP/WS y no cifra el tráfico en la LAN. Para uso remoto se requiere HTTPS/WSS. El repositorio no demuestra cifrado de la base de datos o de copias de seguridad a nivel de aplicación.

Estas medidas reducen riesgos, pero no significan que el proyecto tenga una certificación de seguridad ni que todos los entornos de despliegue estén protegidos por igual.

## 6. Derechos y canal de contacto

La política propuesta debe permitir que una persona solicite información sobre los datos asociados, su corrección/actualización y, cuando corresponda, su eliminación u objeción. Para tramitar una solicitud, el responsable debe verificar la identidad, localizar las tablas y sistemas que contienen los datos, revisar obligaciones asociadas a órdenes o pagos y responder por el canal de contacto publicado.

**Contacto para solicitudes de privacidad:** `[completar con correo institucional del equipo responsable]`. El proyecto aún no implementa un formulario, flujo de autoservicio ni correo público de privacidad; esta parte debe configurarse antes de anunciarla como operativa.

## 7. Texto resumido para mostrar en el sitio

> VoloBot usa el micrófono del tótem cuando se mantiene presionado el botón Push-to-Talk para atender una consulta. El audio se procesa temporalmente y se envía al servicio de transcripción configurado; el texto de la conversación y las respuestas pueden conservarse en el historial operativo. Si se activa la cámara opcional, el sistema analiza localmente los cuadros para contar entradas y salidas y envía al backend los eventos de conteo, no el video. El panel usa cookies de sesión y protección CSRF. Las órdenes, referencias de pago, eventos IoT y mensajes se guardan en las bases de datos del sistema según su función. Las solicitudes de acceso, corrección o eliminación se pueden dirigir a `[correo de contacto por definir]`. Consulta la política completa para conocer finalidades, proveedores y plazos de conservación.

Este texto resumido es una propuesta para la web, no debe publicarse con el marcador de correo pendiente ni presentarse como plenamente operativa mientras no se defina la retención de PostgreSQL/logs y el mecanismo para atender solicitudes.

## 8. Estado de implementación y tareas para publicar

El proyecto ya aplica autenticación, cookies seguras según HTTPS, CSRF, controles de origen, token de dispositivo y acceso restringido al panel. Sin embargo, **no se encontró una página de Política de Privacidad enlazada desde el login**, un contacto público, un calendario automático de eliminación de conversaciones/eventos, una política de retención de logs ni un procedimiento de solicitudes del titular. También se identificó que el log de voz puede contener el texto transcrito. Esos puntos deben resolverse o comunicarse claramente antes de tratar el borrador como política vigente.

Para completar el punto académico se presenta el borrador y se explica el comportamiento actual. Para publicar la política como compromiso del sistema, falta asignar responsable/contacto, decidir e implementar plazos de conservación, limitar la exposición de transcripciones en logs, confirmar los proveedores habilitados y añadir una ruta/enlace accesible desde el login.

## 9. Referencias normativas y del proyecto

- [Constitución Política del Estado — Gaceta Oficial de Bolivia](https://www.gacetaoficialdebolivia.gob.bo/normas/verGratis_gob/154183): artículos 21 y 130 sobre privacidad y Acción de Protección de Privacidad.
- [Decreto Supremo N.º 1793 — ATT, PDF](https://w2.att.gob.bo/sites/default/files/archivos_listados_pdf/2025-09-17/DS%20N%C2%B0%201793%20-%20Reglamento%20a%20la%20Ley%20N%C2%B0%20164%20Desarrollo%20TICs.pdf): artículo 56 sobre información previa, finalidad, tratamiento, derechos y medidas de seguridad.
- [Ley N.º 164 — ATT, PDF](https://www.att.gob.bo/static/LEY164.pdf): Ley General de Telecomunicaciones, Tecnologías de Información y Comunicación.
- [Ley N.º 254 — Procuraduría General del Estado, PDF](https://www.procuraduria.gob.bo/ckfinder/userfiles/files/PGE-WEB/_MarcoLegal/Normas/Ley_254.pdf): artículo 58 sobre la Acción de Protección de Privacidad.
- [`backend/routers/iot_router.py`](../backend/routers/iot_router.py): sesión web, audio temporal, eventos, conteo, endpoints y seguridad del panel.
- [`backend/services/voice_service.py`](../backend/services/voice_service.py): transcripción, proveedores de voz y registro de conversaciones.
- [`backend/repositories/message_repository.py`](../backend/repositories/message_repository.py): persistencia de mensajes.
- [`backend/db/init-local.sql`](../backend/db/init-local.sql) y [`backend/db/002_iot_schema.sql`](../backend/db/002_iot_schema.sql): tablas comerciales y eventos IoT.
- [`vision_ai/run_camera.py`](../vision_ai/run_camera.py): captura y procesamiento local de cámara; envío de eventos de conteo.
