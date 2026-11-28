import asyncio
import os
import sys
import uuid

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Asegurar path de importación
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import db
from core.config import settings
from services.ai_engine import EmbeddingsEngine
from services.whatsapp_service import WhatsAppService
from services.deepseek_service import DeepSeekService
from services.order_service import OrderService
from services.chat_processor import ChatProcessor
from repositories import LeadRepository, ProductRepository

async def run_tests():
    print("🚀 [TEST] Iniciando verificación integral de Fase 2 (Servicios Especializados)...")
    await db.connect_dbs()
    EmbeddingsEngine.load_model()

    try:
        # Test 1: DeepSeekService - System Prompt
        print("\n🧪 [TEST 1] Probando DeepSeekService.build_system_prompt...")
        prompt = DeepSeekService.build_system_prompt(
            rag_context_str="Producto: Funda Shockproof | Slug: funda-shockproof | Precio: 50.0",
            cart_items=[],
            is_troll=False
        )
        assert "REGLAS INVIOLABLES" in prompt, "Prompt debe contener reglas de no alucinar slugs"
        assert "funda-shockproof" in prompt, "Prompt debe contener el contexto de inventario"
        print("   ✅ build_system_prompt OK: Reglas y contexto inyectados correctamente.")

        # Test 2: DeepSeekService - Inferencia con fallback de seguridad
        print("\n🧪 [TEST 2] Probando DeepSeekService.generate_response...")
        content, tokens = await DeepSeekService.generate_response(
            history=[{"role": "user", "content": "Hola casero"}],
            rag_context_str="Sin productos",
            cart_items=[],
            is_troll=False
        )
        assert isinstance(content, dict), "Respuesta debe ser dict"
        assert "message" in content, "Respuesta debe contener 'message'"
        print(f"   ✅ generate_response OK: Contenido={content['message'][:40]}... (Tokens={tokens})")

        # Test 3: OrderService - Validación de items
        print("\n🧪 [TEST 3] Probando OrderService.validate_items...")
        # 3.1 Carrito vacío
        ok_vacio, msg_vacio = await OrderService.validate_items([])
        assert not ok_vacio, "Carrito vacío debe ser inválido"
        print(f"   ✅ Carrito vacío rechazado: '{msg_vacio}'")

        # 3.2 Slug fantasma
        ok_fantasma, msg_fantasma = await OrderService.validate_items([{"slug": "producto-imaginario-123", "qty": 1}])
        assert not ok_fantasma, "Slug fantasma debe ser inválido"
        print(f"   ✅ Slug fantasma rechazado: '{msg_fantasma}'")

        # 3.3 Producto real de ecommerce_db
        async with db.ecommerce_pool.acquire() as conn:
            real_product = await conn.fetchrow("SELECT slug FROM products LIMIT 1")

        if real_product:
            real_slug = real_product['slug']
            ok_real, msg_real = await OrderService.validate_items([{"slug": real_slug, "qty": 2}])
            assert ok_real, f"Producto real '{real_slug}' debe ser válido"
            print(f"   ✅ Producto real '{real_slug}' validado con éxito.")

            # Test 4: OrderService - Creación y Magic Link
            print("\n🧪 [TEST 4] Probando OrderService.process_and_create_order...")
            lead = await LeadRepository.get_or_create(f"59177{uuid.uuid4().hex[:6]}")
            url, total = await OrderService.process_and_create_order(
                lead_id=lead['id'],
                items=[{"slug": real_slug, "qty": 2}]
            )
            assert url is not None, "Debe generar URL de checkout"
            assert "/checkout/" in url, "La URL debe ser un enlace de checkout"
            assert total > 0, "El total debe ser mayor a 0"
            print(f"   ✅ process_and_create_order OK: Magic Link={url}, Total={total} Bs")

        # Test 5: ChatProcessor Orquestador (test_mode=True)
        print("\n🧪 [TEST 5] Probando ChatProcessor orquestador integral...")
        resultado = await ChatProcessor.process_message_async(
            {"from": "59177000000", "text": "Hola, necesito audífonos para correr"},
            test_mode=True
        )
        assert "message" in resultado, "ChatProcessor debe retornar 'message'"
        print(f"   ✅ ChatProcessor orquestador OK: {resultado['message'][:50]}...")

        print("\n🎉 ¡TODOS LOS TESTS DE LA FASE 2 PASARON CON ÉXITO ROTUNDO! (5/5 OK)")

    finally:
        await db.disconnect_dbs()

if __name__ == "__main__":
    asyncio.run(run_tests())
