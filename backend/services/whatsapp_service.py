import logging
import httpx
from core.config import settings

logger = logging.getLogger(__name__)

class WhatsAppService:
    """
    Servicio de infraestructura para comunicación con Meta Graph API (WhatsApp Cloud API v18+).
    """

    @classmethod
    async def send_message(cls, phone: str, text: str) -> bool:
        """
        Envía un mensaje de texto saliente a un número de teléfono mediante Meta Graph API.
        """
        url = f"https://graph.facebook.com/v18.0/{settings.WHATSAPP_PHONE_ID}/messages"
        headers = {
            "Authorization": f"Bearer {settings.WHATSAPP_TOKEN}",
            "Content-Type": "application/json"
        }
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": phone,
            "type": "text",
            "text": {"preview_url": False, "body": text}
        }
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                logger.info(f"✅ Mensaje WhatsApp enviado a {phone} exitosamente.")
                return True
        except Exception as e:
            logger.error(f"❌ Falló el envío de WhatsApp a {phone}. Error: {e}")
            return False

    @classmethod
    async def send_fallback_message(cls, phone: str) -> bool:
        """
        Envía un mensaje amigable de contingencia cuando ocurre una falla en el worker.
        """
        text = "¡Hola casero! Estamos reabasteciendo la tienda un momento. ¿En qué te ayudo?"
        return await cls.send_message(phone, text)
