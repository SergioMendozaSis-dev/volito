"""VoloBot (fase sin altavoz).

Modo por defecto (config.PUSH_TO_TALK = True): mantén el botón pulsado y habla; el audio
del micrófono se manda al backend mientras el botón está presionado. Al soltarlo, el backend
transcribe, consulta el RAG y devuelve STATE / DISPLAY, que se muestran en la pantalla.

Con PUSH_TO_TALK = False el ESP32 transmite audio continuo y el backend detecta "Hey VoloBot"
(requiere WAKE_WORD_ENABLED=true en backend/.env); el botón, si USE_BUTTON, manda WAKE.
"""

import time
import ujson as json
import network
from machine import Pin

import config
import display
from ws_client import WebSocketClient

from mic import create_microphone
from noise_filter import AmbientNoiseFilter

mic = create_microphone()   # adaptador según config.MIC_TYPE; main solo usa la interfaz Microphone
ambient_noise_filter = (
    AmbientNoiseFilter()
    if config.AMBIENT_NOISE_FILTER_ENABLED and config.MIC_TYPE == "i2s"
    else None
)

ws = None
server_state = "IDLE"
button = None
image_left = 0   # bytes de imagen que faltan por recibir (IMAGE_BEGIN + frames binarios)
image_total = 0
image_received = 0
image_chunk_count = 0
image_next_log = 0
people_counts = {"total_in": 0, "total_out": 0, "current_occupancy": 0}
current_temperature_c = None

# Solo modo wake word: la interrupción levanta una bandera (antirrebote 300 ms).
_button_flag = False
_button_last = 0


def _on_button(_pin):
    global _button_flag, _button_last
    now = time.ticks_ms()
    if time.ticks_diff(now, _button_last) > 300:
        _button_last = now
        _button_flag = True


def init_button():
    global button
    if config.PUSH_TO_TALK:
        button = Pin(config.BUTTON_PIN, Pin.IN, Pin.PULL_UP)
        print("Modo botón (mantener y hablar) en GPIO", config.BUTTON_PIN)
    elif config.USE_BUTTON:
        btn = Pin(config.BUTTON_PIN, Pin.IN, Pin.PULL_UP)
        btn.irq(trigger=Pin.IRQ_FALLING, handler=_on_button)
        print("Modo Hey VoloBot + botón WAKE en GPIO", config.BUTTON_PIN)


def take_button():
    global _button_flag
    if _button_flag:
        _button_flag = False
        return True
    return False


def connect_wifi():
    sta = network.WLAN(network.STA_IF)
    if not sta.isconnected() or sta.ifconfig()[0] == '0.0.0.0':
        networks = getattr(config, "WIFI_NETWORKS", [(config.WIFI_SSID, config.WIFI_PASSWORD)])
        for ssid, pwd in networks:
            try:
                sta.active(False)
                time.sleep_ms(200)
            except Exception:
                pass
            sta.active(True)
            time.sleep_ms(200)
            print("Intentando WiFi:", ssid)
            try:
                sta.connect(ssid, pwd)
            except Exception as e:
                print("Error al iniciar conexión WiFi:", e)
                continue
            for _ in range(30):
                if sta.isconnected() and sta.ifconfig()[0] != '0.0.0.0':
                    print("Conectado con éxito a:", ssid)
                    break
                time.sleep_ms(300)
            if sta.isconnected() and sta.ifconfig()[0] != '0.0.0.0':
                break
            else:
                try:
                    sta.disconnect()
                except Exception:
                    pass
                time.sleep_ms(300)
    print("WiFi OK:", sta.ifconfig())


def ws_path():
    return "{}?role=device&device_id={}&rate={}".format(
        config.WS_PATH, config.DEVICE_ID, mic.sample_rate
    )


def send_action(action, extra=None):
    payload = {"action": action}
    if extra:
        payload.update(extra)
    ws.send_text(json.dumps(payload))


def read_mcu_temperature_c():
    """Lee el sensor interno del ESP32 y devuelve grados Celsius si está disponible."""
    try:
        import esp32
        if hasattr(esp32, "mcu_temperature"):
            return round(esp32.mcu_temperature(), 1)
        if hasattr(esp32, "raw_temperature"):
            # En el ESP32 original, MicroPython expone esta lectura en grados Fahrenheit.
            return round((esp32.raw_temperature() - 32) * 5 / 9, 1)
    except Exception as exc:
        print("No se pudo leer la temperatura interna:", exc)
    return None


