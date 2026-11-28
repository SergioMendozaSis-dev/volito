import logging
from core import db

logger = logging.getLogger(__name__)

class MessageRepository:
    """
    Repositorio de datos para el historial de mensajes de WhatsApp y auditoría de tokens en ecommerce_db.
    """

    @staticmethod
    async def log_message(
        lead_id: int, 
        message_id: str, 
        body: str, 
        direction: str, 
        source: str, 
        tokens: int = 0
    ) -> None:
        """
        Registra el mensaje de forma no bloqueante y segura ante fallos de conexión.
        """
        query = """
            INSERT INTO whatsapp_messages (lead_id, message_id, body, direction, source, tokens_used, created_at, updated_at)
            VALUES ($1, $2, $3, $4, $5, $6, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        """
        try:
            async with db.ecommerce_pool.acquire() as conn:
                await conn.execute(query, lead_id, message_id or '', body, direction, source, tokens)
        except Exception as e:
            logger.error(f"Error guardando mensaje en repositorio (no bloqueante): {e}")
