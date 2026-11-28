import json
import logging
import re
from core import db
from services.ai_engine import EmbeddingsEngine
from services.whatsapp_service import WhatsAppService
from services.deepseek_service import DeepSeekService
from services.order_service import OrderService
from repositories import (
    ProductRepository,
    LeadRepository,
    MessageRepository,
)

logger = logging.getLogger(__name__)

class ChatProcessor:
    """
    Orquestador delgado de la conversación de ventas en WhatsApp.
    Coordina Repositorios (Persistencia) y Servicios (Infraestructura / Dominio).
    """

    # Precompiled pattern for common toxic/abusive insults
    _PROHIBITED_WORDS = {
        'mierda', 'carajo', 'pendejo', 'estúpido', 'estupido', 
        'idiota', 'imbécil', 'imbecil', 'cojudo', 'puta'
    }
    _PROHIBITED_REGEX = re.compile(
        r'\b(' + '|'.join(re.escape(w) for w in _PROHIBITED_WORDS) + r')\b', 
        re.IGNORECASE
    )

    @classmethod
    def contains_prohibited_words(cls, text: str) -> bool:
        """
        Filtro de seguridad Nivel 1 para lenguaje abusivo u ofensivo.
        """
        if not text:
            return False
        return bool(cls._PROHIBITED_REGEX.search(text))

    @classmethod
    async def send_whatsapp_message(cls, phone: str, text: str) -> bool:
        """ Fachada hacia WhatsAppService """
        return await WhatsAppService.send_message(phone, text)

    @classmethod
    async def send_fallback_message(cls, phone: str) -> bool:
        """ Fachada hacia WhatsAppService para mensajes de contingencia """
        return await WhatsAppService.send_fallback_message(phone)

    @classmethod
    async def process_message_async(cls, msg_data: dict, test_mode: bool = False) -> dict:
        """
        Flujo maestro de atención:
        1. Identificación y auditoría de lead.
        2. RAG Triple Candado (Semántica + Stock Real SQL).
        3. Generación de respuesta con DeepSeekService.
        4. Transacción de compra con OrderService si intent == 'buy'.
        5. Actualización de memoria en Redis y despacho a Meta.
        """
        try:
            text = msg_data.get('text', '')
            phone = msg_data.get('from', 'test_user')
            wamid = msg_data.get('wamid', '')

            logger.info(f"Procesando msg para {phone}: {text[:30]}...")

            # 1. Registro Inbound y Verificación de Estado
            lead = await LeadRepository.get_or_create(phone)

            if not test_mode:
                await MessageRepository.log_message(lead['id'], wamid, text, 'inbound', 'user')

            # Protocolo Human-in-the-Loop
            if not lead.get('is_ai_enabled', True):
                logger.info(f"Intervención humana activa para {phone}. IA silenciada.")
                return {"status": "human_intervention_active"}

            is_troll = cls.contains_prohibited_words(text)

            # Recuperar Historial y Carrito de Redis
            redis_chat_key = f"chat:{phone}"
            cart_redis_key = f"cart:{phone}"
            raw_history = []
            cart_redis = []

            if db.redis_client:
                try:
                    raw_history = await db.redis_client.lrange(redis_chat_key, 0, -1)
                    cart_raw = await db.redis_client.get(cart_redis_key)
                    if cart_raw:
                        cart_redis = json.loads(cart_raw)
                except Exception as e:
                    logger.warning(f"Redis no disponible para lectura de sesión: {e}")

            history = [json.loads(h) for h in raw_history] if raw_history else []

            # 2. RAG Triple Candado
            # Candado A: Búsqueda Semántica Vectorial
            vector = await EmbeddingsEngine.generate_embedding_async(text)
            similar_products = await EmbeddingsEngine.search_similar_products(vector, limit=3)
            product_ids = [p['product_id'] for p in similar_products]

            # Candado B: Hidratación con stock real desde ProductRepository
            sql_truth = await ProductRepository.get_real_time_stock(product_ids)

            rag_context_str = "No tenemos productos relevantes con stock en este momento."
            if sql_truth:
                lines = [
                    f"Producto: {p['nombre']} | Slug: {p['slug']} | Precio: {p['precio']} | Stock: {p['stock']} | Variante: {p['atributos']}"
                    for p in sql_truth
                ]
                rag_context_str = "\n".join(lines)

            # Formatear mensajes para el LLM
            formatted_history = []
            for msg in history:
                role = "assistant" if msg.get("role") == "model" else "user"
                formatted_history.append({"role": role, "content": msg.get("content", "")})
            formatted_history.append({"role": "user", "content": text})

            # 3. Inferencia con DeepSeekService
            content, tokens_used = await DeepSeekService.generate_response(
                history=formatted_history,
                rag_context_str=rag_context_str,
                cart_items=cart_redis,
                is_troll=is_troll
            )

            final_message = content.get('message', 'Un momento por favor.')
            intent = content.get('intent', 'chat')
            items = content.get('items', [])

            if cls.contains_prohibited_words(final_message):
                intent = 'troll'
                items = []
                final_message = "¡Jajaja casero! Casi me haces decir una locura 😂 ¿Qué buscabas realmente?"

            # 4. Flujo de Compra (Candado C & OrderService)
            compra_items = items if items else cart_redis
            if intent == 'buy' and compra_items and not is_troll:
                is_valid, error_msg = await OrderService.validate_items(compra_items)
                if not is_valid:
                    final_message = error_msg
                    items = []
                else:
                    checkout_url, total_calc = await OrderService.process_and_create_order(
                        lead['id'], compra_items, cart_redis_key
                    )
                    if checkout_url:
                        final_message = (
                            f"¡Ya está tu pedido, casero! Aquí tienes el resumen exacto y tu código seguro (BNB) para pagarlo al instante:\n\n{checkout_url}"
                        )
                        items = []

            logger.info(f"Respuesta generada para {phone}: {final_message[:50]}...")

            # 5. Persistencia y Envío
            if not test_mode:
                if db.redis_client:
                    try:
                        await db.redis_client.rpush(redis_chat_key, json.dumps({'role': 'user', 'content': text}))
                        await db.redis_client.rpush(redis_chat_key, json.dumps({'role': 'model', 'content': final_message, 'items': items}))
                        await db.redis_client.ltrim(redis_chat_key, -5, -1)
                        await db.redis_client.expire(redis_chat_key, 86400)

                        if items:
                            await db.redis_client.setex(cart_redis_key, 86400, json.dumps(items))
                    except Exception as e:
                        logger.warning(f"Redis no disponible para guardar historial: {e}")

                # Log en PostgreSQL
                await MessageRepository.log_message(lead['id'], '', final_message, 'outbound', 'ai', tokens_used)

                # Despacho por WhatsApp
                await WhatsAppService.send_message(phone, final_message)

            return content

        except Exception as e:
            logger.error(f"Falla crítica en procesamiento de chat: {e}", exc_info=True)
            return {"error": str(e)}
