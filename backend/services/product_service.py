import json
import logging
import re
import secrets
import string
from decimal import Decimal
from typing import Any, Optional

from core import db
from services.ai_engine import EmbeddingsEngine

logger = logging.getLogger(__name__)


def _slugify(text: str) -> str:
    """Genera un slug URL-friendly a partir de un nombre."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    text = re.sub(r"^-+|-+$", "", text)
    random_suffix = "".join(secrets.choice(string.ascii_lowercase + string.digits) for _ in range(4))
    return f"{text}-{random_suffix}" if text else f"prod-{random_suffix}"


def _serialize_row(val: Any) -> Any:
    """Convierte tipos no serializables en JSON (Decimal, datetime, etc.)."""
    if isinstance(val, Decimal):
        return float(val)
    if hasattr(val, "isoformat"):
        return val.isoformat()
    return val


class ProductAdminService:
    """
    Servicio integral de Administración de Productos y Variantes para DarkoSync.
    Reemplaza Filament ProductResource y maneja la sincronización RAG in-process.
    """

    @classmethod
    async def get_all_products(cls) -> list[dict[str, Any]]:
        """
        Retorna la lista completa de productos con sus variantes anidadas desde ecommerce_db.
        """
        if db.ecommerce_pool is None:
            raise RuntimeError("ecommerce_pool no está inicializado.")

        async with db.ecommerce_pool.acquire() as conn:
            p_rows = await conn.fetch(
                """
                SELECT id, nombre, slug, descripcion, precio, attributes, 
                       has_variants, marca, categoria, image_url, created_at, updated_at
                FROM products
                ORDER BY id DESC
                """
            )
            v_rows = await conn.fetch(
                """
                SELECT id, product_id, sku, price, stock, variant_attributes, 
                       image_url, created_at, updated_at
                FROM product_variants
                ORDER BY id ASC
                """
            )

        # Agrupar variantes por product_id
        variants_by_prod: dict[int, list[dict[str, Any]]] = {}
        for vr in v_rows:
            pid = vr["product_id"]
            if pid not in variants_by_prod:
                variants_by_prod[pid] = []

            # Parsear variant_attributes de forma segura
            raw_attrs = vr["variant_attributes"]
            attrs = raw_attrs
            if isinstance(raw_attrs, str):
                try:
                    attrs = json.loads(raw_attrs)
                    if isinstance(attrs, str):  # Si estaba doblemente serializado
                        attrs = json.loads(attrs)
                except Exception:
                    attrs = {}
            elif raw_attrs is None:
                attrs = {}

            variants_by_prod[pid].append({
                "id": vr["id"],
                "product_id": pid,
                "sku": vr["sku"] or "",
                "price": _serialize_row(vr["price"]),
                "stock": vr["stock"] or 0,
                "image_url": vr["image_url"] or "",
                "variant_attributes": attrs,
                "created_at": _serialize_row(vr["created_at"]),
                "updated_at": _serialize_row(vr["updated_at"]),
            })

        products: list[dict[str, Any]] = []
        for pr in p_rows:
            pid = pr["id"]
            raw_attrs = pr["attributes"]
            attrs = raw_attrs
            if isinstance(raw_attrs, str):
                try:
                    attrs = json.loads(raw_attrs)
                except Exception:
                    attrs = {}
            elif raw_attrs is None:
                attrs = {}

            products.append({
                "id": pid,
                "nombre": pr["nombre"],
                "slug": pr["slug"],
                "descripcion": pr["descripcion"] or "",
                "precio": _serialize_row(pr["precio"]),
                "attributes": attrs,
                "has_variants": bool(pr["has_variants"]),
                "marca": pr["marca"] or "",
                "categoria": pr["categoria"] or "General",
                "image_url": pr["image_url"] or "",
                "variants": variants_by_prod.get(pid, []),
                "variants_count": len(variants_by_prod.get(pid, [])),
                "created_at": _serialize_row(pr["created_at"]),
                "updated_at": _serialize_row(pr["updated_at"]),
            })

        return products

    @classmethod
    async def get_product_by_id(cls, product_id: int) -> Optional[dict[str, Any]]:
        """Retorna un producto individual con sus variantes."""
        products = await cls.get_all_products()
        for p in products:
            if p["id"] == product_id:
                return p
        return None

    @classmethod
    async def create_product(cls, data: dict[str, Any]) -> dict[str, Any]:
        """
        Inserta un producto y sus variantes en ecommerce_db y dispara el RAG sync en memoria.
        """
        if db.ecommerce_pool is None:
            raise RuntimeError("ecommerce_pool no está inicializado.")

        nombre = str(data.get("nombre") or "").strip()
        if not nombre:
            raise ValueError("El nombre del producto es obligatorio.")

        slug = str(data.get("slug") or "").strip()
        if not slug:
            slug = _slugify(nombre)

        descripcion = str(data.get("descripcion") or "").strip()
        precio = float(data.get("precio") or 0.0)
        marca = str(data.get("marca") or "").strip()
        categoria = str(data.get("categoria") or "General").strip()
        image_url = str(data.get("image_url") or "").strip() or None
        has_variants = bool(data.get("has_variants", False))
        attributes = data.get("attributes") or {}
        if not isinstance(attributes, dict):
            attributes = {}

        variants = data.get("variants") or []

        async with db.ecommerce_pool.acquire() as conn:
            async with conn.transaction():
                row = await conn.fetchrow(
                    """
                    INSERT INTO products (
                        nombre, slug, descripcion, precio, marca, categoria, 
                        image_url, has_variants, attributes, created_at, updated_at
                    )
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9::json, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                    RETURNING id
                    """,
                    nombre,
                    slug,
                    descripcion,
                    Decimal(str(precio)),
                    marca,
                    categoria,
                    image_url,
                    has_variants,
                    json.dumps(attributes),
                )
                product_id = row["id"]

                if has_variants and variants:
                    for v in variants:
                        sku = str(v.get("sku") or "").strip() or None
                        v_price = Decimal(str(v["price"])) if v.get("price") is not None and str(v.get("price")).strip() != "" else None
                        stock = int(v.get("stock") or 0)
                        v_image = str(v.get("image_url") or "").strip() or None
                        v_attrs = v.get("variant_attributes") or {}
                        if not isinstance(v_attrs, dict):
                            v_attrs = {}

                        await conn.execute(
                            """
                            INSERT INTO product_variants (
                                product_id, sku, price, stock, image_url, variant_attributes, created_at, updated_at
                            )
                            VALUES ($1, $2, $3, $4, $5, $6::json, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                            """,
                            product_id,
                            sku,
                            v_price,
                            stock,
                            v_image,
                            json.dumps(v_attrs),
                        )

        # Sincronización inmediata in-process con el RAG
        await cls.sync_product_to_rag(product_id)

        product = await cls.get_product_by_id(product_id)
        return product or {"id": product_id, "nombre": nombre}

    @classmethod
    async def update_product(cls, product_id: int, data: dict[str, Any]) -> dict[str, Any]:
        """
        Actualiza un producto y reemplaza/sincroniza sus variantes en ecommerce_db.
        """
        if db.ecommerce_pool is None:
            raise RuntimeError("ecommerce_pool no está inicializado.")

        nombre = str(data.get("nombre") or "").strip()
        if not nombre:
            raise ValueError("El nombre del producto es obligatorio.")

        slug = str(data.get("slug") or "").strip()
        descripcion = str(data.get("descripcion") or "").strip()
        precio = float(data.get("precio") or 0.0)
        marca = str(data.get("marca") or "").strip()
        categoria = str(data.get("categoria") or "General").strip()
        image_url = str(data.get("image_url") or "").strip() or None
        has_variants = bool(data.get("has_variants", False))
        attributes = data.get("attributes") or {}
        if not isinstance(attributes, dict):
            attributes = {}

        variants = data.get("variants") or []

        async with db.ecommerce_pool.acquire() as conn:
            async with conn.transaction():
                # Actualizar datos del producto
                await conn.execute(
                    """
                    UPDATE products
                    SET nombre = $1,
                        slug = COALESCE(NULLIF($2, ''), slug),
                        descripcion = $3,
                        precio = $4,
                        marca = $5,
                        categoria = $6,
                        image_url = $7,
                        has_variants = $8,
                        attributes = $9::json,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = $10
                    """,
                    nombre,
                    slug,
                    descripcion,
                    Decimal(str(precio)),
                    marca,
                    categoria,
                    image_url,
                    has_variants,
                    json.dumps(attributes),
                    product_id,
                )

                # Si tiene variantes, sincronizarlas
                if has_variants:
                    existing_variant_ids = set()
                    for v in variants:
                        vid = v.get("id")
                        sku = str(v.get("sku") or "").strip() or None
                        v_price = Decimal(str(v["price"])) if v.get("price") is not None and str(v.get("price")).strip() != "" else None
                        stock = int(v.get("stock") or 0)
                        v_image = str(v.get("image_url") or "").strip() or None
                        v_attrs = v.get("variant_attributes") or {}
                        if not isinstance(v_attrs, dict):
                            v_attrs = {}

                        if vid and isinstance(vid, int):
                            await conn.execute(
                                """
                                UPDATE product_variants
                                SET sku = $1, price = $2, stock = $3, image_url = $4, 
                                    variant_attributes = $5::json, updated_at = CURRENT_TIMESTAMP
                                WHERE id = $6 AND product_id = $7
                                """,
                                sku,
                                v_price,
                                stock,
                                v_image,
                                json.dumps(v_attrs),
                                vid,
                                product_id,
                            )
                            existing_variant_ids.add(vid)
                        else:
                            new_v_row = await conn.fetchrow(
                                """
                                INSERT INTO product_variants (
                                    product_id, sku, price, stock, image_url, variant_attributes, created_at, updated_at
                                )
                                VALUES ($1, $2, $3, $4, $5, $6::json, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                                RETURNING id
                                """,
                                product_id,
                                sku,
                                v_price,
                                stock,
                                v_image,
                                json.dumps(v_attrs),
                            )
                            if new_v_row:
                                existing_variant_ids.add(new_v_row["id"])

                    # Eliminar variantes que ya no están en la lista
                    if existing_variant_ids:
                        await conn.execute(
                            """
                            DELETE FROM product_variants 
                            WHERE product_id = $1 AND id NOT IN (SELECT unnest($2::bigint[]))
                            """,
                            product_id,
                            list(existing_variant_ids),
                        )
                    else:
                        await conn.execute("DELETE FROM product_variants WHERE product_id = $1", product_id)
                else:
                    # Si has_variants es False, limpiar variantes si existían
                    await conn.execute("DELETE FROM product_variants WHERE product_id = $1", product_id)

        # Sincronización inmediata in-process con el RAG
        await cls.sync_product_to_rag(product_id)

        product = await cls.get_product_by_id(product_id)
        return product or {"id": product_id, "nombre": nombre}

    @classmethod
    async def delete_product(cls, product_id: int) -> bool:
        """
        Elimina un producto de ecommerce_db (y sus variantes por CASCADE) y remueve su embedding del RAG.
        """
        if db.ecommerce_pool is None:
            raise RuntimeError("ecommerce_pool no está inicializado.")

        async with db.ecommerce_pool.acquire() as conn:
            await conn.execute("DELETE FROM products WHERE id = $1", product_id)

        # Eliminar del RAG
        await cls.delete_product_from_rag(product_id)
        return True

    @classmethod
    async def sync_product_to_rag(cls, product_id: int) -> dict[str, Any]:
        """
        Calcula el embedding semántico del producto con sus variantes y lo persiste en bot_rag_db.product_embeddings.
        Se ejecuta in-process sin necesidad de webhooks o observadores PHP.
        """
        if db.ecommerce_pool is None or db.rag_pool is None:
            logger.warning("No se puede sincronizar RAG: pools de DB no disponibles.")
            return {"status": "skipped", "reason": "pools_unavailable"}

        # 1. Obtener datos frescos del producto
        async with db.ecommerce_pool.acquire() as conn:
            p_row = await conn.fetchrow(
                "SELECT id, nombre, slug, descripcion, precio, marca, categoria FROM products WHERE id = $1",
                product_id,
            )
            if not p_row:
                return {"status": "not_found", "product_id": product_id}

            v_rows = await conn.fetch(
                "SELECT sku, price, stock, variant_attributes FROM product_variants WHERE product_id = $1",
                product_id,
            )

        # 2. Construir el texto canónico para vectorización
        variantes_lines = []
        for v in v_rows:
            raw_attrs = v["variant_attributes"]
            attrs_str = ""
            if isinstance(raw_attrs, str):
                attrs_str = raw_attrs
            elif isinstance(raw_attrs, dict):
                attrs_str = ", ".join(f"{k}: {val}" for k, val in raw_attrs.items())
            else:
                attrs_str = str(raw_attrs or "")

            price_val = v["price"] if v["price"] is not None else p_row["precio"]
            variantes_lines.append(f"- Variante: {attrs_str} | Precio: {price_val} Bs | Stock: {v['stock']}")

        variantes_text = "\n".join(variantes_lines) if variantes_lines else "Sin variantes específicas"

        vector_text = (
            f"Producto: {p_row['nombre']} | Marca: {p_row['marca'] or 'N/A'} | "
            f"Precio Base: {p_row['precio']} Bs | Categoría: {p_row['categoria'] or 'General'}\n"
            f"Descripción: {p_row['descripcion'] or 'Sin descripción'}\n"
            f"Variantes Disponibles:\n{variantes_text}"
        )

        try:
            # 3. Generar embedding vectorial con el modelo local en RAM
            vector = await EmbeddingsEngine.generate_embedding_async(vector_text)
            vector_str = "[" + ",".join(map(str, vector)) + "]"

            query = """
                INSERT INTO product_embeddings (product_id, nombre, categoria, embedding)
                VALUES ($1, $2, $3, $4::vector)
                ON CONFLICT (product_id) DO UPDATE 
                SET embedding = EXCLUDED.embedding, nombre = EXCLUDED.nombre, 
                    categoria = EXCLUDED.categoria, updated_at = CURRENT_TIMESTAMP
            """
            async with db.rag_pool.acquire() as conn:
                await conn.execute(query, product_id, p_row["nombre"], p_row["categoria"] or "General", vector_str)
                await conn.execute("DELETE FROM product_sync_queue WHERE product_id = $1", product_id)

            logger.info(f"RAG Sincronizado in-process para producto #{product_id} ('{p_row['nombre']}')")
            return {"status": "synced", "product_id": product_id, "vector_text_preview": vector_text[:120]}

        except Exception as exc:
            logger.error(f"Fallo sincronización RAG in-process para #{product_id}: {exc}")
            try:
                query_queue = """
                    INSERT INTO product_sync_queue (product_id, nombre, categoria, vector_text, error_log)
                    VALUES ($1, $2, $3, $4, $5)
                    ON CONFLICT (product_id) DO UPDATE
                    SET error_log = EXCLUDED.error_log, next_retry_at = CURRENT_TIMESTAMP + interval '10 seconds'
                """
                async with db.rag_pool.acquire() as conn:
                    await conn.execute(
                        query_queue,
                        product_id,
                        p_row["nombre"],
                        p_row["categoria"] or "General",
                        vector_text,
                        str(exc),
                    )
            except Exception as q_exc:
                logger.error(f"No se pudo encolar reintento RAG: {q_exc}")

            return {"status": "queued_for_retry", "product_id": product_id, "error": str(exc)}

    @classmethod
    async def delete_product_from_rag(cls, product_id: int) -> bool:
        """Elimina el embedding vectorial de bot_rag_db."""
        if db.rag_pool is None:
            return False

        try:
            async with db.rag_pool.acquire() as conn:
                await conn.execute("DELETE FROM product_embeddings WHERE product_id = $1", product_id)
                await conn.execute("DELETE FROM product_sync_queue WHERE product_id = $1", product_id)
            logger.info(f"Vector RAG eliminado para producto #{product_id}")
            return True
        except Exception as exc:
            logger.error(f"Error borrando vector RAG #{product_id}: {exc}")
            return False
