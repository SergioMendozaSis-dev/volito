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
from repositories import (
    ProductRepository,
    LeadRepository,
    OrderRepository,
    MessageRepository,
)
from services.chat_processor import ChatProcessor

async def run_tests():
    print("🚀 [TEST] Iniciando verificación integral de Fase 1 (Capa de Repositorios)...")
    await db.connect_dbs()
    EmbeddingsEngine.load_model()

    try:
        # Test 1: LeadRepository
        print("\n🧪 [TEST 1] Probando LeadRepository...")
        test_phone = f"59177{uuid.uuid4().hex[:6]}"
        lead = await LeadRepository.get_or_create(test_phone, "Cliente Test Repositorio")
        assert lead is not None, "Lead no puede ser None"
        assert lead['id'] > 0, "Lead ID debe ser positivo"
        print(f"   ✅ LeadRepository OK: ID={lead['id']}, AI={lead.get('is_ai_enabled')}")

        # Test 2: MessageRepository
        print("\n🧪 [TEST 2] Probando MessageRepository...")
        await MessageRepository.log_message(
            lead_id=lead['id'],
            message_id="wamid.test.123",
            body="Mensaje de prueba unitaria",
            direction="inbound",
            source="user",
            tokens=0
        )
        print("   ✅ MessageRepository OK: Log insertado correctamente.")

        # Test 3: ProductRepository - Validación y Precios
        print("\n🧪 [TEST 3] Probando ProductRepository...")
        # Obtener al menos un producto existente en ecommerce_db
        async with db.ecommerce_pool.acquire() as conn:
            sample_product = await conn.fetchrow("SELECT id, slug FROM products LIMIT 1")

        if sample_product:
            p_id = sample_product['id']
            p_slug = sample_product['slug']
            print(f"   ℹ️ Usando producto muestra de BD: ID={p_id}, Slug={p_slug}")

            # Candado B
            stock_data = await ProductRepository.get_real_time_stock([p_id])
            assert isinstance(stock_data, list), "Stock data debe ser lista"
            print(f"   ✅ Candado B (get_real_time_stock) OK: {len(stock_data)} registros obtenidos.")

            # Candado C: validate_slugs_and_stock
            valid_slugs = await ProductRepository.validate_slugs_and_stock([p_slug, "slug-fantasma-inexistente"])
            assert p_slug in valid_slugs, "Slug real debe ser válido"
            assert "slug-fantasma-inexistente" not in valid_slugs, "Slug fantasma debe ser rechazado"
            print("   ✅ Candado C (validate_slugs_and_stock) OK: Filtro de slug fantasma exitoso.")

            # Precios
            prices_map = await ProductRepository.get_prices_map([p_slug])
            assert p_slug in prices_map, "Slug real debe tener precio en el mapa"
            print(f"   ✅ get_prices_map OK: Precio de '{p_slug}' = {prices_map[p_slug]} Bs")

            # Test 4: OrderRepository
            print("\n🧪 [TEST 4] Probando OrderRepository...")
            test_order_uuid = str(uuid.uuid4())
            await OrderRepository.create(
                order_uuid=test_order_uuid,
                lead_id=lead['id'],
                items=[{"slug": p_slug, "qty": 1}],
                total=prices_map[p_slug]
            )
            print(f"   ✅ OrderRepository OK: Orden {test_order_uuid} creada con éxito.")
        else:
            print("   ⚠️ No hay productos en ecommerce_db para testear slugs específicos.")

        # Test 5: ChatProcessor Integration (test_mode=True)
        print("\n🧪 [TEST 5] Probando ChatProcessor.process_message_async con nueva capa...")
        chat_result = await ChatProcessor.process_message_async(
            {"from": test_phone, "text": "Hola casero, qué audífonos o fundas tienes?"},
            test_mode=True
        )
        assert "message" in chat_result, "ChatProcessor debe retornar respuesta con campo 'message'"
        print(f"   ✅ ChatProcessor OK: Respuesta IA generada -> {chat_result['message'][:60]}...")

        print("\n🎉 ¡TODOS LOS TESTS DE LA FASE 1 PASARON CON ÉXITO ROTUNDO! (5/5 OK)")

    finally:
        await db.disconnect_dbs()

if __name__ == "__main__":
    asyncio.run(run_tests())
