#set document(title: "Informe técnico VoloBot Tech — Tercera evaluación", author: "Sergio Mendoza, Jaime Huaycho y Antonio Yujra")
#set page(paper: "us-letter", margin: (left: 1in, right: 1in, top: 0.85in, bottom: 0.85in), header: context align(right)[#text(size: 10pt)[#counter(page).display()]], header-ascent: 0.28in)
#set text(font: "Times New Roman", size: 12pt, lang: "es")
#set par(justify: false, leading: 1.5em, spacing: 0.65em, first-line-indent: (amount: 0.5in, all: true))
#set heading(numbering: none)
#show heading.where(level: 1): it => {
  set align(center)
  set text(weight: "bold", size: 14pt)
  block(above: 18pt, below: 12pt)[#it.body]
}
#show heading.where(level: 2): it => {
  set align(left)
  set text(weight: "bold", size: 12pt)
  block(above: 18pt, below: 10pt)[#it.body]
}
#show heading.where(level: 3): it => {
  set align(left)
  set text(weight: "bold", style: "italic", size: 12pt)
  block(above: 14pt, below: 7pt)[#it.body]
}
#show table.cell: set par(first-line-indent: 0pt, leading: 0.1em, spacing: 0.1em)
#show figure.caption: set text(size: 10pt)

#align(center)[
  #set par(first-line-indent: 0pt, leading: 0.65em, spacing: 0.1em)
  #text(size: 14pt, weight: "bold")[UNIVERSIDAD CATÓLICA BOLIVIANA “SAN PABLO”]
  #v(0.75in)
  #text(size: 16pt, weight: "bold")[INFORME]
  #v(4pt)
  #text(size: 14pt, weight: "bold")[TERCERA EVALUACIÓN]
  #v(0.45in)
  #text(weight: "bold")[ASIGNATURA:]
  #v(3pt)
  INTERNET DE LAS COSAS
  #v(0.18in)
  Grupo N.º 1
  #v(0.22in)
  #text(weight: "bold")[INTEGRANTES]
  #v(4pt)
  Sergio Mendoza #linebreak()
  Jaime Huaycho #linebreak()
  Antonio Yujra
  #v(0.22in)
  #text(weight: "bold")[DOCENTE:]
  #v(4pt)
  ING. PAMELA VALENZUELA
  #v(0.14in)
  CARRERA: INGENIERÍA DE SISTEMAS
  #v(0.14in)
  FECHA DE ENTREGA: 22 de noviembre de 2026
  #v(0.35in)
  #text(size: 15pt, weight: "bold")[TÓTEM INTERACTIVO INTELIGENTE CON VISIÓN COMPUTACIONAL, RAG VECTORIAL Y SÍNTESIS DE VOZ EN TIEMPO REAL]
  #v(5pt)
  VOLOBOT TECH
  #v(0.35in)
  LA PAZ – BOLIVIA
  #v(3pt)
  2026
  #v(0.22in)
  #text(size: 9pt, style: "italic")[NOTA GENERAL: El informe debe estar estructurado de forma técnica y coherente, evidenciando la implementación, integración y validación del sistema IoT, así como el cumplimiento de los criterios de evaluación definidos para la Tercera Evaluación.]
]
#pagebreak()

= 1. Introducción

== Descripción general del proyecto y su importancia

VoloBot Tech es un tótem interactivo para atención comercial que combina captura de voz, consulta de productos y un panel web de operación. El nodo físico usa una placa ESP32, un micrófono digital, una pantalla TFT y un pulsador. El backend procesa las solicitudes, accede a los datos del negocio y coordina las respuestas que ve el usuario. El sistema también contempla conteo de aforo mediante una cámara opcional y una interfaz administrativa en Angular (VoloFinal, 2026).

== Planteamiento del problema

La atención de consultas y la gestión de un catálogo requieren que clientes y personal puedan interactuar con la información del negocio de forma oportuna. El proyecto aborda esa necesidad con un tótem que recibe consultas por voz y una interfaz web para supervisar ventas, productos y actividad de los dispositivos IoT.

== Objetivos generales y específicos

El objetivo general es diseñar y documentar un sistema IoT de atención comercial que integre un nodo ESP32, comunicación de red, persistencia de datos y una interfaz de supervisión.

Los objetivos específicos son:

+ Describir el circuito, los componentes, el cableado y el firmware del nodo.
+ Explicar la comunicación entre el tótem, FastAPI, las bases de datos y el panel Angular.
+ Documentar las estructuras de datos, controles de acceso y medidas de seguridad del sistema.
+ Presentar las vistas del frontend y del dashboard, junto con la maqueta del prototipo.
+ Definir el tratamiento de datos y la propuesta de privacidad del sistema.

== Alcance del proyecto

Este informe describe la implementación observada en el repositorio al 28 de noviembre de 2026. Distingue las funciones documentadas de las validaciones que siguen pendientes. No afirma que las pruebas físicas ni la reconstrucción posterior a la migración Angular hayan sido verificadas cuando el proyecto todavía requiere esa evidencia (VoloFinal, 2026).

= 2. Diseño del Circuito del Nodo IoT (Pregunta 1)

== Arquitectura general del sistema y arquitectura lógica del nodo IoT

El nodo IoT de VoloBot utiliza un ESP32 como unidad de control. El usuario mantiene presionado un pulsador mientras habla; el micrófono digital captura la voz y el ESP32 la envía al backend. La pantalla TFT muestra el estado y las respuestas del sistema. En esta fase el nodo no incorpora un altavoz (VoloFinal, 2026).

== Descripción técnica de componentes, microcontrolador, sensores y actuadores

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 1*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Componentes del nodo IoT]]
#text(size: 8.5pt)[#table(columns: 4, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Componente*], [*Función en el nodo*], [*Interfaz o conexión*], [*Estado en la configuración actual*]), [ESP32 DevKit], [Controla los periféricos, captura el audio y se comunica por Wi-Fi con el backend.], [GPIO, SPI, I2S y Wi-Fi], [Controlador principal. El diagrama de Fritzing lo representa con una placa ESP-WROOM-32.], [Pantalla TFT ST7789, 240 × 240], [Presenta estados y respuestas visuales del tótem.], [SPI; pines SCL, SDA, RES y DC; alimentación de 3,3 V], [Incluida. El módulo documentado tiene siete pines y no expone CS.], [Micrófono INMP441], [Convierte la voz en audio digital para el nodo.], [I2S: SCK, WS y SD], [Micrófono activo en el firmware (#raw("MIC_TYPE = \"i2s\"", lang: "text")).], [Pulsador], [Activa el modo Push-to-Talk mientras se mantiene presionado.], [GPIO13 y GND; pull-up interno], [Incluido.], [Protoboard y cables], [Facilitan el montaje y las conexiones entre el ESP32 y los módulos.], [Rieles comunes de 3V3 y GND], [Una protoboard en el diagrama.], [Micrófono MAX4466], [Alternativa analógica para capturar voz.], [OUT a GPIO34, VCC a 3V3 y GND común], [Alternativa opcional. El firmware actual no lo selecciona.])]

- *ESP32:* integra las entradas y salidas del nodo y ofrece Wi-Fi para comunicarse con el backend.
- *INMP441:* entrega audio digital por I2S y es el micrófono seleccionado por la configuración actual del firmware.
- *ST7789:* permite mostrar estados y respuestas en el propio tótem.
- *Pulsador:* da al usuario control explícito sobre cuándo comienza a hablar; el modo actual es Push-to-Talk.
- *Protoboard:* permite montar y revisar las conexiones durante el prototipado.

== Esquema electrónico y diagrama del circuito: conexiones, alimentación y pines

