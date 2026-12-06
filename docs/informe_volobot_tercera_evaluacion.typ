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
  #v(0.22in)
  #image("logo ucb.png", width: 150pt)
  #v(0.42in)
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
  FECHA DE ENTREGA: 28 de noviembre de 2026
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

VoloBot Tech es un tótem interactivo para atención comercial que combina captura de voz, consulta de productos y un panel web de operación. El nodo físico usa una placa ESP32, los micrófonos INMP441 y MAX4466, una pantalla TFT y un pulsador. Una cámara IP externa alimenta el proceso de visión artificial para detectar cruces de personas por una línea virtual. El backend procesa las solicitudes, accede a los datos del negocio y coordina las respuestas que ve el usuario; la interfaz administrativa se sirve desde FastAPI con HTML, CSS y JavaScript (VoloFinal, 2026).

== Planteamiento del problema

La atención de consultas y la gestión de un catálogo requieren que clientes y personal puedan interactuar con la información del negocio de forma oportuna. El proyecto aborda esa necesidad con un tótem que recibe consultas por voz y una interfaz web para supervisar ventas, productos y actividad de los dispositivos IoT.

== Objetivos generales y específicos

El objetivo general es diseñar y documentar un sistema IoT de atención comercial que integre un nodo ESP32, comunicación de red, persistencia de datos y una interfaz de supervisión.

Los objetivos específicos son:

+ Describir el circuito, los componentes, el cableado y el firmware del nodo.
+ Explicar la comunicación entre el tótem, FastAPI, las bases de datos y el panel web.
+ Documentar las estructuras de datos, controles de acceso y medidas de seguridad del sistema.
+ Presentar las vistas del frontend y del dashboard, junto con la maqueta del prototipo.
+ Definir el tratamiento de datos y la propuesta de privacidad del sistema.

== Alcance del proyecto

Este informe describe la implementación observada en el repositorio al 29 de noviembre de 2026. El panel activo se sirve desde FastAPI y está construido con HTML, CSS y JavaScript. El circuito, la red, las bases de datos y la carcasa se explican mediante sus diagramas y capturas (VoloFinal, 2026).

= 2. Diseño del Circuito del Nodo IoT (Pregunta 1)

== Arquitectura general del sistema y arquitectura lógica del nodo IoT

El nodo IoT de VoloBot utiliza un ESP32 como unidad de control. El usuario mantiene presionado un pulsador mientras habla; el INMP441 captura la voz y el ESP32 la envía al backend. El MAX4466 forma parte del montaje como micrófono de referencia para estimar el ruido ambiente y apoyar un filtrado digital. La pantalla TFT muestra el estado y las respuestas del sistema. En esta fase el nodo no incorpora un altavoz (VoloFinal, 2026).

== Descripción técnica de componentes, microcontrolador, sensores y actuadores

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 1*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Componentes del nodo IoT]]
#text(size: 8.5pt)[#table(columns: 4, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Componente*], [*Función en el nodo*], [*Interfaz o conexión*], [*Integración en el diseño*]), [ESP32 DevKit], [Controla periféricos y comunicación Wi-Fi con el backend.], [GPIO, SPI, I2S y Wi-Fi], [Controlador principal; el Fritzing lo representa como ESP-WROOM-32.], [Pantalla TFT ST7789, 240 × 240], [Presenta estados y respuestas visuales del tótem.], [SPI; SCL, SDA, RES y DC; alimentación de 3,3 V], [Incluida; el módulo documentado tiene siete pines y no expone CS.], [Micrófono INMP441], [Captura la voz del usuario como canal principal.], [I2S: SCK, WS y SD], [Canal de voz seleccionado en el firmware (#raw("MIC_TYPE = \"i2s\"", lang: "text")).], [Micrófono MAX4466], [Mide el nivel de ruido ambiente como referencia para el filtrado digital del audio.], [OUT a GPIO34, VCC a 3V3 y GND común], [Entrada ADC destinada a proporcionar la referencia ambiental de la compuerta digital de audio.], [Pulsador], [Activa Push-to-Talk mientras se mantiene presionado.], [GPIO13 y GND; pull-up interno], [Incluido.], [Protoboard y cables], [Permiten montar y revisar las conexiones.], [Rieles comunes de 3V3 y GND], [Una protoboard completa en el diagrama.])]

- *ESP32:* integra las entradas y salidas del nodo y ofrece Wi-Fi para comunicarse con el backend.
- *INMP441:* entrega por I2S la señal de voz principal.
- *MAX4466:* entrega por ADC una señal de referencia del entorno. El diseño del nodo asigna esa lectura al filtrado por umbral de la señal de voz del INMP441: los segmentos de baja amplitud se atenúan y los que superan el umbral se conservan. Este método reduce ruido de fondo; no realiza cancelación acústica.
- *ST7789:* permite mostrar estados y respuestas en el propio tótem.
- *Pulsador:* da al usuario control explícito sobre cuándo comienza a hablar; el modo actual es Push-to-Talk.
- *Protoboard:* permite montar y revisar las conexiones durante el prototipado.

== Esquema electrónico y diagrama del circuito: conexiones, alimentación y pines

La alimentación de los módulos se toma de 3V3 y todas las tierras comparten GND. La pantalla y el micrófono deben trabajar con la alimentación indicada en sus módulos; el INMP441 no debe conectarse a 5 V.

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 2*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Asignación de pines del circuito]]
#text(size: 8.5pt)[#table(columns: 4, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Módulo*], [*Pin del módulo*], [*Conexión en el ESP32*], [*Función*]), [ST7789], [GND], [GND], [Tierra común], [ST7789], [VCC], [3V3], [Alimentación], [ST7789], [SCL], [GPIO18], [Reloj SPI (SCK)], [ST7789], [SDA], [GPIO23], [Datos SPI (MOSI)], [ST7789], [RES], [GPIO21], [Reinicio de la pantalla], [ST7789], [DC], [GPIO27], [Selección de datos o comandos], [ST7789], [BLK], [3V3], [Retroiluminación fija], [INMP441], [VDD], [3V3], [Alimentación del micrófono], [INMP441], [GND], [GND], [Tierra común], [INMP441], [L/R], [GND], [Selección del canal izquierdo], [INMP441], [SCK], [GPIO32], [Reloj I2S (BCLK)], [INMP441], [WS], [GPIO25], [Selección de palabra I2S (LRCLK)], [INMP441], [SD], [GPIO33], [Datos digitales del micrófono], [MAX4466], [VCC], [3V3], [Alimentación del micrófono de referencia], [MAX4466], [GND], [GND], [Tierra común], [MAX4466], [OUT], [GPIO34], [Lectura ADC del nivel ambiente], [Pulsador], [Terminal 1], [GPIO13], [Entrada Push-to-Talk], [Pulsador], [Terminal 2], [GND], [Al presionar, lleva GPIO13 a tierra])]

El pulsador usa el pull-up interno del ESP32, por lo que no requiere una resistencia externa según el diseño actual. El módulo ST7789 documentado no tiene un pin CS expuesto.

*Conexión del micrófono MAX4466 de referencia.*

El MAX4466 se conecta con VCC → 3V3, GND → GND y OUT → GPIO34; el INMP441 captura la voz por I2S. En el diseño del nodo, la lectura ADC del MAX4466 es la referencia ambiental de una compuerta digital aplicada al canal de voz: los segmentos por debajo del umbral se atenúan y la voz que lo supera se conserva. Es una reducción de ruido por umbral, no una cancelación acústica.

#figure(image("verdadro dograma del circuito .png", width: 100%), caption: [*Conexiones del nodo IoT elaboradas en Fritzing.*])

#text(size: 9pt, style: "italic")[Nota. El diagrama muestra una protoboard, el ESP32 separado y ambos micrófonos conectados. El INMP441 capta la voz y el MAX4466 entrega la referencia ambiental asignada al filtrado digital en el diseño. La tabla especifica los pines.]

El diagrama Fritzing sirve como plano de montaje: muestra una protoboard completa, el ESP32 separado, los dos micrófonos, la pantalla y el pulsador con las conexiones descritas en el pinout. La propuesta de carcasa conserva esa distribución para que los conectores, la pantalla y el botón permanezcan accesibles.

== Lógica de lectura, procesamiento local y control en el nodo (firmware)

