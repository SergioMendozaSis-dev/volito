import asyncio
import io
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Asegurar path de importación
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import httpx
from fastapi.testclient import TestClient
from PIL import Image

from core import db
from core.config import settings
from main import app
from services.image_optimizer import ImageOptimizer


async def run_tests():
    print("[TEST] Iniciando verificación de Fase 2 IoT (Optimizador JPEG Baseline 240x240 + Endpoints)...")
    client = TestClient(app)
    token = settings.IOT_DEVICE_TOKEN

    # Test 1: Seguridad HTTP 401 sin token en endpoints de imagen y QR
    print("\n[TEST 1] Verificando rechazo HTTP 401 sin token en endpoints de imagen...")
    assert client.get("/iot/product-image/funda-de-silicona-ultrafina-l2kj").status_code == 401
    assert client.get("/iot/qr-image/ORD-SIM-001").status_code == 401
    print("   OK: Peticiones sin token rechazadas con HTTP 401.")

    # Test 2: Endpoint GET /iot/product-image/{slug} (modo fallback sin DB y validación Baseline JPEG)
    print("\n[TEST 2] Probando GET /iot/product-image/funda-de-silicona-ultrafina-l2kj...")
    prod_resp = client.get(f"/iot/product-image/funda-de-silicona-ultrafina-l2kj?token={token}")
    assert prod_resp.status_code == 200, f"Status inesperado: {prod_resp.status_code}"
    assert prod_resp.headers.get("content-type") == "image/jpeg"

    prod_bytes = prod_resp.content
    assert len(prod_bytes) < 25000, f"El JPEG excede 25KB ({len(prod_bytes)} bytes)"
    assert ImageOptimizer.is_baseline_jpeg(prod_bytes) is True, (
        "El JPEG de producto debe ser estrictamente Baseline DCT (SOF0, no progresivo)"
    )

    with Image.open(io.BytesIO(prod_bytes)) as prod_img:
        assert prod_img.size == (240, 240), f"Dimensiones inesperadas: {prod_img.size}"
        assert prod_img.mode == "RGB", f"Modo de color inesperado: {prod_img.mode}"
    print(
        f"   OK: Imagen de producto 240x240 RGB Baseline JPEG validada ({len(prod_bytes)} bytes)."
    )

    # Test 3: Endpoint GET /iot/qr-image/{order_uuid}
    print("\n[TEST 3] Probando GET /iot/qr-image/ORD-SIM-001...")
    qr_resp = client.get(f"/iot/qr-image/ORD-SIM-001?token={token}")
    assert qr_resp.status_code == 200, f"Status inesperado: {qr_resp.status_code}"
    assert qr_resp.headers.get("content-type") == "image/jpeg"

    qr_bytes = qr_resp.content
    assert len(qr_bytes) < 25000, f"El JPEG de QR excede 25KB ({len(qr_bytes)} bytes)"
    assert ImageOptimizer.is_baseline_jpeg(qr_bytes) is True, (
        "El JPEG de QR debe ser estrictamente Baseline DCT (SOF0, no progresivo)"
    )

    with Image.open(io.BytesIO(qr_bytes)) as qr_img:
        assert qr_img.size == (240, 240), f"Dimensiones QR inesperadas: {qr_img.size}"
        assert qr_img.mode == "RGB", f"Modo de color QR inesperado: {qr_img.mode}"
    print(
        f"   OK: Imagen QR 240x240 RGB Baseline JPEG validada ({len(qr_bytes)} bytes)."
    )

    # Test 4: Prueba unitaria de recorte LANCZOS con raw_image_bytes y detección de JPEG progresivo
    print("\n[TEST 4] Probando recorte de foto real (LANCZOS) y detector SOF0 vs SOF2...")
    wide_img = Image.new("RGB", (640, 360), (40, 120, 200))
    raw_buf = io.BytesIO()
    wide_img.save(raw_buf, format="PNG")
    cropped_jpeg = ImageOptimizer.create_product_jpeg_240(
        name="Audífonos Bluetooth Pro",
        price=250.0,
        slug="audifonos-bluetooth-pro",
        raw_image_bytes=raw_buf.getvalue(),
    )
    assert len(cropped_jpeg) < 25000
    assert ImageOptimizer.is_baseline_jpeg(cropped_jpeg) is True
    with Image.open(io.BytesIO(cropped_jpeg)) as c_img:
        assert c_img.size == (240, 240)
        assert c_img.mode == "RGB"

    prog_buf = io.BytesIO()
    wide_img.resize((240, 240)).save(prog_buf, format="JPEG", progressive=True)
    assert ImageOptimizer.is_baseline_jpeg(prog_buf.getvalue()) is False, (
        "is_baseline_jpeg debía rechazar un JPEG progresivo (SOF2)"
    )
    print("   OK: Recorte LANCZOS y rechazo de JPEG progresivo (SOF2) verificados.")

    # Test 5: Integración con base de datos real (ecommerce_db)
    print("\n[TEST 5] Probando integración real con ecommerce_db...")
    await db.connect_dbs()
    try:
        async with db.ecommerce_pool.acquire() as conn:
            sample = await conn.fetchrow("SELECT slug, nombre FROM products LIMIT 1")
        assert sample is not None, "Debe existir al menos un producto en ecommerce_db"
        real_slug = sample["slug"]

        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as async_client:
            real_resp = await async_client.get(
                f"/iot/product-image/{real_slug}",
                headers={"X-Device-Token": token},
            )
            assert real_resp.status_code == 200
            assert real_resp.headers.get("content-type") == "image/jpeg"
            assert len(real_resp.content) < 25000
            assert ImageOptimizer.is_baseline_jpeg(real_resp.content) is True

            with Image.open(io.BytesIO(real_resp.content)) as r_img:
                assert r_img.size == (240, 240)
                assert r_img.mode == "RGB"

            sim_prod = await async_client.post(
                "/iot/simulate/product",
                headers={"X-Device-Token": token},
            )
            assert sim_prod.status_code == 200
            sim_payload = sim_prod.json()["payload"]
            assert sim_payload["image_url"].startswith(("http://", "https://"))
            print(
                f"   OK: Producto real '{real_slug}' ({sample['nombre']}) renderizado desde ecommerce_db "
                f"({len(real_resp.content)} bytes)."
            )
    finally:
        await db.disconnect_dbs()

    print("\n[OK] TODOS LOS TESTS DE LA FASE 2 IOT PASARON CON EXITO (5/5 OK)")


if __name__ == "__main__":
    asyncio.run(run_tests())
