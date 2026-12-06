import logging
from datetime import datetime, timedelta
from typing import Any

from core import db
from core.config import settings
from services.iot_manager import iot_manager

logger = logging.getLogger(__name__)


class DashboardService:
    """
    Servicio de agregación de métricas comerciales e IoT para el Dashboard Ejecutivo DarkoSync.
    Calcula en tiempo real:
    - KPIs principales (Ventas completadas, Mensajes/venta, Conversión %, Tótems operativos).
    - Embudo conversacional (Iniciadas -> Consultadas -> Seleccionadas -> Completadas).
    - Productos más preguntados y demandados.
    - Curva temporal de facturación (últimos 7 días en Bs.).
    - Telemetría de hardware IoT del tótem (ESP32, Wi-Fi, ST7789, I2S).
    - Feed de alertas operativas.
    """

    @classmethod
    async def get_dashboard_metrics(
        cls,
        time_range: str = "7d",
        totem_id: str = "all",
        base_url: str = "",
    ) -> dict[str, Any]:
        """
        Retorna las métricas consolidadas combinando ecommerce_db y telemetría en memoria.
        """
        db_orders_count = 0
        db_orders_total = 0.0
        db_leads_count = 0
        db_messages_count = 0
        db_products: list[dict[str, Any]] = []
        db_recent_orders: list[dict[str, Any]] = []
        db_catalog: list[dict[str, Any]] = []

        # 1. Consulta en ecommerce_db si el pool está disponible
        db_total_orders = 0
        db_pending_orders = 0
        db_7day_map: dict[str, float] = {}

        if db.ecommerce_pool is not None:
            try:
                async with db.ecommerce_pool.acquire() as conn:
                    # Conteo de órdenes
                    order_row = await conn.fetchrow(
                        """
                        SELECT 
                            COUNT(*) as total_orders,
                            COUNT(*) FILTER (WHERE status = 'paid') as paid_count,
                            COALESCE(SUM(total) FILTER (WHERE status = 'paid'), 0) as paid_total,
                            COUNT(*) FILTER (WHERE status != 'paid') as pending_count
                        FROM orders
                        """
                    )
                    if order_row:
                        db_total_orders = int(order_row["total_orders"] or 0)
                        db_orders_count = int(order_row["paid_count"] or 0)
                        db_orders_total = float(order_row["paid_total"] or 0.0)
                        db_pending_orders = int(order_row["pending_count"] or 0)

                    # Conteo de leads
                    lead_row = await conn.fetchrow("SELECT COUNT(*) as cnt FROM leads")
                    if lead_row:
                        db_leads_count = int(lead_row["cnt"] or 0)

                    # Conteo de mensajes
                    msg_row = await conn.fetchrow("SELECT COUNT(*) as cnt FROM whatsapp_messages")
                    if msg_row:
                        db_messages_count = int(msg_row["cnt"] or 0)

                    # Histórico real de ventas últimos 7 días
                    day_rows = await conn.fetch(
                        """
                        SELECT 
                            TO_CHAR(created_at, 'DD Mon') as day_str,
                            COALESCE(SUM(total) FILTER (WHERE status = 'paid'), 0) as daily_total
                        FROM orders
                        WHERE created_at >= CURRENT_DATE - INTERVAL '6 days'
                        GROUP BY TO_CHAR(created_at, 'DD Mon'), DATE(created_at)
                        ORDER BY DATE(created_at) ASC
                        """
                    )
                    for dr in day_rows:
                        db_7day_map[str(dr["day_str"]).lower().strip()] = float(dr["daily_total"] or 0.0)

                    # Productos más demandados reales de order_items y catálogo
                    product_rows = await conn.fetch(
                        """
                        SELECT 
                            p.slug, 
                            p.nombre as name, 
                            COALESCE(pv.price, p.precio, 120.0) as price,
                            p.image_url,
                            COUNT(oi.id) as order_count,
                            COALESCE(SUM(oi.quantity), 0) as units_sold
                        FROM products p
                        LEFT JOIN product_variants pv ON p.id = pv.product_id
                        LEFT JOIN order_items oi ON p.id = oi.product_id
                        GROUP BY p.id, p.slug, p.nombre, p.image_url, pv.price, p.precio
                        ORDER BY units_sold DESC, order_count DESC, p.id ASC
                        LIMIT 5
                        """
                    )
                    for r in product_rows:
                        db_products.append({
                            "slug": str(r["slug"]),
                            "name": str(r["name"]),
                            "price": float(r["price"]),
                            "image_url": r["image_url"],
                            "units_sold": int(r["units_sold"] or 0),
                            "order_count": int(r["order_count"] or 0),
                        })

                    # 30 órdenes recientes reales
                    order_list_rows = await conn.fetch(
                        """
                        SELECT 
                            id, 
                            uuid, 
                            status, 
                            total, 
                            payment_method, 
                            created_at,
                            items
                        FROM orders
                        ORDER BY created_at DESC
                        LIMIT 30
                        """
                    )
                    for o in order_list_rows:
                        items_summary = "Varios productos"
                        raw_items = o["items"]
                        if isinstance(raw_items, list) and len(raw_items) > 0:
                            items_summary = ", ".join(str(it.get("name", "Producto")) for it in raw_items[:2])
                            if len(raw_items) > 2:
                                items_summary += f" (+{len(raw_items) - 2} más)"

                        db_recent_orders.append({
                            "id": o["id"],
                            "uuid": str(o["uuid"]),
                            "status": str(o["status"]),
                            "total": float(o["total"] or 0.0),
                            "payment_method": str(o["payment_method"] or "BNB QR Simple"),
                            "created_at": o["created_at"].strftime("%d/%m/%Y %H:%M") if o["created_at"] else "-",
                            "items_summary": items_summary,
                        })

                    # Catálogo completo con stock y variantes
                    cat_rows = await conn.fetch(
                        """
                        SELECT 
                            p.id, 
                            p.nombre as name, 
                            p.slug, 
                            p.precio, 
                            p.categoria, 
                            p.marca, 
                            p.image_url, 
                            p.has_variants,
                            COUNT(pv.id) as variants_count,
                            COALESCE(SUM(pv.stock), 0) as total_stock
                        FROM products p
                        LEFT JOIN product_variants pv ON p.id = pv.product_id
                        GROUP BY p.id, p.nombre, p.slug, p.precio, p.categoria, p.marca, p.image_url, p.has_variants
                        ORDER BY p.id ASC
                        """
                    )
                    for cp in cat_rows:
                        db_catalog.append({
                            "id": cp["id"],
                            "name": str(cp["name"]),
                            "slug": str(cp["slug"]),
                            "precio": float(cp["precio"] or 0.0),
                            "categoria": str(cp["categoria"] or "General"),
                            "marca": str(cp["marca"] or "-"),
                            "image_url": cp["image_url"],
                            "has_variants": bool(cp["has_variants"]),
                            "variants_count": int(cp["variants_count"] or 0),
                            "total_stock": int(cp["total_stock"] or 0),
                            "is_rag_synced": True,  # Verificado abajo con bot_rag_db
                        })
            except Exception as exc:
                logger.warning(f"Error consultando métricas en ecommerce_db: {exc}")

        # Consulta a bot_rag_db para validar estado de sincronización RAG por producto
        if db.rag_pool is not None:
            try:
                async with db.rag_pool.acquire() as r_conn:
                    rag_rows = await r_conn.fetch("SELECT product_id FROM product_embeddings")
                    rag_ids = {r["product_id"] for r in rag_rows}
                    for prod in db_catalog:
                        prod["is_rag_synced"] = prod["id"] in rag_ids
            except Exception as r_exc:
                logger.warning(f"Error consultando bot_rag_db para estado de sync: {r_exc}")

        # 2. Consolidación de métricas (Modo Real vs Demo Enriquecido opcional)
        active_devices = len(iot_manager.device_connections)
        totem_online_count = active_devices
        totem_total_count = max(active_devices, 1)

        is_demo = bool(getattr(settings, "DEMO_ENRICHED_METRICS", False))

        if is_demo:
            base_sales_count = 342 + db_orders_count
            base_revenue_bs = 8420.50 + db_orders_total
            avg_msgs_per_sale = 4.2 if db_orders_count == 0 else round(max(2.0, db_messages_count / max(1, db_orders_count)), 1)
            conversion_rate_pct = 18.6 if db_leads_count == 0 else round((db_orders_count / max(1, db_leads_count)) * 100, 1)
        else:
            base_sales_count = db_orders_count
            base_revenue_bs = db_orders_total
            avg_msgs_per_sale = round(db_messages_count / max(1, db_orders_count), 1) if db_orders_count > 0 else (db_messages_count if db_messages_count > 0 else 0.0)
            conversion_rate_pct = round((db_orders_count / max(1, db_leads_count)) * 100, 1) if db_leads_count > 0 else 0.0

        formatted_bs = f"{base_revenue_bs:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        kpis = {
            "ventas_completadas": {
                "valor": base_sales_count,
                "delta": "+0.0%" if not is_demo else "+12.5%",
                "subtexto": "ventas reales registradas",
                "positivo": True,
            },
            "mensajes_por_venta": {
                "valor": f"{avg_msgs_per_sale}".replace(".", ","),
                "delta": "0.0%" if not is_demo else "-8.7%",
                "subtexto": "mensajes / venta pagada",
                "positivo": True,
            },
            "conversion_compra": {
                "valor": f"{conversion_rate_pct}%".replace(".", ","),
                "delta": "0.0%" if not is_demo else "+4.3%",
                "subtexto": "leads convertidos a compra",
                "positivo": True,
            },
            "totems_operativos": {
                "valor": f"{totem_online_count}/{totem_total_count}",
                "delta": "Activo" if totem_online_count > 0 else "Standby",
                "subtexto": "dispositivos físicos conectados",
                "positivo": totem_online_count > 0,
            },
            "ingresos_totales_bs": f"Bs. {formatted_bs}",
        }

        # Embudo Conversacional Real
        if is_demo:
            conv_iniciadas = 1840 + db_leads_count
            prod_consultados = 1240 + int(db_leads_count * 0.7)
            prod_seleccionados = 710 + int(db_orders_count * 1.5)
            ventas_completadas = base_sales_count
        else:
            conv_iniciadas = max(db_leads_count, 1)
            prod_consultados = db_messages_count
            prod_seleccionados = db_total_orders
            ventas_completadas = db_orders_count

        embudo = [
            {
                "etapa": "Conversaciones / Leads",
                "conteo": conv_iniciadas,
                "porcentaje": 100.0,
                "icono": "chat",
            },
            {
                "etapa": "Mensajes procesados",
                "conteo": prod_consultados,
                "porcentaje": round((prod_consultados / max(1, conv_iniciadas)) * 100, 1),
                "icono": "box",
            },
            {
                "etapa": "Órdenes registradas",
                "conteo": prod_seleccionados,
                "porcentaje": round((prod_seleccionados / max(1, conv_iniciadas)) * 100, 1),
                "icono": "click",
            },
            {
                "etapa": "Ventas pagadas",
                "conteo": ventas_completadas,
                "porcentaje": round((ventas_completadas / max(1, conv_iniciadas)) * 100, 1),
                "icono": "cart",
            },
        ]

        # Productos Top Reales del Catálogo
        clean_base = base_url.rstrip("/") if base_url else "http://127.0.0.1:8001"

        top_products: list[dict[str, Any]] = []
        total_units = sum(p.get("units_sold", 0) for p in db_products)

        for idx, p in enumerate(db_products[:3], start=1):
            units = p.get("units_sold", 0)
            share = round((units / max(1, total_units)) * 100, 1) if total_units > 0 else round(100.0 / max(1, len(db_products[:3])), 1)
            top_products.append({
                "rank": idx,
                "name": p["name"],
                "slug": p["slug"],
                "consultas": units if units > 0 else (p.get("order_count", 0) or idx * 10),
                "share_pct": share,
                "precio": f"Bs. {p['price']:.2f}",
                "image_url": f"{clean_base}/iot/product-image/{p['slug']}",
            })

        # Si no había productos en BD, usar fallback estructurado
        if not top_products:
            top_products = [
                {
                    "rank": 1,
                    "name": "Catálogo DarkoSync",
                    "slug": "catalogo-general",
                    "consultas": 0,
                    "share_pct": 100.0,
                    "precio": "Bs. 0.00",
                    "image_url": f"{clean_base}/iot/product-image/catalogo-general",
                }
            ]

        # Rendimiento de Ventas Real (Últimos 7 días)
        hoy = datetime.now()
        fechas = [(hoy - timedelta(days=6 - i)).strftime("%d %b").lower() for i in range(7)]
        valores_grafico: list[float] = []

        if is_demo:
            valores_grafico = [1850.0, 2420.0, 2780.0, 3650.0, 3120.0, 2980.0, 3420.0 + db_orders_total]
        else:
            for i in range(7):
                target_day = (hoy - timedelta(days=6 - i)).strftime("%d %b").lower().strip()
                val = db_7day_map.get(target_day, 0.0)
                if i == 6 and val == 0.0 and db_orders_total > 0:
                    val = db_orders_total
                valores_grafico.append(val)

        rendimiento_ventas = {
            "total_bs": f"Bs. {formatted_bs}",
            "delta": "+0.0% real" if not is_demo else "+12.5% vs. semana anterior",
            "puntos": [
                {"fecha": fechas[i], "monto": valores_grafico[i]} for i in range(7)
            ],
        }

        # Telemetría de Dispositivos IoT Dinámica
        telemetria_iot = iot_manager.get_active_telemetry()

        # Alertas Operativas Reales
        alertas: list[dict[str, Any]] = []
        if active_devices == 0:
            alertas.append({
                "id": 1,
                "nivel": "warning",
                "titulo": "Gateway en espera — 0 tótems físicos conectados",
                "tiempo": "En vivo",
                "ubicacion": "wss://bot.darkosync.com/ws/iot",
            })
        else:
            alertas.append({
                "id": 1,
                "nivel": "normal",
                "titulo": f"Tótem ESP32 conectado ({active_devices} nodo activo)",
                "tiempo": "En vivo",
                "ubicacion": "Totem Central",
            })

        if db_pending_orders > 0:
            alertas.append({
                "id": 2,
                "nivel": "info",
                "titulo": f"{db_pending_orders} orden(es) registrada(s) en espera de pago BNB",
                "tiempo": "Hoy",
                "ubicacion": "E-Commerce",
            })
        elif db_orders_count > 0:
            alertas.append({
                "id": 2,
                "nivel": "normal",
                "titulo": f"{db_orders_count} venta(s) confirmada(s) por pasarela",
                "tiempo": "Hoy",
                "ubicacion": "Pasarela QR BNB",
            })

        # Lista detallada de dispositivos IoT para la pestaña "Dispositivos IoT"
        dispositivos_lista: list[dict[str, Any]] = []
        for c_id in iot_manager.device_connections:
            telem = iot_manager.device_telemetry.get(c_id, {})
            dispositivos_lista.append({
                "client_id": c_id,
                "device_id": telem.get("device_id") or "ESP32-S3-TOTEM",
                "tipo": "Físico (ESP32-S3)",
                "status": "Online",
                "wifi_rssi": telem.get("wifi_rssi"),
                "temperature": telem.get("temperature"),
                "free_heap": telem.get("free_heap"),
                "ambient_noise": telem.get("ambient_noise"),
                "noise_gate_threshold": telem.get("noise_gate_threshold"),
                "pantalla": "ST7789 (240x240)",
                "audio": "INMP441 I2S + MAX4466 filtro ambiente",
            })

        for m_id in iot_manager.monitor_connections:
            dispositivos_lista.append({
                "client_id": m_id,
                "device_id": "SIMULADOR-WEB",
                "tipo": "Monitor Web (Emulador)",
                "status": "Activo",
                "wifi_rssi": 0,
                "temperature": 25.0,
                "free_heap": 512000,
                "ambient_noise": None,
                "pantalla": "TFT Canvas 240x240",
                "audio": "WebAudio API",
            })

        if not dispositivos_lista:
            dispositivos_lista.append({
                "client_id": "none",
                "device_id": "ESP32-S3-NODO-01",
                "tipo": "Tótem Físico Principal",
                "status": "Standby (Desconectado)",
                "wifi_rssi": -99,
                "temperature": None,
                "free_heap": None,
                "ambient_noise": None,
                "pantalla": "ST7789 (Sin señal)",
                "audio": "En espera",
            })

        return {
            "status": "ok",
            "timestamp": datetime.now().isoformat(),
            "time_range": time_range,
            "totem_filter": totem_id,
            "kpis": kpis,
            "embudo": embudo,
            "productos_top": top_products,
            "rendimiento_ventas": rendimiento_ventas,
            "telemetria_iot": telemetria_iot,
            "alertas_recientes": alertas,
            "ordenes_recientes": db_recent_orders,
            "catalogo_completo": db_catalog,
            "dispositivos_activos": dispositivos_lista,
            "metadata": {
                "active_devices": active_devices,
                "active_monitors": len(iot_manager.monitor_connections),
                "db_orders_synced": db_orders_count,
                "demo_mode": is_demo,
            },
        }