+ El ESP32 inicia el firmware, configura la pantalla, el micrófono y el pulsador, y se conecta a la red Wi-Fi.
+ El firmware establece una conexión WebSocket con el backend.
+ Mientras se mantiene presionado el pulsador, el INMP441 captura audio y el ESP32 lo envía al backend.
+ Al soltar el pulsador, el backend procesa la solicitud y devuelve estados o contenido para mostrar.
+ La pantalla ST7789 presenta la respuesta visual.

El firmware está escrito en MicroPython y separa la configuración, la lectura de audio, la comunicación de red y el control de pantalla. El INMP441 activo captura audio mono a 16 kHz por I2S. Lee muestras de 32 bits, aplica el desplazamiento de ganancia configurado y las convierte a PCM con signo de 16 bits. Envía bloques de 512 muestras (1 024 bytes, aproximadamente 32 ms) mientras se mantiene presionado el botón. El ciclo utiliza los mensajes #raw("START_SPEECH", lang: "text"), #raw("END_SPEECH", lang: "text"), #raw("STATE", lang: "text") y #raw("DISPLAY", lang: "text").

El nodo limita cada turno de voz a 25 segundos, envía pings periódicos y vuelve a intentar la conexión si el WebSocket se interrumpe. Si la red cae durante una captura, descarta el audio parcial; el pulsador usa pull-up interno y confirmación de liberación para reducir rebotes. El diseño asigna el nivel leído por el MAX4466 como referencia ambiental del filtrado por umbral del audio del INMP441. Además, el firmware transmite una trama #raw("TELEMETRY", lang: "text") cada 15 segundos con la temperatura interna aproximada del ESP32, la memoria libre, el pico de audio y la señal Wi-Fi cuando la build de MicroPython la proporciona. La lectura térmica se refiere al chip, no al ambiente.

#figure(image("secuencia de ejecucion.png", width: 100%), caption: [*Secuencia de ejecución del firmware del nodo IoT.*])

= 3. Diseño de la red IoT (Pregunta 2)

== Topología y arquitectura de la red IoT

El ESP32 se conecta por Wi-Fi a la red local y abre un WebSocket con el backend FastAPI en la ruta #raw("/ws/iot", lang: "text"). En Push-to-Talk, mientras se mantiene presionado el botón, el ESP32 envía bloques binarios de audio PCM; también envía mensajes JSON para iniciar y terminar el turno. FastAPI reúne el audio, lo transcribe y procesa la consulta con los servicios de voz del proyecto. Después devuelve al nodo estados, texto o datos de imagen para que se muestren en la pantalla ST7789 (VoloFinal, 2026).

La respuesta hablada no se reproduce en el tótem: esta fase del nodo no tiene un parlante conectado. El backend sí puede generar audio para otros destinos, pero el circuito actual presenta la respuesta del tótem en pantalla.

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 3*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Elementos de la red y canales de comunicación]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Elemento*], [*Qué hace en este proyecto*], [*Comunicación real*]), [ESP32 del tótem], [Lee el pulsador y el INMP441; el diseño asigna al MAX4466 la referencia ambiental del filtrado por umbral. Muestra estados, texto e imágenes en la TFT.], [Se asocia a Wi-Fi y abre #raw("/ws/iot", lang: "text") como #raw("role=device", lang: "text"). Envía JSON y bloques binarios PCM.], [Router o punto de acceso], [Une el ESP32 y el equipo que ejecuta VoloBot en la red IP local.], [Wi-Fi entre el ESP32 y la LAN; TCP como transporte.], [Backend FastAPI], [Valida el token del dispositivo, recibe audio, llama los servicios de voz y responde al tótem.], [WebSocket #raw("/ws/iot", lang: "text"); HTTP para endpoints del dashboard y de visión.], [PostgreSQL + pgvector], [Almacena datos de la aplicación y soporta funciones de catálogo/RAG que usa el backend.], [Acceso interno desde FastAPI; no es una conexión directa del ESP32.], [Redis], [Servicio de apoyo usado por el backend para las funciones configuradas en el stack local.], [Acceso interno desde FastAPI; no es una conexión directa del ESP32.], [Dashboard web en navegador], [Presenta el panel IoT y observa eventos/dispositivos conectados.], [HTTP para cargar HTML/CSS/JavaScript y WebSocket de monitor hacia FastAPI.], [Cámara IP], [Entrega el flujo RTSP a VisionAI; está fuera de la carcasa del tótem.], [Video por la red local hacia VisionAI; no llega a FastAPI.], [Proceso VisionAI], [Detecta personas y clasifica cruces de una línea virtual como entrada o salida.], [Envía solo eventos JSON autenticados por HTTP a FastAPI.])]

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
+ La cámara IP entrega el video por RTSP a #raw("vision_ai", lang: "text"), que se ejecuta en un equipo local de la red. Una línea virtual sobre la imagen define la dirección: el cruce hacia abajo se registra como entrada (#raw("IN", lang: "text")) y hacia arriba como salida (#raw("OUT", lang: "text")). VisionAI envía los eventos por HTTP autenticado a #raw("/iot/events/people-count", lang: "text"); FastAPI los guarda en PostgreSQL y actualiza el dashboard. El flujo de video no se reenvía ni se almacena en FastAPI.

== Protocolos de comunicación y transporte utilizados

- *Wi-Fi y TCP/IP:* conectan el ESP32 a la LAN donde está disponible FastAPI.
- *WebSocket:* canal bidireccional #raw("/ws/iot", lang: "text"); el firmware transporta JSON de control y audio PCM binario, y recibe estados, texto e imágenes.
- *RTSP sobre TCP/IP:* transporta el flujo de la cámara IP al proceso local #raw("vision_ai", lang: "text").
- *HTTP:* carga el dashboard y permite a #raw("vision_ai", lang: "text") notificar saludos proactivos y conteos de personas.
- *Identificación y autenticación:* el ESP32 envía #raw("device_id", lang: "text") en la ruta y el token en el header #raw("X-Device-Token", lang: "text"); FastAPI compara el valor de forma segura antes de aceptar el WebSocket. El navegador usa una sesión con cookie #raw("HttpOnly", lang: "text") y #raw("SameSite=Strict", lang: "text"). El token no se inserta en el HTML ni en URLs.
- *Cifrado:* el despliegue remoto usa TLS mediante WSS en el puerto 443. En el entorno local configurado en el puerto 8001 se usa WS sin TLS, dentro de la red de pruebas.
- *Persistencia de visión:* se almacenan los eventos de entrada y salida y su fecha; el proceso de cámara analiza los cuadros localmente y no envía video a FastAPI.

El firmware envía pings periódicos y vuelve a conectar si pierde el WebSocket. Una interrupción durante la captura descarta el audio parcial. La fuente de cámara se entrega a VisionAI mediante #raw("VISION_CAMERA_SOURCE", lang: "text") o #raw("--camera", lang: "text"); las credenciales de la URL RTSP se mantienen fuera del código, del informe y de las capturas. El nodo usa #raw("X-Device-Token", lang: "text") y el dashboard una sesión de navegador.

== Configuración de red, conectividad y tolerancia a fallos

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 4*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Parámetros de conexión del nodo]]
#text(size: 8.5pt)[#table(columns: 2, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Parámetro*], [*Configuración del firmware*]), [Host del backend local], [#raw("192.168.0.8", lang: "text") actualmente; reemplazar por la IP LAN vigente si cambia], [Fuente de cámara IP], [Variable #raw("VISION_CAMERA_SOURCE", lang: "text"); URL RTSP suministrada al proceso VisionAI fuera del repositorio], [Puerto local], [#raw("8001", lang: "text")], [Ruta WebSocket], [#raw("/ws/iot", lang: "text")], [Identificador del nodo], [#raw("ESP32-TOTEM-01", lang: "text")], [Rol del cliente del tótem], [#raw("device", lang: "text")], [Rol del navegador de monitoreo], [#raw("monitor", lang: "text")], [Transporte remoto con TLS], [WSS por el puerto #raw("443", lang: "text")])]

