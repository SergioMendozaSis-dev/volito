import asyncio
import io
import json
import os
import sys
import uuid
import wave

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Asegurar path de importación
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient

from core import db
from core.config import settings
from main import app
from services.image_optimizer import ImageOptimizer
from services.voice_service import VoiceService


async def verify_order_in_db(order_uuid: str) -> dict | None:
    """
    Consulta ecommerce_db.orders para confirmar que la orden fue persistida realmente.
    """
    await db.connect_dbs()
    try:
        async with db.ecommerce_pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT uuid, total, status, payment_method FROM orders WHERE uuid = $1 LIMIT 1",
                order_uuid,
            )
            return dict(row) if row else None
    finally:
        await db.disconnect_dbs()


def run_tests():
    print("[TEST] Iniciando verificación de Fase 3 IoT (Voz en Tiempo Real: STT + RAG + TTS Neuronal 16kHz + QR)...")
    token = settings.IOT_DEVICE_TOKEN
    auth_headers = {"X-Device-Token": token}

    # Test 1: Empaquetado PCM crudo a contenedor RIFF/WAV (16kHz, 16-bit, mono)
    print("\n[TEST 1] Verificando VoiceService.pcm_to_wav_bytes (16kHz, 16-bit, Mono)...")
    raw_pcm_sample = b"\x00\x01" * 16000  # 1 segundo = 32000 bytes
    wav_bytes = VoiceService.pcm_to_wav_bytes(raw_pcm_sample, sample_rate=16000)
    assert wav_bytes[:4] == b"RIFF", "El archivo WAV debe iniciar con cabecera RIFF"
    assert wav_bytes[8:12] == b"WAVE", "El archivo WAV debe contener firma WAVE"
    assert len(wav_bytes) == len(raw_pcm_sample) + 44, "El contenedor WAV debe añadir 44 bytes de cabecera"

    with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
        assert wf.getnchannels() == 1, f"Se esperaba 1 canal (mono), se obtuvo {wf.getnchannels()}"
        assert wf.getsampwidth() == 2, f"Se esperaba 2 bytes (16-bit), se obtuvo {wf.getsampwidth()}"
        assert wf.getframerate() == 16000, f"Se esperaba 16000 Hz, se obtuvo {wf.getframerate()}"
        assert wf.getnframes() == 16000, f"Se esperaban 16000 frames, se obtuvo {wf.getnframes()}"
    print("   OK: Contenedor RIFF/WAV 16kHz 16-bit mono validado correctamente.")

    # Test 2: Síntesis TTS Neuronal (es-BO-MarceloNeural) decodificada en memoria a PCM 16kHz 16-bit mono
    print("\n[TEST 2] Probando síntesis neuronal Edge TTS (es-BO-MarceloNeural) -> PCM 16kHz...")
    tts_pcm = asyncio.run(
        VoiceService.synthesize_speech_pcm("Hola casero, tenemos fundas disponibles.")
    )
    assert isinstance(tts_pcm, bytes), "synthesize_speech_pcm debe retornar bytes"
    assert len(tts_pcm) > 10000, f"Audio PCM demasiado corto ({len(tts_pcm)} bytes)"
    assert len(tts_pcm) % 2 == 0, "El flujo PCM de 16 bits debe tener una cantidad par de bytes"
    duration_sec = len(tts_pcm) / 32000.0
    print(
        f"   OK: Audio neuronal PCM generado en memoria ({len(tts_pcm)} bytes, ~{duration_sec:.2f}s a 16kHz)."
    )

    # Test 3 y 4: Ciclo conversacional completo con lifespan activo (DBs + EmbeddingsEngine + WebSocket)
    order_uuid_created = None
    with TestClient(app) as client:
        with client.websocket_connect(f"/ws/iot?token={token}") as ws_device:
            init_msg = json.loads(ws_device.receive_text())
            assert init_msg["type"] == "STATE" and init_msg["state"] == "IDLE"

            # Test 3: Consulta de catálogo -> THINKING -> SHOW_PRODUCT -> SPEAKING -> PCM -> IDLE
            print("\n[TEST 3] Probando turno de consulta de producto vía POST /iot/voice-turn...")
            resp_inquiry = client.post(
                "/iot/voice-turn",
                headers=auth_headers,
                json={
                    "text": "Hola casero, ¿qué fundas o audífonos tienes?",
                    "device_id": "IOT-TEST-PHASE3",
                },
            )
            assert resp_inquiry.status_code == 200, f"Error HTTP: {resp_inquiry.text}"
            inquiry_data = resp_inquiry.json()
            assert inquiry_data["status"] == "ok"
            assert inquiry_data["visual_event"] is not None
            assert inquiry_data["visual_event"]["type"] == "SHOW_PRODUCT"
            assert inquiry_data["pcm_bytes_sent"] > 10000

            ws_events_inquiry = []
            pcm_bytes_inquiry = 0
            pcm_chunks_inquiry = 0

            while True:
                raw_msg = ws_device.receive()
                if "text" in raw_msg and raw_msg["text"] is not None:
                    ev = json.loads(raw_msg["text"])
                    ws_events_inquiry.append(ev)
                    if ev.get("type") == "STATE" and ev.get("state") == "IDLE":
                        break
                elif "bytes" in raw_msg and raw_msg["bytes"] is not None:
                    pcm_bytes_inquiry += len(raw_msg["bytes"])
                    pcm_chunks_inquiry += 1

            event_types = [
                f"{e.get('type')}:{e.get('state')}" if e.get("type") == "STATE" else e.get("type")
                for e in ws_events_inquiry
            ]
            assert "STATE:THINKING" in event_types, f"Faltó STATE:THINKING en {event_types}"
            assert "SHOW_PRODUCT" in event_types, f"Faltó SHOW_PRODUCT en {event_types}"
            assert "STATE:SPEAKING" in event_types, f"Faltó STATE:SPEAKING en {event_types}"
            assert event_types[-1] == "STATE:IDLE", f"El turno debía cerrar en STATE:IDLE, se obtuvo {event_types}"
            assert pcm_bytes_inquiry == inquiry_data["pcm_bytes_sent"]

            show_prod_ev = next(e for e in ws_events_inquiry if e.get("type") == "SHOW_PRODUCT")
            img_path = show_prod_ev["image_url"].split("http://testserver")[-1]
            img_resp = client.get(img_path)
            assert img_resp.status_code == 200
            assert ImageOptimizer.is_baseline_jpeg(img_resp.content) is True
            print(
                f"   OK: Secuencia WS verificada {event_types} | Producto: '{show_prod_ev['name']}' "
                f"({show_prod_ev['price']}) | Audio TTS: {pcm_chunks_inquiry} tramas ({pcm_bytes_inquiry} bytes)."
            )

            # Test 4: Intención de compra -> THINKING -> SHOW_QR (orden real en BD) -> SPEAKING -> PCM -> IDLE
            print("\n[TEST 4] Probando turno de compra real y generación de QR vía POST /iot/voice-turn...")
            resp_buy = client.post(
                "/iot/voice-turn",
                headers=auth_headers,
                json={
                    "text": "Me llevo la funda de silicona ultrafina, quiero comprarla ya",
                    "device_id": "IOT-TEST-PHASE3",
                },
            )
            assert resp_buy.status_code == 200, f"Error HTTP en compra: {resp_buy.text}"
            buy_data = resp_buy.json()
            assert buy_data["status"] == "ok"
            assert buy_data["intent"] == "buy", f"Se esperaba intent='buy', se obtuvo {buy_data['intent']}"
            assert buy_data["visual_event"] is not None
            assert buy_data["visual_event"]["type"] == "SHOW_QR"

            ws_events_buy = []
            pcm_bytes_buy = 0
            pcm_chunks_buy = 0

            while True:
                raw_msg = ws_device.receive()
                if "text" in raw_msg and raw_msg["text"] is not None:
                    ev = json.loads(raw_msg["text"])
                    ws_events_buy.append(ev)
                    if ev.get("type") == "STATE" and ev.get("state") == "IDLE":
                        break
                elif "bytes" in raw_msg and raw_msg["bytes"] is not None:
                    pcm_bytes_buy += len(raw_msg["bytes"])
                    pcm_chunks_buy += 1

            buy_event_types = [
                f"{e.get('type')}:{e.get('state')}" if e.get("type") == "STATE" else e.get("type")
                for e in ws_events_buy
            ]
            assert "STATE:THINKING" in buy_event_types
            assert "SHOW_QR" in buy_event_types
            assert "STATE:SPEAKING" in buy_event_types
            assert buy_event_types[-1] == "STATE:IDLE"
            assert pcm_bytes_buy > 10000

            show_qr_ev = next(e for e in ws_events_buy if e.get("type") == "SHOW_QR")
            order_uuid_created = show_qr_ev["order_id"]
            # Validar que order_id es un UUID real
            uuid.UUID(str(order_uuid_created))

            qr_path = show_qr_ev["qr_image_url"].split("http://testserver")[-1]
            qr_resp = client.get(qr_path)
            assert qr_resp.status_code == 200
            assert ImageOptimizer.is_baseline_jpeg(qr_resp.content) is True
            print(
                f"   OK: Orden QR generada UUID={order_uuid_created} ({show_qr_ev['amount']}) | "
                f"Audio TTS: {pcm_chunks_buy} tramas ({pcm_bytes_buy} bytes)."
            )

    # Confirmar que la orden existe físicamente en ecommerce_db.orders
    assert order_uuid_created is not None
    db_order = asyncio.run(verify_order_in_db(order_uuid_created))
    assert db_order is not None, f"La orden {order_uuid_created} no fue encontrada en ecommerce_db.orders"
    assert db_order["status"] == "pending"
    print(
        f"   OK: Orden {order_uuid_created} verificada en ecommerce_db.orders "
        f"(status={db_order['status']}, total=Bs. {float(db_order['total']):.2f})."
    )

    print("\n[OK] TODOS LOS TESTS DE LA FASE 3 IOT PASARON CON EXITO (4/4 OK)")


if __name__ == "__main__":
    run_tests()
