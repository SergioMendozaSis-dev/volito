import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from core.config import settings
from main import app


async def run_dashboard_tests():
    print("[TEST] Iniciando verificación del Dashboard Ejecutivo DarkoSync IoT...")
    client = TestClient(app)
    token = settings.IOT_DEVICE_TOKEN

    # Test 1: Seguridad 401 en endpoints del dashboard sin token
    print("\n[TEST 1] Verificando rechazo 401 sin token de seguridad...")
    r1 = client.get("/iot/dashboard/metrics")
    r2 = client.get("/iot/dashboard", follow_redirects=False)
    assert r1.status_code == 401, f"Status inesperado en metrics: {r1.status_code}"
    assert r2.status_code == 303, f"Status inesperado en dashboard (debe redirigir a login): {r2.status_code}"
    assert r2.headers.get("location") == "/iot/login"
    print("   OK: Peticiones no autorizadas protegidas (API 401, Web 303 a /iot/login).")

    # Test 2: Endpoint GET /iot/dashboard/metrics con token válido
    print("\n[TEST 2] Verificando contrato de datos en GET /iot/dashboard/metrics...")
    m_resp = client.get(f"/iot/dashboard/metrics?token={token}")
    assert m_resp.status_code == 200, f"Error en métricas: {m_resp.status_code}"
    data = m_resp.json()
    assert data.get("status") == "ok"
    assert "kpis" in data, "Faltan KPIs en respuesta"
    assert "embudo" in data, "Falta embudo conversacional"
    assert "productos_top" in data, "Faltan productos top"
    assert "rendimiento_ventas" in data, "Falta rendimiento de ventas"
    assert "telemetria_iot" in data, "Falta telemetría IoT"
    assert "alertas_recientes" in data, "Faltan alertas"

    kpis = data["kpis"]
    assert "ventas_completadas" in kpis
    assert "mensajes_por_venta" in kpis
    assert "conversion_compra" in kpis
    assert "totems_operativos" in kpis
    assert "ingresos_totales_bs" in kpis
    print(f"   OK: KPIs verificados -> Ventas: {kpis['ventas_completadas']['valor']}, Ingresos: {kpis['ingresos_totales_bs']}.")

    # Test 3: Embudo conversacional (4 etapas)
    print("\n[TEST 3] Verificando embudo conversacional de 4 etapas...")
    embudo = data["embudo"]
    assert len(embudo) == 4
    etapas = [e["etapa"] for e in embudo]
    assert "Conversaciones iniciadas" in etapas
    assert "Ventas completadas" in etapas
    print(f"   OK: Embudo de 4 etapas validado ({[e['conteo'] for e in embudo]}).")

    # Test 4: Telemetría IoT del ESP32 (sin rollo de papel)
    print("\n[TEST 4] Verificando telemetría del nodo físico ESP32...")
    telemetria = data["telemetria_iot"]
    assert len(telemetria) >= 4
    nombres_sensores = [s["nombre"] for s in telemetria]
    assert any("ESP32" in n for n in nombres_sensores)
    assert any("Wi-Fi" in n for n in nombres_sensores)
    assert any("ST7789" in n for n in nombres_sensores)
    assert any("Audio I2S" in n for n in nombres_sensores)
    assert not any("papel" in n.lower() for n in nombres_sensores), "¡No debe haber papel de impresora!"
    print(f"   OK: Telemetría de hardware realista validada ({len(telemetria)} nodos).")

    # Test 5: Endpoint GET /iot/dashboard entrega HTML5 DarkoSync
    print("\n[TEST 5] Verificando renderizado HTML5 de /iot/dashboard...")
    d_resp = client.get(f"/iot/dashboard?token={token}")
    assert d_resp.status_code == 200
    assert "text/html" in d_resp.headers.get("content-type", "")
    html_text = d_resp.text
    assert "DARKOSYNC" in html_text
    assert "Resumen del negocio" in html_text
    assert "Embudo conversacional" in html_text
    assert "Estado de dispositivos IoT" in html_text
    assert "view-simulator" in html_text, "El simulador de El Bicho debe estar integrado en DarkoSync"
    print(f"   OK: HTML5 DarkoSync renderizado ({len(html_text)} bytes).")

    # Test 6: Endpoint GET /iot/simulator redirige a /iot/dashboard?tab=simulator
    print("\n[TEST 6] Verificando redirección 307 de /iot/simulator hacia DarkoSync...")
    sim_resp = client.get(f"/iot/simulator?token={token}", follow_redirects=False)
    assert sim_resp.status_code in (307, 303, 302, 301), f"Status inesperado en redirect: {sim_resp.status_code}"
    loc = sim_resp.headers.get("location", "")
    assert "/iot/dashboard?tab=simulator" in loc
    print(f"   OK: Redirección transparente confirmada hacia '{loc}'.")

    # Test 7: Verificando generación de QR ultra-nítido <24KB Baseline JPEG
    print("\n[TEST 7] Verificando contrato de QR JPEG 240x240...")
    from services.image_optimizer import ImageOptimizer
    # Dummy base64 png
    test_qr_bytes = ImageOptimizer.create_qr_jpeg_240(
        qr_data="00020101021226580014bo.com.bnb.qr0116TEST001520400005303068",
        amount_str="Bs. 120.00",
        order_id="ORD-TEST-001",
    )
    assert len(test_qr_bytes) < 24000, f"QR excede 24KB: {len(test_qr_bytes)} bytes"
    assert ImageOptimizer.is_baseline_jpeg(test_qr_bytes), "El QR debe ser Baseline JPEG SOF0"
    print(f"   OK: Generación de QR validada ({len(test_qr_bytes)} bytes, Baseline SOF0).")

    print("\n[OK] TODOS LOS TESTS DEL DASHBOARD DARKOSYNC PASARON CON EXITO (7/7 OK)")


def test_dashboard_suite():
    asyncio.run(run_dashboard_tests())


if __name__ == "__main__":
    asyncio.run(run_dashboard_tests())
