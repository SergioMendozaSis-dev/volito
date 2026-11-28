import asyncio
import io
import json
import os
import sys
import uuid

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Asegurar path de importación
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from PIL import Image

from core import db
from core.config import settings
from main import app
from services.image_optimizer import ImageOptimizer


async def fetch_order_and_qr_from_db(order_uuid: str) -> tuple[dict | None, dict | None]:
    """
    Consulta ecommerce_db.orders y ecommerce_db.bnb_qr_payments para verificar el estado real
    de una orden y su registro bancario QrBNB.
    """
    await db.connect_dbs()
    try:
        async with db.ecommerce_pool.acquire() as conn:
            order_row = await conn.fetchrow(
                "SELECT uuid, total, status, payment_method FROM orders WHERE uuid = $1 LIMIT 1",
                order_uuid,
            )
            qr_row = await conn.fetchrow(
                """
                SELECT id, code, qr_id, reference_id, amount, currency, gloss,
                       COALESCE(qr_image_base64, url) AS qr_image_base64,
                       status, metadata, paid_at
                FROM bnb_qr_payments
                WHERE reference_id = $1
                ORDER BY id DESC
                LIMIT 1
                """,
                order_uuid,
            )
            return (
                dict(order_row) if order_row else None,
                dict(qr_row) if qr_row else None,
            )
    finally:
        await db.disconnect_dbs()


