import json
import logging
import httpx
from core.config import settings

logger = logging.getLogger(__name__)

class GeminiService:
    """
    Servicio de respaldo y alta disponibilidad usando Google AI Studio.
    Garantiza que el bot de ventas siga operando con bajo consumo de tokens (~300 tokens/turno)
    y rotación automática de modelos ante límites de cuota (429).
    """
    MODEL = "gemini-flash-lite-latest"
    MODELS = (
        "gemini-flash-lite-latest",
        "gemini-3.5-flash-lite",
        "gemini-3.5-flash",
    )
    BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"

    @classmethod
    async def generate_response(
        cls, 
        history: list[dict], 
        system_instruction: str,
        api_key_override: str | None = None,
    ) -> tuple[dict, int]:
        """
        Envía los mensajes formateados a Gemini con salida JSON obligatoria.
        Retorna (content: dict, tokens_used: int).
        """
        api_key = (api_key_override or "").strip() or settings.GEMINI_API_KEY
        if not api_key:
            logger.warning("No hay GEMINI_API_KEY configurada para failover.")
            return None, 0

        # Convertir historial al formato de Gemini
        contents = []
        for msg in history:
            role = "model" if msg.get("role") in ["assistant", "model"] else "user"
            text = msg.get("content", "")
            if text:
                contents.append({"role": role, "parts": [{"text": text}]})

        payload = {
            "system_instruction": {
                "parts": [{"text": system_instruction}]
            },
            "contents": contents,
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": 0.4,
                "maxOutputTokens": 1024,
            }
        }

        async with httpx.AsyncClient(timeout=6.0) as client:
            for model_name in cls.MODELS:
                url = f"{cls.BASE_URL}/{model_name}:generateContent?key={api_key}"
                try:
                    response = await client.post(url, json=payload)
                    if response.status_code == 429:
                        logger.warning(f"Cuota alcanzada (429) en {model_name}, rotando al siguiente modelo...")
                        continue
                    response.raise_for_status()
                    data = response.json()

                    candidates = data.get("candidates", [])
                    if not candidates:
                        continue

                    raw_text = candidates[0]["content"]["parts"][0]["text"].strip()
                    if raw_text.startswith("```"):
                        lines = raw_text.splitlines()
                        if lines[0].startswith("```"):
                            lines = lines[1:]
                        if lines and lines[-1].startswith("```"):
                            lines = lines[:-1]
                        raw_text = "\n".join(lines).strip()

                    content = json.loads(raw_text)

                    usage = data.get("usageMetadata", {})
                    prompt_tokens = usage.get("promptTokenCount", 0)
                    output_tokens = usage.get("candidatesTokenCount", 0)
                    tokens_used = usage.get("totalTokenCount", 0)
                    logger.info(
                        f"⚡ [GEMINI {model_name}] Respuesta generada ({tokens_used} tokens totales: "
                        f"prompt={prompt_tokens}, output={output_tokens})."
                    )
                    return content, tokens_used

                except Exception as e:
                    logger.error(f"Error en GeminiService ({model_name}): {e}")
                    continue

        return None, 0
