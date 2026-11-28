import logging
from core import db

logger = logging.getLogger(__name__)

class ProductRepository:
    """
    Repositorio de datos para productos y variantes en ecommerce_db.
    Aísla las consultas SQL de Candado B (Stock real) y Candado C (Validación y Precios).
    """

    @staticmethod
    async def search_product_names(search_terms: list[str]) -> list[dict]:
        """Busca nombres que contengan términos relevantes de una consulta de producto."""
        if not search_terms:
            return []
        if db.ecommerce_pool is None:
            raise RuntimeError("ecommerce_pool no está inicializado.")

        patterns = [f"%{term.lower()}%" for term in search_terms]
        async with db.ecommerce_pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT id, nombre
                FROM products
                WHERE LOWER(nombre) LIKE ANY($1::text[])
                """,
                patterns,
            )
        return [dict(row) for row in rows]

    @staticmethod
    async def get_real_time_stock(product_ids: list[int]) -> list[dict]:
        """
        CANDADO B: Hidratación SQL con la fuente de verdad.
        Busca primero variantes con stock > 0; si no hay variantes, busca en la tabla products.
        """
        if not product_ids:
            return []

        placeholders = ",".join(f"${i+1}" for i in range(len(product_ids)))

        async with db.ecommerce_pool.acquire() as conn:
            # 1. Buscar productos que tienen variantes con stock > 0
            query_variants = f"""
                SELECT p.id, p.slug, p.nombre, p.descripcion,
                       pv.variant_attributes as atributos, COALESCE(pv.price, p.precio) as precio, pv.stock,
                       COALESCE(pv.image_url, p.image_url) as image_url
                FROM product_variants pv
                JOIN products p ON p.id = pv.product_id
                WHERE p.id IN ({placeholders}) AND pv.stock > 0
            """
            variant_rows = await conn.fetch(query_variants, *product_ids)
            results = [dict(r) for r in variant_rows]
            found_ids = {r["id"] for r in results}

            # 2. Para los product_ids sin variantes, leer directo de la tabla products
            missing_ids = [pid for pid in product_ids if pid not in found_ids]
            if missing_ids:
                miss_ph = ",".join(f"${i+1}" for i in range(len(missing_ids)))
                query_products = f"""
                    SELECT id, slug, nombre, descripcion,
                           attributes as atributos, precio, 0 as stock,
                           image_url
                    FROM products
                    WHERE id IN ({miss_ph})
                """
                prod_rows = await conn.fetch(query_products, *missing_ids)
                results.extend(dict(r) for r in prod_rows)

            return results

    @staticmethod
    async def validate_slugs_and_stock(slugs: list[str]) -> set[str]:
        """
        CANDADO C: Verifica qué slugs de la lista existen y cuentan con stock disponible.
        """
        if not slugs:
            return set()

        placeholders = ",".join(f"${i+1}" for i in range(len(slugs)))
        query = f"""
            SELECT p.slug
            FROM products p
            LEFT JOIN product_variants pv ON p.id = pv.product_id
            WHERE p.slug IN ({placeholders}) 
            AND (pv.stock > 0 OR (pv.id IS NULL AND p.precio IS NOT NULL))
        """
        async with db.ecommerce_pool.acquire() as conn:
            rows = await conn.fetch(query, *slugs)
            return {row['slug'] for row in rows}

    @staticmethod
    async def get_prices_map(slugs: list[str]) -> dict[str, float]:
        """
        Obtiene el mapa de precios {slug: precio} para cálculo matemático de órdenes.
        Prioriza el precio de variante y hace fallback a precio de producto base.
        """
        if not slugs:
            return {}

        placeholders = ",".join(f"${i+1}" for i in range(len(slugs)))
        prices_map = {}

        async with db.ecommerce_pool.acquire() as conn:
            # 1. Precios desde variantes
            query_variant_prices = f"""
                SELECT p.slug, pv.price as precio
                FROM product_variants pv
                JOIN products p ON p.id = pv.product_id
                WHERE p.slug IN ({placeholders})
                ORDER BY pv.price ASC
            """
            variant_rows = await conn.fetch(query_variant_prices, *slugs)
            for row in variant_rows:
                slug_key = row['slug']
                if slug_key not in prices_map:
                    prices_map[slug_key] = float(row['precio'])

            # 2. Fallback: precio directo de products.precio para los que no tengan variante
            missing_slugs = [s for s in slugs if s not in prices_map]
            if missing_slugs:
                miss_ph = ",".join(f"${i+1}" for i in range(len(missing_slugs)))
                product_rows = await conn.fetch(
                    f"SELECT slug, precio FROM products WHERE slug IN ({miss_ph})",
                    *missing_slugs
                )
                for row in product_rows:
                    prices_map[row['slug']] = float(row['precio'])

        return prices_map
