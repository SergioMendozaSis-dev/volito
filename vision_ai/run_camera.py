import argparse
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv

# Lee la configuración local del proyecto sin imprimir URLs ni credenciales de cámara.
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

import cv2
import httpx

# Asegurar codificación UTF-8 en terminales Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from detection import process_frame

API_BASE_URL = os.getenv("DARKOSYNC_API_BASE_URL", "http://127.0.0.1:8001").rstrip("/")
BOT_GREETING_URL = f"{API_BASE_URL}/iot/proactive-greeting"
PEOPLE_COUNT_URL = f"{API_BASE_URL}/iot/events/people-count"
VISION_FRAME_URL = f"{API_BASE_URL}/iot/vision/frame"
VISION_PREVIEW_STATUS_URL = f"{API_BASE_URL}/iot/vision/preview/status"
DEVICE_TOKEN = os.getenv("IOT_DEVICE_TOKEN", "")
DEVICE_ID = os.getenv("IOT_DEVICE_ID", "ESP32-TOTEM-01")
API_HEADERS = {"X-IoT-Token": DEVICE_TOKEN} if DEVICE_TOKEN else {}
PREVIEW_ENABLED = os.getenv("VISION_PREVIEW_ENABLED", "false").strip().lower() in {"1", "true", "yes", "on"}
try:
    PREVIEW_FPS = min(12.0, max(0.2, float(os.getenv("VISION_PREVIEW_FPS", "12"))))
except ValueError:
    PREVIEW_FPS = 12.0
PREVIEW_INTERVAL = 1.0 / PREVIEW_FPS
PREVIEW_MAX_WIDTH = 800
PREVIEW_JPEG_QUALITY = 65
COOLDOWN_SECONDS = 30.0  # Tiempo mínimo entre saludos para no ser invasivo
LINE_POSITION_RATIO = 0.4  # Línea virtual algo por encima del centro, independiente de la resolución.
CAMERA_RETRY_SECONDS = 2.0
CAMERA_MAX_READ_ERRORS = 10
_last_preview_error = 0.0


def _require_device_token():
    if len(DEVICE_TOKEN) < 48:
        raise RuntimeError(
            "IOT_DEVICE_TOKEN no está configurado. Ejecuta ./start-local.sh y vuelve a iniciar la visión."
        )


def _resolve_camera_source(source):
    """Acepta un índice de cámara local o una URL RTSP/HTTP de una cámara IP."""
    if isinstance(source, str):
        source = source.strip()
        if not source:
            raise ValueError("La fuente de cámara no puede estar vacía")
        if source.isdigit():
            return int(source)
        parsed = urlsplit(source)
        if parsed.scheme.lower() not in {"rtsp", "rtsps", "http", "https"} or not parsed.hostname:
            raise ValueError("Usa un índice local o una URL RTSP/RTSPS/HTTP(S) válida")
    return source


def _camera_source_label(source):
    if isinstance(source, int):
        return f"cámara local (índice {source})"
    # No imprimir URL: puede incluir usuario y contraseña de RTSP.
    return "cámara IP (URL protegida)"


def _open_camera(source):
    capture = cv2.VideoCapture(source)
    if capture.isOpened():
        capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        capture.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        return capture
    capture.release()
    return None


def _send_people_count(direction):
    response = httpx.post(
        PEOPLE_COUNT_URL,
        json={"direction": direction, "device_id": DEVICE_ID},
        headers=API_HEADERS,
        timeout=3.0,
    )
    response.raise_for_status()
    return response.json()


def _send_people_count_safely(direction):
    try:
        _send_people_count(direction)
    except Exception as exc:
        print(f"[ERROR] No se pudo registrar el conteo {direction} en el backend ({type(exc).__name__}).")


