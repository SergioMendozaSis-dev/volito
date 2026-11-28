import json
import os
import sys

# Asegurar path de importación
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from core.config import settings
from main import app


def run_tests():
    print("[TEST] Iniciando verificación de Fase 1 IoT Gateway (WebSocket + Auth + Simulador)...")
    client = TestClient(app)
    token = settings.IOT_DEVICE_TOKEN
    auth_headers = {"X-Device-Token": token}

    # Test 1: Rechazar /ws/iot y endpoints HTTP /iot/* cuando falta el token o es inválido
    print("\n[TEST 1] Probando rechazo de conexiones WS y HTTP sin token o con token inválido...")
    rejected_missing = False
    try:
        with client.websocket_connect("/ws/iot") as ws:
            ws.receive_text()
    except WebSocketDisconnect as exc:
        rejected_missing = True
        assert exc.code == 1008, f"Se esperaba código 1008, se obtuvo {exc.code}"
    except Exception:
        rejected_missing = True
    assert rejected_missing, "La conexión sin token debía ser rechazada"

    rejected_invalid = False
    try:
        with client.websocket_connect("/ws/iot?token=token-incorrecto") as ws:
            ws.receive_text()
    except WebSocketDisconnect as exc:
        rejected_invalid = True
        assert exc.code == 1008, f"Se esperaba código 1008, se obtuvo {exc.code}"
    except Exception:
        rejected_invalid = True
    assert rejected_invalid, "La conexión con token inválido debía ser rechazada"

    # Verificar HTTP 401 en /iot/status, /iot/simulator y /iot/simulate/*
    assert client.get("/iot/status").status_code == 401
    assert client.get("/iot/simulator").status_code == 401
    assert client.post("/iot/simulate/idle").status_code == 401
    assert client.post("/iot/simulate/product", headers={"X-Device-Token": "invalido"}).status_code == 401
    print("   OK: Conexiones WS (1008) y peticiones HTTP no autorizadas (401) rechazadas correctamente.")

    # Test 2: Separación de connected_devices vs connected_monitors y estado inicial IDLE
    print("\n[TEST 2] Probando conexión autenticada y separación Dispositivos vs Monitores...")
    with client.websocket_connect(f"/ws/iot?token={token}") as ws_device:
        initial_msg = json.loads(ws_device.receive_text())
        assert initial_msg == {
            "type": "STATE",
            "state": "IDLE",
            "mood": "neutral",
        }, f"Estado inicial inesperado: {initial_msg}"

        status_resp = client.get("/iot/status", headers=auth_headers)
        assert status_resp.status_code == 200
        assert status_resp.json() == {
            "connected_devices": 1,
            "connected_monitors": 0,
        }, f"Conteo inesperado: {status_resp.json()}"

        with client.websocket_connect(f"/ws/iot?token={token}&role=monitor") as ws_monitor:
            mon_init = json.loads(ws_monitor.receive_text())
            assert mon_init["state"] == "IDLE"

            status_both = client.get(f"/iot/status?token={token}")
            assert status_both.status_code == 200
            assert status_both.json() == {
                "connected_devices": 1,
                "connected_monitors": 1,
            }, f"Separación dispositivo/monitor falló: {status_both.json()}"
            print(f"   OK: Estado inicial y separación verificados: {status_both.json()}")

        # Al cerrar ws_monitor, connected_monitors vuelve a 0
        status_after = client.get("/iot/status", headers=auth_headers)
        assert status_after.json() == {"connected_devices": 1, "connected_monitors": 0}

        # Test 3: START_SPEECH, envío de chunks PCM binarios y END_SPEECH
        print("\n[TEST 3] Probando flujo de captura de voz (START_SPEECH -> PCM -> END_SPEECH)...")
        ws_device.send_text(json.dumps({"action": "START_SPEECH"}))
        listening_msg = json.loads(ws_device.receive_text())
        assert listening_msg == {
            "type": "STATE",
            "state": "LISTENING",
            "mood": "curious",
        }, f"Se esperaba estado LISTENING, se obtuvo {listening_msg}"

        chunk_1 = b"\x01\x02" * 512  # 1024 bytes
        chunk_2 = b"\x03\x04" * 1024  # 2048 bytes
        ws_device.send_bytes(chunk_1)
        ws_device.send_bytes(chunk_2)

        ws_device.send_text(json.dumps({"action": "END_SPEECH"}))
        thinking_msg = json.loads(ws_device.receive_text())
        assert thinking_msg == {
            "type": "STATE",
            "state": "THINKING",
            "mood": "curious",
        }, f"Se esperaba estado THINKING, se obtuvo {thinking_msg}"

        ack_msg = json.loads(ws_device.receive_text())
        expected_bytes = len(chunk_1) + len(chunk_2)
        assert ack_msg == {
            "type": "SPEECH_RECEIVED",
            "bytes_received": expected_bytes,
        }, f"Acuse de audio inesperado: {ack_msg}"
        print(f"   OK: Flujo de voz completado ({expected_bytes} bytes recibidos).")

        # Test 4: Simulación de eventos product, qr, paid y speaking con URLs absolutas
        print("\n[TEST 4] Probando endpoints de simulación (/iot/simulate/*) y URLs absolutas...")

        # 4.1 Producto
        res_prod = client.post("/iot/simulate/product", headers=auth_headers)
        assert res_prod.status_code == 200
        assert res_prod.json()["clients_notified"] == 1
        ev_prod = json.loads(ws_device.receive_text())
        assert ev_prod["type"] == "SHOW_PRODUCT"
        assert ev_prod["image_url"].startswith(("http://", "https://")), (
            f"image_url debe ser absoluta para ESP32 HTTPClient: {ev_prod['image_url']}"
        )
        assert "/iot/product-image/" in ev_prod["image_url"]
        assert f"token={token}" in ev_prod["image_url"]
        assert "display_price=" in ev_prod["image_url"]
        print(f"   OK: Evento SHOW_PRODUCT recibido con URL absoluta: {ev_prod['image_url']}")

        # 4.2 QR
        res_qr = client.post("/iot/simulate/qr", headers=auth_headers)
        assert res_qr.status_code == 200
        ev_qr = json.loads(ws_device.receive_text())
        assert ev_qr["type"] == "SHOW_QR"
        assert ev_qr["order_id"] == "ORD-SIM-001"
        assert ev_qr["qr_image_url"].startswith(("http://", "https://")), (
            f"qr_image_url debe ser absoluta para ESP32 HTTPClient: {ev_qr['qr_image_url']}"
        )
        assert "/iot/qr-image/ORD-SIM-001" in ev_qr["qr_image_url"]
        assert f"token={token}" in ev_qr["qr_image_url"]
        print(f"   OK: Evento SHOW_QR recibido con URL absoluta: {ev_qr['qr_image_url']}")

        # 4.3 Pago confirmado
        res_paid = client.post("/iot/simulate/paid", headers=auth_headers)
        assert res_paid.status_code == 200
        ev_paid = json.loads(ws_device.receive_text())
        assert ev_paid["type"] == "PAYMENT_CONFIRMED"
        assert ev_paid["order_id"] == "ORD-SIM-001"
        print(f"   OK: Evento PAYMENT_CONFIRMED recibido: {ev_paid['message']}")

        # 4.4 Speaking + streaming PCM binario + retorno a IDLE
        res_speak = client.post("/iot/simulate/speaking", headers=auth_headers)
        assert res_speak.status_code == 200

        ev_speaking = json.loads(ws_device.receive_text())
        assert ev_speaking == {
            "type": "STATE",
            "state": "SPEAKING",
            "mood": "happy",
        }, f"Se esperaba SPEAKING, se obtuvo {ev_speaking}"

        # 1.0 segundo a 16000 Hz, 16-bit mono = 32000 bytes en chunks de 2048 bytes (16 tramas)
        total_pcm_bytes = 0
        binary_frames = 0
        while True:
            raw_msg = ws_device.receive()
            if "bytes" in raw_msg and raw_msg["bytes"] is not None:
                total_pcm_bytes += len(raw_msg["bytes"])
                binary_frames += 1
            elif "text" in raw_msg and raw_msg["text"] is not None:
                end_state = json.loads(raw_msg["text"])
                assert end_state == {
                    "type": "STATE",
                    "state": "IDLE",
                    "mood": "neutral",
                }, f"Se esperaba retorno a IDLE tras hablar, se obtuvo {end_state}"
                break

        assert total_pcm_bytes == 32000, f"Se esperaban 32000 bytes PCM, se recibieron {total_pcm_bytes}"
        assert binary_frames == 16, f"Se esperaban 16 tramas binarias, se recibieron {binary_frames}"
        print(f"   OK: Streaming PCM recibido ({binary_frames} tramas, {total_pcm_bytes} bytes) y retorno a IDLE.")

    # Test 5: Panel HTML /iot/simulator autenticado
    print("\n[TEST 5] Probando panel web GET /iot/simulator con token...")
    sim_resp = client.get(f"/iot/simulator?token={token}")
    assert sim_resp.status_code == 200
    assert "text/html" in sim_resp.headers.get("content-type", "")
    assert "VoloBot IoT" in sim_resp.text
    assert "X-Device-Token" in sim_resp.text
    print("   OK: Panel HTML /iot/simulator responde HTTP 200 correctamente.")

    print("\n[OK] TODOS LOS TESTS DE LA FASE 1 IOT PASARON CON EXITO (5/5 OK)")


if __name__ == "__main__":
    run_tests()
