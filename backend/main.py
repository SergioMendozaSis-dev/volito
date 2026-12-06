import json
import logging
import secrets as secrets_mod
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import PlainTextResponse, RedirectResponse

from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from core import db
from core.config import settings
from core.rate_limit import limiter
from routers.iot_router import router as iot_router
from routers.admin_router import router as admin_router
from services.ai_engine import EmbeddingsEngine

# Configuración básica de Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

async def verify_internal_token(x_internal_secret: str = Header(...)):
    """Validates X-Internal-Secret header for internal endpoints."""
    expected = settings.IOT_DEVICE_TOKEN  # reuse the device token for now
    if not expected or not secrets_mod.compare_digest(x_internal_secret, expected):
        raise HTTPException(status_code=403, detail="Invalid internal secret")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ON_STARTUP
    await db.connect_dbs()
    EmbeddingsEngine.load_model()
    yield
    # ON_SHUTDOWN
    await db.disconnect_dbs()

app = FastAPI(
    title="DarkoSync Brain", 
    description="Microservicio de Ventas Asíncrono con RAG Triple Candado",
    lifespan=lifespan,
    # Sin documentación interactiva: el servidor es público y no debe publicar el mapa de la API.
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

# Registramos Middleware de Rate Limiting y manejador de Errores
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault("Permissions-Policy", "microphone=(self), camera=(), geolocation=()")
    response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
    response.headers.setdefault("Cross-Origin-Resource-Policy", "same-origin")
    response.headers.setdefault("X-Permitted-Cross-Domain-Policies", "none")
    if request.url.path.startswith(("/iot/", "/api/admin/")):
        response.headers.setdefault("Cache-Control", "private, no-store")
    forwarded_proto = (request.headers.get("x-forwarded-proto") or "").split(",", 1)[0].strip().lower()
    if request.url.scheme == "https" or forwarded_proto == "https":
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    return response

# Registro de Routers
app.include_router(iot_router)
app.include_router(admin_router)

# Servir archivos estáticos locales (imágenes de productos)
import os
from fastapi.staticfiles import StaticFiles

_static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(_static_dir):
    app.mount("/static", StaticFiles(directory=_static_dir), name="static")

@app.get("/", include_in_schema=False)
async def root():
    """Redirige la raíz directamente al Dashboard IoT."""
    return RedirectResponse(url="/iot/dashboard", status_code=303)


@app.get("/health")
async def check_health():
    """
    Endpoint de salud nativo para Traefik y Docker Healthcheck (Liveness Probe).
    Responde 200 OK inmediatamente sin ejecutar transacciones ni saturar conexiones.
    """
    return {"status": "ok", "service": "darkosync-iot"}


@app.get("/health/ready")
async def check_readiness():
    """
    Readiness Probe profunda para diagnóstico manual de conectividad con Redis y PostgreSQL.
    """
    health_status = {"status": "healthy"}
    services = {}

    try:
        # Verificar Redis
        if db.redis_client:
            await db.redis_client.ping()
            services['redis'] = "ok"
        else:
            services['redis'] = "not_loaded"

        # Verificar ecommerce_db
        if db.ecommerce_pool:
            async with db.ecommerce_pool.acquire() as conn:
                await conn.fetchval('SELECT 1')
            services['ecommerce_db'] = "ok"
        else:
            services['ecommerce_db'] = "not_loaded"

        # Verificar bot_rag_db
        if db.rag_pool:
            async with db.rag_pool.acquire() as conn:
                await conn.fetchval('SELECT 1')
            services['bot_rag_db'] = "ok"
        else:
            services['bot_rag_db'] = "not_loaded"

    except Exception as e:
        health_status["status"] = "degraded"
        logger.error(f"Readiness probe failed: {e}")

    health_status["services"] = services
    return health_status


@app.get("/webhook/whatsapp")
async def verify_whatsapp_webhook(request: Request):
    """
    Endpoint para verificación de Meta Developers
    """
    params = request.query_params
    mode = params.get('hub.mode')
    token = params.get('hub.verify_token')
    challenge = params.get('hub.challenge')

    if mode == 'subscribe' and token == settings.WHATSAPP_VERIFY_TOKEN:
        logger.info("Webhook Verified by Meta Successfully!")
        return PlainTextResponse(content=challenge, status_code=200)
    
    raise HTTPException(status_code=403, detail="Error, wrong validation token")


@app.post("/webhook/whatsapp")
@limiter.limit("100/minute")
async def receive_whatsapp_message(request: Request):
    """
    El canal Asíncrono de Ingesta. Parseará el JSON entrante y empujará a una Cola Redis (Trabajo no Bloqueante).
    """
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON Payload")

    entries = body.get('entry', [])
    for entry in entries:
        changes = entry.get('changes', [])
        for change in changes:
            value = change.get('value', {})
            
            # Defensa 1: Ignorar actualizaciones de estatus (tickets azules o entregados)
            if 'statuses' in value:
                continue

            messages = value.get('messages', [])
            
            for msg in messages:
                # Defensa 2: Por ahora solo procesamos mensajes de texto.
                if msg.get('type') != 'text':
                    continue

                msg_data = {
                    'id': msg.get('id'),
                    'from': msg.get('from'),
                    'timestamp': msg.get('timestamp'),
                    'type': msg.get('type'),
                    'text': msg.get('text', {}).get('body', ''),
                    'wamid': msg.get('id')
                }

                # RPUSH es FIFO (Primero en Entrar, Primero en Salir). 
                # Meta los envía en orden, debemos desencolarlos en orden.
                if db.redis_client:
                    await db.redis_client.rpush("whatsapp_queue", json.dumps(msg_data))
                    logger.info(f"Mensaje encolado en Redis desde {msg_data['from']}")

    # Importante retornar "received" rápidamente o Meta nos castigará bajando el límite de la API
    return {"status": "received"}


@app.post("/chat/test", dependencies=[Depends(verify_internal_token)])
async def test_rag_deepseek(request: Request):
    """
    Endpoint de depuración: Llama directamente al procesador asíncrono evadiendo la Cola Redis.
    Requiere el header X-Internal-Secret: gasta cuota de los LLM y puede crear pedidos pendientes.
    """
    body = await request.json()
    from services.chat_processor import ChatProcessor
    
    # Creamos estructura mínima simulada de WA
    msg_data = {
        'from': body.get('phone', 'test_dev'),
        'text': body.get('message', 'Hola')
    }
    
    # Ejecutamos el procesador en modo test_mode=True para que no guarde basura en DB/Redis
    response = await ChatProcessor.process_message_async(msg_data, test_mode=True)
    return response


# ==========================================
# MÓDULO 4: ENDPOINTS INTERNOS DE SINCRONIZACIÓN B2B
# ==========================================

@app.post("/internal/sync-products", dependencies=[Depends(verify_internal_token)])
async def internal_sync_products(request: Request):
    """
    Recibe un POST silencioso desde Laravel Observer (Cuando el Admin edita producto).
    Actualiza el Vector RAG inmediatamente en bot_rag_db.
    """
    payload = await request.json()
    product_id = payload.get("id")
    text_to_vectorize = payload.get("vector_text")
    nombre = payload.get("nombre", "Sin Nombre")
    categoria = payload.get("categoria", "General")
    
    if not text_to_vectorize or not product_id:
        raise HTTPException(status_code=400, detail="Faltan datos para vectorizar")
        
    try:
        vector = await EmbeddingsEngine.generate_embedding_async(text_to_vectorize)
        vector_str = "[" + ",".join(map(str, vector)) + "]"
        
        query = """
            INSERT INTO product_embeddings (product_id, nombre, categoria, embedding)
            VALUES ($1, $2, $3, $4::vector)
            ON CONFLICT (product_id) DO UPDATE 
            SET embedding = EXCLUDED.embedding, nombre = EXCLUDED.nombre, 
                categoria = EXCLUDED.categoria, updated_at = CURRENT_TIMESTAMP
        """
        async with db.rag_pool.acquire() as conn:
            await conn.execute(query, product_id, nombre, categoria, vector_str)
            
            # Borrar de la cola de reintentos si existía
            await conn.execute("DELETE FROM product_sync_queue WHERE product_id = $1", product_id)
            
        logger.info(f"RAG Sincronizado para producto_id {product_id}")
        return {"status": "synced", "product_id": product_id}
    except Exception as e:
        logger.error(f"Error vectorizando producto {product_id}, encolando para reintento: {e}")
        query_queue = """
            INSERT INTO product_sync_queue (product_id, nombre, categoria, vector_text, error_log)
            VALUES ($1, $2, $3, $4, $5)
            ON CONFLICT (product_id) DO UPDATE
            SET error_log = EXCLUDED.error_log, next_retry_at = CURRENT_TIMESTAMP + interval '10 seconds'
        """
        async with db.rag_pool.acquire() as conn:
            await conn.execute(query_queue, product_id, nombre, categoria, text_to_vectorize, str(e))
        return {"status": "queued_for_retry", "product_id": product_id}


@app.delete("/internal/sync-products/{product_id}", dependencies=[Depends(verify_internal_token)])
async def internal_delete_product(product_id: int):
    """
    Elimina el vector RAG de un producto cuando es borrado en Laravel.
    """
    try:
        async with db.rag_pool.acquire() as conn:
            await conn.execute("DELETE FROM product_embeddings WHERE product_id = $1", product_id)
            await conn.execute("DELETE FROM product_sync_queue WHERE product_id = $1", product_id)
        logger.info(f"Vector RAG eliminado para producto_id {product_id}")
        return {"status": "deleted", "product_id": product_id}
    except Exception as e:
        logger.error(f"Error eliminando vector RAG para producto {product_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/internal/create-order", dependencies=[Depends(verify_internal_token)])
async def internal_sync_order(request: Request):
    """
    Endpoint para separar la analítica: Registra una orden creada.
    """
    payload = await request.json()
    uuid = payload.get("uuid")
    phone = payload.get("phone")
    total = payload.get("total")
    
    if not uuid:
        raise HTTPException(status_code=400, detail="Falta UUID")
        
    query = """
        INSERT INTO orders_sync (order_uuid, phone, total)
        VALUES ($1, $2, $3)
        ON CONFLICT (order_uuid) DO NOTHING
    """
    async with db.rag_pool.acquire() as conn:
        await conn.execute(query, uuid, phone, total)
        
    logger.info(f"Orden B2B Sincronizada en bot_rag_db: {uuid}")
    return {"status": "order_synced"}


@app.post("/internal/iot-payment-confirmed", dependencies=[Depends(verify_internal_token)])
async def internal_iot_payment_confirmed(request: Request):
    """
    Callback interno B2B desde Laravel (BnbWebhookController) cuando un código QR es pagado.
    Actualiza el estado de la orden en ecommerce_db.orders, emite PAYMENT_CONFIRMED por WebSocket
    al ESP32-S3 y reproduce confirmación por voz neuronal 16kHz.
    """
    from services.voice_service import VoiceService

    try:
        payload = await request.json()
    except Exception:
        payload = {}

    order_id = payload.get("order_id") or payload.get("qrId") or payload.get("uuid")
    amount = payload.get("amount") or payload.get("total")
    speak = payload.get("speak", True)

    result = await VoiceService.confirm_iot_order_payment(
        order_id=str(order_id) if order_id else None,
        amount=amount,
        speak_confirmation=bool(speak),
    )
    return result