La alimentación de los módulos se toma de 3V3 y todas las tierras comparten GND. La pantalla y el micrófono deben trabajar con la alimentación indicada en sus módulos; el INMP441 no debe conectarse a 5 V.

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 2*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Asignación de pines del circuito]]
#text(size: 8.5pt)[#table(columns: 4, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Módulo*], [*Pin del módulo*], [*Conexión en el ESP32*], [*Función*]), [ST7789], [GND], [GND], [Tierra común], [ST7789], [VCC], [3V3], [Alimentación], [ST7789], [SCL], [GPIO18], [Reloj SPI (SCK)], [ST7789], [SDA], [GPIO23], [Datos SPI (MOSI)], [ST7789], [RES], [GPIO21], [Reinicio de la pantalla], [ST7789], [DC], [GPIO27], [Selección de datos o comandos], [ST7789], [BLK], [3V3], [Retroiluminación fija], [INMP441], [VDD], [3V3], [Alimentación del micrófono], [INMP441], [GND], [GND], [Tierra común], [INMP441], [L/R], [GND], [Selección del canal izquierdo], [INMP441], [SCK], [GPIO32], [Reloj I2S (BCLK)], [INMP441], [WS], [GPIO25], [Selección de palabra I2S (LRCLK)], [INMP441], [SD], [GPIO33], [Datos digitales del micrófono], [Pulsador], [Terminal 1], [GPIO13], [Entrada Push-to-Talk], [Pulsador], [Terminal 2], [GND], [Al presionar, lleva GPIO13 a tierra])]

El pulsador usa el pull-up interno del ESP32, por lo que no requiere una resistencia externa según el diseño actual. El módulo ST7789 documentado no tiene un pin CS expuesto.

*Micrófono alternativo MAX4466.*

Si se selecciona el micrófono analógico, sus conexiones son VCC → 3V3, GND → GND y OUT → GPIO34. La opción se selecciona en #raw("firmware/config.py", lang: "text") con #raw("MIC_TYPE = \"adc\"", lang: "text"). La configuración actual usa el INMP441 con #raw("MIC_TYPE = \"i2s\"", lang: "text").

#figure(image("verdadro dograma del circuito .png", width: 100%), caption: [*Conexiones del nodo IoT elaboradas en Fritzing.*])

#text(size: 9pt, style: "italic")[Nota. El diagrama muestra el ESP32 separado y una protoboard. El MAX4466 es una alternativa; el firmware actual usa el INMP441. La tabla de conexiones especifica los pines.]

*Evidencia física pendiente.* El pinout y el diagrama están documentados; todavía falta adjuntar fotografías del montaje y una demostración de captura de voz y respuesta en pantalla.

== Lógica de lectura, procesamiento local y control en el nodo (firmware)

+ El ESP32 inicia el firmware, configura la pantalla, el micrófono y el pulsador, y se conecta a la red Wi-Fi.
+ El firmware establece una conexión WebSocket con el backend.
+ Mientras se mantiene presionado el pulsador, el INMP441 captura audio y el ESP32 lo envía al backend.
+ Al soltar el pulsador, el backend procesa la solicitud y devuelve estados o contenido para mostrar.
+ La pantalla ST7789 presenta la respuesta visual.

El firmware está escrito en MicroPython y separa la configuración, la lectura de audio, la comunicación de red y el control de pantalla. El INMP441 activo captura audio mono a 16 kHz por I2S. Lee muestras de 32 bits, aplica el desplazamiento de ganancia configurado y las convierte a PCM con signo de 16 bits. Envía bloques de 512 muestras (1 024 bytes, aproximadamente 32 ms) mientras se mantiene presionado el botón. El ciclo utiliza los mensajes #raw("START_SPEECH", lang: "text"), #raw("END_SPEECH", lang: "text"), #raw("STATE", lang: "text") y #raw("DISPLAY", lang: "text").

El nodo limita cada turno de voz a 25 segundos, envía pings periódicos y vuelve a intentar la conexión si el WebSocket se interrumpe. Si la red cae durante una captura, descarta el audio parcial; el pulsador usa pull-up interno y confirmación de liberación para reducir rebotes. El micrófono MAX4466 tiene un adaptador alternativo por ADC, pero la configuración actual selecciona el INMP441 (#raw("MIC_TYPE = \"i2s\"", lang: "text")).

#figure(image("diagrama_secuencia_firmware.svg", width: 100%), caption: [*Secuencia de lectura, envío y respuesta del nodo IoT.*])

= 3. Diseño de la red IoT (Pregunta 2)

== Topología y arquitectura de la red IoT

El ESP32 se conecta por Wi-Fi a la red local y abre un WebSocket con el backend FastAPI en la ruta #raw("/ws/iot", lang: "text"). En Push-to-Talk, mientras se mantiene presionado el botón, el ESP32 envía bloques binarios de audio PCM; también envía mensajes JSON para iniciar y terminar el turno. FastAPI reúne el audio, lo transcribe y procesa la consulta con los servicios de voz del proyecto. Después devuelve al nodo estados, texto o datos de imagen para que se muestren en la pantalla ST7789 (VoloFinal, 2026).

La respuesta hablada no se reproduce en el tótem: esta fase del nodo no tiene un parlante conectado. El backend sí puede generar audio para otros destinos, pero el circuito actual presenta la respuesta del tótem en pantalla.

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 3*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Elementos de la red y canales de comunicación]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Elemento*], [*Qué hace en este proyecto*], [*Comunicación real*]), [ESP32 del tótem], [Lee el pulsador y el INMP441; muestra estados, texto e imágenes en la TFT.], [Se asocia a Wi-Fi y abre #raw("/ws/iot", lang: "text") como #raw("role=device", lang: "text"). Envía JSON y bloques binarios PCM.], [Router o punto de acceso], [Une el ESP32 y el equipo que ejecuta VoloBot en la red IP local.], [Wi-Fi entre el ESP32 y la LAN; TCP como transporte.], [Backend FastAPI], [Valida el token del dispositivo, recibe audio, llama los servicios de voz y responde al tótem.], [WebSocket #raw("/ws/iot", lang: "text"); HTTP para endpoints del dashboard y de visión.], [PostgreSQL + pgvector], [Almacena datos de la aplicación y soporta funciones de catálogo/RAG que usa el backend.], [Acceso interno desde FastAPI; no es una conexión directa del ESP32.], [Redis], [Servicio de apoyo usado por el backend para las funciones configuradas en el stack local.], [Acceso interno desde FastAPI; no es una conexión directa del ESP32.], [Dashboard Angular en navegador], [Presenta el panel IoT y observa eventos/dispositivos conectados.], [HTTP para cargar el panel y WebSocket de monitor hacia FastAPI.], [#raw("vision_ai", lang: "text") (opcional)], [Procesa localmente los cuadros de la cámara, detecta cercanía y cruces de entrada/salida.], [Envía eventos JSON por HTTP con #raw("X-IoT-Token", lang: "text"); no manda el video por el WebSocket del ESP32.])]

#pagebreak()
== Diagrama de red y flujo de comunicación entre el nodo, router y servicios

#figure(image("diagrama de arquitectura.png", height: 540pt, fit: "contain"), caption: [*Diagrama de arquitectura de VoloBot.*])

#text(size: 9pt, style: "italic")[Nota. El ESP32 se comunica con FastAPI por WebSocket. PostgreSQL y Redis son servicios internos, no conexiones directas del dispositivo.]

+ El ESP32 se asocia a la Wi-Fi indicada en #raw("firmware/config.py", lang: "text"). En la configuración local actual el backend figura como #raw("192.168.0.8:8001", lang: "text"); la dirección debe corresponder a la IP vigente del equipo que ejecuta FastAPI.
+ El cliente abre #raw("ws://<host>:8001/ws/iot", lang: "text"), se identifica con #raw("role=device", lang: "text") y #raw("device_id", lang: "text"), y presenta el token en el header #raw("X-Device-Token", lang: "text"). Si se configura el puerto 443, el cliente activa TLS y usa #raw("wss://", lang: "text").
+ Al presionar el botón, el ESP32 envía #raw("START_SPEECH", lang: "text"); mientras se habla, transmite bloques de audio PCM binario. Al soltarlo, envía #raw("END_SPEECH", lang: "text").
+ FastAPI acumula el audio del turno, lo transcribe y ejecuta el procesamiento de conversación de VoloBot. Ese procesamiento puede consultar los datos del catálogo y las funciones RAG del backend.
+ El backend notifica estados como #raw("LISTENING", lang: "text") y #raw("THINKING", lang: "text"); según la respuesta, también envía texto #raw("DISPLAY", lang: "text") o una imagen en un mensaje #raw("IMAGE_BEGIN", lang: "text") seguido de bloques binarios. El ESP32 actualiza la pantalla con esos mensajes.
+ El navegador inicia sesión y recibe una cookie protegida; el dashboard se conecta al mismo gateway como monitor (#raw("role=monitor", lang: "text")) y su WebSocket se autoriza mediante esa sesión.
+ Si se inicia #raw("vision_ai", lang: "text"), ese proceso analiza los cuadros localmente. Cuando detecta una llegada cercana, hace un POST autenticado a #raw("/iot/proactive-greeting", lang: "text"); cuando detecta un cruce, envía #raw("IN", lang: "text") o #raw("OUT", lang: "text") a #raw("/iot/events/people-count", lang: "text"). FastAPI guarda cada cruce en PostgreSQL y difunde el total calculado desde los eventos al dashboard por WebSocket.

== Protocolos de comunicación y transporte utilizados

- *Wi-Fi y TCP/IP:* conectan el ESP32 a la LAN donde está disponible FastAPI.
- *WebSocket:* canal bidireccional #raw("/ws/iot", lang: "text"); el firmware transporta JSON de control y audio PCM binario, y recibe estados, texto e imágenes.
- *HTTP:* carga el dashboard y permite a #raw("vision_ai", lang: "text") notificar saludos proactivos y conteos de personas.
- *Identificación y autenticación:* el ESP32 envía #raw("device_id", lang: "text") en la ruta y el token en el header #raw("X-Device-Token", lang: "text"); FastAPI compara el valor de forma segura antes de aceptar el WebSocket. El navegador usa una sesión con cookie #raw("HttpOnly", lang: "text") y #raw("SameSite=Strict", lang: "text"). El token no se inserta en el HTML ni en URLs.
- *Cifrado:* el despliegue remoto usa TLS mediante WSS en el puerto 443. En el entorno local configurado en el puerto 8001 se usa WS sin TLS, dentro de la red de pruebas.
- *Persistencia de visión:* se almacenan los eventos de entrada y salida y su fecha; el proceso de cámara analiza los cuadros localmente y no envía video a FastAPI.

El firmware envía pings periódicos y vuelve a conectar si pierde el WebSocket. Una interrupción durante la captura descarta el audio parcial. No se debe incluir el valor real del token en el diagrama ni en las capturas del informe.

== Configuración de red, conectividad y tolerancia a fallos

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 4*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Parámetros de conexión del nodo]]
#text(size: 8.5pt)[#table(columns: 2, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Parámetro*], [*Configuración del firmware*]), [Host del backend local], [#raw("192.168.0.8", lang: "text") actualmente; reemplazar por la IP LAN vigente si cambia], [Puerto local], [#raw("8001", lang: "text")], [Ruta WebSocket], [#raw("/ws/iot", lang: "text")], [Identificador del nodo], [#raw("ESP32-TOTEM-01", lang: "text")], [Rol del cliente del tótem], [#raw("device", lang: "text")], [Rol del navegador de monitoreo], [#raw("monitor", lang: "text")], [Transporte remoto con TLS], [WSS por el puerto #raw("443", lang: "text")])]