def handle_server_message(opcode, payload):
    global server_state, image_left, image_total, image_received, image_chunk_count, image_next_log, people_counts
    if opcode == 0x2:  # binario: trozos de la imagen que anunció IMAGE_BEGIN
        if image_left > 0:
            try:
                display.image_chunk(payload)
            except Exception as exc:
                print("[TFT] ERROR enviando trama de imagen por SPI:", exc)
                image_left = 0
                return
            image_left -= len(payload)
            image_received += len(payload)
            image_chunk_count += 1
            if image_received >= image_next_log or image_left <= 0:
                print("[TFT] Imagen: %d/%d bytes, %d tramas; SPI write sin error" % (
                    image_received, image_total, image_chunk_count
                ))
                image_next_log = image_received + max(1, image_total // 4)
            if image_left <= 0:
                image_left = 0
                import gc
                gc.collect()
                print("[TFT] Transferencia terminada (%d bytes). El módulo no devuelve ACK de imagen." % image_received)
        return
    if opcode != 0x1:
        return

    try:
        data = json.loads(payload)
    except ValueError:
        print("JSON inválido:", payload)
        return

    msg_type = data.get("type")
    if msg_type == "INTERRUPT":
        if image_left > 0:
            print("<- INTERRUPT: cancelando imagen")
            image_left = 0
            display.set_state("IDLE")
    elif msg_type == "STATE":
        new_state = data.get("state", "IDLE")
        mood = data.get("mood", "neutral")
        if image_left > 0 and new_state in ("LISTENING", "IDLE"):
            image_left = 0
        server_state = new_state
        print("<- STATE:", server_state, "mood:", mood)
        display.set_state(server_state, mood=mood)
        print("[TFT] Cara %s enviada por SPI; el módulo no confirma recepción" % server_state)
        if server_state == "IDLE" and image_left == 0:
            display.show_people_counts(**people_counts)
    elif msg_type == "PEOPLE_COUNT_UPDATED":
        total_in = data.get("total_in")
        total_out = data.get("total_out")
        occupancy = data.get("current_occupancy")
        if (
            type(total_in) is not int or total_in < 0
            or type(total_out) is not int or total_out < 0
            or type(occupancy) is not int or occupancy < 0
        ):
            print("<- Conteo de personas inválido")
            return
        people_counts = {
            "total_in": total_in,
            "total_out": total_out,
            "current_occupancy": occupancy,
        }
        print("<- AFORO: entradas %d, salidas %d, actuales %d" % (
            total_in, total_out, occupancy
        ))
        if server_state == "IDLE" and image_left == 0:
            display.show_people_counts(**people_counts)
    elif msg_type == "TEMPERATURE_ACK":
        pass
    elif msg_type == "IMAGE_BEGIN":
        import gc
        gc.collect()
        image_total = data.get("size", 0)
        if type(image_total) is not int or image_total <= 0:
            print("[TFT] IMAGE_BEGIN inválido; tamaño:", image_total)
            image_left = 0
            image_total = 0
            return
        image_left = image_total
        image_received = 0
        image_chunk_count = 0
        image_next_log = max(1, image_total // 4)
        server_state = "IDLE"   # con una imagen en pantalla ya se puede volver a grabar
        print("[TFT] <- IMAGE_BEGIN kind=%s size=%d bytes; esperado para 240x240 RGB565: 115200" % (
            data.get("kind"), image_total
        ))
        display.image_begin()
        print("[TFT] Inicio de imagen enviado; esperando tramas binarias del backend")
    elif msg_type == "DISPLAY":
        image_left = 0
        print("<- DISPLAY:", data.get("text", ""))
        display.show_text(data.get("text", ""))
    elif msg_type == "PONG":
        pass
    elif msg_type == "TELEMETRY_ACK":
        print("<- telemetría guardada en PostgreSQL")


def connect_ws():
    global ws
    ws = WebSocketClient(
        config.WS_HOST,
        config.WS_PORT,
        ws_path(),
        headers={"X-Device-Token": config.DEVICE_TOKEN},
        use_ssl=(config.WS_PORT == 443),
    )
    ws.connect()
    print("WebSocket conectado con éxito a %s:%d" % (config.WS_HOST, config.WS_PORT))


def main():
    global image_left, server_state, ambient_noise_filter, current_temperature_c
    import gc
    gc.collect()
    display.init()
    display.set_state("IDLE")
    print("[TFT] Cara IDLE enviada por SPI; el módulo no confirma recepción")

    connect_wifi()
    gc.collect()
    print("Before connect_ws, free RAM:", gc.mem_free(), "alloc:", gc.mem_alloc())
    connected = False
    for attempt in range(5):
        try:
            connect_ws()
            connected = True
            break
        except Exception as exc:
            print("Intento WS falló (%d/5): %s" % (attempt + 1, exc))
            time.sleep_ms(2000)
    if not connected:
        raise OSError("Fallo crítico al conectar WebSocket")
    mic.init()
    current_temperature_c = read_mcu_temperature_c()
    last_temperature_sample = time.ticks_ms()
    if current_temperature_c is not None:
        send_action("TEMPERATURE_LIVE", {"temperature": current_temperature_c})
    if ambient_noise_filter is not None:
        try:
            ambient_noise_filter.init()
            level, calculated_threshold = ambient_noise_filter.update()
            # El MAX4466 solo aporta una lectura y un umbral informativo al dashboard.
            # Mantener el gate en cero evita que silencie bloques capturados por INMP441.
            mic.set_noise_gate_threshold(0)
            print("MAX4466 activo: ruido %d; umbral de referencia %d; gate INMP441 desactivado (0)" % (
                level, calculated_threshold
            ))
        except Exception as exc:
            # Una falla en el medidor no debe dejar inutilizable el micrófono principal.
            print("MAX4466 no disponible; se desactiva el filtro adaptativo:", exc)
            ambient_noise_filter = None
    init_button()

    last_ping = time.ticks_ms()
    last_stat = time.ticks_ms()
    last_level = time.ticks_ms()
    last_telemetry = time.ticks_ms()
    last_ambient_sample = time.ticks_ms()
    sent_bytes = 0
    recording = False
    rec_start = 0
    release_count = 0

    while True:
        if not ws.connected:
            if recording:
                print("Se cayó la conexión grabando; descarto la grabación")
                recording = False
                release_count = 0
            image_left = 0
            display.set_state("IDLE")
            print("WS desconectado, reconectando en 2s...")
            time.sleep_ms(2000)
            try:
                connect_wifi()
                connect_ws()
            except Exception as exc:
                print("Reintento falló:", exc)
            continue

        try:
            frame = ws.poll()
            if frame:
                handle_server_message(*frame)
                if image_left > 0:
                    img_deadline = time.ticks_add(time.ticks_ms(), 4000)
                    while image_left > 0 and ws.connected and time.ticks_diff(img_deadline, time.ticks_ms()) > 0:
                        if config.USE_BUTTON and button.value() == 0:
                            print("Botón pulsado durante descarga de imagen -> cancelando imagen")
                            image_left = 0
                            break
                        f = ws.poll()
                        if f:
                            img_deadline = time.ticks_add(time.ticks_ms(), 2500)
                            handle_server_message(*f)
                        else:
                            time.sleep_ms(1)

                    if image_left > 0:
                        print("<- Timeout recibiendo imagen (%d bytes pendientes). Restaurando cara." % image_left)
                        image_left = 0
                        display.set_state(server_state or "IDLE")

            if config.PUSH_TO_TALK:
                now = time.ticks_ms()
                if recording:
                    chunk = mic.read_chunk()
                    if chunk:
                        ws.send_binary(chunk)
                        sent_bytes += len(chunk)

                    # Send ping every 6s even while recording to keep Cloudflare Tunnel active
                    if time.ticks_diff(now, last_ping) > 6000:
                        ws.ping()
                        last_ping = now

                    # Detección de liberación del botón con antirrebote robusto:
                    # Requiere 3 lecturas consecutivas en 1 (~90ms) para confirmar que se soltó.
                    if button.value() == 0:
                        release_count = 0
                    else:
                        release_count += 1
                        if release_count >= 3:
                            last_chunk = mic.read_chunk()
                            if last_chunk:
                                ws.send_binary(last_chunk)
                            send_action("END_SPEECH", {"device_id": config.DEVICE_ID})
                            recording = False
                            release_count = 0
                            server_state = "THINKING"
                            display.set_state("THINKING", mood="curious")
                            print("botón soltado tras %d ms -> END_SPEECH (nivel mic: %d)" % (
                                time.ticks_diff(now, rec_start), mic.last_peak
                            ))

                    if recording and time.ticks_diff(now, rec_start) > 25000:
                        last_chunk = mic.read_chunk()
                        if last_chunk:
                            ws.send_binary(last_chunk)
                        send_action("END_SPEECH", {"device_id": config.DEVICE_ID})
                        recording = False
                        release_count = 0
                        server_state = "THINKING"
                        display.set_state("THINKING", mood="curious")
                        print("Límite máx de grabación alcanzado (25s) -> END_SPEECH")

                elif button.value() == 0:
                    time.sleep_ms(15)              # antirrebote inicial
                    if button.value() == 0:
                        image_left = 0             # interrumpe cualquier descarga de imagen activa
                        server_state = "LISTENING"
                        display.set_state("LISTENING", mood="curious")
                        mic.flush()                # descarta muestras previas en buffer I2S
                        send_action("START_SPEECH")
                        recording = True
                        rec_start = time.ticks_ms()
                        release_count = 0
                        print("botón pulsado -> START_SPEECH")
            else:
                if take_button():
                    print("botón -> WAKE")
                    send_action("WAKE")
                chunk = mic.read_chunk()
                if chunk and ws.connected:
                    ws.send_binary(chunk)
                    sent_bytes += len(chunk)

            if time.ticks_diff(time.ticks_ms(), last_ping) > 7000:
                ws.ping()
                last_ping = time.ticks_ms()

            if (
                ambient_noise_filter is not None
                and not recording
                and time.ticks_diff(time.ticks_ms(), last_ambient_sample)
                >= config.AMBIENT_NOISE_SAMPLE_INTERVAL_MS
            ):
                level, calculated_threshold = ambient_noise_filter.update()
                # La medición del MAX se muestra, pero nunca controla el micrófono de voz.
                mic.set_noise_gate_threshold(0)
                last_ambient_sample = time.ticks_ms()
                send_action("AMBIENT_NOISE_LIVE", {
                    "ambient_noise": level,
                    "noise_gate_threshold": calculated_threshold,
                })

            now = time.ticks_ms()
            if time.ticks_diff(now, last_temperature_sample) >= config.MCU_TEMPERATURE_SAMPLE_INTERVAL_MS:
                current_temperature_c = read_mcu_temperature_c()
                last_temperature_sample = now
                if current_temperature_c is not None:
                    send_action("TEMPERATURE_LIVE", {"temperature": current_temperature_c})

            if time.ticks_diff(now, last_telemetry) >= config.IOT_TELEMETRY_INTERVAL_MS:
                gc.collect()
                telemetry = {
                    "free_heap": gc.mem_free(),
                    "audio_peak": min(65535, int(getattr(mic, "last_peak", 0)) * 2),
                }
                if ambient_noise_filter is not None:
                    telemetry["ambient_noise"] = ambient_noise_filter.level
                if current_temperature_c is not None:
                    telemetry["temperature"] = current_temperature_c
                try:
                    wlan = network.WLAN(network.STA_IF)
                    if wlan.isconnected():
                        rssi = wlan.status("rssi")
                        if isinstance(rssi, int):
                            telemetry["wifi_rssi"] = rssi
                except Exception:
                    # Algunas builds de MicroPython no exponen RSSI por status("rssi").
                    pass
                send_action("TELEMETRY", telemetry)
                last_telemetry = time.ticks_ms()
                print("-> telemetría", telemetry)
        except OSError as exc:
            print("Error de red:", exc)
            try:
                with open("network_error.txt", "w") as f:
                    f.write("Network error: " + str(exc) + "\n")
            except Exception:
                pass
            if recording:
                recording = False
                display.set_state("IDLE")
            ws.close()
            continue

        if (
            config.MIC_LEVEL_INTERVAL_MS
            and not recording
            and time.ticks_diff(time.ticks_ms(), last_level) >= config.MIC_LEVEL_INTERVAL_MS
        ):
            level = mic.measure_level()
            last_level = time.ticks_ms()
            note = "  <- SIN SEÑAL" if level == 0 else ("  <- SATURADO" if level >= 64000 else "")
            print("nivel mic: %5d / 65535%s" % (level, note))

        if not config.PUSH_TO_TALK and time.ticks_diff(time.ticks_ms(), last_stat) > 5000:
            print("audio enviado: %d KB | nivel mic: %d" % (sent_bytes // 1024, mic.last_peak))
            last_stat = time.ticks_ms()

        if not recording:
            try:
                display.tick()   # parpadeo y gesticulación de boca
            except Exception as exc:
                print("display.tick error:", exc)
            time.sleep_ms(5)


print("Iniciando en 3 s (Ctrl+C ahora para detener y poder copiar archivos)")
time.sleep(3)

while True:
    try:
        main()
    except Exception as exc:
        print("VOLOBOT_ERROR:", exc)
        try:
            import sys
            with open("last_error.txt", "w") as f:
                sys.print_exception(exc, f)
        except Exception:
            pass
        time.sleep_ms(3000)
