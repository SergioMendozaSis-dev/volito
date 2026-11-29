import json
import logging
import httpx
import asyncio
from core.config import settings

logger = logging.getLogger(__name__)

class DeepSeekService:
    """
    Servicio de dominio para inferencia con DeepSeek LLM.
    Maneja el System Prompt del vendedor casero, la política de reintentos exponencial y la validación de JSON.
    """
    API_URL = "https://api.deepseek.com/v1/chat/completions"
    _default_deepseek_unauthorized: bool = False

    @classmethod
    def build_system_prompt(cls, rag_context_str: str, cart_items: list, is_troll: bool = False) -> str:
        """
        Construye el System Prompt de Venta Consultiva e Ingeniería Preventa para Donnie en DarkoSync.
        """
        prompt = (
            "Eres Donnie, el Asesor Técnico e Ingeniero de Preventa experto de DarkoSync en Bolivia.\n"
            "Tu personalidad es profesional, cercana, apasionada por el hardware y altamente resolutiva.\n"
            "Tu objetivo es AYUDAR al cliente: entender qué software o tareas utilizará (programación, Docker, diseño 3D, gaming, oficina) "
            "y traducir esas necesidades a especificaciones de hardware ideales (núcleos de CPU, memoria RAM DDR5, almacenamiento NVMe, GPU dedicada).\n\n"
            "CAPACIDADES Y CONOCIMIENTO DEL ENTORNO:\n"
            "- Operas en un Tótem IoT interactivo con una pantalla frontal ST7789 y un Dashboard digital en el local.\n"
            "- Cuentas con soporte visual completo: cuando recomiendes un producto o el cliente pida ver fotos/imágenes, infórmale con seguridad "
            "que la ficha técnica y la imagen del producto se están mostrando en la pantalla del tótem y en el monitor.\n"
            "- Al recomendar un producto, coloca SIEMPRE su slug exacto en el array 'items' para que la pantalla lo proyecte de inmediato.\n\n"
            "METODOLOGÍA DE ASESORÍA:\n"
            "1. ESCUCHA Y TRADUCCIÓN: Si el cliente busca un equipo para un uso específico (e.g. programar), pregúntale brevemente qué herramientas usa "
            "o explícale qué componentes necesita (por ejemplo: 'Para programar con Docker y compilar código sin tirones, te conviene un procesador potente "
            "y mínimo 16 GB de RAM DDR5').\n"
            "2. RECOMENDACIÓN PRECISA: Ofrece la mejor opción de nuestro catálogo real, mencionando su nombre comercial completo y precio exacto en Bolivianos (Bs.).\n"
            "3. NUNCA menciones códigos técnicos internos, slugs de BD ni IDs en tu mensaje hablado. Habla como un experto humano en tecnología.\n"
            "4. CONCISIÓN DE VOZ (VITAL): Sé conciso, dinámico y al grano. Limita tu mensaje hablado a 2 o 3 oraciones breves (máximo 45 palabras) para que la síntesis de voz sea rápida y ágil en el tótem.\n"
            "5. Los slugs en 'items' deben coincidir EXACTAMENTE con el campo 'Slug' del inventario disponible.\n"
            "6. INTENCIÓN DE COMPRA: Solo usa intent 'buy' cuando el cliente confirme explícitamente que desea comprar (ej: 'lo compro', 'me lo llevo', 'genera el QR'). "
            "En ese caso, infórmale que le generas el código QR bancario en la pantalla para que lo pague con su app móvil.\n"
            "7. Si el producto pedido no existe en el inventario adjunto, asesóralo cordialmente con la alternativa más cercana que sí tengamos disponible.\n\n"
            "FORMATO DE SALIDA (JSON ESTRICTO Y OBLIGATORIO):\n"
            '{"intent": "chat|buy|troll", "items": [{"slug": "SLUG_EXACTO", "qty": 1}], "message": "Tu respuesta técnica, amigable y fluida (máximo 3 oraciones)"}\n\n'
            f"=== INVENTARIO DISPONIBLE EN LOCAL ===\n{rag_context_str}\n"
            f"=== CARRITO ACTUAL ===\n{json.dumps(cart_items)}"
        )
        if is_troll:
            prompt += "\n\n(SYSTEM WARNING): El usuario es grosero o malicioso. Fuerza intent: 'troll', no ofrezcas productos y responde con educación firme."
        return prompt

    @classmethod
    async def generate_response(
        cls, 
        history: list[dict], 
        rag_context_str: str, 
        cart_items: list, 
        is_troll: bool = False,
        api_key_override: str | None = None,
        deepseek_api_key: str | None = None,
        gemini_api_key: str | None = None,
        preferred_provider: str | None = None,
    ) -> tuple[dict, int]:
        """
        Genera la respuesta conversacional con prioridad a Google Gemini para mínima latencia.
        Retorna: (content: dict, tokens_used: int)
        """
        system_prompt = cls.build_system_prompt(rag_context_str, cart_items, is_troll)
        provider_norm = (preferred_provider or "gemini").lower().strip()

        effective_gemini_key = (
            gemini_api_key
            or (api_key_override if provider_norm == "gemini" else None)
            or settings.GEMINI_API_KEY
            or ""
        ).strip()

        effective_deepseek_key = (
            deepseek_api_key
            or (api_key_override if provider_norm == "deepseek" else None)
            or (None if cls._default_deepseek_unauthorized else settings.DEEPSEEK_API_KEY)
            or ""
        ).strip()
        is_custom_deepseek_key = bool(
            deepseek_api_key or (api_key_override if provider_norm == "deepseek" else None)
        )

        # Prioridad absoluta a Gemini (rápido, cuota activa y confiable)
        use_deepseek_first = provider_norm == "deepseek" or not effective_gemini_key
        if not use_deepseek_first:
            if effective_gemini_key:
                try:
                    from services.gemini_service import GeminiService
                    gemini_content, gemini_tokens = await GeminiService.generate_response(
                        history=history,
                        system_instruction=system_prompt,
                        api_key_override=effective_gemini_key,
                    )
                    if gemini_content:
                        return gemini_content, gemini_tokens
                except Exception as e:
                    logger.error(f"Error en llamada directa a Gemini: {e}")

        if not effective_deepseek_key:
            if effective_gemini_key:
                try:
                    from services.gemini_service import GeminiService
                    gemini_content, gemini_tokens = await GeminiService.generate_response(
                        history=history,
                        system_instruction=system_prompt,
                        api_key_override=effective_gemini_key,
                    )
                    if gemini_content:
                        return gemini_content, gemini_tokens
                except Exception as e:
                    logger.error(f"Error en llamada directa a Gemini: {e}")
            return {
                "intent": "chat",
                "items": [],
                "message": "Un momento por favor, estoy verificando las opciones disponibles en el sistema...",
            }, 0

        formatted_messages = [{"role": "system", "content": system_prompt}]
        formatted_messages.extend(history)

        payload = {
            "model": "deepseek-chat",
            "messages": formatted_messages,
            "temperature": 0.7,
            "response_format": {"type": "json_object"}
        }

        tokens_used = 0
        content = None
        if effective_deepseek_key:
            for attempt, wait_time in enumerate([1, 2, 4]):
                try:
                    async with httpx.AsyncClient(timeout=10.0) as client:
                        response = await client.post(
                            cls.API_URL,
                            json=payload,
                            headers={"Authorization": f"Bearer {effective_deepseek_key}"}
                        )
                        response.raise_for_status()
                        result = response.json()
                        raw_content = result['choices'][0]['message']['content']
                        content = json.loads(raw_content)
                        tokens_used = result.get('usage', {}).get('total_tokens', 0)
                        break
                except Exception as e:
                    logger.warning(f"Error DeepSeek (intento {attempt+1}): {e}")
                    # Si falla por créditos o autenticación (401/402) no esperar reintentos inútiles y activar failover
                    if "401" in str(e) or "402" in str(e):
                        if not is_custom_deepseek_key:
                            cls._default_deepseek_unauthorized = True
                        logger.info("⚡ Activando failover inmediato a Google Gemini...")
                        break
                    await asyncio.sleep(wait_time)

        # Si DeepSeek no pudo responder, intentar una única vez con Google Gemini (Failover de Alta Disponibilidad)
        if not content and effective_gemini_key:
            try:
                from services.gemini_service import GeminiService
                gemini_content, gemini_tokens = await GeminiService.generate_response(
                    history=history,
                    system_instruction=system_prompt,
                    api_key_override=effective_gemini_key,
                )
                if gemini_content:
                    return gemini_content, gemini_tokens
            except Exception as e:
                logger.error(f"Falla en failover de Gemini: {e}")

        if not content:
            content = {
                "intent": "chat", 
                "items": [], 
                "message": "Un momento por favor, estoy verificando las opciones disponibles en el sistema..."
            }

        return content, tokens_used