La arquitectura, el flujo de voz, los protocolos y la ruta opcional de visión se describen según el código actual. Para documentar una prueba real, falta adjuntar una captura del panel con el ESP32 conectado o un registro de consola que muestre la asociación Wi-Fi y la apertura del WebSocket. La autenticación del nodo usa #raw("X-Device-Token", lang: "text"), el dashboard usa sesión de navegador y el conteo de personas queda respaldado en PostgreSQL. La red local sigue usando HTTP/WS sin TLS; para una instalación fuera de la LAN de pruebas se debe desplegar detrás de HTTPS/WSS.

= 4. Diseño de la base de datos (Pregunta 3)

== Tipo de base de datos elegida y justificación técnica

VoloBot utiliza PostgreSQL relacional para la información comercial y los eventos IoT, con pgvector para búsqueda semántica. Separa la información de comercio de los datos que alimentan la búsqueda semántica. #raw("ecommerce_db", lang: "text") guarda el catálogo, variantes, clientes potenciales, mensajes, pedidos y pagos QR. #raw("bot_rag_db", lang: "text") conserva embeddings de productos, historial conversacional y la cola de sincronización del RAG. Para que el proyecto también conserve actividad del nodo IoT, se añadieron a #raw("ecommerce_db", lang: "text") tres tablas relacionadas: #raw("iot_devices", lang: "text"), #raw("iot_events", lang: "text") e #raw("iot_measurements", lang: "text") (VoloFinal, 2026).

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 5*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Bases de datos y relaciones principales]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Base de datos*], [*Tablas existentes relevantes*], [*Relaciones principales*]), [#raw("ecommerce_db", lang: "text")], [#raw("products", lang: "text"), #raw("product_variants", lang: "text"), #raw("leads", lang: "text"), #raw("whatsapp_messages", lang: "text"), #raw("orders", lang: "text"), #raw("order_items", lang: "text"), #raw("bnb_qr_payments", lang: "text")], [Un producto tiene variantes; los mensajes pueden asociarse a un lead; una orden puede asociarse a un lead y contiene ítems vinculados con productos.], [#raw("bot_rag_db", lang: "text")], [#raw("product_embeddings", lang: "text"), #raw("chat_history", lang: "text"), #raw("orders_sync", lang: "text"), #raw("product_sync_queue", lang: "text")], [Conserva embeddings y colas de sincronización. #raw("product_id", lang: "text") vincula lógicamente registros con #raw("ecommerce_db", lang: "text"); al ser bases distintas, no hay una clave foránea entre ellas.])]

La cámara opcional transmite únicamente eventos de entrada/salida; el backend registra también conexiones y metadatos del ciclo de voz. El audio se procesa temporalmente para la conversación: no se guarda como archivo ni se registra la transcripción en estas tablas IoT. El esquema permite guardar telemetría numérica, pero el firmware actual todavía debe emitir mensajes #raw("TELEMETRY", lang: "text") para que haya mediciones del ESP32.

== Modelo entidad-relación y estructura de tablas, campos y colecciones

#figure(image("rag db.png", width: 100%), caption: [*Modelo entidad-relación de la base bot_rag_db.*])

#text(size: 9pt, style: "italic")[Nota. La definición SQL de #raw("product_embeddings", lang: "text") también incluye #raw("embedding vector(384)", lang: "text") y #raw("updated_at TIMESTAMP", lang: "text"), campos que no aparecen en la imagen exportada.]

#figure(image("eccomerce db.png", width: 100%), caption: [*Modelo entidad-relación de la base ecommerce_db.*])

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 6*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Estructura de las tablas para dispositivos y eventos IoT]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Tabla*], [*Campos principales y tipos*], [*Propósito*]), [#raw("iot_devices", lang: "text")], [#raw("device_id VARCHAR(80)", lang: "text") PK; #raw("display_name", lang: "text"), #raw("location", lang: "text"), #raw("hardware_model", lang: "text"), #raw("firmware_version", lang: "text"); #raw("status", lang: "text"); #raw("first_seen_at", lang: "text"), #raw("last_seen_at", lang: "text"), #raw("created_at", lang: "text"), #raw("updated_at", lang: "text") (#raw("TIMESTAMPTZ", lang: "text"))], [Identifica cada nodo y mantiene su estado más reciente. El identificador se valida con una expresión regular y el estado solo acepta #raw("online", lang: "text") u #raw("offline", lang: "text").], [#raw("iot_events", lang: "text")], [#raw("id BIGSERIAL", lang: "text") PK; #raw("device_id VARCHAR(80)", lang: "text") FK; #raw("event_type VARCHAR(32)", lang: "text"); #raw("value NUMERIC(14,3)", lang: "text"); #raw("unit VARCHAR(24)", lang: "text"); #raw("metadata JSONB", lang: "text"); #raw("occurred_at TIMESTAMPTZ", lang: "text")], [Historial de eventos de conexión, desconexión, voz e ingreso/salida de personas. Cada evento queda ligado a un dispositivo.], [#raw("iot_measurements", lang: "text")], [#raw("id BIGSERIAL", lang: "text") PK; #raw("device_id VARCHAR(80)", lang: "text") FK; #raw("metric VARCHAR(24)", lang: "text"); #raw("value NUMERIC(14,3)", lang: "text"); #raw("unit VARCHAR(12)", lang: "text"); #raw("metadata JSONB", lang: "text"); #raw("measured_at TIMESTAMPTZ", lang: "text")], [Serie temporal numérica para temperatura, señal Wi-Fi, memoria libre y nivel de audio. La base valida métrica, unidad y rango permitido.])]

La relación es uno a muchos: un nodo puede tener numerosos eventos y mediciones. Las claves foráneas impiden guardar actividad de un dispositivo inexistente y usan #raw("ON DELETE RESTRICT", lang: "text") para no borrar accidentalmente un nodo con historial.

Los tipos de evento permitidos son #raw("device_connected", lang: "text"), #raw("device_disconnected", lang: "text"), #raw("person_in", lang: "text"), #raw("person_out", lang: "text"), #raw("speech_started", lang: "text") y #raw("speech_ended", lang: "text"). Las métricas admitidas son #raw("temperature", lang: "text") (°C), #raw("wifi_rssi", lang: "text") (dBm), #raw("free_heap", lang: "text") (bytes) y #raw("audio_peak", lang: "text") (nivel). Cada una tiene rango y unidad fija para rechazar valores inconsistentes.

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 7*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Métricas admitidas por el esquema IoT]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Métrica*], [*Unidad*], [*Rango aceptado*]), [#raw("temperature", lang: "text")], [#raw("C", lang: "text")], [−40 a 125], [#raw("wifi_rssi", lang: "text")], [#raw("dBm", lang: "text")], [−127 a 0], [#raw("free_heap", lang: "text")], [#raw("bytes", lang: "text")], [0 a 4 294 967 295], [#raw("audio_peak", lang: "text")], [#raw("level", lang: "text")], [0 a 65 535])]

== Tipos de datos, llaves, integridad y optimización de consultas

- #raw("TIMESTAMPTZ", lang: "text") permite ordenar y comparar hechos con zona horaria; #raw("NUMERIC", lang: "text") evita errores de precisión en cantidades y métricas; #raw("JSONB", lang: "text") admite metadatos acotados sin modificar el esquema por cada detalle opcional.
- Separar eventos de mediciones evita mezclar registros narrativos con series numéricas y facilita agregar métricas temporales.
- Los índices #raw("(device_id, occurred_at DESC)", lang: "text") y #raw("(event_type, occurred_at DESC)", lang: "text") aceleran historial por nodo y agregaciones de entradas/salidas. #raw("(device_id, metric, measured_at DESC)", lang: "text") acelera gráficas de una métrica. El índice de estado y última conexión apoya el panel de dispositivos.
- El backend usa consultas parametrizadas (#raw("$1", lang: "text"), #raw("$2", lang: "text"), …), no concatena valores recibidos en SQL.

== Seguridad de la base de datos

El esquema IoT no habilita Row Level Security (RLS); por ello, el aislamiento se realiza en FastAPI y mediante los privilegios del rol de base de datos. No se afirma que exista cifrado a nivel de aplicación o cifrado del disco: el cifrado de transporte se configura con TLS en el despliegue remoto.

+ *Mínimo privilegio:* FastAPI se conecta con el rol #raw("volito_app", lang: "text"), separado del administrador/propietario de PostgreSQL. El rol de aplicación no es superusuario ni puede crear bases, roles o tablas; las migraciones se ejecutan durante el inicio con el rol de bootstrap. En el historial IoT la aplicación puede leer e insertar, pero no modificar, borrar ni truncar eventos o mediciones.
+ *Separación de permisos y autenticación sin secretos en URL:* el ESP32 y #raw("vision_ai", lang: "text") usan el token en #raw("X-Device-Token", lang: "text") o #raw("X-IoT-Token", lang: "text"); los endpoints de administración, pagos, configuración, imágenes y control exigen una sesión del dashboard y no aceptan el token del nodo. Se quitaron los tokens de los enlaces generados y de la URL del WebSocket. El navegador usa una cookie de sesión firmada, #raw("HttpOnly", lang: "text"), #raw("SameSite=Strict", lang: "text"), #raw("Secure", lang: "text") cuando hay HTTPS y de 12 horas; las operaciones de escritura con cookie validan el origen. El inicio de sesión limita intentos a cinco por minuto y dirección IP en el proceso local.
+ *Secretos locales:* el arranque genera credenciales aleatorias de aplicación, dispositivo y dashboard. #raw(".env", lang: "text") y #raw("firmware/device_secrets.py", lang: "text") tienen permisos restringidos y están excluidos de Git. El ESP32 recibe el token al cargar el firmware; si se rota, hay que volver a cargarlo.
+ *Validación en capas:* Pydantic valida el cuerpo HTTP; el repositorio valida identificadores, tipos, límites y metadatos; PostgreSQL aplica claves foráneas, #raw("CHECK", lang: "text") y tipos de columna.
+ *Reducción de superficie:* PostgreSQL y Redis se publican solo en #raw("127.0.0.1", lang: "text"); el dashboard y las API exigen sesión o header de dispositivo. El servicio local queda expuesto a la LAN para que se conecte el ESP32, por lo que se debe usar únicamente en una red confiable.
+ *Protección de recursos:* el backend limita el buffer temporal de audio a 1 MiB (aproximadamente 32 segundos de PCM a 16 kHz/16 bits); si se supera, cierra la conexión para descartar el audio parcial y liberar memoria.
+ *Minimización:* no se almacenan audio crudo, video, token del dispositivo ni transcripciones en las tablas IoT. El conteo de visión conserva el tipo de evento y la fecha, no las imágenes ni el identificador de seguimiento.

En HTTP/WS local no hay cifrado de transporte y el rate limit local vive en memoria por proceso; una instalación remota debe usar HTTPS/WSS, limitación compartida en el proxy y secretos en un gestor de secretos. El motor tampoco cifra los datos almacenados a nivel de aplicación: hay que proteger el disco y las copias de seguridad. La aplicación todavía requiere definir y aplicar una política de retención para mensajes de clientes, eventos y mediciones antes de operar con datos reales.

= 5. Diseño del Front End (Pregunta 4)

== Arquitectura y tecnologías utilizadas en la interfaz web

El panel se migró a una SPA de Angular con TypeScript, componentes independientes y rutas protegidas. FastAPI sigue siendo el backend y entrega el #raw("index.html", lang: "text") compilado en #raw("/iot/login", lang: "text") y en las rutas #raw("/iot/dashboard/...", lang: "text"); los archivos con hash se sirven desde #raw("/static/dashboard/", lang: "text"). La aplicación se construye en una etapa Node del Dockerfile y se copia a la imagen Python final. Así el navegador y la API comparten origen y la sesión no necesita exponerse al código Angular (VoloFinal, 2026).

La configuración Angular aplica TypeScript estricto y compilación de producción. FastAPI entrega el shell de Angular en las rutas internas.

== Estructura de vistas, navegación y experiencia de usuario (UI/UX)

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 9*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Vistas del panel e integración con el backend]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Vista*], [*Qué permite hacer*], [*Integración principal*]), [*Inicio*], [Ver ventas, conversión, tótems, entradas/salidas, embudo, ingresos semanales, productos y actividad reciente.], [#raw("GET /iot/dashboard/metrics", lang: "text") y #raw("/iot/events/people-count", lang: "text"); refresco cada ocho segundos.], [*Control del bot*], [Enviar consultas, dictar por micrófono, escuchar PCM, probar estados, proyectar productos y QR, y administrar el proveedor BYOK.], [#raw("/iot/simulate/...", lang: "text"), #raw("/iot/voice-turn", lang: "text"), #raw("/iot/confirm-payment", lang: "text"), #raw("/iot/llm-config", lang: "text") y #raw("/ws/iot?role=monitor", lang: "text").], [*Dispositivos IoT*], [Consultar ESP32 y monitores conectados, señal Wi-Fi, temperatura, memoria y periféricos; ejecutar prueba de pantalla o audio.], [#raw("/iot/dashboard/metrics", lang: "text"), #raw("/iot/status", lang: "text") y eventos simulados.], [*Ventas y QR*], [Filtrar órdenes, consultar cliente y productos, cambiar estado, ver el QR y proyectar el QR real en los dispositivos conectados.], [API de órdenes y #raw("POST /iot/project/order-qr", lang: "text").], [*Productos*], [Buscar, crear, editar y eliminar productos; mantener variantes, stock e imágenes; ver una previsualización 240×240, probar el producto en el tótem y forzar sincronización RAG.], [API administrativa de productos, Cloudinary y sincronización RAG.], [*Alertas*], [Consultar eventos operativos recientes, nivel, tiempo y módulo.], [Alertas reales incluidas en las métricas.])]

Angular muestra los datos con interpolación y plantillas tipadas; no construye tablas con HTML recibido del servidor. Incluye estados de carga y vacío, notificaciones, búsqueda, formularios con variantes y modales de órdenes/QR. El diseño se adapta a pantallas pequeñas y mantiene controles accesibles por teclado.

== Integración con autenticación y control de acceso de usuarios

+ *Autenticación de servidor:* la sesión firmada se almacena en cookie #raw("HttpOnly", lang: "text"), #raw("SameSite=Strict", lang: "text") y #raw("Secure", lang: "text") cuando se usa HTTPS. La API valida la sesión en cada endpoint protegido; Angular agrega una guarda de navegación como segunda protección de experiencia, no como autorización.
+ *CSRF y origen:* Angular #raw("HttpClient", lang: "text") lee #raw("XSRF-TOKEN", lang: "text") y envía #raw("X-XSRF-TOKEN", lang: "text") en escrituras. FastAPI comprueba la firma del token ligado a la sesión, la cookie, el encabezado y el #raw("Origin", lang: "text") exacto. El login usa un token anónimo que se rota al crear la sesión. El logout cambió a #raw("POST", lang: "text") protegido.
+ *Política de contenido:* la SPA usa CSP sin #raw("unsafe-inline", lang: "text") ni #raw("unsafe-eval", lang: "text"), limita scripts y estilos al mismo origen, restringe las conexiones al backend/WebSocket y a la carga de Cloudinary, y desactiva objetos y formularios externos. Se añaden #raw("X-Content-Type-Options", lang: "text"), #raw("X-Frame-Options", lang: "text"), #raw("Referrer-Policy", lang: "text"), #raw("Permissions-Policy", lang: "text") y políticas de aislamiento del origen.
+ *WebSocket:* el monitor del navegador necesita la cookie de sesión y un #raw("Origin", lang: "text") con esquema y host coincidentes. El nodo ESP32 mantiene su autenticación separada mediante el token del dispositivo.
+ *CORS:* se quitó la política #raw("*", lang: "text"); el panel trabaja en el mismo origen. Cloudinary recibe la imagen sin cookies ni credenciales del dashboard.
+ *Manejo de datos:* Angular escapa los textos interpolados y sanitiza las vinculaciones de URL. La interfaz valida datos de formulario y aplica una comprobación inicial de tipo y tamaño de imagen; la configuración del preset de Cloudinary también debe limitar formatos y tamaño porque una validación del navegador se puede omitir. Las reglas de negocio y permisos se vuelven a validar en FastAPI y PostgreSQL.

El despliegue local continúa usando HTTP/WS para facilitar la conexión del dispositivo en la LAN; una publicación pública debe usar HTTPS/WSS. La directiva CSP permite HTTPS para imágenes del catálogo porque el proyecto admite direcciones de imagen guardadas en productos; no habilita esas direcciones como scripts ni como destinos de conexión.

== Diseño responsivo y manejo de estados en el cliente

La interfaz adapta su navegación a pantallas pequeñas y presenta estados de carga, vacío y error. Los formularios incluyen etiquetas, validación inicial y mensajes de resultado. La autorización se comprueba en FastAPI, no solo en la navegación Angular.

= 6. Back End (Pregunta 5)

== Arquitectura del servidor y servicios API REST

El servidor está desarrollado con FastAPI y Python. La aplicación registra los routers de IoT y administración, y separa las consultas y operaciones en servicios y repositorios. PostgreSQL almacena la información comercial y los eventos IoT; una segunda base mantiene los datos del RAG, y Redis presta servicios internos. El navegador Angular consume la API bajo el mismo origen que sirve la aplicación. El ESP32 transmite el audio y los mensajes de control por el WebSocket #raw("/ws/iot", lang: "text"); este canal mantiene la interacción de voz en tiempo real y no es una ruta REST (VoloFinal, 2026).

== Endpoints implementados para recepción, consulta y gestión

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 10*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Endpoints principales del Back End]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Método y ruta*], [*Función en el proyecto*], [*Autorización*]), [GET #raw("/iot/dashboard/metrics", lang: "text")], [Agrega métricas comerciales y estado de los tótems para el dashboard.], [Sesión válida del dashboard.], [POST #raw("/iot/events/people-count", lang: "text")], [Valida un evento #raw("IN", lang: "text") o #raw("OUT", lang: "text"), lo guarda como evento IoT y difunde el conteo actualizado.], [Token IoT en cabecera.], [GET #raw("/iot/events/people-count", lang: "text")], [Consulta el historial persistido y devuelve entradas, salidas y ocupación estimada.], [Sesión válida del dashboard.], [POST #raw("/iot/proactive-greeting", lang: "text")], [Solicita un saludo proactivo al tótem desde el proceso de visión.], [Token IoT en cabecera.], [GET/POST #raw("/api/admin/products", lang: "text"); PUT/DELETE #raw("/api/admin/products/{id}", lang: "text")], [Consulta y administra productos y variantes; las operaciones de catálogo disparan la sincronización RAG correspondiente.], [Sesión; las escrituras también requieren origen y token CSRF válidos.], [GET #raw("/api/admin/orders", lang: "text") y PATCH #raw("/api/admin/orders/{id}/status", lang: "text")], [Consulta órdenes, filtra y cambia el estado operativo de una orden.], [Sesión; PATCH requiere origen y token CSRF válidos.], [WebSocket #raw("/ws/iot", lang: "text")], [Transporta audio y mensajes de control entre el ESP32, FastAPI y el monitor del dashboard.], [Token de dispositivo para #raw("role=device", lang: "text"); sesión y origen coincidente para #raw("role=monitor", lang: "text").])]

El evento #raw("POST /iot/events/people-count", lang: "text") corresponde al conteo de la cámara opcional. El firmware del ESP32 envía audio por WebSocket, pero aún no reporta muestras numéricas periódicas por un endpoint POST de telemetría. Aunque el esquema incluye #raw("iot_measurements", lang: "text"), esa integración debe implementarse antes de afirmar que el nodo transmite temperatura, señal Wi-Fi, memoria o nivel de audio a la base de datos.

== Lógica de negocio, validación y seguridad en el servidor

FastAPI procesa las consultas de voz, coordina los servicios de conversación, productos, RAG, pagos y síntesis, y construye las métricas del dashboard. El repositorio IoT persiste eventos con consultas parametrizadas. Los cuerpos JSON de conteo se validan con Pydantic: se limita el identificador de dispositivo, se aceptan únicamente las direcciones #raw("IN", lang: "text") y #raw("OUT", lang: "text"), y se rechazan campos inesperados.

- La identidad del dispositivo se valida con el token en #raw("X-Device-Token", lang: "text") o #raw("X-IoT-Token", lang: "text"); los valores se comparan de forma segura y nunca se envían en la URL.
- Las rutas administrativas requieren cookie de sesión firmada. Las operaciones de escritura verifican origen y CSRF; la sesión usa #raw("HttpOnly", lang: "text"), #raw("SameSite=Strict", lang: "text") y #raw("Secure", lang: "text") cuando hay HTTPS.
- La SPA y la API se sirven bajo el mismo origen; no se habilita CORS con comodín. Si el frontend se separa del servidor, se deben autorizar explícitamente los orígenes permitidos.
- Las credenciales y tokens se leen de variables de entorno o del archivo local de secretos del dispositivo, excluido de Git. Las consultas SQL son parametrizadas y los permisos de ejecución usan un rol separado del propietario de la base.
- El inicio de sesión limita intentos y el servidor envía cabeceras CSP y de protección del navegador.

== Manejo de errores y códigos de respuesta HTTP

El backend devuelve #raw("400", lang: "text") ante JSON inválido, #raw("401", lang: "text") cuando falta una sesión, #raw("403", lang: "text") ante token CSRF u origen no autorizado, #raw("404", lang: "text") para recursos inexistentes, #raw("422", lang: "text") ante campos o valores que no cumplen la validación y #raw("503", lang: "text") cuando no se puede persistir o consultar el conteo IoT. Los errores inesperados de las rutas de catálogo y órdenes se registran en el servidor y se responden como #raw("500", lang: "text").

El endpoint #raw("/health", lang: "text") informa si el proceso está activo; #raw("/health/ready", lang: "text") consulta PostgreSQL y Redis para indicar si las dependencias están disponibles. La ejecución integrada y la evidencia de llamadas reales deben añadirse después de levantar y validar el stack completo.

= 7. Dashboard (Pregunta 6)

== Diseño estructural del panel y distribución de métricas

#figure(image("diagrama_dashboard_arquitectura.svg", width: 100%), caption: [*Componentes y comunicación del dashboard.*])

El dashboard de VoloBot presenta en una sola interfaz el rendimiento comercial, la actividad de clientes y el estado de los dispositivos IoT. La interfaz visual está implementada en *Angular con TypeScript*; el backend *FastAPI, escrito en Python*, consulta y consolida los datos para la aplicación. El navegador utiliza las API del mismo servidor y recibe actualizaciones en vivo por WebSocket (VoloFinal, 2026).

El dashboard se protege con la sesión autenticada del panel. FastAPI comprueba la sesión en las rutas de métricas; el WebSocket del monitor requiere una sesión válida y un origen coincidente. Angular maneja la presentación y no sustituye la autorización del servidor.

== Visualización de datos históricos y en tiempo real

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 14*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Indicadores y visualizaciones del dashboard]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Indicador o vista*], [*Dato que representa*], [*Fuente y utilidad*]), [*Ventas completadas*], [Cantidad de órdenes pagadas.], [#raw("orders", lang: "text") en #raw("ecommerce_db", lang: "text"); permite observar compras concluidas.], [*Ingresos cobrados*], [Suma del total de órdenes pagadas.], [#raw("orders", lang: "text") en PostgreSQL; resume el ingreso registrado por la aplicación.], [*Mensajes por venta*], [Mensajes registrados en relación con órdenes pagadas.], [#raw("whatsapp_messages", lang: "text") y #raw("orders", lang: "text"); aproxima la interacción comercial necesaria para concretar una venta.], [*Conversión de compra*], [Órdenes pagadas respecto a los leads registrados, en porcentaje.], [Tablas de leads y órdenes; ayuda a observar qué parte de los contactos termina comprando.], [*Tótems operativos*], [Conexiones de dispositivos físicos activas en el gestor IoT.], [Estado de las conexiones WebSocket; permite advertir si el nodo está conectado.], [*Entradas, salidas y ocupación estimada*], [Conteo de personas que entraron, salieron y diferencia entre ambos conteos.], [Eventos de conteo registrados por el flujo de visión IoT; facilita observar el flujo del local.], [*Ingresos de los últimos siete días*], [Serie diaria de ventas cobradas representada como gráfico de línea SVG.], [Órdenes pagadas en PostgreSQL; permite comparar visualmente los días del período.], [*Embudo de conversión*], [Leads/conversaciones, mensajes, órdenes y ventas pagadas.], [Agregación de leads, mensajes y órdenes; muestra las etapas del proceso comercial.], [*Productos destacados*], [Productos ordenados por unidades vendidas y órdenes asociadas.], [Catálogo y #raw("order_items", lang: "text"); ayuda a identificar productos con actividad comercial.], [*Órdenes recientes y alertas*], [Últimas compras y avisos como pagos pendientes o ausencia de dispositivos conectados.], [Órdenes de PostgreSQL y estado operativo del backend/gestor IoT.])]

La configuración local establece #raw("DEMO_ENRICHED_METRICS=false", lang: "text"), por lo que los KPI principales no se incrementan con los totales de demostración enriquecida. La aplicación necesita registros en la base de datos para que las cifras representen actividad del sistema. Si aún no existen productos, el servicio devuelve una tarjeta de catálogo general; el informe y la exposición deben identificarla como estado vacío y no como una venta real. La telemetría de conexión del dispositivo se mantiene en memoria mientras el proceso está activo; no debe confundirse con los registros comerciales almacenados en PostgreSQL.

== Actualización dinámica de lecturas procedentes de los nodos IoT

#figure(image("diagrama_secuencia_dashboard.svg", width: 100%), caption: [*Secuencia de consulta de métricas y recepción de eventos IoT.*])

Al abrir el resumen, #raw("DashboardStore", lang: "text") ejecuta de inmediato dos consultas protegidas: #raw("GET /iot/dashboard/metrics", lang: "text") y #raw("GET /iot/events/people-count", lang: "text"). Después repite la consulta cada *ocho segundos*. La conexión WebSocket separada del dashboard permite observar eventos y cambios del tótem sin esperar al siguiente sondeo de métricas. El endpoint admite los parámetros #raw("range", lang: "text") y #raw("totem", lang: "text"), pero la vista Angular actual presenta el período de siete días predeterminado y no ofrece selectores de fecha o tótem en el resumen.

Las cifras agregadas de negocio provienen de PostgreSQL cuando el pool de base de datos está disponible. El estado de conexiones y parte de la telemetría IoT se obtiene del gestor de conexiones en memoria. Por ello, el panel combina datos persistidos y estado operativo actual, según la métrica mostrada.

== Interactividad, filtros, rangos de fecha y manejo de errores

El resumen consulta las métricas cada ocho segundos y recibe eventos IoT por WebSocket. La API acepta filtros de período y tótem, pero la vista actual no presenta selectores para cambiarlos; muestra el período de siete días predeterminado. La simulación y el control del tótem están en su vista específica. Si la primera consulta de métricas falla, el panel conserva el indicador de carga; falta mostrar un mensaje de error explícito.

= 8. Maquetado del Proyecto (Pregunta 7)

== Diseño físico y estructural de la maqueta o prototipo funcional

La maqueta propuesta integra un nodo ESP32 con micrófono, pulsador y pantalla, conectado al backend por Wi-Fi. El diagrama Fritzing de la Pregunta 1 muestra el ESP32 separado de una protoboard de tamaño completo. El MAX4466 aparece como alternativa al INMP441, no como un segundo micrófono activo.

== Distribución e integración de los componentes electrónicos

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 16*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Distribución funcional de los componentes en la maqueta]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Componente*], [*Ubicación en el diseño*], [*Integración*]), [ESP32 DevKit], [Separado de la protoboard para facilitar acceso a la alimentación y conexiones.], [Controla el nodo y se comunica por Wi-Fi.], [Protoboard], [Superficie central para montar módulos y conexiones.], [Distribuye las señales y las líneas comunes de 3V3 y GND.], [INMP441], [Montado en la protoboard como micrófono activo.], [Conectado al ESP32 mediante I2S.], [Pantalla ST7789], [Colocada en el frente del tótem para lectura del usuario.], [Conectada al ESP32 mediante SPI.], [Pulsador Push-to-Talk], [Ubicado en una zona accesible del prototipo.], [Conectado a GPIO13 y GND.], [MAX4466 opcional], [Alternativa de micrófono en la protoboard.], [Salida analógica a GPIO34; no se usa simultáneamente con el INMP441.])]