def _request_proactive_greeting():
    try:
        response = httpx.post(
            BOT_GREETING_URL,
            json={"device_id": DEVICE_ID},
            headers=API_HEADERS,
            timeout=3.0,
        )
        if response.status_code == 200:
            print(f">>> [VOZ BOT] {response.json().get('message')}\n")
        elif response.status_code == 409 or "busy" in response.text:
            print(">>> [INFO] Bot ocupado atendiendo al usuario.\n")
        else:
            print(f">>> [ALERTA] El servidor respondió con HTTP {response.status_code}.\n")
    except Exception as exc:
        print(f">>> [ERROR] Falló el saludo proactivo ({type(exc).__name__}).\n")


def _draw_frame_overlay(frame, results, total_in, total_out, any_close, line_position):
    """Annotate the same frame shown locally and, when enabled, in the dashboard."""
    status_color = (0, 0, 255) if any_close else (0, 255, 0)
    status_text = "ESTADO: PERSONA CERCA!" if any_close else "ESTADO: ESCANEANDO..."
    cv2.putText(frame, status_text, (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, status_color, 2)
    line_y = int(frame.shape[0] * line_position)
    cv2.line(frame, (0, line_y), (frame.shape[1], line_y), (255, 255, 0), 2)
    cv2.putText(
        frame,
        f"IN v {total_in}   |   OUT ^ {total_out}",
        (20, max(60, line_y - 12)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 0),
        2,
    )

    for person in results:
        person_id = person["id"]
        is_close = person["is_close"]
        ratio = person.get("proximity_ratio", 0.0)
        centroid = person.get("centroid", [0, 0])
        color = (0, 0, 255) if is_close else (255, 200, 0)
        label = f"ID {person_id}: {ratio * 100:.1f}% {'(CERCA)' if is_close else ''}"
        center_x, center_y = int(centroid[0]), int(centroid[1])
        cv2.circle(frame, (center_x, center_y), 6, color, -1)
        cv2.putText(frame, label, (center_x - 30, center_y - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)


def _send_dashboard_preview(frame, results, total_in, total_out, any_close, line_position):
    global _last_preview_error
    frame = frame.copy()
    height, width = frame.shape[:2]
    if width > PREVIEW_MAX_WIDTH:
        scaled_height = max(1, int(height * PREVIEW_MAX_WIDTH / width))
        frame = cv2.resize(frame, (PREVIEW_MAX_WIDTH, scaled_height), interpolation=cv2.INTER_AREA)
    _draw_frame_overlay(frame, results, total_in, total_out, any_close, line_position)
    encoded, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, PREVIEW_JPEG_QUALITY])
    if not encoded:
        return
    try:
        response = httpx.post(
            VISION_FRAME_URL,
            content=buffer.tobytes(),
            headers={**API_HEADERS, "Content-Type": "image/jpeg"},
            timeout=2.0,
        )
        response.raise_for_status()
    except Exception as exc:
        now = time.time()
        if now - _last_preview_error >= 15.0:
            print(f"[VISION] No se pudo actualizar la vista del dashboard ({type(exc).__name__}).")
            _last_preview_error = now


def _dashboard_preview_is_requested():
    global _last_preview_error
    try:
        response = httpx.get(VISION_PREVIEW_STATUS_URL, headers=API_HEADERS, timeout=2.0)
        response.raise_for_status()
        return bool(response.json().get("enabled"))
    except Exception as exc:
        now = time.time()
        if now - _last_preview_error >= 15.0:
            print(f"[VISION] No se pudo consultar el estado de la vista del dashboard ({type(exc).__name__}).")
            _last_preview_error = now
        return False


