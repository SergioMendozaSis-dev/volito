import argparse
import os
import sys
import time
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
DEVICE_TOKEN = os.getenv("IOT_DEVICE_TOKEN", "")
DEVICE_ID = os.getenv("IOT_DEVICE_ID", "ESP32-TOTEM-01")
API_HEADERS = {"X-IoT-Token": DEVICE_TOKEN} if DEVICE_TOKEN else {}
COOLDOWN_SECONDS = 30.0  # Tiempo mínimo entre saludos para no ser invasivo
LINE_Y = 240  # Línea virtual horizontal de cruce (mitad de cuadro 480p)


def run_vision_loop(show_window: bool = True, camera_index: int = 0):
    print("=" * 60)
    print("[DARKOSYNC] Donnie Vision - Conteo de Aforo & Detección")
    print(f"[CAMARA] Iniciando camara integrada (indice {camera_index})...")
    print(f"[CONTEO] Linea virtual de cruce configurada en Y = {LINE_Y} px")
    print("=" * 60)

    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print(f"[ERROR] No se pudo abrir la camara {camera_index}.")
        sys.exit(1)

    # Configuración de resolución óptima para inferencia fluida (640x480)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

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

    print("[OK] Camara conectada. Escaneando presencia de personas...")
    print("[INFO] Presiona Ctrl+C en la terminal para detener el detector.\n")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("[ALERTA] Error temporal leyendo cuadro de la camara.")
                time.sleep(0.1)
                continue

            results = process_frame(frame)
            now = time.time()

            # Lógica de detección de cruce de línea virtual (Conteo In / Out sin duplicados)
            for p in results:
                p_id = p["id"]
                cY = p["centroid"][1]
                prev_y = previous_positions.get(p_id)

                if prev_y is not None:
                    # Cruce descendente (hacia abajo): Entrada
                    if prev_y < LINE_Y and cY >= LINE_Y:
                        if counted_direction.get(p_id) != "IN":
                            total_in += 1
                            counted_direction[p_id] = "IN"
                            print(f"\n[CONTEO ++] Persona #{p_id} cruzo la linea hacia ADENTRO (ENTRADA). Total IN: {total_in}, OUT: {total_out}")
                            try:
                                httpx.post(
                                    PEOPLE_COUNT_URL,
                                    json={"direction": "IN", "id": p_id},
                                    headers=API_HEADERS,
                                    timeout=2.0,
                                )
                            except Exception:
                                pass
                    # Cruce ascendente (hacia arriba): Salida
                    elif prev_y > LINE_Y and cY <= LINE_Y:
                        if counted_direction.get(p_id) != "OUT":
                            total_out += 1
                            counted_direction[p_id] = "OUT"
                            print(f"\n[CONTEO --] Persona #{p_id} cruzo la linea hacia AFUERA (SALIDA). Total IN: {total_in}, OUT: {total_out}")
                            try:
                                httpx.post(
                                    PEOPLE_COUNT_URL,
                                    json={"direction": "OUT", "id": p_id},
                                    headers=API_HEADERS,
                                    timeout=2.0,
                                )
                            except Exception:
                                pass

                previous_positions[p_id] = cY

            # Limpiar IDs que ya no están en escena para evitar fugas de memoria
            active_ids = {p["id"] for p in results}
            for stored_id in list(previous_positions.keys()):
                if stored_id not in active_ids:
                    del previous_positions[stored_id]
                    if stored_id in counted_direction:
                        del counted_direction[stored_id]

            any_close = any(p["is_close"] for p in results)

            if any_close:
                last_seen_close_time = now
                if not person_present:
                    # Una persona acaba de llegar al frente del totem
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

                        try:
                            resp = httpx.post(
                                BOT_GREETING_URL,
                                json={"device_id": DEVICE_ID},
                                headers=API_HEADERS,
                                timeout=3.0,
                            )
                            if resp.status_code == 200:
                                print(f">>> [VOZ BOT] {resp.json().get('message')}\n")
                            elif resp.status_code == 409 or "busy" in resp.text:
                                print(">>> [INFO] Bot ocupado atendiendo al usuario.\n")
                            else:
                                print(f">>> [ALERTA] Servidor respondio con {resp.status_code}: {resp.text}\n")
                        except Exception as exc:
                            print(f">>> [ERROR] Fallo al contactar {BOT_GREETING_URL}: {exc}\n")
                    else:
                        person_present = True
            else:
                # Nadie cerca en este cuadro
                if person_present and (now - last_seen_close_time >= ABSENCE_TIMEOUT):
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

            # Modo visual si hay soporte de GUI
            if show_window:
                try:
                    status_color = (0, 0, 255) if any_close else (0, 255, 0)
                    status_text = "ESTADO: PERSONA CERCA!" if any_close else "ESTADO: ESCANEANDO..."
                    cv2.putText(frame, status_text, (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, status_color, 2)

                    for person in results:
                        p_id = person["id"]
                        is_close = person["is_close"]
                        ratio = person.get("proximity_ratio", 0.0)
                        centroid = person.get("centroid", [0, 0])

                        box_color = (0, 0, 255) if is_close else (255, 200, 0)
                        label = f"ID {p_id}: {ratio * 100:.1f}% {'(CERCA)' if is_close else ''}"
                        cx, cy = int(centroid[0]), int(centroid[1])

                        cv2.circle(frame, (cx, cy), 6, box_color, -1)
                        cv2.putText(frame, label, (cx - 30, cy - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.55, box_color, 2)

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
        cap.release()
        if show_window:
            try:
                cv2.destroyAllWindows()
            except Exception:
                pass
        print("[OK] Camara liberada.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Donnie Vision - Detección de Presencia y Aforo")
    parser.add_argument("--camera", type=int, default=0, help="Indice de la camara (0 por defecto)")
    parser.add_argument("--no-window", action="store_true", help="Ejecutar directamente en consola sin ventana")
    args = parser.parse_args()

    run_vision_loop(show_window=not args.no_window, camera_index=args.camera)