== Evidencia fotográfica del ensamblaje, montaje y pruebas

El informe aún no incluye fotografías del ensamblaje físico ni de las pruebas del prototipo. La figura Fritzing documenta el diseño de conexiones, pero no sustituye las fotografías del montaje. Para completar este apartado se deben insertar imágenes del nodo ensamblado y de una prueba de funcionamiento real o simulada.

= 9. Política de privacidad web (Pregunta 8)

== Alcance y propósito de las políticas de privacidad

La propuesta toma como referencias el derecho a la privacidad e intimidad reconocido por la Constitución Política del Estado, la disposición sobre protección de datos personales del artículo 56 del Reglamento aprobado por el Decreto Supremo N.º 1793 y las posibilidades de acceso, rectificación u objeción descritas en el artículo 58 de la Ley N.º 254. La Ley N.º 164 aporta el marco general de telecomunicaciones y TIC. Estas normas orientan el borrador; su inclusión no significa que el sistema haya completado una revisión de cumplimiento (Estado Plurinacional de Bolivia, 2009, art. 21; Estado Plurinacional de Bolivia, 2011; Estado Plurinacional de Bolivia, 2012, art. 58; Estado Plurinacional de Bolivia, 2013, art. 56).

VoloBot/DarkoSync es un sistema académico de asistencia comercial con un tótem IoT y un panel web administrativo. El responsable del tratamiento debe identificarse con el nombre legal o institucional del equipo que opere la instalación. *El proyecto todavía no define un responsable legal ni un correo de contacto público*; esos datos deben completarse antes de publicar la política en el sitio (VoloFinal, 2026).