def run_tests():
    print(
        "[TEST] Iniciando verificación de Fase 4 IoT "
        "(BYOK + QrBNB Golden Master + Glosa Legal + Baseline JPEG 240x240 + Webhook Pago Real -> DB Paid + WS + TTS)..."
    )
    token = settings.IOT_DEVICE_TOKEN
    auth_headers = {"X-Device-Token": token}

    with TestClient(app) as client:
        # Test 1: Configuración BYOK (Bring Your Own Key) para Gemini y DeepSeek
        print("\n[TEST 1] Verificando endpoints GET/POST /iot/llm-config (BYOK)...")
        assert client.get("/iot/llm-config").status_code == 401

        initial_cfg = client.get("/iot/llm-config", headers=auth_headers)
        assert initial_cfg.status_code == 200
        assert initial_cfg.json()["has_custom_key"] is False

        custom_key = "AIzaSyDemoKeyForTeammate123bAc"
        set_resp = client.post(
            "/iot/llm-config",
            headers=auth_headers,
            json={"provider": "gemini", "api_key": custom_key},
        )
        assert set_resp.status_code == 200
        set_data = set_resp.json()
        assert set_data["status"] == "ok"
        assert set_data["provider"] == "gemini"
        assert set_data["has_custom_key"] is True
        assert set_data["masked_key"] == "AIza...bAc"

        get_resp = client.get("/iot/llm-config", headers=auth_headers)
        assert get_resp.status_code == 200
        get_data = get_resp.json()
        assert get_data["has_custom_key"] is True
        assert get_data["masked_key"] == "AIza...bAc"

        # Limpiar llave BYOK y restaurar configuración por defecto (.env)
        clear_resp = client.post(
            "/iot/llm-config",
            headers=auth_headers,
            json={"provider": "gemini", "api_key": ""},
        )
        assert clear_resp.status_code == 200
        clear_data = clear_resp.json()
        assert clear_data["has_custom_key"] is False
        assert clear_data["masked_key"] is None
        print("   OK: BYOK configurado, enmascarado ('AIza...bAc') y restaurado a default correctamente.")

        # Test 2: Flujo End-to-End Compra QrBNB -> Glosa Legal -> Imagen 240x240 -> Pago Confirmado -> DB + WS + TTS 16kHz
        print(
            "\n[TEST 2] Probando Compra QrBNB -> Glosa Legal en bnb_qr_payments -> "
            "QR Baseline JPEG 240x240 -> Confirmación Pago -> Push WS + Voz TTS 16kHz..."
        )
        with client.websocket_connect(f"/ws/iot?token={token}") as ws_device:
            init_msg = json.loads(ws_device.receive_text())
            assert init_msg["type"] == "STATE" and init_msg["state"] == "IDLE"

            # Paso 2.1: Crear orden pendiente mediante turno de compra en /iot/voice-turn
            resp_buy = client.post(
                "/iot/voice-turn",
                headers=auth_headers,
                json={
                    "text": "Me llevo la funda de silicona ultrafina, quiero comprarla ya",
                    "device_id": "IOT-TEST-PHASE4",
                },
            )
            assert resp_buy.status_code == 200, f"Error creando orden de compra: {resp_buy.text}"
            buy_data = resp_buy.json()
            assert buy_data["intent"] == "buy"
            assert buy_data["visual_event"] is not None
            assert buy_data["visual_event"]["type"] == "SHOW_QR"

            order_uuid = str(buy_data["visual_event"]["order_id"])
            expected_amount = buy_data["visual_event"]["amount"]
            uuid.UUID(order_uuid)

            # Verificar cumplimiento de glosa legal en el evento visual
            event_gloss = str(buy_data["visual_event"].get("gloss") or "")
            expected_gloss_prefix = f"Donacion Prueba QrBNB - Ref {order_uuid[:8]}"
            assert event_gloss == expected_gloss_prefix, (
                f"Glosa inválida en visual_event: '{event_gloss}' != '{expected_gloss_prefix}'"
            )

            # Consumir los eventos del turno de compra hasta retornar a IDLE
            while True:
                raw_msg = ws_device.receive()
                if "text" in raw_msg and raw_msg["text"] is not None:
                    ev = json.loads(raw_msg["text"])
                    if ev.get("type") == "STATE" and ev.get("state") == "IDLE":
                        break

            # Paso 2.2: Verificar GET /iot/qr-image/{order_uuid} renderiza 240x240 Baseline JPEG (SOF0) desde bnb_qr_payments
            qr_img_resp = client.get(f"/iot/qr-image/{order_uuid}", headers=auth_headers)
            assert qr_img_resp.status_code == 200, f"Error obteniendo imagen QR: {qr_img_resp.status_code}"
            assert qr_img_resp.headers["content-type"] == "image/jpeg"
            jpeg_bytes = qr_img_resp.content
            assert ImageOptimizer.is_baseline_jpeg(jpeg_bytes), "El QR generado no es Baseline JPEG (SOF0)"
            with Image.open(io.BytesIO(jpeg_bytes)) as pil_qr:
                assert pil_qr.size == (240, 240), f"Dimensiones incorrectas: {pil_qr.size}"
                assert pil_qr.mode == "RGB", f"Modo de color incorrecto: {pil_qr.mode}"
            print(
                f"   OK: GET /iot/qr-image/{order_uuid} retornó Baseline JPEG (SOF0) 240x240 RGB ({len(jpeg_bytes)} bytes)."
            )

            # Paso 2.3: Disparar el callback B2B /internal/iot-payment-confirmed con el order_id
            resp_confirm = client.post(
                "/internal/iot-payment-confirmed",
                json={"order_id": order_uuid, "speak": True},
            )
            assert resp_confirm.status_code == 200, f"Error en confirmación de pago: {resp_confirm.text}"
            confirm_data = resp_confirm.json()
            assert confirm_data["status"] == "paid"
            assert confirm_data["order_id"] == order_uuid
            assert confirm_data["db_updated"] is True
            assert confirm_data["bnb_qr_updated"] is True
            assert confirm_data["pcm_bytes_sent"] > 10000

            # Paso 2.4: Verificar eventos WebSocket en el dispositivo ESP32
            ws_payment_events = []
            pcm_bytes_received = 0
            pcm_chunks_received = 0

            while True:
                raw_msg = ws_device.receive()
                if "text" in raw_msg and raw_msg["text"] is not None:
                    ev = json.loads(raw_msg["text"])
                    ws_payment_events.append(ev)
                    if ev.get("type") == "STATE" and ev.get("state") == "IDLE":
                        break
                elif "bytes" in raw_msg and raw_msg["bytes"] is not None:
                    pcm_bytes_received += len(raw_msg["bytes"])
                    pcm_chunks_received += 1

            ev_sequence = [
                f"{e.get('type')}:{e.get('state')}" if e.get("type") == "STATE" else e.get("type")
                for e in ws_payment_events
            ]
            assert "PAYMENT_CONFIRMED" in ev_sequence, f"Faltó PAYMENT_CONFIRMED en {ev_sequence}"
            assert "STATE:SPEAKING" in ev_sequence, f"Faltó STATE:SPEAKING en {ev_sequence}"
            assert ev_sequence[-1] == "STATE:IDLE", f"Se esperaba cierre en STATE:IDLE, se obtuvo {ev_sequence}"
            assert pcm_bytes_received > 10000, f"Audio PCM insuficiente: {pcm_bytes_received} bytes"
            assert pcm_bytes_received == confirm_data["pcm_bytes_sent"]

            paid_ev = next(e for e in ws_payment_events if e.get("type") == "PAYMENT_CONFIRMED")
            assert paid_ev["order_id"] == order_uuid
            assert paid_ev["amount"] == expected_amount
            assert paid_ev["message"] == "¡Pago recibido con éxito!"
            print(
                f"   OK: Secuencia de pago verificada {ev_sequence} | Orden: {order_uuid} ({expected_amount}) | "
                f"Audio confirmación TTS: {pcm_chunks_received} tramas ({pcm_bytes_received} bytes)."
            )

    # Paso 2.5: Consultar ecommerce_db.orders y ecommerce_db.bnb_qr_payments directamente
    db_order, db_qr = asyncio.run(fetch_order_and_qr_from_db(order_uuid))
    assert db_order is not None, f"La orden {order_uuid} no existe en ecommerce_db.orders"
    assert db_order["status"] == "paid", f"Se esperaba orders.status='paid' en BD, se obtuvo '{db_order['status']}'"

    assert db_qr is not None, f"El registro QrBNB para {order_uuid} no existe en ecommerce_db.bnb_qr_payments"
    assert db_qr["gloss"].startswith("Donacion Prueba QrBNB - Ref "), (
        f"Glosa ilegal en bnb_qr_payments: '{db_qr['gloss']}'"
    )
    lower_gloss = db_qr["gloss"].lower()
    for forbidden_word in ("funda", "silicona", "ultrafina", "audifono", "cargador"):
        assert forbidden_word not in lower_gloss, (
            f"La glosa bancaria NUNCA debe contener nombres de productos ('{forbidden_word}' en '{db_qr['gloss']}')"
        )
    assert db_qr["qr_image_base64"] and len(db_qr["qr_image_base64"]) > 100, "qr_image_base64 vacío en bnb_qr_payments"
    assert db_qr["status"] == "PAID", f"Se esperaba bnb_qr_payments.status='PAID', se obtuvo '{db_qr['status']}'"
    assert db_qr["paid_at"] is not None, "Se esperaba bnb_qr_payments.paid_at != None tras confirmar pago"

    print(
        f"   OK: Orden {order_uuid} en ecommerce_db.orders (status='{db_order['status']}') y "
        f"bnb_qr_payments (qr_id='{db_qr['qr_id']}', gloss='{db_qr['gloss']}', status='{db_qr['status']}')."
    )

    print("\n[OK] TODOS LOS TESTS DE LA FASE 4 IOT + QRBNB GOLDEN MASTER PASARON CON EXITO (2/2 OK)")


if __name__ == "__main__":
    run_tests()
