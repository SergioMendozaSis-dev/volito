import logging
from core import db

logger = logging.getLogger(__name__)

class LeadRepository:
    """
    Repositorio de datos para clientes y prospectos (leads) en ecommerce_db.
    Emula el comportamiento de Eloquent Lead::firstOrCreate.
    """

    @staticmethod
    async def get_or_create(phone: str, name: str = 'Cliente') -> dict:
        """
        Recupera un lead por su whatsapp_id o lo crea si no existe.
        Incrementa el contador de interacciones atómicamente.
        """
        query_select = "SELECT id, is_ai_enabled FROM leads WHERE whatsapp_id = $1"

        async with db.ecommerce_pool.acquire() as conn:
            lead = await conn.fetchrow(query_select, phone)

            if not lead:
                query_insert = """
                    INSERT INTO leads (whatsapp_id, name, interaction_count, is_ai_enabled, created_at, updated_at)
                    VALUES ($1, $2, 1, true, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                    RETURNING id, is_ai_enabled
                """
                lead = await conn.fetchrow(query_insert, phone, name)
            else:
                query_update = """
                    UPDATE leads 
                    SET interaction_count = interaction_count + 1, updated_at = CURRENT_TIMESTAMP 
                    WHERE id = $1
                """
                await conn.execute(query_update, lead['id'])

        return dict(lead)