Esta política cubriría el panel administrativo, las consultas por voz del tótem, el catálogo y las órdenes, el conteo opcional de personas y las integraciones externas activadas por la instalación. No se debe presentar como publicada: actualmente no se encontró una ruta o enlace de política en el login Angular.

== Tipos de datos recopilados y finalidad del tratamiento

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 18*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Datos tratados y finalidades]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Categoría*], [*Datos que aparecen en la implementación*], [*Finalidad*]), [*Cuenta del panel*], [Usuario de administración y cookie de sesión firmada; cookie CSRF del navegador.], [Autenticar al personal y proteger las operaciones del dashboard.], [*Voz del tótem*], [Audio PCM durante la consulta; texto transcrito; respuesta del asistente; identificador del dispositivo y tamaño/duración del audio del turno.], [Atender la consulta, consultar productos y devolver una respuesta al tótem.], [*Conversaciones por WhatsApp, si se habilitan*], [Número de WhatsApp, nombre cuando se recibe, contenido del mensaje, respuesta del asistente y conteo de interacciones.], [Responder consultas y conservar el contexto operativo de atención.], [*Compras y pagos*], [Productos, cantidades, total, estado, método, vínculo con un lead, datos de invitado cuando existan y referencias/metadatos del QR o pago.], [Crear y gestionar órdenes, mostrar el QR y actualizar el estado del pago. El esquema no incluye campos para almacenar número de tarjeta o contraseña bancaria.], [*Eventos IoT y aforo*], [Identificador del nodo, conexión/desconexión, inicio/fin de voz, cantidad/tipo de evento y fecha; entradas y salidas detectadas por la cámara opcional.], [Operar dispositivos, calcular conteos y mostrar actividad en el dashboard.], [*Telemetría técnica opcional*], [Señal Wi-Fi, memoria libre, pico de audio y temperatura, si un dispositivo envía esos campos.], [Diagnosticar el estado del nodo. El esquema acepta estos valores, pero el firmware actual no envía un mensaje #raw("TELEMETRY", lang: "text") de forma periódica.], [*Imagen de productos*], [Archivo de imagen que el administrador carga para el catálogo.], [Mostrar y optimizar imágenes de productos. La carga se realiza a Cloudinary si la integración está configurada.], [*Datos de navegación del navegador*], [Solicitudes HTTP, dirección IP y datos técnicos que puedan registrar el servidor o el proxy.], [Entregar el panel, prevenir abusos y diagnosticar errores. La retención de logs depende de la configuración del entorno.])]

El tótem opera por defecto en modo Push-to-Talk. El firmware empieza a capturar mientras se mantiene presionado el botón y termina el turno al soltarlo, con un máximo de 25 segundos. El backend acumula temporalmente el audio en memoria, con un límite de 1 MiB, vacía el búfer al finalizar la captura y lo usa para solicitar transcripción a Gemini. El audio crudo no se escribe como archivo ni en las tablas de eventos IoT.

La transcripción y la respuesta del asistente sí se registran en #raw("whatsapp_messages", lang: "text") para el flujo del tótem. Además, el servicio registra actualmente la transcripción completa en el log de la aplicación. Por ello, la política no debe afirmar que las conversaciones son completamente efímeras o que no aparecen en logs.

La cámara pertenece a un proceso opcional #raw("vision_ai", lang: "text"). Según el código revisado, los cuadros se leen y procesan localmente; no se envía el video a FastAPI ni se encontró una operación que guarde imágenes o clips. El backend recibe eventos de entrada/salida con identificador de dispositivo, dirección del cruce y fecha, no el video ni el ID interno de seguimiento de cada persona. Si la cámara se instala en un local, se debe informar visiblemente a las personas antes de activar el conteo.

En el simulador del panel, el dictado del navegador solo se inicia cuando el operador elige “Dictar por micrófono”. El navegador produce texto para la consulta; el proyecto no debe prometer que el audio del dictado se procesa solo localmente, porque el proveedor del reconocimiento lo determina el navegador.

== Almacenamiento, retención y medidas de protección

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 19*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Almacenamiento y conservación observada]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Información*], [*Dónde se procesa o guarda actualmente*], [*Conservación observada*]), [Audio crudo del tótem], [Búfer temporal en memoria del backend; después se envía al servicio de transcripción configurado.], [El búfer se vacía al cerrar el turno; no hay archivo de audio guardado por el backend. La retención del proveedor de transcripción depende de sus condiciones y no está controlada por este repositorio.], [Texto de la conversación], [PostgreSQL (#raw("whatsapp_messages", lang: "text")); contexto reciente en Redis; copia limitada en memoria del proceso.], [Redis conserva hasta seis mensajes por 24 horas; la memoria se pierde al reiniciar el proceso. PostgreSQL y los logs no tienen una tarea automática de eliminación configurada en el proyecto.], [Leads, órdenes y pagos], [PostgreSQL (#raw("ecommerce_db", lang: "text")).], [No se encontró una política de borrado automático en el repositorio. Se mantienen hasta una eliminación manual o una política de base de datos que se defina.], [Eventos y dispositivos IoT], [PostgreSQL (#raw("iot_devices", lang: "text"), #raw("iot_events", lang: "text") y #raw("iot_measurements", lang: "text")).], [No se encontró una tarea de purga o vencimiento; los eventos permanecen hasta su eliminación manual o política futura. El esquema IoT no almacena audio, video ni transcripciones.], [Sesión administrativa], [Cookie de sesión del navegador.], [La sesión tiene duración máxima de 12 horas; cerrar sesión elimina las cookies.], [Logs del servidor], [Salida del proceso y del entorno de despliegue.], [El proyecto no fija un plazo; depende del host o sistema de logging. Actualmente puede incluir transcripciones y datos de contacto en algunas rutas.])]

El audio transcrito puede enviarse a Google Gemini para reconocimiento de voz. El texto de consulta y el contexto necesario para responder pueden enviarse a DeepSeek o Gemini, según la configuración y el proveedor alternativo activado. La síntesis de voz puede usar ElevenLabs y mecanismos de respaldo de voz configurados por el proyecto. Si están habilitados los módulos correspondientes, WhatsApp/Meta recibe mensajes para su entrega, BNB procesa la solicitud de QR/pago y Cloudinary recibe imágenes de productos. Antes de una operación real, se deben informar los proveedores efectivamente activos y revisar sus condiciones de tratamiento y retención; el proyecto no puede garantizar las políticas internas de esos terceros.

- El dashboard requiere inicio de sesión. La cookie de sesión es #raw("HttpOnly", lang: "text"), #raw("SameSite=Strict", lang: "text") y se marca #raw("Secure", lang: "text") cuando la solicitud llega por HTTPS; vence a las 12 horas.
- Las operaciones de escritura comprueban token CSRF y origen. FastAPI vuelve a autorizar las rutas administrativas; una guarda de Angular solo controla la navegación.
- El token del nodo se transmite en cabecera y no en la URL. Las credenciales del backend se configuran mediante secretos de entorno.
- La aplicación incorpora CSP y cabeceras de seguridad. PostgreSQL separa el rol de ejecución de la cuenta propietaria del esquema.
- La configuración local usa HTTP/WS y no cifra el tráfico en la LAN. Para uso remoto se requiere HTTPS/WSS. El repositorio no demuestra cifrado de la base de datos o de copias de seguridad a nivel de aplicación.

Estas medidas reducen riesgos, pero no significan que el proyecto tenga una certificación de seguridad ni que todos los entornos de despliegue estén protegidos por igual.

== Derechos de los usuarios, cookies, sesiones y contacto

La política propuesta debe permitir que una persona solicite información sobre los datos asociados, su corrección/actualización y, cuando corresponda, su eliminación u objeción. Para tramitar una solicitud, el responsable debe verificar la identidad, localizar las tablas y sistemas que contienen los datos, revisar obligaciones asociadas a órdenes o pagos y responder por el canal de contacto publicado.

*Contacto para solicitudes de privacidad:* pendiente de definición por el equipo responsable. El proyecto aún no implementa un formulario, flujo de autoservicio ni correo público de privacidad; esta parte debe configurarse antes de anunciarla como operativa.

= 10. Conclusiones

La revisión documenta un sistema con piezas que se integran alrededor del nodo ESP32: el micrófono INMP441 captura audio por I2S, el botón activa Push-to-Talk, la pantalla ST7789 presenta estados y respuestas, y FastAPI recibe el flujo por WebSocket. El repositorio también contiene un esquema PostgreSQL para datos comerciales y eventos IoT, un frontend Angular con controles de sesión y CSRF, y servicios para métricas, catálogo y operación del tótem (VoloFinal, 2026).

El diseño está suficientemente descrito para explicar cómo se conectan los componentes y cómo se organiza la aplicación. Sin embargo, el estado del proyecto exige separar diseño de validación: se deben adjuntar fotografías y una demostración del nodo físico; el build y el uso integrado del frontend Angular requieren validación después del fallo de exportación de la imagen Docker; el firmware aún no envía telemetría periódica aunque exista el esquema de base de datos; y la política de privacidad permanece como borrador sin página publicada, canal de contacto ni plazos automáticos para conversaciones, eventos y logs.

Como siguientes acciones, corresponde completar evidencia de montaje y pruebas, confirmar el arranque de la versión Angular, decidir si se implementará el envío de telemetría, y definir responsable, contacto, retención y procedimiento para solicitudes de privacidad. Estas acciones permiten que la exposición muestre con claridad qué funciona y qué constituye trabajo pendiente. El aprendizaje principal fue comprobar que el diseño técnico debe describirse junto con sus límites: un esquema, endpoint o interfaz documentados no equivalen por sí solos a una prueba integrada del prototipo.

= 11. Anexos

- Enlace al repositorio con el firmware del nodo, el frontend y el backend: #link("https://github.com/favianyuj13392-stack/VoloFinal")[GitHub: VoloFinal].
- Capturas del sistema en funcionamiento, pruebas de API y base de datos, y fotografías de la maqueta. Las imágenes del ensamblaje y las pruebas físicas quedan pendientes de incorporar.

= 12. Referencias

#set par(first-line-indent: 0pt, hanging-indent: 0.5in, leading: 1.5em, spacing: 0.5em)
Estado Plurinacional de Bolivia. (2009, 7 de febrero). _Constitución Política del Estado_. Gaceta Oficial del Estado Plurinacional de Bolivia. #link("https://www.gacetaoficialdebolivia.gob.bo/normas/verGratis_gob/154183")[https://www.gacetaoficialdebolivia.gob.bo/normas/verGratis_gob/154183]

Estado Plurinacional de Bolivia. (2011, 8 de agosto). _Ley N.º 164, Ley General de Telecomunicaciones, Tecnologías de Información y Comunicación_. Autoridad de Regulación y Fiscalización de Telecomunicaciones y Transportes. #link("https://www.att.gob.bo/static/LEY164.pdf")[https://www.att.gob.bo/static/LEY164.pdf]

Estado Plurinacional de Bolivia. (2012, 5 de julio). _Ley N.º 254, Código Procesal Constitucional_. Procuraduría General del Estado. #link("https://www.procuraduria.gob.bo/ckfinder/userfiles/files/PGE-WEB/_MarcoLegal/Normas/Ley_254.pdf")[https://www.procuraduria.gob.bo/ckfinder/userfiles/files/PGE-WEB/_MarcoLegal/Normas/Ley_254.pdf]

Estado Plurinacional de Bolivia. (2013, 13 de noviembre). _Decreto Supremo N.º 1793: Reglamento a la Ley N.º 164 para el desarrollo de tecnologías de información y comunicación_. Autoridad de Regulación y Fiscalización de Telecomunicaciones y Transportes. #link("https://w2.att.gob.bo/sites/default/files/archivos_listados_pdf/2025-09-17/DS%20N%C2%BA%201793%20-%20Reglamento%20a%20la%20Ley%20N%C2%BA%20164%20Desarrollo%20TICs.pdf")[https://w2.att.gob.bo/sites/default/files/archivos_listados_pdf/2025-09-17/DS%20N%C2%BA%201793%20-%20Reglamento%20a%20la%20Ley%20N%C2%BA%20164%20Desarrollo%20TICs.pdf]

VoloFinal. (2026). _VoloBot Tech: Documentación y código fuente del proyecto_ [Repositorio de software]. GitHub. #link("https://github.com/favianyuj13392-stack/VoloFinal")[https://github.com/favianyuj13392-stack/VoloFinal]

= 13. Enlace al repositorio GitHub o GitLab

#link("https://github.com/favianyuj13392-stack/VoloFinal")[https://github.com/favianyuj13392-stack/VoloFinal]