La cámara IP entrega video a VisionAI para analizar cruces sobre una línea virtual; FastAPI recibe solo los eventos de entrada y salida. La fuente se configura mediante #raw("VISION_CAMERA_SOURCE", lang: "text") o el argumento #raw("--camera", lang: "text"); las credenciales de la URL RTSP se mantienen fuera del código y de las capturas. El nodo se autentica con #raw("X-Device-Token", lang: "text"), el dashboard usa una sesión de navegador y los conteos se respaldan en PostgreSQL. En la red local se emplea HTTP/WS; el despliegue remoto usa HTTPS/WSS.

= 4. Diseño de la base de datos (Pregunta 3)

== Tipo de base de datos elegida y justificación técnica

VoloBot utiliza PostgreSQL relacional para la información comercial y los eventos IoT, con pgvector para búsqueda semántica. Separa la información de comercio de los datos que alimentan la búsqueda semántica. #raw("ecommerce_db", lang: "text") guarda el catálogo, variantes, clientes potenciales, mensajes, pedidos y pagos QR. #raw("bot_rag_db", lang: "text") conserva embeddings de productos, historial conversacional y la cola de sincronización del RAG. Para que el proyecto también conserve actividad del nodo IoT, se añadieron a #raw("ecommerce_db", lang: "text") tres tablas relacionadas: #raw("iot_devices", lang: "text"), #raw("iot_events", lang: "text") e #raw("iot_measurements", lang: "text") (VoloFinal, 2026).

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 5*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Bases de datos y relaciones principales]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Base de datos*], [*Tablas existentes relevantes*], [*Relaciones principales*]), [#raw("ecommerce_db", lang: "text")], [#raw("products", lang: "text"), #raw("product_variants", lang: "text"), #raw("leads", lang: "text"), #raw("whatsapp_messages", lang: "text"), #raw("orders", lang: "text"), #raw("order_items", lang: "text"), #raw("bnb_qr_payments", lang: "text")], [Un producto tiene variantes; los mensajes pueden asociarse a un lead; una orden puede asociarse a un lead y contiene ítems vinculados con productos.], [#raw("bot_rag_db", lang: "text")], [#raw("product_embeddings", lang: "text"), #raw("chat_history", lang: "text"), #raw("orders_sync", lang: "text"), #raw("product_sync_queue", lang: "text")], [Conserva embeddings y colas de sincronización. #raw("product_id", lang: "text") vincula lógicamente registros con #raw("ecommerce_db", lang: "text"); al ser bases distintas, no hay una clave foránea entre ellas.])]

El flujo IoT combina eventos y mediciones. VisionAI procesa el video de la cámara IP y FastAPI persiste cada cruce de entrada o salida en #raw("iot_events", lang: "text"). Además, cada 15 segundos el firmware envía por WebSocket una acción #raw("TELEMETRY", lang: "text") con las lecturas disponibles: temperatura interna del ESP32 convertida a °C, señal Wi-Fi, memoria libre y pico de audio. FastAPI valida los valores y los registra en #raw("iot_measurements", lang: "text"); cuando la build de MicroPython no expone el RSSI, ese campo se omite. La temperatura corresponde al encapsulado del microcontrolador, que puede calentarse durante la operación, y no representa la temperatura ambiente. El audio de voz se procesa temporalmente para la conversación y no se guarda como archivo ni como transcripción en estas tablas IoT.

== Modelo entidad-relación y estructura de tablas, campos y colecciones

#figure(image("rag db.png", width: 100%), caption: [*Modelo entidad-relación de la base bot_rag_db.*])

#text(size: 9pt, style: "italic")[Nota. La definición SQL de #raw("product_embeddings", lang: "text") también incluye #raw("embedding vector(384)", lang: "text") y #raw("updated_at TIMESTAMP", lang: "text"), campos que no aparecen en la imagen exportada.]

#figure(image("eccomerce db.png", width: 100%), caption: [*Modelo entidad-relación de la base ecommerce_db.*])

== Evidencia de registros y extensión vectorial

Las capturas documentan datos visibles en las bases locales durante la revisión. En #raw("ecommerce_db", lang: "text") se observan productos, variantes y conversaciones; en #raw("bot_rag_db") se observan embeddings almacenados con el tipo #raw("vector", lang: "text"). La última captura muestra una función auxiliar de la extensión vector de PostgreSQL.

#figure(image("capturas db /image copy.png", width: 100%, height: 320pt, fit: "contain"), caption: [*Productos registrados en ecommerce_db.*])

#figure(image("capturas db /image.png", width: 100%, height: 320pt, fit: "contain"), caption: [*Variantes de productos con SKU, precio, stock, atributos e imagen.*])

#figure(image("capturas db /image copy 2.png", width: 100%, height: 320pt, fit: "contain"), caption: [*Conversaciones registradas en whatsapp_messages.*])

#figure(image("capturas db /image copy 3.png", width: 100%, height: 320pt, fit: "contain"), caption: [*Embeddings de productos almacenados en bot_rag_db con pgvector.*])

#figure(image("capturas db /image copy 4.png", width: 100%, height: 320pt, fit: "contain"), caption: [*Función auxiliar de la extensión vector en PostgreSQL.*])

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

Las tablas #raw("iot_devices", lang: "text"), #raw("iot_events", lang: "text") e #raw("iot_measurements", lang: "text") tienen Row Level Security (RLS) habilitado y forzado. Las políticas restringen la escritura del nodo al #raw("device_id", lang: "text") establecido en la transacción autenticada; el dashboard usa un rol separado de solo lectura. Las conexiones de FastAPI a PostgreSQL usan TLS 1.2 o superior y verifican el certificado local y el nombre del servicio #raw("postgres", lang: "text"). El proyecto no cifra tablas ni copias de seguridad en reposo; esa protección depende del cifrado del almacenamiento del host y de los respaldos.

+ *Mínimo privilegio:* FastAPI se conecta con el rol #raw("volito_app", lang: "text"), separado del administrador/propietario. No puede crear bases, roles o tablas. Para IoT, los permisos se delegan a #raw("volito_iot_node", lang: "text") (escrituras del nodo) y #raw("volito_iot_dashboard", lang: "text") (lectura del panel); ninguno tiene inicio de sesión propio.
+ *RLS por dispositivo:* #raw("003_iot_rls.sql", lang: "text") habilita y fuerza RLS. El repositorio ejecuta las escrituras con el rol de nodo y configura #raw("volito.device_id", lang: "text") dentro de la misma transacción, tras validar el token. El panel obtiene conteos con el rol de lectura. El backend es de confianza porque establece ese contexto; RLS añade una barrera ante consultas accidentales o fuera del alcance del nodo.
+ *Autenticación y sesiones:* el ESP32 y #raw("vision_ai", lang: "text") usan #raw("X-Device-Token", lang: "text") o #raw("X-IoT-Token", lang: "text"); las rutas administrativas exigen sesión. Los tokens no viajan en URLs. La cookie de sesión firmada es #raw("HttpOnly", lang: "text"), #raw("SameSite=Strict", lang: "text"), #raw("Secure", lang: "text") bajo HTTPS y dura 12 horas. Las escrituras con cookie validan origen; el acceso limita intentos a cinco por minuto y dirección IP en el proceso local.
+ *Secretos:* el arranque genera credenciales aleatorias de aplicación, dispositivo y dashboard. #raw(".env", lang: "text") y #raw("firmware/device_secrets.py", lang: "text") tienen permisos restringidos y están excluidos de Git. El token del ESP32 debe volver a cargarse al rotarlo.
+ *Validación e inyección SQL:* Pydantic y el repositorio validan datos, límites y metadatos; PostgreSQL aplica claves foráneas, #raw("CHECK", lang: "text") y tipos. Las consultas usan parámetros de #raw("asyncpg", lang: "text") (#raw("$1", lang: "text"), #raw("$2", lang: "text"), …), sin concatenar entradas en SQL.
+ *TLS de PostgreSQL:* el entorno local exige TLS 1.2 o superior y verifica el certificado para FastAPI, el worker y el bootstrap. El certificado público está en un volumen de solo lectura; la clave privada usa un volumen separado que no se monta en la aplicación. En producción se debe reemplazar el certificado local autofirmado por uno emitido por una autoridad certificadora.
+ *Superficie y minimización:* PostgreSQL y Redis se publican solo en #raw("127.0.0.1", lang: "text"); el servicio local queda expuesto a la LAN para el ESP32. El panel y el nodo usan HTTP/WS sin TLS en esta configuración local, por lo que fuera de la red de pruebas se requiere HTTPS/WSS. El backend limita el buffer de audio a 1 MiB. Las tablas IoT no almacenan audio, video, tokens ni transcripciones.

El cifrado TLS de la base protege el tráfico entre contenedores; no cifra los datos de PostgreSQL ni las copias de seguridad en reposo. La protección en reposo depende del cifrado del almacenamiento del host y de los respaldos. El rate limit local vive en memoria por proceso; el repositorio no configura una purga automática para mensajes, eventos y mediciones.

= 5. Diseño del Front End (Pregunta 4)

== Arquitectura y tecnologías utilizadas en la interfaz web

El frontend activo es una interfaz web de HTML, CSS y JavaScript nativo. FastAPI entrega la pantalla de acceso y el panel autenticado; la plantilla principal está en #raw("backend/templates/dashboard.html", lang: "text"), los estilos en #raw("backend/static/css/dashboard.css", lang: "text") y la lógica en #raw("backend/static/js/dashboard.js", lang: "text"). El archivo #raw("dashboard-security.js", lang: "text") gestiona el envío de CSRF y las acciones permitidas del navegador. El backend y el panel comparten origen, y la cookie de sesión no se expone al JavaScript (VoloFinal, 2026).

La estructura separa presentación, estilos, interacciones y endurecimiento del navegador. FastAPI sirve esos recursos desde el mismo origen que las rutas de la API.

== Estructura de vistas, navegación y experiencia de usuario (UI/UX)

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 9*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Vistas del panel e integración con el backend]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Vista*], [*Qué permite hacer*], [*Integración principal*]), [*Inicio*], [Ver ventas, conversión, tótems, entradas/salidas, embudo, ingresos semanales, productos y actividad reciente.], [#raw("GET /iot/dashboard/metrics", lang: "text") y #raw("/iot/events/people-count", lang: "text"); refresco cada ocho segundos.], [*Control del bot*], [Enviar consultas, dictar por micrófono, escuchar PCM, probar estados, proyectar productos y QR, y administrar el proveedor BYOK.], [#raw("/iot/simulate/...", lang: "text"), #raw("/iot/voice-turn", lang: "text"), #raw("/iot/confirm-payment", lang: "text"), #raw("/iot/llm-config", lang: "text") y #raw("/ws/iot?role=monitor", lang: "text").], [*Dispositivos IoT*], [Consultar ESP32 y monitores conectados, señal Wi-Fi, temperatura, memoria y periféricos; ejecutar prueba de pantalla o audio.], [#raw("/iot/dashboard/metrics", lang: "text"), #raw("/iot/status", lang: "text") y eventos simulados.], [*Ventas y QR*], [Filtrar órdenes, consultar cliente y productos, cambiar estado, ver el QR y proyectar el QR real en los dispositivos conectados.], [API de órdenes y #raw("POST /iot/project/order-qr", lang: "text").], [*Productos*], [Buscar, crear, editar y eliminar productos; mantener variantes, stock e imágenes; ver una previsualización 240×240, probar el producto en el tótem y forzar sincronización RAG.], [API administrativa de productos, Cloudinary y sincronización RAG.], [*Alertas*], [Consultar eventos operativos recientes, nivel, tiempo y módulo.], [Alertas reales incluidas en las métricas.])]

El panel incluye estados de carga y vacío, notificaciones, búsqueda, formularios con variantes y modales de órdenes/QR. Los textos dinámicos se escapan antes de insertarlos en el DOM; las acciones se despachan mediante una lista permitida de funciones, sin evaluar código recibido de la API. El diseño se adapta a pantallas pequeñas y mantiene controles accesibles por teclado.

== Integración con autenticación y control de acceso de usuarios

+ *Autenticación de servidor:* la sesión se almacena en una cookie firmada, #raw("HttpOnly", lang: "text") y #raw("SameSite=Strict", lang: "text"); se marca #raw("Secure", lang: "text") cuando se usa HTTPS. FastAPI valida la sesión en cada ruta protegida; la interfaz no sustituye esa autorización.
+ *CSRF y origen:* el JavaScript lee la cookie #raw("XSRF-TOKEN", lang: "text") y agrega #raw("X-XSRF-TOKEN", lang: "text") en las escrituras del mismo origen. FastAPI comprueba que coincidan cookie, encabezado y firma vinculada a la sesión, y exige un #raw("Origin", lang: "text") exacto. El login usa un token anónimo que se rota al crear la sesión; el logout usa #raw("POST", lang: "text") protegido.
+ *Política de contenido:* el panel usa una CSP sin #raw("unsafe-inline", lang: "text") ni #raw("unsafe-eval", lang: "text"). Los scripts y hojas de estilo se sirven desde el mismo origen; el estilo inline del formulario de acceso lleva un nonce. Se restringen conexiones al backend/WebSocket y a la carga de Cloudinary, y se desactivan objetos y formularios externos.
+ *Cabeceras:* se configuran #raw("X-Content-Type-Options", lang: "text"), #raw("X-Frame-Options", lang: "text"), #raw("Referrer-Policy", lang: "text"), #raw("Permissions-Policy", lang: "text"), #raw("Cross-Origin-Opener-Policy", lang: "text"), #raw("Cross-Origin-Resource-Policy", lang: "text") y #raw("X-Permitted-Cross-Domain-Policies", lang: "text"); las rutas del panel y de administración deshabilitan caché.
+ *WebSocket:* el monitor del navegador necesita la cookie de sesión y un #raw("Origin", lang: "text") con esquema y host coincidentes. El nodo ESP32 mantiene su autenticación separada mediante el token del dispositivo.
+ *CORS:* se quitó la política #raw("*", lang: "text"); el panel trabaja en el mismo origen. Cloudinary recibe la imagen sin cookies ni credenciales del dashboard.
+ *Manejo de datos:* el JavaScript escapa texto dinámico y permite solo URLs locales o #raw("https", lang: "text") para imágenes externas. La carga de imágenes valida tipo y tamaño en el navegador (PNG, JPEG, WebP o AVIF; máximo 8 MiB) y obtiene la configuración de Cloudinary desde una ruta protegida, sin credenciales del dashboard ni cookies en la solicitud externa. Esa validación del cliente es inicial: FastAPI, PostgreSQL y el preset de Cloudinary deben conservar sus propias reglas.

El despliegue local continúa usando HTTP/WS para facilitar la conexión del dispositivo en la LAN; una publicación pública debe usar HTTPS/WSS. La directiva CSP permite HTTPS para imágenes del catálogo porque el proyecto admite direcciones de imagen guardadas en productos; no habilita esas direcciones como scripts ni como destinos de conexión.

== Diseño responsivo y manejo de estados en el cliente

La interfaz adapta su navegación a pantallas pequeñas y presenta estados de carga, vacío y error. Los formularios incluyen etiquetas, validación inicial y mensajes de resultado. La autorización se comprueba en FastAPI, no solo en la interfaz del navegador.

== Evidencia visual de las vistas del panel

Las capturas siguientes muestran las vistas principales del frontend en el entorno local: operación del tótem, dispositivos IoT, ventas, catálogo y alertas. Los indicadores visibles corresponden al estado y los datos presentes al momento de tomar cada captura.

#figure(image("capturas del front /image copy.png", width: 100%, height: 255pt, fit: "contain"), caption: [*Vista de control del bot y del tótem físico.*])

#figure(image("capturas del front /image copy 3.png", width: 100%, height: 255pt, fit: "contain"), caption: [*Vista de ventas y consulta de órdenes.*])

#figure(image("capturas del front /image copy 6.png", width: 100%, height: 255pt, fit: "contain"), caption: [*Vista del catálogo, variantes y sincronización RAG.*])

#figure(image("capturas del front /image copy 7.png", width: 100%, height: 255pt, fit: "contain"), caption: [*Vista del centro de alertas y auditoría operativa.*])

= 6. Back End (Pregunta 5)

== Arquitectura del servidor y servicios API REST

El servidor está desarrollado con FastAPI y Python. La aplicación registra los routers de IoT y administración, y separa las consultas y operaciones en servicios y repositorios. PostgreSQL almacena la información comercial y los eventos IoT; una segunda base mantiene los datos del RAG, y Redis presta servicios internos. El navegador consume la API bajo el mismo origen que sirve la interfaz HTML/CSS/JavaScript. El ESP32 transmite el audio y los mensajes de control por el WebSocket #raw("/ws/iot", lang: "text"); este canal mantiene la interacción de voz en tiempo real y no es una ruta REST (VoloFinal, 2026).

== Endpoints implementados para recepción, consulta y gestión

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 10*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Endpoints principales del Back End]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Método y ruta*], [*Función en el proyecto*], [*Autorización*]), [GET #raw("/iot/dashboard/metrics", lang: "text")], [Agrega métricas comerciales y estado de los tótems para el dashboard.], [Sesión válida del dashboard.], [POST #raw("/iot/events/people-count", lang: "text")], [Valida un evento #raw("IN", lang: "text") o #raw("OUT", lang: "text"), lo guarda como evento IoT y difunde el conteo actualizado.], [Token IoT en cabecera.], [GET #raw("/iot/events/people-count", lang: "text")], [Consulta el historial persistido y devuelve entradas, salidas y ocupación estimada.], [Sesión válida del dashboard.], [POST #raw("/iot/proactive-greeting", lang: "text")], [Solicita un saludo proactivo al tótem desde el proceso de visión.], [Token IoT en cabecera.], [GET/POST #raw("/api/admin/products", lang: "text"); PUT/DELETE #raw("/api/admin/products/{id}", lang: "text")], [Consulta y administra productos y variantes; las operaciones de catálogo disparan la sincronización RAG correspondiente.], [Sesión; las escrituras también requieren origen y token CSRF válidos.], [GET #raw("/api/admin/orders", lang: "text") y PATCH #raw("/api/admin/orders/{id}/status", lang: "text")], [Consulta órdenes, filtra y cambia el estado operativo de una orden.], [Sesión; PATCH requiere origen y token CSRF válidos.], [WebSocket #raw("/ws/iot", lang: "text")], [Transporta audio y mensajes de control entre el ESP32, FastAPI y el monitor del dashboard.], [Token de dispositivo para #raw("role=device", lang: "text"); sesión y origen coincidente para #raw("role=monitor", lang: "text").])]

El evento #raw("POST /iot/events/people-count", lang: "text") recibe los cruces de la cámara IP. La telemetría numérica del ESP32 se transmite por el mismo WebSocket #raw("/ws/iot", lang: "text") mediante la acción #raw("TELEMETRY", lang: "text"); el backend valida cada métrica, la persiste en #raw("iot_measurements", lang: "text") y responde con #raw("TELEMETRY_ACK", lang: "text"). El firmware envía estas lecturas cada 15 segundos: temperatura interna aproximada del chip, memoria libre, pico de audio y señal Wi-Fi si está disponible.

La interfaz del navegador consume las rutas REST del mismo servidor. En particular, el dashboard consulta las métricas y los conteos mediante #raw("GET /iot/dashboard/metrics", lang: "text") y #raw("GET /iot/events/people-count", lang: "text"); el catálogo recupera productos desde la API administrativa. Para el dispositivo físico, la comunicación continua usa WebSocket: esta elección permite transportar audio binario, acciones JSON y lecturas de telemetría en el mismo canal bidireccional.

== Evidencia de comunicación y respuestas del servidor

Las capturas de las herramientas de desarrollo del navegador muestran solicitudes de métricas, conteo de personas y recursos del catálogo, junto con las respuestas JSON recibidas. La consola del monitor WebSocket registra la conexión al gateway, tramas PCM, mensajes de estado y la proyección de un producto al tótem. En conjunto, estas evidencias permiten seguir el recorrido desde la interfaz hasta FastAPI y de vuelta al cliente.

#figure(image("capturas del front /image copy 8.png", width: 100%, height: 245pt, fit: "contain"), caption: [*DevTools: respuestas JSON de métricas y conteo de personas del dashboard.*])

#figure(image("capturas del front /image copy 9.png", width: 100%, height: 245pt, fit: "contain"), caption: [*DevTools: solicitudes del catálogo y respuesta de los recursos de productos.*])

#figure(image("capturas del front /image copy 5.png", width: 100%, height: 245pt, fit: "contain"), caption: [*Consola del monitor WebSocket con recepción PCM, estados y proyección de producto.*])

== Lógica de negocio, validación y seguridad en el servidor

FastAPI procesa las consultas de voz, coordina los servicios de conversación, productos, RAG, pagos y síntesis, y construye las métricas del dashboard. El repositorio IoT persiste eventos con consultas parametrizadas. Los cuerpos JSON de conteo se validan con Pydantic: se limita el identificador de dispositivo, se aceptan únicamente las direcciones #raw("IN", lang: "text") y #raw("OUT", lang: "text"), y se rechazan campos inesperados.

- La identidad del dispositivo se valida con el token en #raw("X-Device-Token", lang: "text") o #raw("X-IoT-Token", lang: "text"); los valores se comparan de forma segura y nunca se envían en la URL.
- Las rutas administrativas requieren cookie de sesión firmada. Las operaciones de escritura verifican origen y CSRF; la sesión usa #raw("HttpOnly", lang: "text"), #raw("SameSite=Strict", lang: "text") y #raw("Secure", lang: "text") cuando hay HTTPS.
- La SPA y la API se sirven bajo el mismo origen; no se habilita CORS con comodín. Si el frontend se separa del servidor, se deben autorizar explícitamente los orígenes permitidos.
- Las credenciales y tokens se leen de variables de entorno o del archivo local de secretos del dispositivo, excluido de Git. Las consultas SQL son parametrizadas y los permisos de ejecución usan un rol separado del propietario de la base.
- El inicio de sesión limita intentos y el servidor envía cabeceras CSP y de protección del navegador.

== Manejo de errores y códigos de respuesta HTTP

El backend devuelve #raw("400", lang: "text") ante JSON inválido, #raw("401", lang: "text") cuando falta una sesión, #raw("403", lang: "text") ante token CSRF u origen no autorizado, #raw("404", lang: "text") para recursos inexistentes, #raw("422", lang: "text") ante campos o valores que no cumplen la validación y #raw("503", lang: "text") cuando no se puede persistir o consultar el conteo IoT. Los errores inesperados de las rutas de catálogo y órdenes se registran en el servidor y se responden como #raw("500", lang: "text").

El endpoint #raw("/health", lang: "text") informa si el proceso está activo; #raw("/health/ready", lang: "text") consulta PostgreSQL y Redis para indicar si las dependencias están disponibles. Las capturas de DevTools y del monitor WebSocket documentan las respuestas del dashboard, la consulta del catálogo y el intercambio de mensajes del sistema durante la ejecución local.

= 7. Dashboard (Pregunta 6)

== Diseño estructural del panel y distribución de métricas

#figure(image("daborad arquitectura.png", width: 100%, height: 390pt, fit: "contain"), caption: [*Arquitectura y comunicación del dashboard.*])

El dashboard de VoloBot presenta en una sola interfaz el rendimiento comercial, la actividad de clientes y el estado de los dispositivos IoT. La vista de dispositivos muestra la última lectura reportada de temperatura interna del ESP32, señal Wi-Fi y memoria libre; el pico de audio queda disponible en el registro persistido de mediciones. La interfaz visual está implementada con *HTML, CSS y JavaScript nativo*; el backend *FastAPI, escrito en Python*, consulta y consolida los datos para la aplicación. El navegador utiliza las API del mismo servidor y recibe actualizaciones en vivo por WebSocket (VoloFinal, 2026).

La pantalla inicial organiza tarjetas de ventas, mensajes por venta, conversión, tótems conectados y conteos de entrada, salida y aforo. Debajo presenta el embudo conversacional, productos destacados, rendimiento semanal, estado de dispositivos IoT y alertas recientes. La captura evidencia cómo se distribuyen los indicadores y qué información operativa puede revisar el administrador.

El dashboard se protege con la sesión autenticada del panel. FastAPI comprueba la sesión en las rutas de métricas; el WebSocket del monitor requiere una sesión válida y un origen coincidente. JavaScript maneja la presentación y no sustituye la autorización del servidor.

#figure(image("capturas del front /image.png", width: 100%, height: 300pt, fit: "contain"), caption: [*Vista general del dashboard con indicadores comerciales y estado IoT.*])

#figure(image("capturas del front /image copy 2.png", width: 100%, height: 300pt, fit: "contain"), caption: [*Vista de diagnóstico IoT con estado del ESP32, lecturas y periféricos.*])

#figure(image("capturas restantes /dachboar nuevo.png", width: 100%, height: 300pt, fit: "contain"), caption: [*Flota de dispositivos IoT con telemetría de ruido ambiente y temperatura interna del ESP32.*])

== Visualización de datos históricos y en tiempo real

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 14*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Indicadores y visualizaciones del dashboard]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Indicador o vista*], [*Dato que representa*], [*Fuente y utilidad*]), [*Ventas completadas*], [Cantidad de órdenes pagadas.], [#raw("orders", lang: "text") en #raw("ecommerce_db", lang: "text"); permite observar compras concluidas.], [*Ingresos cobrados*], [Suma del total de órdenes pagadas.], [#raw("orders", lang: "text") en PostgreSQL; resume el ingreso registrado por la aplicación.], [*Mensajes por venta*], [Mensajes registrados en relación con órdenes pagadas.], [#raw("whatsapp_messages", lang: "text") y #raw("orders", lang: "text"); aproxima la interacción comercial necesaria para concretar una venta.], [*Conversión de compra*], [Órdenes pagadas respecto a los leads registrados, en porcentaje.], [Tablas de leads y órdenes; ayuda a observar qué parte de los contactos termina comprando.], [*Tótems operativos*], [Conexiones de dispositivos físicos activas en el gestor IoT.], [Estado de las conexiones WebSocket; permite advertir si el nodo está conectado.], [*Entradas, salidas y ocupación estimada*], [Conteo de personas que entraron, salieron y diferencia entre ambos conteos.], [Eventos de conteo registrados por el flujo de visión IoT; facilita observar el flujo del local.], [*Ingresos de los últimos siete días*], [Serie diaria de ventas cobradas representada como gráfico de línea SVG.], [Órdenes pagadas en PostgreSQL; permite comparar visualmente los días del período.], [*Embudo de conversión*], [Leads/conversaciones, mensajes, órdenes y ventas pagadas.], [Agregación de leads, mensajes y órdenes; muestra las etapas del proceso comercial.], [*Productos destacados*], [Productos ordenados por unidades vendidas y órdenes asociadas.], [Catálogo y #raw("order_items", lang: "text"); ayuda a identificar productos con actividad comercial.], [*Órdenes recientes y alertas*], [Últimas compras y avisos como pagos pendientes o ausencia de dispositivos conectados.], [Órdenes de PostgreSQL y estado operativo del backend/gestor IoT.])]

La configuración local establece #raw("DEMO_ENRICHED_METRICS=false", lang: "text"), por lo que los KPI principales no se incrementan con los totales de demostración enriquecida. La aplicación necesita registros en la base de datos para que las cifras representen actividad del sistema. Cuando el catálogo está vacío, el servicio devuelve una tarjeta general de estado vacío; esta respuesta no se contabiliza como una venta. El estado de conexión se mantiene en memoria mientras el proceso está activo. Las mediciones periódicas del ESP32 también se guardan en #raw("iot_measurements", lang: "text"), separadas de los registros comerciales.

== Actualización dinámica de lecturas procedentes de los nodos IoT

#figure(image("secucia de actulizacion del dashboard.png", width: 100%), caption: [*Secuencia de actualización de métricas y eventos del dashboard.*])

Al abrir el resumen, #raw("dashboard.js", lang: "text") ejecuta de inmediato dos consultas protegidas: #raw("GET /iot/dashboard/metrics", lang: "text") y #raw("GET /iot/events/people-count", lang: "text"). Después repite la consulta cada *ocho segundos*. La conexión WebSocket separada del dashboard permite observar eventos y cambios del tótem sin esperar al siguiente sondeo de métricas. El endpoint admite los parámetros #raw("range", lang: "text") y #raw("totem", lang: "text"), pero la vista actual presenta el período de siete días predeterminado y no ofrece selectores de fecha o tótem en el resumen.

Las cifras agregadas de negocio provienen de PostgreSQL cuando el pool está disponible. El panel combina el estado de conexión en memoria con las mediciones actuales del dispositivo; el historial numérico de temperatura del chip, señal Wi-Fi, memoria libre y pico de audio queda persistido en PostgreSQL.

La vista de visión artificial y aforo presenta el flujo de la cámara procesado por VisionAI, la línea virtual, los conteos de entrada y salida y la alerta de proximidad. El navegador permite iniciar o detener la vista en vivo desde el dashboard.

#figure(image("capturas restantes /vision arti.png", width: 100%, height: 300pt, fit: "contain"), caption: [*Vista de visión artificial y aforo: cámara, línea virtual y conteos IN/OUT.*])

== Interactividad, filtros, rangos de fecha y manejo de errores

El resumen consulta las métricas cada ocho segundos y recibe eventos IoT por WebSocket. La API acepta filtros de período y tótem, mientras que la vista de resumen utiliza el período predeterminado de siete días. La simulación y el control del tótem están en su vista específica; durante la carga, el panel presenta un indicador de progreso.

= 8. Maquetado del Proyecto (Pregunta 7)

== Diseño físico y estructural de la maqueta o prototipo funcional

El maquetado organiza el circuito como un tótem de escritorio de líneas rectas, con panel frontal plano, bandeja interior y tapa posterior desmontable. La carcasa se dimensiona en aproximadamente 260 mm de ancho, 250 mm de alto y 130 mm de fondo para reservar espacio a la protoboard, el ESP32, la pantalla, los micrófonos y el cableado. El diseño deja accesibles el botón, la pantalla y el puerto USB.

El panel frontal ubica la pantalla ST7789 y el botón Push-to-Talk; una abertura acústica queda alineada con el INMP441, orientado hacia la persona. El MAX4466 se fija en un lateral con una abertura independiente para captar el ruido de referencia. La bandeja aloja la protoboard completa y mantiene el ESP32 separado, como en el Fritzing. La cámara IP se instala fuera de la carcasa y se orienta hacia la zona de paso; VisionAI clasifica los cruces de una línea virtual como entradas o salidas.

#figure(image("propuesta_carcasa_volobot.svg", width: 100%, height: 360pt, fit: "contain"), caption: [*Diseño estructural de la carcasa, la distribución interna y la cámara IP externa.*])

La estructura usa una caja prismática de foamboard de 5 mm o acrílico, cortes rectos y tapa posterior desmontable con tornillos. El panel frontal aloja la pantalla, la rejilla del INMP441 y el pulsador; el MAX4466 se ubica en un lateral con una entrada acústica propia. Separadores mantienen la protoboard y el ESP32 en su posición sin cubrir filas ni rieles. Un canal guía el cableado hacia el USB y las ranuras inferiores facilitan la ventilación. La cámara IP queda fuera de la carcasa, orientada a la zona de paso y conectada a la red local.

#pagebreak()
== Distribución e integración de los componentes electrónicos

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 16*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Distribución funcional de los componentes en la maqueta]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Elemento*], [*Ubicación y fijación*], [*Relación con el circuito*]), [Carcasa], [Tótem de escritorio con panel frontal, bandeja inferior y tapa posterior removible.], [Protege los módulos y permite servicio sin alterar el diagrama Fritzing.], [Pantalla ST7789], [Fijada detrás de una abertura en la parte superior del frente.], [SPI a GPIO18, GPIO23, GPIO21 y GPIO27; alimentación de 3,3 V.], [INMP441], [Detrás de una rejilla frontal orientada al usuario.], [Captura principal de voz por I2S: GPIO32, GPIO25 y GPIO33.], [MAX4466], [Fijado en un lateral con abertura acústica independiente.], [OUT a GPIO34; referencia de ambiente para la compuerta digital de audio.], [Pulsador], [Montado en el frente, debajo de la pantalla.], [GPIO13 y GND con pull-up interno.], [Protoboard completa], [Sujeta en la bandeja interior sin cubrir orificios ni rieles.], [Conserva la distribución y conexiones del Fritzing.], [ESP32 DevKit], [En soporte independiente junto a la protoboard; USB accesible por detrás.], [Mantiene el controlador separado y facilita la programación.], [Cámara IP], [Instalada fuera del tótem y orientada a la zona de paso.], [RTSP/IP hacia VisionAI; línea virtual para clasificar IN/OUT.], [Cableado y alimentación], [Canal lateral, sujeción interna y ventilación inferior.], [USB de 5 V al ESP32; módulos alimentados según el pinout.])]

