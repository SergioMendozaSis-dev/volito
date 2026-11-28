import json
import logging
from core import db

logger = logging.getLogger(__name__)

class OrderRepository:
    """
    Repositorio de datos para órdenes de compra en ecommerce_db.
    """

    @staticmethod
    async def create(order_uuid: str, lead_id: int, items: list, total: float) -> str:
        """
        Inserta una nueva orden en estado 'pending' asociada a un lead.
        """
        query = """
            INSERT INTO orders (uuid, lead_id, items, total, total_amount, status, type, payment_method, created_at, updated_at)
            VALUES ($1, $2, $3, $4, $4, 'pending', 'informal', 'manual_qr', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        """
        async with db.ecommerce_pool.acquire() as conn:
            await conn.execute(query, order_uuid, lead_id, json.dumps(items), total)

        logger.info(f"Orden creada exitosamente en DB: UUID={order_uuid}, Total={total} Bs")
        return order_uuid