def run_vision_loop(show_window: bool = True, camera_index: int = 0, camera_source=None):
    _require_device_token()
    source = _resolve_camera_source(camera_source if camera_source is not None else camera_index)
    print("=" * 60)
    print("[DARKOSYNC] Donnie Vision - Conteo de Aforo & Detección")
    print(f"[CAMARA] Iniciando {_camera_source_label(source)}...")
    print(f"[CONTEO] Línea virtual ubicada al {LINE_POSITION_RATIO:.0%} desde la parte superior")
    print("=" * 60)

    cap = _open_camera(source)
    if cap is None:
        print(f"[ERROR] No se pudo abrir la {_camera_source_label(source)}.")
        sys.exit(1)

    last_greeting_time = 0.0
    person_present = False
    last_seen_close_time = 0.0
    last_status_log = 0.0
    gui_tested = False
    ABSENCE_TIMEOUT = 5.0

    # Variables para seguimiento y conteo de cruce bidireccional sin duplicados
    previous_positions = {}   # objectID -> cY anterior
    counted_direction = {}    # objectID -> última dirección contada ('IN' o 'OUT')
    total_in = 0
    total_out = 0
    read_errors = 0
    results = []
    inference_future = None
    inference_frame_height = 1
    last_preview_time = 0.0
    last_preview_status_check = 0.0
    preview_requested = False

    print("[OK] Camara conectada. Escaneando presencia de personas...")
    print("[INFO] Presiona Ctrl+C en la terminal para detener el detector.\n")

    # Inferencia fuera del hilo de video para que no congele la vista en vivo.
    inference_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="vision-inference")
    api_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="vision-api")

    try:
        while True:
            if cap is None:
                time.sleep(CAMERA_RETRY_SECONDS)
                cap = _open_camera(source)
                continue

            ret, frame = cap.read()
            if not ret:
                read_errors += 1
                if read_errors >= CAMERA_MAX_READ_ERRORS:
                    print("[ALERTA] Flujo sin cuadros; reconectando cámara IP...")
                    cap.release()
                    time.sleep(CAMERA_RETRY_SECONDS)
                    cap = _open_camera(source)
                    if cap is None:
                        print("[ALERTA] Cámara no disponible; se reintentará en unos segundos.")
                        time.sleep(CAMERA_RETRY_SECONDS)
                        cap = _open_camera(source)
                    read_errors = 0
                else:
                    time.sleep(0.1)
                continue
            read_errors = 0

            inference_results_ready = False
            if inference_future is not None and inference_future.done():
                try:
                    results = inference_future.result()
                    inference_results_ready = True
                except Exception as exc:
                    print(f"[ERROR] Falló la inferencia de un cuadro ({type(exc).__name__}).")
                inference_future = None

            if inference_future is None:
                inference_frame_height = max(1, frame.shape[0])
                inference_future = inference_executor.submit(process_frame, frame.copy())

            now = time.time()
            if PREVIEW_ENABLED and now - last_preview_status_check >= 2.0:
                preview_requested = _dashboard_preview_is_requested()
                last_preview_status_check = now
            line_position = LINE_POSITION_RATIO

            # Lógica de detección de cruce de línea virtual (Conteo In / Out sin duplicados)
            if inference_results_ready:
                frame_height = inference_frame_height
                for p in results:
                    p_id = p["id"]
                    cY = p["centroid"][1]
                    current_position = cY / frame_height
                    prev_y = previous_positions.get(p_id)

                    if prev_y is not None:
                        # Cruce descendente (hacia abajo): Entrada
                        if prev_y < line_position and current_position >= line_position:
                            if counted_direction.get(p_id) != "IN":
                                total_in += 1
                                counted_direction[p_id] = "IN"
                                print(f"\n[CONTEO ++] Persona #{p_id} cruzo la linea hacia ADENTRO (ENTRADA). Total IN: {total_in}, OUT: {total_out}")
                                api_executor.submit(_send_people_count_safely, "IN")
                        # Cruce ascendente (hacia arriba): Salida
                        elif prev_y > line_position and current_position <= line_position:
                            if counted_direction.get(p_id) != "OUT":
                                total_out += 1
                                counted_direction[p_id] = "OUT"
                                print(f"\n[CONTEO --] Persona #{p_id} cruzo la linea hacia AFUERA (SALIDA). Total IN: {total_in}, OUT: {total_out}")
                                api_executor.submit(_send_people_count_safely, "OUT")

                    previous_positions[p_id] = current_position

                # Limpiar IDs que ya no están en escena para evitar fugas de memoria
                active_ids = {p["id"] for p in results}
                for stored_id in list(previous_positions.keys()):
                    if stored_id not in active_ids:
                        del previous_positions[stored_id]
                        counted_direction.pop(stored_id, None)

            any_close = any(p["is_close"] for p in results)

            if inference_results_ready:
                if any_close:
                    last_seen_close_time = now
                    if not person_present:
                        time_since_last = now - last_greeting_time
                        if time_since_last >= COOLDOWN_SECONDS:
                            person_present = True
                            last_greeting_time = now
                            close_people = [p for p in results if p["is_close"]]
                            ratio = max(p.get("proximity_ratio", 0.0) for p in close_people) if close_people else 0.0

                            print(
                                f"\n>>> [LLEGADA DE CLIENTE] Persona detectada al frente del totem! "
                                f"(Proximidad: {ratio * 100:.1f}% del cuadro)"
                            )
                            print(">>> [DISPARANDO] Enviando saludo proactivo al bot (puerto 8001)...")

                            api_executor.submit(_request_proactive_greeting)
                        else:
                            person_present = True
                elif person_present and (now - last_seen_close_time >= ABSENCE_TIMEOUT):
                    person_present = False
                    print("\n>>> [SALIDA] El cliente se retiro del totem. Listo para saludar a la proxima persona.\n")

            # Reporte periódico en consola cada 3 segundos si no hay saludo
            if now - last_status_log > 3.0:
                last_status_log = now
                if results:
                    p_info = ", ".join(
                        f"ID {p['id']}: {p.get('proximity_ratio', 0.0)*100:.1f}% {'(CERCA)' if p['is_close'] else '(lejos)'}"
                        for p in results
                    )
                    print(f"[ESTADO] Personas en camara: {p_info}")
                else:
                    print("[ESTADO] Escaneando... (sin personas en cuadro)")

            if PREVIEW_ENABLED and preview_requested and now - last_preview_time >= PREVIEW_INTERVAL:
                _send_dashboard_preview(frame, results, total_in, total_out, any_close, line_position)
                last_preview_time = now

            # Modo visual si hay soporte de GUI
            if show_window:
                try:
                    _draw_frame_overlay(frame, results, total_in, total_out, any_close, line_position)
                    cv2.imshow("Donnie Vision - DarkoSync Aforo & Presencia", frame)
                    gui_tested = True
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord("q") or key == 27:
                        print("\n[FIN] Deteniendo detector por teclado...")
                        break
                except (cv2.error, Exception):
                    if not gui_tested:
                        print("[INFO] OpenCV sin GUI detectado. Continuando en modo consola de alto rendimiento.")
                    show_window = False
            else:
                time.sleep(0.04)

    except KeyboardInterrupt:
        print("\n[FIN] Detector detenido.")
    finally:
        inference_executor.shutdown(wait=True, cancel_futures=True)
        api_executor.shutdown(wait=False, cancel_futures=True)
        if cap is not None:
            cap.release()
        if show_window:
            try:
                cv2.destroyAllWindows()
            except Exception:
                pass
        print("[OK] Camara liberada.")


if __name__ == "__main__":
    _require_device_token()
    parser = argparse.ArgumentParser(description="Donnie Vision - Detección de Presencia y Aforo")
    parser.add_argument(
        "--camera",
        default=os.getenv("VISION_CAMERA_SOURCE", "0"),
        help="Índice local (0) o URL RTSP/HTTP de una cámara IP. También admite VISION_CAMERA_SOURCE.",
    )
    parser.add_argument("--no-window", action="store_true", help="Ejecutar directamente en consola sin ventana")
    args = parser.parse_args()

    run_vision_loop(show_window=not args.no_window, camera_source=args.camera)