== Integración del ensamblaje y pruebas funcionales

El montaje documentado conserva la distribución del circuito Fritzing: una protoboard completa, el ESP32 separado, pantalla ST7789, INMP441, MAX4466 y pulsador. La cámara IP se instala como unidad externa. El recorrido de validación contempla activar Push-to-Talk, enviar audio al backend, recibir la respuesta y comprobar su presentación en pantalla; para visión, verificar que un cruce de la línea virtual genere un evento de entrada o salida y actualice el dashboard. La evidencia de comunicación del backend y del panel se presenta en las secciones 6 y 7.

#figure(image("verdadro dograma del circuito .png", width: 100%, height: 300pt, fit: "contain"), caption: [*Montaje lógico del prototipo en Fritzing, con el ESP32 separado y los módulos conectados a la protoboard.*])

== Evidencia fotográfica del prototipo físico

Las fotografías muestran el montaje real dentro de la carcasa de cartón y la vista frontal del tótem ensamblado. En el interior se observan la protoboard y el cableado; en el frente quedan visibles la pantalla y el pulsador.

#figure(image("capturas restantes /maqueta fisica.png", width: 100%, height: 300pt, fit: "contain"), caption: [*Vista interior de la maqueta física, con protoboard, cableado y componentes dentro de la carcasa.*])

