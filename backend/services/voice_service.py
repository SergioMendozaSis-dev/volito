import asyncio
import base64
import io
import json
import logging
import re
import unicodedata
import uuid as uuid_lib
import wave
from typing import Any

import edge_tts
import httpx
import miniaudio

from core import db
from core.config import settings
from repositories import LeadRepository, MessageRepository, ProductRepository
from services.ai_engine import EmbeddingsEngine
from services.bnb_qr_service import BnbQrService
from services.chat_processor import ChatProcessor
from services.deepseek_service import DeepSeekService
from services.image_optimizer import ImageOptimizer
from services.iot_manager import iot_manager
from services.order_service import OrderService

logger = logging.getLogger(__name__)


class VoiceService:
    """
    Servicio de procesamiento de voz en tiempo real para el tótem VoloBot IoT:
    - Conversión de PCM crudo a RIFF/WAV (16kHz, 16-bit, mono).
    - Transcripción STT mediante Google Gemini 2.5 Flash.
    - Síntesis neuronal TTS en español boliviano (es-BO-MarceloNeural) decodificada a PCM 16kHz 16-bit mono.
    - Orquestación conversacional RAG Triple Candado con emisión de eventos visuales y audio por WebSocket.
    """

    VOICE = "es-BO-MarceloNeural"
    GEMINI_STT_MODEL = "gemini-flash-lite-latest"
    GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"
    GOOGLE_TTS_URL = "https://translate.google.com/translate_tts"
    _PRICE_MENTION_RE = re.compile(
        r"(?<![\w.,])(?:Bs\.?\s*\d(?:[\d.,]*\d)?|\d(?:[\d.,]*\d)?\s*(?:Bs\.?|bolivianos?))(?!\w)",
        re.IGNORECASE,
    )
    _PRODUCT_QUERY_STOP_WORDS = {
        "a", "al", "algo", "con", "cual", "cuanto", "cuesta", "de", "del",
        "dame", "detalles", "dime", "el", "es", "especificaciones", "esta",
        "favor", "la", "las", "lo", "los", "me", "mi", "muestrame", "muestre",
        "necesito", "por", "precio", "puedes", "que", "recomiendas", "recomiendame",
        "si", "tiene", "tienes", "un", "una", "vale", "ver", "y",
    }

    _mem_history: dict[str, list[dict[str, Any]]] = {}
    _mem_cart: dict[str, list[dict[str, Any]]] = {}
    _edge_tts_available: bool = True
    _redis_available: bool = True
    _active_speech_task: asyncio.Task | None = None
    _pending_greeting: dict | None = None  # set when greeting fires but no device is connected yet
    _byok_config: dict[str, str | None] = {
        "provider": "gemini",
        "gemini_api_key": None,
        "deepseek_api_key": None,
        "elevenlabs_api_key": None,
    }

    @classmethod
    def interrupt(cls) -> None:
        """
        Interrumpe inmediatamente la reproducción de audio local en PC y cancela
        la retención de estado o envío demorado para permitir una nueva pregunta.
        """
        try:
            import winsound
            winsound.PlaySound(None, 0)
        except Exception:
            pass

        if cls._active_speech_task and not cls._active_speech_task.done():
            cls._active_speech_task.cancel()
            cls._active_speech_task = None
            logger.info("Voz e interacción previa interrumpidas por nueva entrada del usuario.")

    @classmethod
    async def finish_speech_turn(cls, speech_duration: float = 2.5) -> None:
        """
        Espera la duración del audio y transiciona limpiamente a estado IDLE.
        Permite ser interrumpido inmediatamente por VoiceService.interrupt().
        """
        try:
            if speech_duration > 0:
                await asyncio.sleep(speech_duration)
            await iot_manager.broadcast_event(
                {"type": "STATE", "state": "IDLE", "mood": "neutral"}
            )
        except asyncio.CancelledError:
            logger.info("Turno de voz interrumpido por el usuario.")
        finally:
            cls._active_speech_task = None

    @classmethod
    def set_byok_config(cls, provider: str, api_key: str | None) -> dict[str, Any]:
        """
        Configura en memoria una API key personalizada (BYOK) para Gemini, DeepSeek o ElevenLabs.
        Si api_key está vacío o es None, limpia la llave personalizada y restaura la configuración por defecto.
        """
        provider_norm = (provider or "gemini").lower().strip()
        if provider_norm not in ("gemini", "deepseek", "elevenlabs"):
            provider_norm = "gemini"

        clean_key = (api_key or "").strip() or None
        cls._byok_config["provider"] = provider_norm

        if clean_key is None:
            cls._byok_config["gemini_api_key"] = None
            cls._byok_config["deepseek_api_key"] = None
            cls._byok_config["elevenlabs_api_key"] = None
        elif provider_norm == "gemini":
            cls._byok_config["gemini_api_key"] = clean_key
        elif provider_norm == "deepseek":
            cls._byok_config["deepseek_api_key"] = clean_key
        else:
            cls._byok_config["elevenlabs_api_key"] = clean_key

        return cls.get_byok_config()

    @classmethod
    def get_byok_config(cls) -> dict[str, Any]:
        """
        Retorna el estado actual de la configuración BYOK con la API key enmascarada.
        """
        provider_norm = cls._byok_config.get("provider") or "gemini"
        active_key = (
            cls._byok_config.get(f"{provider_norm}_api_key")
            or cls._byok_config.get("gemini_api_key")
            or cls._byok_config.get("deepseek_api_key")
            or cls._byok_config.get("elevenlabs_api_key")
        )
        if active_key:
            if len(active_key) > 8:
                masked_key = f"{active_key[:4]}...{active_key[-3:]}"
            else:
                masked_key = f"{active_key[:2]}***"
        else:
            masked_key = None

        return {
            "provider": provider_norm,
            "has_custom_key": bool(active_key),
            "masked_key": masked_key,
        }

    @staticmethod
    def pcm_to_wav_bytes(pcm_bytes: bytes, sample_rate: int = 16000) -> bytes:
        """
        Empaqueta bytes PCM crudos (16-bit signed little-endian, mono) en un contenedor RIFF/WAV en memoria.
        """
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(pcm_bytes)
        return buffer.getvalue()

    @staticmethod
    def clean_text_for_speech(text: str) -> str:
        """
        Limpia URLs, formato Markdown y caracteres técnicos para que el motor TTS pronuncie texto natural.
        """
        if not text:
            return ""

        cleaned = re.sub(
            r"https?://\S+/checkout/\S+",
            "Revísalo en la pantalla del tótem.",
            text,
        )
        cleaned = re.sub(r"https?://\S+", "", cleaned)
        cleaned = re.sub(r"[*_#`~>]+", " ", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        return cleaned

    @classmethod
    async def transcribe_pcm_audio(
        cls,
        pcm_bytes: bytes,
        fallback_text: str | None = None,
        api_key_override: str | None = None,
    ) -> str:
        """
        Transcribe audio PCM 16kHz 16-bit mono a texto en español utilizando Gemini 2.5 Flash.
        Si se provee fallback_text explícitamente, lo retorna directamente para pruebas o simulador.
        """
        if fallback_text is not None and str(fallback_text).strip():
            return str(fallback_text).strip()

        if not pcm_bytes or len(pcm_bytes) < 1600:
            return ""

        api_key = (
            api_key_override
            or cls._byok_config.get("gemini_api_key")
            or settings.GEMINI_API_KEY
            or ""
        ).strip()
        if not api_key:
            logger.warning("GEMINI_API_KEY no configurada para transcripción STT.")
            return ""

        wav_bytes = cls.pcm_to_wav_bytes(pcm_bytes, sample_rate=16000)
        b64_wav = base64.b64encode(wav_bytes).decode("ascii")
        url = f"{cls.GEMINI_BASE_URL}/{cls.GEMINI_STT_MODEL}:generateContent?key={api_key}"

        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": (
                                "Transcribe exactamente lo que dice la persona en español. "
                                "Si solo hay ruido, un tono artificial o silencio, responde "
                                "únicamente con la palabra SILENCIO. No agregues comillas ni explicaciones."
                            )
                        },
                        {
                            "inlineData": {
                                "mimeType": "audio/wav",
                                "data": b64_wav,
                            }
                        },
                    ],
                }
            ],
            "generationConfig": {
                "temperature": 0.1,
                "maxOutputTokens": 100,
            },
        }

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()

                candidates = data.get("candidates", [])
                if not candidates:
                    return ""

                parts = candidates[0].get("content", {}).get("parts", [])
                if not parts:
                    return ""

                transcript = str(parts[0].get("text", "")).strip()
                if not transcript or "SILENCIO" in transcript.upper():
                    logger.info("STT detectó silencio o ruido no verbal.")
                    return ""

                logger.info(f"STT transcripción exitosa: '{transcript}'")
                return transcript
        except Exception as exc:
            logger.warning(f"Fallo en transcripción STT con Gemini: {exc}")
            return ""

    @classmethod
    async def _fetch_google_tts_mp3(cls, text: str) -> bytes:
        """
        Descarga MP3 de voz en español desde Google TTS como failover de alta disponibilidad.
        """
        segments = [seg.strip() for seg in re.split(r"(?<=[.!?])\s+", text) if seg.strip()]
        if not segments:
            segments = [text[:190]]

        mp3_out = bytearray()
        async with httpx.AsyncClient(timeout=10.0) as client:
            for seg in segments:
                chunk_text = seg[:190]
                resp = await client.get(
                    cls.GOOGLE_TTS_URL,
                    params={
                        "ie": "UTF-8",
                        "client": "tw-ob",
                        "tl": "es",
                        "q": chunk_text,
                    },
                    headers={"User-Agent": "Mozilla/5.0"},
                )
                resp.raise_for_status()
                mp3_out.extend(resp.content)
        return bytes(mp3_out)

    @classmethod
    async def _fetch_elevenlabs_pcm(cls, text: str) -> bytes | None:
        """
        Sintetiza texto a audio PCM crudo 16kHz 16-bit mono utilizando la API oficial de ElevenLabs
        con el modelo eleven_multilingual_v2 y entrega directa de stream PCM (output_format=pcm_16000).
        """
        api_key = (
            cls._byok_config.get("elevenlabs_api_key")
            or settings.ELEVENLABS_API_KEY
            or ""
        ).strip()
        if not api_key:
            return None

        voice_id = (settings.ELEVENLABS_VOICE_ID or "nPczCjzI2devNBz1zQrb").strip()
        model_id = (settings.ELEVENLABS_MODEL_ID or "eleven_turbo_v2_5").strip()
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=pcm_16000"
        headers = {
            "xi-api-key": api_key,
            "Content-Type": "application/json",
        }
        payload = {
            "text": text,
            "model_id": model_id,
            "language_code": "es",
            "voice_settings": {
                "stability": 0.50,
                "similarity_boost": 0.85,
                "style": 0.0,
                "use_speaker_boost": True,
            },
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(url, json=payload, headers=headers)
                if response.status_code == 200 and len(response.content) > 100:
                    pcm_data = response.content
                    if len(pcm_data) % 2 != 0:
                        pcm_data = pcm_data[:-1]
                    logger.info(f"ElevenLabs TTS exitoso ({len(pcm_data)} bytes PCM 16kHz)")
                    return pcm_data
                logger.warning(f"ElevenLabs HTTP {response.status_code}: {response.text[:200]}")
                return None
        except Exception as exc:
            logger.warning(f"Excepción llamando ElevenLabs TTS: {exc}")
            return None

    @classmethod
    async def synthesize_speech_pcm(cls, text: str) -> bytes:
        """
        Sintetiza voz neuronal hiperrealista en español.
        Jerarquía de motores:
        1. ElevenLabs (Multilingual v2, salida nativa PCM 16kHz 16-bit LE mono)
        2. Edge TTS (es-BO-MarceloNeural -> MP3 -> miniaudio PCM 16kHz)
        3. Google TTS HTTP (es -> MP3 -> miniaudio PCM 16kHz)
        4. Tono sinusoidal de prueba si no hay conectividad externa.
        """
        clean_text = cls.clean_text_for_speech(text)
        if not clean_text:
            clean_text = "Un momento por favor."

        # 1. Prioridad: ElevenLabs (máxima naturalidad y realismo de voz)
        eleven_pcm = await cls._fetch_elevenlabs_pcm(clean_text)
        if eleven_pcm:
            return eleven_pcm

        # 2. Respaldo: Edge TTS (Red neuronal de Microsoft en español boliviano)
        mp3_bytes = b""
        try:
            mp3_buffer = bytearray()
            communicate = edge_tts.Communicate(clean_text, cls.VOICE)
            async for chunk in communicate.stream():
                if chunk.get("type") == "audio" and chunk.get("data"):
                    mp3_buffer.extend(chunk["data"])
            mp3_bytes = bytes(mp3_buffer)
        except Exception as exc:
            logger.info(f"Edge TTS no disponible ({exc}), activando failover TTS HTTP...")

        # 3. Respaldo: Google TTS
        if not mp3_bytes:
            try:
                mp3_bytes = await cls._fetch_google_tts_mp3(clean_text)
            except Exception as exc:
                logger.warning(f"Fallo en failover TTS HTTP: {exc}")

        if mp3_bytes:
            try:
                decoded = miniaudio.decode(
                    mp3_bytes,
                    output_format=miniaudio.SampleFormat.SIGNED16,
                    nchannels=1,
                    sample_rate=16000,
                )
                pcm_bytes = decoded.samples.tobytes()
                if len(pcm_bytes) % 2 != 0:
                    pcm_bytes = pcm_bytes[:-1]
                return pcm_bytes
            except Exception as exc:
                logger.warning(f"Error decodificando MP3 a PCM 16kHz con miniaudio: {exc}")

        return iot_manager.generate_modulated_test_pcm(duration_sec=1.2, sample_rate=16000)

    @classmethod
    def play_pcm_locally(cls, pcm_bytes: bytes, sample_rate: int = 16000) -> None:
        """
        Reproduce audio PCM 16kHz 16-bit mono directamente en los parlantes de la PC usando winsound nativo.
        Se ejecuta en segundo plano con SND_ASYNC para no bloquear el event loop asíncrono.
        """
        if not pcm_bytes:
            return
        try:
            import io
            import threading
            import wave
            import winsound

            buf = io.BytesIO()
            with wave.open(buf, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                wf.writeframes(pcm_bytes)
            wav_bytes = buf.getvalue()

            def _play():
                try:
                    winsound.PlaySound(wav_bytes, winsound.SND_MEMORY)
                except Exception as e:
                    logger.warning(f"Error en hilo de reproducción winsound: {e}")

            threading.Thread(target=_play, daemon=True).start()
            logger.info(f"Audio local reproducido en parlantes de la PC ({len(pcm_bytes)} bytes)")
        except Exception as exc:
            logger.warning(f"No se pudo reproducir audio en la PC: {exc}")

    @staticmethod
    def _has_explicit_purchase_intent(text: str) -> bool:
        """
        Detecta intención explícita de compra en la frase del usuario como respaldo determinista.
        """
        lower_text = (text or "").lower()
        buy_patterns = [
            r"\bcomprar(?:la|lo|los|las)?\b",
            r"\bquiero comprar\b",
            r"\bme llevo\b",
            r"\bme la llevo\b",
            r"\bme lo llevo\b",
            r"\bdame una?\b",
            r"\bgenera(?:me)? el qr\b",
        ]
        return any(re.search(pattern, lower_text) for pattern in buy_patterns)

    @staticmethod
    def _product_query_tokens(text: str) -> list[str]:
        normalized = unicodedata.normalize("NFKD", text or "")
        normalized = "".join(char for char in normalized if not unicodedata.combining(char))
        tokens = re.findall(r"[a-z0-9]+", normalized.lower())
        return list(dict.fromkeys(
            token for token in tokens
            if token not in VoiceService._PRODUCT_QUERY_STOP_WORDS and len(token) > 1
        ))

    @staticmethod
    def _match_explicit_catalog_product(text: str, products: list[dict]) -> dict | None:
        query_tokens = set(VoiceService._product_query_tokens(text))
        if len(query_tokens) < 2:
            return None

        ranked = []
        for product in products:
            name_tokens = set(VoiceService._product_query_tokens(str(product.get("nombre", ""))))
            matched = len(query_tokens & name_tokens)
            coverage = matched / len(name_tokens) if name_tokens else 0.0
            if matched >= 2 and coverage >= 0.5:
                ranked.append(((matched, coverage), product))

        if not ranked:
            return None
        ranked.sort(key=lambda item: item[0], reverse=True)
        if len(ranked) > 1 and ranked[0][0] == ranked[1][0]:
            return None
        return ranked[0][1]

    @staticmethod
    def _select_best_product_from_truth(text: str, sql_truth: list[dict], items: list[dict]) -> dict | None:
        """
        Selecciona el producto más relevante de sql_truth según coincidencia léxica o los items sugeridos por el LLM.
        """
        if not sql_truth:
            return None

        if items:
            requested_slugs = [itm.get("slug") for itm in items if itm.get("slug")]
            for slug in requested_slugs:
                for prod in sql_truth:
                    if prod.get("slug") == slug:
                        return prod

        query_tokens = set(VoiceService._product_query_tokens(text))
        ranked = []
        for prod in sql_truth:
            name_tokens = set(VoiceService._product_query_tokens(str(prod.get("nombre", ""))))
            matched = len(query_tokens & name_tokens)
            if matched:
                ranked.append((matched, prod))
        if not ranked:
            return None
        ranked.sort(key=lambda item: item[0], reverse=True)
        if len(ranked) > 1 and ranked[0][0] == ranked[1][0]:
            return None
        return ranked[0][1]

    @staticmethod
    def _align_spoken_product_price(message: str, catalog_price: str) -> str:
        aligned, count = VoiceService._PRICE_MENTION_RE.subn(
            lambda match: catalog_price + ("." if match.group(0).endswith(".") else ""),
            message,
        )
        if count:
            return aligned
        if re.search(r"\b(?:Bs\.?|bolivianos?)\b", message, re.IGNORECASE):
            return f"El precio del producto mostrado en pantalla es {catalog_price}."
        return message

    @staticmethod
    def _format_product_price(price: Any) -> str:
        if price is None:
            return "Precio no disponible"
        try:
            return f"Bs. {float(price):.2f}"
        except (TypeError, ValueError):
            logger.error("Precio inválido recibido para producto IoT: %r", price)
            return "Precio no disponible"

    @classmethod
    async def process_iot_conversation(
        cls,
        text: str,
        base_url: str,
        device_id: str = "IOT-TOTEM-01",
        emit_thinking: bool = True,
    ) -> dict[str, Any]:
        """
        Orquesta un turno conversacional completo para el tótem IoT:
        1. Emite estado THINKING.
        2. Ejecuta RAG Triple Candado (Embeddings + Stock SQL + Validación de Orden).
        3. Emite SHOW_QR (si es compra) o SHOW_PRODUCT (si es consulta de catálogo).
        4. Emite estado SPEAKING y transmite audio neuronal PCM 16kHz en fragmentos de 2048 bytes.
        5. Retorna a estado IDLE.
        """
        clean_input = (text or "").strip()
        if not clean_input:
            return {
                "status": "ignored",
                "reason": "empty_text",
                "text_in": "",
                "message": "",
                "intent": "none",
                "visual_event": None,
                "pcm_bytes_sent": 0,
                "tokens_used": 0,
            }

        cls.interrupt()

        if emit_thinking:
            await iot_manager.broadcast_event(
                {"type": "STATE", "state": "THINKING", "mood": "curious"}
            )

        if EmbeddingsEngine._model is None:
            EmbeddingsEngine.load_model()

        lead = await LeadRepository.get_or_create(device_id, "Cliente Totem IoT")
        try:
            await MessageRepository.log_message(lead["id"], "", clean_input, "inbound", "user")
        except Exception as exc:
            logger.warning(f"No se pudo registrar mensaje inbound IoT: {exc}")

        is_troll = ChatProcessor.contains_prohibited_words(clean_input)

        # Recuperar historial y carrito desde Redis con fallback en memoria local
        redis_chat_key = f"chat:{device_id}"
        cart_redis_key = f"cart:{device_id}"
        history: list[dict[str, Any]] = list(cls._mem_history.get(device_id, []))
        cart_items: list[dict[str, Any]] = list(cls._mem_cart.get(device_id, []))

        if db.redis_client and cls._redis_available:
            try:
                raw_history = await db.redis_client.lrange(redis_chat_key, 0, -1)
                if raw_history:
                    history = [json.loads(h) for h in raw_history]
                cart_raw = await db.redis_client.get(cart_redis_key)
                if cart_raw:
                    cart_items = json.loads(cart_raw)
            except Exception:
                cls._redis_available = False
                logger.info("Redis local no disponible; sesión IoT gestionada en memoria RAM.")

        # Detección inteligente de categoría objetivo según la frase del usuario
        lower_in = clean_input.lower()
        cat_filter = None
        if any(w in lower_in for w in ("laptop", "laptops", "notebook", "notebooks", "portatil", "portatiles", "portátil", "portátiles")):
            cat_filter = "Laptop"
        elif any(w in lower_in for w in ("escritorio", "computadora", "torre", "desktop", "computadoras")) and not any(w in lower_in for w in ("laptop", "portatil", "portátil")):
            cat_filter = "PC de escritorio"
        elif any(w in lower_in for w in ("tarjeta grafica", "tarjeta de video", "grafica", "gpu", "procesador", "cpu", "placa madre", "motherboard", "fuente de poder", "ram", "componente", "componentes")):
            cat_filter = "Componente"
        elif any(w in lower_in for w in ("teclado", "mouse", "raton", "ratón", "monitor", "pantalla", "mochila", "auriculares", "audifonos", "audífonos", "ups", "periferico", "periférico")):
            cat_filter = "Periférico/accesorio"

        # Resolver nombres explícitos desde el catálogo; el RAG por sí solo puede no incluir el producto pedido.
        query_terms = cls._product_query_tokens(clean_input)
        catalog_candidates = await ProductRepository.search_product_names(query_terms)
        explicit_product = cls._match_explicit_catalog_product(clean_input, catalog_candidates)

        # 1. Candado A: Búsqueda semántica vectorial
        vector = await EmbeddingsEngine.generate_embedding_async(clean_input)
        similar_products = await EmbeddingsEngine.search_similar_products(vector, limit=6, category=cat_filter)
        if not similar_products and cat_filter:
            similar_products = await EmbeddingsEngine.search_similar_products(vector, limit=6)
        product_ids = [p["product_id"] for p in similar_products]
        if explicit_product:
            product_ids.insert(0, explicit_product["id"])
        product_ids = list(dict.fromkeys(product_ids))

        # 2. Candado B: Stock real en ecommerce_db
        sql_truth = await ProductRepository.get_real_time_stock(product_ids)
        if explicit_product:
            sql_truth.sort(key=lambda product: product["id"] != explicit_product["id"])
        if not sql_truth and db.ecommerce_pool is not None and not explicit_product:
            async with db.ecommerce_pool.acquire() as conn:
                fallback_rows = await conn.fetch("SELECT id FROM products LIMIT 6")
                fallback_ids = [r["id"] for r in fallback_rows]
                if fallback_ids:
                    sql_truth = await ProductRepository.get_real_time_stock(fallback_ids)

        rag_context_str = "No tenemos productos relevantes con stock en este momento."
        if sql_truth:
            lines = [
                f"Producto: {p['nombre']} | Slug: {p['slug']} | Precio: {p['precio']} | Stock: {p['stock']} | Variante: {p['atributos']}"
                for p in sql_truth[:6]
            ]
            rag_context_str = "\n".join(lines)

        formatted_history = []
        for msg in history[-4:]:
            role = "assistant" if msg.get("role") in ("model", "assistant") else "user"
            formatted_history.append({"role": role, "content": msg.get("content", "")})
        formatted_history.append({"role": "user", "content": clean_input})

        # 3. Inferencia con DeepSeek + Failover automático a Gemini (con soporte BYOK)
        content, tokens_used = await DeepSeekService.generate_response(
            history=formatted_history,
            rag_context_str=rag_context_str,
            cart_items=cart_items,
            is_troll=is_troll,
            deepseek_api_key=cls._byok_config.get("deepseek_api_key"),
            gemini_api_key=cls._byok_config.get("gemini_api_key"),
            preferred_provider=cls._byok_config.get("provider"),
        )

        spoken_message = str(content.get("message", "Un momento por favor."))
        intent = str(content.get("intent", "chat"))
        items = content.get("items") or []

        if ChatProcessor.contains_prohibited_words(spoken_message):
            intent = "troll"
            items = []
            spoken_message = "Disculpa casero, no pude procesar esa solicitud. ¿Qué equipo o componente estás buscando?"

        # Respaldo determinista si el usuario pide comprar explícitamente
        if not is_troll and intent != "buy" and cls._has_explicit_purchase_intent(clean_input):
            intent = "buy"

        visual_event: dict[str, Any] | None = None
        visual_product_slug: str | None = None
        clean_base_url = base_url.rstrip("/")

        # 4. Candado C y Despacho de Eventos Visuales (SHOW_QR vs SHOW_PRODUCT)
        if intent == "buy" and not is_troll:
            compra_items = items if items else cart_items
            if sql_truth:
                matched = next(
                    (product for product in sql_truth if explicit_product and product["id"] == explicit_product["id"]),
                    None,
                ) or cls._select_best_product_from_truth(clean_input, sql_truth, items)
                if matched and (explicit_product or not items):
                    requested_qty = next(
                        (item.get("qty", 1) for item in items if item.get("slug") == matched["slug"]),
                        1,
                    )
                    compra_items = [{"slug": matched["slug"], "qty": requested_qty}]

            is_valid, error_msg = await OrderService.validate_items(compra_items)
            if not is_valid and sql_truth:
                matched = cls._select_best_product_from_truth(clean_input, sql_truth, [])
                if matched:
                    compra_items = [{"slug": matched["slug"], "qty": 1}]
                    is_valid, error_msg = await OrderService.validate_items(compra_items)

            if not is_valid:
                spoken_message = error_msg
                items = []
            else:
                checkout_url, total_calc = await OrderService.process_and_create_order(
                    lead["id"],
                    compra_items,
                    cart_redis_key if cls._redis_available else None,
                )
                if checkout_url:
                    order_uuid = checkout_url.rstrip("/").split("/")[-1]
                    qr_record = await BnbQrService.generate_and_persist_qr(
                        order_id=order_uuid,
                        amount=total_calc,
                        metadata={
                            "order_id": order_uuid,
                            "items": compra_items,
                            "device_id": device_id,
                            "channel": "iot_voice_turn",
                        },
                    )
                    cls._mem_cart[device_id] = []
                    items = []
                    amount_formatted = f"Bs. {total_calc:.2f}"
                    iot_manager.last_pending_order = {
                        "order_id": order_uuid,
                        "qr_id": qr_record.get("qr_id"),
                        "amount": amount_formatted,
                    }
                    decoded_payload = BnbQrService.extract_qr_payload(qr_record.get("qr_image_base64"))
                    effective_qr_data = decoded_payload or BnbQrService.build_emvco_simple_qr(
                        amount=total_calc,
                        order_id=order_uuid,
                    )
                    visual_event = {
                        "type": "SHOW_QR",
                        "order_id": order_uuid,
                        "qr_id": qr_record.get("qr_id"),
                        "gloss": qr_record.get("gloss"),
                        "amount": amount_formatted,
                        "qr_image_url": (
                            f"{clean_base_url}/iot/qr-image/{order_uuid}"
                            f"?amount=Bs.%20{total_calc:.2f}"
                        ),
                        "qr_data": effective_qr_data,
                        "mock": bool(qr_record.get("mock")),
                    }
                    if qr_record.get("error"):
                        visual_event["error"] = qr_record["error"]
                    spoken_message = (
                        f"¡Listo casero! Ya generé tu código QR por {total_calc:.0f} bolivianos "
                        "en la pantalla. Escanealo con tu celular para completar el pago."
                    )

        elif intent != "troll" and sql_truth:
            selected_prod = next(
                (product for product in sql_truth if explicit_product and product["id"] == explicit_product["id"]),
                None,
            ) or cls._select_best_product_from_truth(clean_input, sql_truth, items)
            if selected_prod:
                visual_product_slug = str(selected_prod["slug"])
                if explicit_product and not any(item.get("slug") == selected_prod["slug"] for item in items):
                    items = [{"slug": selected_prod["slug"], "qty": 1}]
                elif not items:
                    items = [{"slug": selected_prod["slug"], "qty": 1}]
                cls._mem_cart[device_id] = items
                product_price = cls._format_product_price(selected_prod.get("precio"))
                if product_price == "Precio no disponible":
                    logger.warning("Producto IoT sin precio registrado: %s", selected_prod["slug"])
                image_url = (
                    f"{clean_base_url}/iot/product-image/{selected_prod['slug']}"
                )
                if selected_prod.get("precio") is not None:
                    image_url += f"&display_price={selected_prod['precio']}"
                visual_event = {
                    "type": "SHOW_PRODUCT",
                    "name": str(selected_prod["nombre"]),
                    "price": product_price,
                    "image_url": image_url,
                    "product_image_url": selected_prod.get("image_url") or "",
                    "raw_image_url": selected_prod.get("image_url") or "",
                }

        if visual_event and visual_event.get("type") == "SHOW_PRODUCT":
            spoken_message = cls._align_spoken_product_price(
                spoken_message, str(visual_event["price"])
            )
            if visual_event["price"] == "Precio no disponible":
                spoken_message = (
                    f"{spoken_message.rstrip()} "
                    "No tengo un precio registrado para este producto ahora."
                )

        # Actualizar memoria conversacional en RAM y Redis
        updated_history = history + [
            {"role": "user", "content": clean_input},
            {"role": "model", "content": spoken_message, "items": items},
        ]
        cls._mem_history[device_id] = updated_history[-6:]

        if db.redis_client and cls._redis_available:
            try:
                await db.redis_client.rpush(
                    redis_chat_key, json.dumps({"role": "user", "content": clean_input})
                )
                await db.redis_client.rpush(
                    redis_chat_key,
                    json.dumps({"role": "model", "content": spoken_message, "items": items}),
                )
                await db.redis_client.ltrim(redis_chat_key, -6, -1)
                await db.redis_client.expire(redis_chat_key, 86400)
                if items:
                    await db.redis_client.setex(cart_redis_key, 86400, json.dumps(items))
            except Exception:
                cls._redis_available = False

        try:
            await MessageRepository.log_message(
                lead["id"], "", spoken_message, "outbound", "ai", tokens_used
            )
        except Exception as exc:
            logger.warning(f"No se pudo registrar mensaje outbound IoT: {exc}")

        # 5. Emitir texto explícito para nodos sin parlante (pantalla texto ST7789)
        await iot_manager.broadcast_event(
            {
                "type": "BOT_REPLY",
                "text": spoken_message,
                "message": spoken_message,
                "intent": intent,
                "items": items,
                "tokens_used": tokens_used,
            }
        )

        # Preparar RGB565 para transmisión al hardware ESP32 si hay evento visual
        rgb565_bytes: bytes | None = None
        if visual_event:
            try:
                v_type = visual_event.get("type")
                if v_type == "SHOW_PRODUCT":
                    raw_img = None
                    prod_slug = visual_product_slug or ""
                    import os
                    local_img_path = os.path.abspath(
                        os.path.join(os.path.dirname(__file__), "..", "static", "products", f"{prod_slug}.jpg")
                    )
                    if os.path.exists(local_img_path):
                        try:
                            with open(local_img_path, "rb") as f:
                                raw_img = f.read()
                        except Exception as e:
                            logger.warning(f"Error leyendo imagen local {local_img_path}: {e}")
                    else:
                        img_u = visual_event.get("product_image_url") or visual_event.get("raw_image_url")
                        if img_u and str(img_u).startswith("http"):
                            try:
                                async with httpx.AsyncClient(timeout=4.0, follow_redirects=True) as client:
                                    dl_resp = await client.get(str(img_u))
                                    if dl_resp.status_code == 200:
                                        raw_img = dl_resp.content
                            except Exception as dl_err:
                                logger.warning(f"No se pudo descargar imagen para pantalla ESP32: {dl_err}")
                    rgb565_bytes = ImageOptimizer.create_product_rgb565(
                        name=visual_event.get("name", "Producto"),
                        price=visual_event.get("price", "Bs. 120.00"),
                        slug=prod_slug,
                        raw_image_bytes=raw_img,
                    )
                elif v_type == "SHOW_QR":
                    rgb565_bytes = ImageOptimizer.create_qr_rgb565(
                        qr_data=visual_event.get("qr_data", ""),
                        amount_str=visual_event.get("amount", "Bs. 120.00"),
                        order_id=visual_event.get("order_id", "ORD-001"),
                        base64_png=qr_record.get("qr_image_base64") if 'qr_record' in locals() else None,
                    )
            except Exception as exc:
                logger.warning(f"Error preparando frame binario RGB565 para hardware ESP32: {exc}")

        # 1. Sintetizar primero en memoria para sincronización absoluta de voz y pantalla (sin delay previo)
        pcm_bytes = await cls.synthesize_speech_pcm(spoken_message)
        speech_duration = len(pcm_bytes) / 32000.0 if pcm_bytes else 0.0

        # 2. Despachar imagen a la pantalla o estado SPEAKING simultáneamente con el inicio del audio
        image_devices_notified = 0
        if visual_event:
            await iot_manager.broadcast_event(visual_event)
            if rgb565_bytes:
                image_devices_notified = await iot_manager.send_image_to_devices(
                    rgb565_bytes,
                    kind="qr" if visual_event.get("type") == "SHOW_QR" else "product",
                )
        else:
            await iot_manager.broadcast_event(
                {"type": "STATE", "state": "SPEAKING", "mood": "happy"}
            )

        # 3. Iniciar audio local en PC y streaming WebSocket
        cls.play_pcm_locally(pcm_bytes)
        await iot_manager.broadcast_pcm_audio(pcm_bytes, chunk_size=2048)

        async def _finish_turn():
            try:
                if speech_duration > 0:
                    await asyncio.sleep(speech_duration)
                # Si no hay imagen en pantalla, volver a la cara IDLE
                if not visual_event:
                    await iot_manager.broadcast_event(
                        {"type": "STATE", "state": "IDLE", "mood": "neutral"}
                    )
            except asyncio.CancelledError:
                logger.info("Turno de voz interrumpido por el usuario.")
            finally:
                cls._active_speech_task = None

        cls._active_speech_task = asyncio.create_task(_finish_turn())

        return {
            "status": "ok",
            "text_in": clean_input,
            "message": spoken_message,
            "intent": intent,
            "items": items,
            "visual_event": visual_event,
            "image_devices_notified": image_devices_notified,
            "pcm_bytes_sent": len(pcm_bytes),
            "tokens_used": tokens_used,
        }

    @classmethod
    async def confirm_iot_order_payment(
        cls,
        order_id: str | None = None,
        amount: float | str | None = None,
        speak_confirmation: bool = True,
    ) -> dict[str, Any]:
        """
        Marca una orden como pagada en ecommerce_db.orders y en ecommerce_db.bnb_qr_payments,
        notifica a todos los dispositivos ESP32-S3 y monitores vía PAYMENT_CONFIRMED y reproduce
        confirmación de voz neuronal a 16kHz.
        """
        pending = iot_manager.last_pending_order or {}
        resolved_order_id = str(order_id or pending.get("order_id") or "ORD-SIM-001").strip()

        formatted_amount: str | None = None
        if amount is not None and str(amount).strip():
            raw_amt = str(amount).strip()
            if raw_amt.lower().startswith("bs"):
                formatted_amount = raw_amt
            else:
                try:
                    formatted_amount = f"Bs. {float(raw_amt):.2f}"
                except ValueError:
                    formatted_amount = raw_amt

        db_updated = False
        is_valid_uuid = False
        try:
            uuid_lib.UUID(resolved_order_id)
            is_valid_uuid = True
        except ValueError:
            is_valid_uuid = False

        if db.ecommerce_pool is not None and is_valid_uuid:
            try:
                async with db.ecommerce_pool.acquire() as conn:
                    row = await conn.fetchrow(
                        """
                        UPDATE orders
                        SET status = 'paid', updated_at = CURRENT_TIMESTAMP
                        WHERE uuid = $1
                        RETURNING total
                        """,
                        resolved_order_id,
                    )
                    if row is not None:
                        db_updated = True
                        if formatted_amount is None and row["total"] is not None:
                            formatted_amount = f"Bs. {float(row['total']):.2f}"
            except Exception as exc:
                logger.warning(f"No se pudo actualizar estado 'paid' para orden {resolved_order_id}: {exc}")

        bnb_qr_updated = await BnbQrService.mark_payment_confirmed(resolved_order_id)
        if bnb_qr_updated:
            db_updated = True

        if not formatted_amount:
            formatted_amount = str(pending.get("amount") or "Bs. 120.00")

        payment_event = {
            "type": "PAYMENT_CONFIRMED",
            "order_id": resolved_order_id,
            "amount": formatted_amount,
            "message": "¡Pago recibido con éxito!",
        }
        clients_notified = await iot_manager.broadcast_event(payment_event)

        pcm_bytes = b""
        if speak_confirmation:
            await iot_manager.broadcast_event(
                {"type": "STATE", "state": "SPEAKING", "mood": "excited"}
            )
            confirmation_speech = (
                "¡Pago confirmado, casero! Muchas gracias por tu compra, ya puedes retirar tu pedido."
            )
            pcm_bytes = await cls.synthesize_speech_pcm(confirmation_speech)
            cls.play_pcm_locally(pcm_bytes)
            await iot_manager.broadcast_pcm_audio(pcm_bytes, chunk_size=2048)
            speech_duration = len(pcm_bytes) / 32000.0 if pcm_bytes else 0.0

            async def _finish_payment_turn():
                try:
                    if speech_duration > 0:
                        await asyncio.sleep(speech_duration)
                    await iot_manager.broadcast_event(
                        {"type": "STATE", "state": "IDLE", "mood": "neutral"}
                    )
                except asyncio.CancelledError:
                    logger.info("Confirmación de voz interrumpida por el usuario.")
                finally:
                    cls._active_speech_task = None

            cls._active_speech_task = asyncio.create_task(_finish_payment_turn())

        return {
            "status": "paid",
            "order_id": resolved_order_id,
            "amount": formatted_amount,
            "clients_notified": clients_notified,
            "db_updated": db_updated,
            "bnb_qr_updated": bnb_qr_updated,
            "pcm_bytes_sent": len(pcm_bytes),
        }

    @classmethod
    async def trigger_proactive_greeting(
        cls, device_id: str = "ESP32-TOTEM-01", greeting: str | None = None
    ) -> dict[str, Any]:
        """
        Saluda proactivamente cuando la visión artificial detecta que una persona se acerca al tótem.
        Si no hay dispositivos conectados, guarda el saludo como pendiente y lo reintenta cuando
        el ESP32 se reconecte (hasta 45s de gracia).
        """
        if cls._active_speech_task and not cls._active_speech_task.done():
            logger.info("Bot ocupado; se descarta saludo proactivo redundante.")
            return {"status": "busy", "message": "Bot is currently busy"}

        import random
        greetings = [
            "¡Hola! Bienvenido a DarkoSync, soy Donnie, tu asesor de tecnología. ¿Qué estás buscando hoy? Tenemos laptops, componentes y periféricos de primera.",
            "¡Buenas! Bienvenido al área tecnológica de DarkoSync. Me llamo Donnie. Contame qué necesitas y te muestro las mejores opciones en PCs y componentes.",
            "¡Hola! Pasa adelante, bienvenido a DarkoSync. Si necesitas una laptop para trabajo o estudio, o armar una PC a medida, avisame y con gusto te asesoro.",
        ]
        spoken_message = greeting or random.choice(greetings)

        logger.info(f"[PROACTIVE GREETING] Disparando saludo: '{spoken_message}'")

        # 1. Sintetizar primero en memoria para sincronizar cara y voz exactamente al mismo tiempo
        try:
            pcm_bytes = await asyncio.wait_for(cls.synthesize_speech_pcm(spoken_message), timeout=10.0)
        except (asyncio.TimeoutError, Exception) as exc:
            logger.warning(f"[PROACTIVE GREETING] Timeout o fallo en síntesis de saludo proactivo: {exc}")
            pcm_bytes = b""
        speech_duration = max(len(pcm_bytes) / 32000.0 if pcm_bytes else 0.0, 4.0)

        # 2. If no device is currently connected, queue the pre-synthesised greeting
        #    and wait up to 45s for the ESP32 to reconnect before firing.
        if not iot_manager.device_connections:
            logger.info("[PROACTIVE GREETING] No hay dispositivos conectados; esperando reconexión (máx 45s)...")
            cls._pending_greeting = {
                "spoken_message": spoken_message,
                "pcm_bytes": pcm_bytes,
                "speech_duration": speech_duration,
            }

            async def _wait_and_fire():
                waited = 0
                while waited < 45:
                    await asyncio.sleep(1)
                    waited += 1
                    if iot_manager.device_connections:
                        logger.info(f"[PROACTIVE GREETING] Dispositivo reconectado tras {waited}s; reproduciendo saludo pendiente.")
                        await cls._fire_greeting(
                            cls._pending_greeting["spoken_message"],
                            cls._pending_greeting["pcm_bytes"],
                            cls._pending_greeting["speech_duration"],
                        )
                        cls._pending_greeting = None
                        return
                logger.info("[PROACTIVE GREETING] Timeout 45s sin dispositivo; saludo pendiente descartado.")
                cls._pending_greeting = None

            asyncio.create_task(_wait_and_fire())
            return {"status": "queued", "message": spoken_message}

        # Device is connected — fire immediately
        await cls._fire_greeting(spoken_message, pcm_bytes, speech_duration)
        return {"status": "ok", "message": spoken_message}

    @classmethod
    async def _fire_greeting(cls, spoken_message: str, pcm_bytes: bytes, speech_duration: float) -> None:
        """Send SPEAKING state + audio to connected devices."""
        # Avisar texto y carita SPEAKING en tiempo real
        await iot_manager.broadcast_event(
            {
                "type": "BOT_REPLY",
                "text": spoken_message,
                "message": spoken_message,
                "intent": "greeting",
                "items": [],
            }
        )
        await iot_manager.broadcast_event(
            {"type": "STATE", "state": "SPEAKING", "mood": "happy"}
        )

        # Reproducir en parlantes locales y hacer streaming por WebSocket
        cls.play_pcm_locally(pcm_bytes)
        await iot_manager.broadcast_pcm_audio(pcm_bytes, chunk_size=2048)

        async def _finish_greeting():
            try:
                if speech_duration > 0:
                    await asyncio.sleep(speech_duration)
                await iot_manager.broadcast_event(
                    {"type": "STATE", "state": "IDLE", "mood": "neutral"}
                )
            except asyncio.CancelledError:
                logger.info("Saludo proactivo interrumpido por el usuario.")
            finally:
                cls._active_speech_task = None

        cls._active_speech_task = asyncio.create_task(_finish_greeting())
