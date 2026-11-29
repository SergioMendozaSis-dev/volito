import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
from core.config import settings
from routers.iot_router import verify_dashboard_session
from services.product_service import ProductAdminService
from services.order_service import OrderAdminService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin", tags=["Admin API"])


@router.get("/cloudinary-config", dependencies=[Depends(verify_dashboard_session)])
async def get_cloudinary_config():
    """
    Retorna las credenciales públicas de Cloudinary configuradas en el servidor
    para permitir subidas directas ('unsigned upload') desde el navegador del admin.
    """
    return {
        "cloud_name": settings.CLOUDINARY_CLOUD_NAME,
        "upload_preset": settings.CLOUDINARY_UPLOAD_PRESET,
    }


@router.get("/products", dependencies=[Depends(verify_dashboard_session)])
async def list_admin_products():
    """
    Retorna el catálogo completo de productos con sus variantes anidadas.
    Reemplaza Filament ProductResource con latencia < 5ms.
    """
    try:
        products = await ProductAdminService.get_all_products()
        return {
            "status": "ok",
            "count": len(products),
            "products": products,
        }
    except Exception as exc:
        logger.error(f"Error listando productos para admin: {exc}")
        raise HTTPException(status_code=500, detail=f"Error obteniendo catálogo: {exc}")


@router.get("/products/{product_id}", dependencies=[Depends(verify_dashboard_session)])
async def get_admin_product(product_id: int):
    """
    Retorna el detalle completo de un producto y sus variantes por ID.
    """
    product = await ProductAdminService.get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail=f"Producto #{product_id} no encontrado")
    return {"status": "ok", "product": product}


@router.post("/products", dependencies=[Depends(verify_dashboard_session)])
async def create_admin_product(request: Request):
    """
    Crea un nuevo producto con sus variantes en ecommerce_db y
    dispara automáticamente la sincronización RAG in-process.
    """
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Payload JSON inválido")

    try:
        created = await ProductAdminService.create_product(payload)
        return {
            "status": "created",
            "message": f"Producto '{created.get('nombre')}' creado y sincronizado con RAG exitosamente.",
            "product": created,
        }
    except ValueError as ve:
        raise HTTPException(status_code=422, detail=str(ve))
    except Exception as exc:
        logger.error(f"Error creando producto: {exc}")
        raise HTTPException(status_code=500, detail=f"Fallo al guardar producto: {exc}")


@router.put("/products/{product_id}", dependencies=[Depends(verify_dashboard_session)])
async def update_admin_product(product_id: int, request: Request):
    """
    Actualiza los datos y variantes de un producto existente y
    refresca inmediatamente su vector semántico en bot_rag_db.
    """
    try:
        payload = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Payload JSON inválido")

    try:
        updated = await ProductAdminService.update_product(product_id, payload)
        return {
            "status": "updated",
            "message": f"Producto #{product_id} actualizado y vectorizado en RAG.",
            "product": updated,
        }
    except ValueError as ve:
        raise HTTPException(status_code=422, detail=str(ve))
    except Exception as exc:
        logger.error(f"Error actualizando producto #{product_id}: {exc}")
        raise HTTPException(status_code=500, detail=f"Fallo al actualizar producto: {exc}")


@router.delete("/products/{product_id}", dependencies=[Depends(verify_dashboard_session)])
async def delete_admin_product(product_id: int):
    """
    Elimina un producto (con borrado en cascada de variantes) y
    remueve su embedding del vector database.
    """
    try:
        success = await ProductAdminService.delete_product(product_id)
        if not success:
            raise HTTPException(status_code=404, detail="No se pudo eliminar el producto")
        return {
            "status": "deleted",
            "message": f"Producto #{product_id} eliminado de ecommerce_db y del RAG.",
            "product_id": product_id,
        }
    except Exception as exc:
        logger.error(f"Error eliminando producto #{product_id}: {exc}")
        raise HTTPException(status_code=500, detail=f"Fallo al eliminar: {exc}")