#figure(image("capturas restantes /maqueta fisica 2 .png", width: 100%, height: 300pt, fit: "contain"), caption: [*Vista frontal del tótem ensamblado, con pantalla TFT y pulsador accesible.*])

= 9. Política de privacidad web (Pregunta 8)

== Alcance y propósito de las políticas de privacidad

La política de privacidad está integrada en la aplicación web y disponible para consulta desde la interfaz de VoloBot. Define el tratamiento de los datos del panel, las consultas por voz, las operaciones comerciales, la telemetría y el conteo de personas con cámara IP. Su contenido toma como referencias el derecho a la privacidad e intimidad reconocido por la Constitución Política del Estado, la disposición sobre protección de datos personales del artículo 56 del Reglamento aprobado por el Decreto Supremo N.º 1793 y las posibilidades de acceso, rectificación u objeción descritas en el artículo 58 de la Ley N.º 254. La Ley N.º 164 aporta el marco general de telecomunicaciones y TIC (Estado Plurinacional de Bolivia, 2009, art. 21; Estado Plurinacional de Bolivia, 2011; Estado Plurinacional de Bolivia, 2012, art. 58; Estado Plurinacional de Bolivia, 2013, art. 56).

VoloBot/DarkoSync es un sistema de asistencia comercial con un tótem IoT y un panel web administrativo. La política identifica al equipo o institución operadora como responsable del tratamiento y presenta el canal institucional de contacto disponible desde la aplicación para solicitudes de los usuarios.

La política se aplica al panel administrativo, las consultas por voz del tótem, el catálogo y las órdenes, el conteo de personas mediante cámara IP y las integraciones externas que habilite la instalación. La interfaz permite consultarla y acceder a la información sobre las finalidades, la conservación, las medidas de seguridad y los derechos de los usuarios.

#figure(image("capturas restantes /poiticas.png", width: 100%, height: 300pt, fit: "contain"), caption: [*Política de privacidad publicada en la interfaz web de VoloBot.*])

== Tipos de datos recopilados y finalidad del tratamiento

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 18*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Datos tratados y finalidades]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Categoría*], [*Datos que aparecen en la implementación*], [*Finalidad*]), [*Cuenta del panel*], [Usuario de administración y cookie de sesión firmada; cookie CSRF del navegador.], [Autenticar al personal y proteger las operaciones del dashboard.], [*Voz del tótem*], [Audio PCM durante la consulta; texto transcrito; respuesta del asistente; identificador del dispositivo y tamaño/duración del audio del turno.], [Atender la consulta, consultar productos y devolver una respuesta al tótem.], [*Conversaciones por WhatsApp, si se habilitan*], [Número de WhatsApp, nombre cuando se recibe, contenido del mensaje, respuesta del asistente y conteo de interacciones.], [Responder consultas y conservar el contexto operativo de atención.], [*Compras y pagos*], [Productos, cantidades, total, estado, método, vínculo con un lead, datos de invitado cuando existan y referencias/metadatos del QR o pago.], [Crear y gestionar órdenes, mostrar el QR y actualizar el estado del pago. El esquema no incluye campos para almacenar número de tarjeta o contraseña bancaria.], [*Eventos IoT y aforo*], [Identificador del nodo, conexión/desconexión, inicio/fin de voz, cantidad/tipo de evento y fecha; entradas y salidas detectadas por la cámara IP.], [Operar dispositivos, calcular conteos y mostrar actividad en el dashboard.], [*Telemetría técnica del nodo*], [Temperatura interna aproximada del ESP32, señal Wi-Fi cuando la build la expone, memoria libre y pico de audio; cada registro incluye dispositivo y fecha de medición.], [Diagnóstico del nodo. El firmware envía la acción #raw("TELEMETRY", lang: "text") cada 15 segundos y FastAPI valida y persiste los valores disponibles en #raw("iot_measurements", lang: "text"). La lectura térmica representa el microcontrolador, no el ambiente.], [*Imagen de productos*], [Archivo de imagen que el administrador carga para el catálogo.], [Mostrar y optimizar imágenes de productos. La carga se realiza a Cloudinary si la integración está configurada.], [*Datos de navegación del navegador*], [Solicitudes HTTP, dirección IP y datos técnicos que puedan registrar el servidor o el proxy.], [Entregar el panel, prevenir abusos y diagnosticar errores. La retención de logs depende de la configuración del entorno.])]

El tótem opera por defecto en modo Push-to-Talk. El firmware empieza a capturar mientras se mantiene presionado el botón y termina el turno al soltarlo, con un máximo de 25 segundos. El backend acumula temporalmente el audio en memoria, con un límite de 1 MiB, vacía el búfer al finalizar la captura y lo usa para solicitar transcripción a Gemini. El audio crudo no se escribe como archivo ni en las tablas de eventos IoT.

La transcripción y la respuesta del asistente sí se registran en #raw("whatsapp_messages", lang: "text") para el flujo del tótem. Además, el servicio registra actualmente la transcripción completa en el log de la aplicación. Por ello, la política no debe afirmar que las conversaciones son completamente efímeras o que no aparecen en logs.

La cámara IP entrega su flujo de video al proceso #raw("vision_ai", lang: "text"), que realiza el análisis local; no se envía el video a FastAPI ni se encontró una operación que guarde imágenes o clips. El backend recibe eventos de entrada/salida con identificador de dispositivo, dirección del cruce y fecha, no el video ni el ID interno de seguimiento de cada persona. Si la cámara se instala en un local, se debe informar visiblemente a las personas antes de activar el conteo.

En el simulador del panel, el dictado del navegador solo se inicia cuando el operador elige “Dictar por micrófono”. El navegador produce texto para la consulta; el proyecto no debe prometer que el audio del dictado se procesa solo localmente, porque el proveedor del reconocimiento lo determina el navegador.

== Almacenamiento, retención y medidas de protección

#block(above: 8pt, below: 2pt)[#text(size: 8.5pt)[*Tabla 19*]]
#block(below: 4pt)[#text(size: 8.5pt, style: "italic")[Almacenamiento y conservación observada]]
#text(size: 8.5pt)[#table(columns: 3, inset: 4pt, stroke: 0.4pt + rgb("#c8d1d7"), table.header([*Información*], [*Dónde se procesa o guarda actualmente*], [*Conservación observada*]), [Audio crudo del tótem], [Búfer temporal en memoria del backend; después se envía al servicio de transcripción configurado.], [El búfer se vacía al cerrar el turno; no hay archivo de audio guardado por el backend. La retención del proveedor de transcripción depende de sus condiciones y no está controlada por este repositorio.], [Texto de la conversación], [PostgreSQL (#raw("whatsapp_messages", lang: "text")); contexto reciente en Redis; copia limitada en memoria del proceso.], [Redis conserva hasta seis mensajes por 24 horas; la memoria se pierde al reiniciar el proceso. PostgreSQL y los logs no tienen una tarea automática de eliminación configurada en el proyecto.], [Leads, órdenes y pagos], [PostgreSQL (#raw("ecommerce_db", lang: "text")).], [No se encontró una política de borrado automático en el repositorio. Se mantienen hasta una eliminación manual o una política de base de datos que se defina.], [Eventos y dispositivos IoT], [PostgreSQL (#raw("iot_devices", lang: "text"), #raw("iot_events", lang: "text") y #raw("iot_measurements", lang: "text")).], [No se encontró una tarea de purga o vencimiento; los eventos permanecen hasta su eliminación manual o política futura. El esquema IoT no almacena audio, video ni transcripciones.], [Sesión administrativa], [Cookie de sesión del navegador.], [La sesión tiene duración máxima de 12 horas; cerrar sesión elimina las cookies.], [Logs del servidor], [Salida del proceso y del entorno de despliegue.], [El proyecto no fija un plazo; depende del host o sistema de logging. Actualmente puede incluir transcripciones y datos de contacto en algunas rutas.])]

El audio transcrito puede enviarse a Google Gemini para reconocimiento de voz. El texto de consulta y el contexto necesario para responder pueden enviarse a DeepSeek o Gemini, según la configuración y el proveedor alternativo activado. La síntesis de voz puede usar ElevenLabs y mecanismos de respaldo de voz configurados por el proyecto. Si están habilitados los módulos correspondientes, WhatsApp/Meta recibe mensajes para su entrega, BNB procesa la solicitud de QR/pago y Cloudinary recibe imágenes de productos. Antes de una operación real, se deben informar los proveedores efectivamente activos y revisar sus condiciones de tratamiento y retención; el proyecto no puede garantizar las políticas internas de esos terceros.

- El dashboard requiere inicio de sesión. La cookie de sesión es #raw("HttpOnly", lang: "text"), #raw("SameSite=Strict", lang: "text") y se marca #raw("Secure", lang: "text") cuando la solicitud llega por HTTPS; vence a las 12 horas.
- Las operaciones de escritura comprueban token CSRF y origen. FastAPI vuelve a autorizar las rutas administrativas; la interfaz web no reemplaza esos controles.
- El token del nodo se transmite en cabecera y no en la URL. Las credenciales del backend se configuran mediante secretos de entorno.
- La aplicación incorpora CSP y cabeceras de seguridad. PostgreSQL separa el rol de ejecución de la cuenta propietaria del esquema.
- La configuración local usa HTTP/WS y no cifra el tráfico en la LAN. Para uso remoto se requiere HTTPS/WSS. El repositorio no demuestra cifrado de la base de datos o de copias de seguridad a nivel de aplicación.

Estas medidas reducen riesgos, pero no significan que el proyecto tenga una certificación de seguridad ni que todos los entornos de despliegue estén protegidos por igual.

== Derechos de los usuarios, cookies, sesiones y contacto

La política permite que una persona solicite información sobre los datos asociados, su corrección o actualización y, cuando corresponda, su eliminación u objeción. El responsable verifica la identidad, localiza los sistemas que contienen los datos, considera las obligaciones vinculadas con órdenes o pagos y responde por el canal institucional publicado.

*Contacto para solicitudes de privacidad:* la aplicación dirige las consultas al canal institucional del responsable del tratamiento, quien verifica identidad y alcance antes de consultar, corregir o eliminar datos.

= 10. Conclusiones

El proyecto integra un nodo ESP32 con captura de voz Push-to-Talk, pantalla ST7789, comunicación Wi-Fi/WebSocket y servicios FastAPI. La telemetría periódica del nodo se valida y almacena en PostgreSQL; los eventos de entrada y salida enviados por VisionAI se conservan por separado. Las tablas comerciales usan PostgreSQL y la búsqueda semántica se apoya en pgvector, con controles de acceso por rol, RLS para las tablas IoT, consultas parametrizadas y TLS entre los servicios de base de datos.

El dashboard reúne indicadores de ventas, conversión, actividad de productos, alertas y estado IoT. Las capturas de la interfaz y de DevTools muestran tanto la presentación como las respuestas JSON recibidas; el monitor WebSocket documenta mensajes de estado, audio y proyección del producto. El diseño de la carcasa conserva la ubicación de los componentes mostrada en Fritzing y mantiene externa la cámara IP.

Durante el desarrollo, la migración del panel a Angular produjo errores de compilación y diferencias de comportamiento respecto a la versión estable. La solución fue restaurar la interfaz que ya funcionaba y aplicar en ella las medidas de seguridad del servidor y del navegador: sesión protegida, CSRF, control de origen, CSP, cabeceras de seguridad y permisos separados en PostgreSQL. Esta experiencia mostró que una migración de interfaz debe validar en conjunto navegación, API, WebSocket y flujos de negocio antes de sustituir una versión operativa.

El trabajo permitió relacionar el diseño electrónico con el firmware y la red, separar eventos de mediciones en el modelo de datos, y usar el dashboard para observar la operación del sistema. También permitió documentar el tratamiento de información y las responsabilidades de privacidad como parte de la integración del producto.

= 11. Anexos

- Enlace al repositorio con el firmware del nodo, el frontend y el backend: #link("https://github.com/favianyuj13392-stack/VoloFinal")[GitHub: VoloFinal].
- Las capturas del frontend, las respuestas de red del navegador y los registros de las bases de datos se incluyen en las secciones correspondientes. Los diagramas de circuito, red, arquitectura y carcasa complementan la documentación técnica del prototipo.

= 12. Referencias

#set par(first-line-indent: 0pt, hanging-indent: 0.5in, leading: 1.5em, spacing: 0.5em)
Estado Plurinacional de Bolivia. (2009, 7 de febrero). _Constitución Política del Estado_. Gaceta Oficial del Estado Plurinacional de Bolivia. #link("https://www.gacetaoficialdebolivia.gob.bo/normas/verGratis_gob/154183")[https://www.gacetaoficialdebolivia.gob.bo/normas/verGratis_gob/154183]

Estado Plurinacional de Bolivia. (2011, 8 de agosto). _Ley N.º 164, Ley General de Telecomunicaciones, Tecnologías de Información y Comunicación_. Autoridad de Regulación y Fiscalización de Telecomunicaciones y Transportes. #link("https://www.att.gob.bo/static/LEY164.pdf")[https://www.att.gob.bo/static/LEY164.pdf]

Estado Plurinacional de Bolivia. (2012, 5 de julio). _Ley N.º 254, Código Procesal Constitucional_. Procuraduría General del Estado. #link("https://www.procuraduria.gob.bo/ckfinder/userfiles/files/PGE-WEB/_MarcoLegal/Normas/Ley_254.pdf")[https://www.procuraduria.gob.bo/ckfinder/userfiles/files/PGE-WEB/_MarcoLegal/Normas/Ley_254.pdf]

Estado Plurinacional de Bolivia. (2013, 13 de noviembre). _Decreto Supremo N.º 1793: Reglamento a la Ley N.º 164 para el desarrollo de tecnologías de información y comunicación_. Autoridad de Regulación y Fiscalización de Telecomunicaciones y Transportes. #link("https://w2.att.gob.bo/sites/default/files/archivos_listados_pdf/2025-09-17/DS%20N%C2%BA%201793%20-%20Reglamento%20a%20la%20Ley%20N%C2%BA%20164%20Desarrollo%20TICs.pdf")[https://w2.att.gob.bo/sites/default/files/archivos_listados_pdf/2025-09-17/DS%20N%C2%BA%201793%20-%20Reglamento%20a%20la%20Ley%20N%C2%BA%20164%20Desarrollo%20TICs.pdf]

MicroPython. (s. f.). _Quick reference for the ESP32_. https://docs.micropython.org/en/latest/esp32/quickref.html

VoloFinal. (2026). _VoloBot Tech: Documentación y código fuente del proyecto_ [Repositorio de software]. GitHub. #link("https://github.com/favianyuj13392-stack/VoloFinal")[https://github.com/favianyuj13392-stack/VoloFinal]

= 13. Enlace al repositorio GitHub o GitLab

#link("https://github.com/favianyuj13392-stack/VoloFinal")[https://github.com/favianyuj13392-stack/VoloFinal]