@router.post("/products/{product_id}/sync-rag", dependencies=[Depends(verify_dashboard_session)])
async def trigger_product_rag_sync(product_id: int):
    """
    Permite forzar manualmente la re-sincronización semántica de un producto en el RAG.
    """
    try:
        result = await ProductAdminService.sync_product_to_rag(product_id)
        return {"status": "ok", "sync_result": result}
    except Exception as exc:
        logger.error(f"Error en re-sincronización RAG de #{product_id}: {exc}")
        raise HTTPException(status_code=500, detail=f"Error en RAG sync: {exc}")


# =====================================================================
# FASE 2: GESTIÓN DE ÓRDENES, VENTAS Y COMPROBANTES QR BNB
# =====================================================================

@router.get("/orders", dependencies=[Depends(verify_dashboard_session)])
async def list_admin_orders(
    status: str | None = None,
    search: str | None = None,
    limit: int = 100,
    offset: int = 0,
):
    """
    Retorna el listado completo de órdenes y ventas con métricas consolidadas,
    datos enriquecidos de clientes de WhatsApp y comprobantes bancarios BNB.
    """
    try:
        data = await OrderAdminService.get_all_orders(
            status=status,
            search=search,
            limit=limit,
            offset=offset,
        )
        return {"status": "ok", **data}
    except Exception as exc:
        logger.error(f"Error listando órdenes para admin: {exc}")
        raise HTTPException(status_code=500, detail=f"Error obteniendo órdenes: {exc}")


@router.get("/orders/{order_id}", dependencies=[Depends(verify_dashboard_session)])
async def get_admin_order_detail(order_id: str):
    """
    Retorna el detalle completo de una orden individual por ID o UUID,
    desglosando items, precios, teléfono de WhatsApp y datos del QR BNB.
    """
    try:
        order = await OrderAdminService.get_order_by_id(order_id)
        if not order:
            raise HTTPException(status_code=404, detail=f"Orden '{order_id}' no encontrada")
        return {"status": "ok", "order": order}
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"Error obteniendo orden #{order_id}: {exc}")
        raise HTTPException(status_code=500, detail=f"Fallo al consultar orden: {exc}")


@router.patch("/orders/{order_id}/status", dependencies=[Depends(verify_dashboard_session)])
async def update_admin_order_status(order_id: int, request: Request):
    """
    Actualiza el estado operativo de una orden ('paid', 'pending', 'cancelled')
    y sincroniza automáticamente la transacción bancaria en bnb_qr_payments.
    """
    try:
        body = await request.json()
        new_status = str(body.get("status", "")).strip()
    except Exception:
        raise HTTPException(status_code=400, detail="Payload JSON inválido")

    if not new_status:
        raise HTTPException(status_code=422, detail="El campo 'status' es obligatorio")

    try:
        updated = await OrderAdminService.update_order_status(order_id, new_status)
        return {
            "status": "updated",
            "message": f"Orden #{order_id} actualizada a '{new_status}' exitosamente.",
            "order": updated,
        }
    except ValueError as ve:
        raise HTTPException(status_code=422, detail=str(ve))
    except Exception as exc:
        logger.error(f"Error actualizando estado de orden #{order_id}: {exc}")
        raise HTTPException(status_code=500, detail=f"Fallo al actualizar orden: {exc}")


@router.get("/orders/{order_id}/qr", dependencies=[Depends(verify_dashboard_session)])
async def get_admin_order_qr(order_id: str, request: Request):
    """
    Retorna los datos del código QR BNB oficial para visualización, descarga o proyección en tótem.
    """
    order = await OrderAdminService.get_order_by_id(order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"Orden '{order_id}' no encontrada")

    uuid_str = order["uuid"]
    amount = order["total"]
    qr_url = f"/iot/qr-image/{uuid_str}?amount={amount:.2f}"

    return {
        "status": "ok",
        "order_id": order["id"],
        "uuid": uuid_str,
        "amount": amount,
        "order_status": order["status"],
        "qr_image_url": qr_url,
        "bnb_payment": order.get("bnb_payment"),
    }

