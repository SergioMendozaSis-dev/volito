import base64
import datetime
import io
import json
import logging
import math
import os
import re
import time
import uuid
from typing import Any

import httpx
import qrcode

from core import db
from core.config import settings

logger = logging.getLogger(__name__)


class BnbPayloadBuilder:
    """
    Constructor de payloads JSON crudos compatible con las especificaciones del API Market BNB
    (homologado con QrBnb\\Infrastructure\\Bnb\\BnbPayloadBuilder).
    """

    @staticmethod
    def build_legal_gloss(order_id: str) -> str:
        """
        Regla de cumplimiento normativo QrBNB:
        La glosa bancaria NUNCA debe contener nombres de productos comerciales.
        Siempre utiliza el formato certificado: 'Donacion Prueba QrBNB - Ref {shortOrderId}'.
        """
        clean_ref = re.sub(r"[\r\n\t]+", "", str(order_id or "").strip())
        short_id = clean_ref[:8] if clean_ref else "IOT00001"
        return f"Donacion Prueba QrBNB - Ref {short_id}"

    @staticmethod
    def build_auth_payload(account_id: str, authorization_id: str) -> str:
        acc = account_id.replace("\\", "\\\\").replace('"', '\\"')
        auth = authorization_id.replace("\\", "\\\\").replace('"', '\\"')
        return f'{{"accountId":"{acc}","authorizationId":"{auth}"}}'

    @classmethod
    def build_generate_qr_payload(
        cls,
        amount: float | int,
        order_id: str,
        expiration_date: str,
        tracking_id: str,
        currency: str = "BOB",
        destination_account_id: str = "1",
    ) -> tuple[str, str]:
        """
        Construye el JSON crudo para /main/getQRWithImageAsync garantizando la glosa legal.
        Retorna (payload_json_str, legal_gloss).
        """
        legal_gloss = cls.build_legal_gloss(order_id)
        num_amount = max(1.0, float(amount))
        if math.floor(num_amount) == num_amount:
            formatted_amount = str(int(num_amount))
        else:
            formatted_amount = f"{num_amount:.2f}"

        curr = currency.replace("\\", "\\\\").replace('"', '\\"')
        gloss_escaped = legal_gloss.replace("\\", "\\\\").replace('"', '\\"')
        exp_escaped = expiration_date.replace("\\", "\\\\").replace('"', '\\"')
        track_escaped = tracking_id.replace("\\", "\\\\").replace('"', '\\"')
        dest_escaped = str(destination_account_id).replace("\\", "\\\\").replace('"', '\\"')

        raw_json = (
            "{"
            f'"currency":"{curr}",'
            f'"gloss":"{gloss_escaped}",'
            f'"amount":{formatted_amount},'
            '"singleUse":true,'
            f'"expirationDate":"{exp_escaped}",'
            f'"additionalData":"{track_escaped}",'
            f'"destinationAccountId":"{dest_escaped}"'
            "}"
        )
        return raw_json, legal_gloss

    @staticmethod
    def build_status_payload(qr_id: str) -> str:
        escaped = str(qr_id).replace("\\", "\\\\").replace('"', '\\"')
        return f'{{"qrId":"{escaped}"}}'


class BnbQrService:
    """
    Servicio Python certificado del módulo QrBNB para FastAPI IoT Gateway.
    - Autenticación JWT Bearer con caché en memoria.
    - Generación de QR oficial con imagen Base64 vía /main/getQRWithImageAsync.
    - Cumplimiento estricto de glosa legal ('Donacion Prueba QrBNB - Ref {shortOrderId}').
    - Persistencia y conciliación en ecommerce_db.bnb_qr_payments.
    """

    _token_cache: dict[str, tuple[str, float]] = {}
    _schema_ensured: bool = False

    @classmethod
    def _resolve_ca_bundle(cls) -> str | bool:
        """
        Resuelve el archivo storage/ca-bundle.crt copiado desde el Golden Master QrBNB.
        """
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        candidates = [
            os.path.join(project_root, "storage", "ca-bundle.crt"),
            os.path.join(project_root, "storage", "app", "cacert.pem"),
            r"C:\laragon\etc\ssl\cacert.pem",
        ]
        for path in candidates:
            if path and os.path.isfile(path) and os.path.getsize(path) > 0:
                return path
        return True

    @staticmethod
    def _default_headers(bearer_token: str | None = None) -> dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "cache-control": "no-cache",
            "User-Agent": "PostmanRuntime/7.32.0",
        }
        if bearer_token:
            headers["Authorization"] = f"Bearer {bearer_token}"
        return headers

    @classmethod
    def _get_endpoints(cls) -> tuple[str, str]:
        env = (settings.BNB_ENVIRONMENT or "production").strip().lower()
        if env == "production":
            return (
                settings.BNB_PROD_AUTH_URL.rstrip("/"),
                settings.BNB_PROD_QR_URL.rstrip("/"),
            )
        return (
            settings.BNB_SANDBOX_AUTH_URL.rstrip("/"),
            settings.BNB_SANDBOX_QR_URL.rstrip("/"),
        )

    @staticmethod
    def extract_qr_payload(qr_image_base64: str | None) -> str | None:
        """
        Decodifica el payload textual / criptográfico de un código QR en base64 usando OpenCV.
        """
        if not qr_image_base64:
            return None
        try:
            import cv2
            import numpy as np
            clean_b64 = qr_image_base64.split(",")[-1].strip()
            img_bytes = base64.b64decode(clean_b64)
            nparr = np.frombuffer(img_bytes, np.uint8)
            img_cv = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if img_cv is not None:
                detector = cv2.QRCodeDetector()
                val, _, _ = detector.detectAndDecode(img_cv)
                if val and len(val.strip()) > 0:
                    return val.strip()
        except Exception:
            pass
        return None

    @staticmethod
    def build_emvco_simple_qr(
        amount: float | int,
        order_id: str,
        merchant_name: str = "DARKOSYNC SHOP",
        merchant_city: str = "LA PAZ",
    ) -> str:
        """
        Genera un payload QR Simple estándar EMVCo para Bolivia con Tag 63 (CRC16-CCITT)
        homologado con la normativa de ASOBAN y ASFI.
        """
        num_amount = max(1.0, float(amount or 1.0))
        amount_str = f"{num_amount:.2f}"
        clean_order = re.sub(r"[^A-Za-z0-9_-]", "", str(order_id or "ORD001"))[:16] or "ORD001"
        clean_name = re.sub(r"[^A-Za-z0-9 ]", "", merchant_name)[:25] or "DARKOSYNC"
        clean_city = re.sub(r"[^A-Za-z0-9 ]", "", merchant_city)[:15] or "LA PAZ"

        tag26_sub00 = "0013bo.com.bnb.qr"
        tag26_sub01 = f"01{len(clean_order):02d}{clean_order}"
        tag26_val = tag26_sub00 + tag26_sub01
        tag26 = f"26{len(tag26_val):02d}{tag26_val}"

        raw = (
            "000201"
            "010212"
            f"{tag26}"
            "52040000"
            "5303068"
            f"54{len(amount_str):02d}{amount_str}"
            "5802BO"
            f"59{len(clean_name):02d}{clean_name}"
            f"60{len(clean_city):02d}{clean_city}"
            "6304"
        )

        crc = 0xFFFF
        for ch in raw.encode("ascii"):
            crc ^= (ch << 8)
            for _ in range(8):
                if crc & 0x8000:
                    crc = ((crc << 1) ^ 0x1021) & 0xFFFF
                else:
                    crc = (crc << 1) & 0xFFFF
        return f"{raw}{crc:04X}"

    @staticmethod
    def _generate_fallback_png_base64(qr_payload: str) -> str:
        """
        Genera un PNG válido en Base64 para modo simulador o contingencia sin red.
        """
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=6,
            border=2,
        )
        qr.add_data(qr_payload)
        qr.make(fit=True)
        pil_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
        buf = io.BytesIO()
        pil_img.save(buf, format="PNG")
        return base64.b64encode(buf.getvalue()).decode("ascii")

    @classmethod
    async def authenticate(cls, force_refresh: bool = False) -> str | None:
        """
        Obtiene y cachea el JWT Bearer Token del API Market del BNB.
        """
        env = (settings.BNB_ENVIRONMENT or "production").strip().lower()
        cache_key = f"qrbnb_bearer_token_{env}"
        now_ts = time.time()

        if not force_refresh and cache_key in cls._token_cache:
            cached_token, exp_ts = cls._token_cache[cache_key]
            if now_ts < exp_ts and cached_token:
                return cached_token

        if settings.BNB_MOCK_MODE:
            mock_token = f"mock_bearer_jwt_{uuid.uuid4().hex[:12]}"
            cls._token_cache[cache_key] = (mock_token, now_ts + settings.BNB_TOKEN_CACHE_TTL)
            return mock_token

        auth_base, _ = cls._get_endpoints()
        url = f"{auth_base}/auth/token"
        payload = BnbPayloadBuilder.build_auth_payload(
            settings.BNB_ACCOUNT_ID.strip(),
            settings.BNB_AUTH_ID.strip(),
        )
        verify_ssl = cls._resolve_ca_bundle()

        try:
            async with httpx.AsyncClient(verify=verify_ssl, timeout=10.0) as client:
                response = await client.post(
                    url,
                    content=payload.encode("utf-8"),
                    headers=cls._default_headers(),
                )
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success"):
                        raw_token = str(data.get("message") or "")
                        token = raw_token.strip(" \t\n\r\"'")
                        if token:
                            cls._token_cache[cache_key] = (
                                token,
                                now_ts + int(settings.BNB_TOKEN_CACHE_TTL or 3000),
                            )
                            logger.info("QrBnb FastAPI: Token de autenticación BNB obtenido exitosamente.")
                            return token
                logger.warning(
                    f"QrBnb FastAPI: Falló autenticación BNB (HTTP {response.status_code}): {response.text}"
                )
        except Exception as exc:
            logger.warning(f"QrBnb FastAPI: Excepción durante autenticación BNB: {exc}")

        return None

    @classmethod
    async def ensure_table_schema(cls, conn) -> None:
        """
        Garantiza que la tabla ecommerce_db.bnb_qr_payments exista con todas las columnas
        requeridas tanto por Laravel QrBnb como por FastAPI IoT Gateway.
        """
        if cls._schema_ensured:
            return

        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS bnb_qr_payments (
                id BIGSERIAL PRIMARY KEY,
                code VARCHAR(100) UNIQUE,
                qr_id VARCHAR(100),
                external_qr_id VARCHAR(100),
                reference_id VARCHAR(100),
                amount NUMERIC(12, 2) NOT NULL DEFAULT 1.00,
                currency VARCHAR(10) NOT NULL DEFAULT 'BOB',
                gloss VARCHAR(100) NOT NULL,
                url TEXT,
                qr_image_base64 TEXT,
                status VARCHAR(30) NOT NULL DEFAULT 'PENDING',
                voucher_id VARCHAR(100),
                origin_name VARCHAR(255),
                source_bank_id VARCHAR(50),
                metadata JSONB,
                bnb_blob TEXT,
                expiration_date TIMESTAMP,
                payment_date TIMESTAMP,
                paid_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        await conn.execute("ALTER TABLE bnb_qr_payments ADD COLUMN IF NOT EXISTS qr_id VARCHAR(100)")
        await conn.execute("ALTER TABLE bnb_qr_payments ADD COLUMN IF NOT EXISTS qr_image_base64 TEXT")
        await conn.execute("ALTER TABLE bnb_qr_payments ADD COLUMN IF NOT EXISTS paid_at TIMESTAMP")
        await conn.execute("ALTER TABLE bnb_qr_payments ALTER COLUMN status TYPE VARCHAR(30)")
        # Destructive constraint dropping removed for safety and data integrity
        try:
            await conn.execute(
                """
                INSERT INTO migrations (migration, batch)
                SELECT '2026_09_10_000001_create_bnb_qr_payments_table', COALESCE(MAX(batch), 0) + 1
                FROM migrations
                WHERE NOT EXISTS (
                    SELECT 1 FROM migrations WHERE migration = '2026_09_10_000001_create_bnb_qr_payments_table'
                )
                """
            )
        except Exception:
            pass
        cls._schema_ensured = True

    @classmethod
    async def generate_and_persist_qr(
        cls,
        order_id: str,
        amount: float | int,
        metadata: dict[str, Any] | None = None,
        force_new: bool = False,
    ) -> dict[str, Any]:
        """
        Genera un código QR en el BNB (o recupera el existente para order_id),
        aplicando estrictamente la glosa legal 'Donacion Prueba QrBNB - Ref {shortOrderId}'
        y almacenando el detalle comercial únicamente en metadata.
        """
        clean_order_id = str(order_id or "ORD-SIM-001").strip()
        num_amount = max(1.0, float(amount or 1.0))
        legal_gloss = BnbPayloadBuilder.build_legal_gloss(clean_order_id)

        if not force_new and db.ecommerce_pool is not None:
            try:
                async with db.ecommerce_pool.acquire() as conn:
                    await cls.ensure_table_schema(conn)
                    existing = await conn.fetchrow(
                        """
                        SELECT id, code, qr_id, reference_id, amount, currency, gloss,
                               COALESCE(qr_image_base64, url) AS qr_image_base64,
                               status, metadata, paid_at
                        FROM bnb_qr_payments
                        WHERE (reference_id = $1 OR qr_id = $1 OR code = $1)
                          AND status = 'PENDING'
                        ORDER BY id DESC
                        LIMIT 1
                        """,
                        clean_order_id,
                    )
                    if existing and existing["qr_image_base64"]:
                        return {
                            "qr_id": str(existing["qr_id"] or existing["code"]),
                            "reference_id": str(existing["reference_id"] or clean_order_id),
                            "amount": float(existing["amount"]),
                            "currency": str(existing["currency"] or "BOB"),
                            "gloss": str(existing["gloss"]),
                            "qr_image_base64": str(existing["qr_image_base64"]),
                            "status": str(existing["status"]),
                            "metadata": (
                                json.loads(existing["metadata"])
                                if isinstance(existing["metadata"], str)
                                else (existing["metadata"] or {})
                            ),
                        }
            except Exception as exc:
                logger.warning(f"QrBnb FastAPI: Error consultando QR previo para {clean_order_id}: {exc}")

        exp_days = max(1, int(settings.BNB_QR_EXPIRATION_DAYS or 1))
        exp_date_dt = datetime.datetime.now() + datetime.timedelta(days=exp_days)
        exp_date_str = exp_date_dt.strftime("%Y-%m-%d")
        tracking_id = f"ord_{uuid.uuid4().hex[:8]}_{clean_order_id[:24]}"

        raw_payload, legal_gloss = BnbPayloadBuilder.build_generate_qr_payload(
            amount=num_amount,
            order_id=clean_order_id,
            expiration_date=exp_date_str,
            tracking_id=tracking_id,
            currency=settings.BNB_CURRENCY or "BOB",
            destination_account_id=str(settings.BNB_DESTINATION_ACCOUNT or "1"),
        )

        qr_id: str | None = None
        qr_image_base64: str | None = None
        raw_bank_response: dict[str, Any] = {}
        is_mock = bool(settings.BNB_MOCK_MODE)

        if not is_mock:
            token = await cls.authenticate()
            if token:
                _, qr_base = cls._get_endpoints()
                url = f"{qr_base}/main/getQRWithImageAsync"
                verify_ssl = cls._resolve_ca_bundle()
                try:
                    async with httpx.AsyncClient(verify=verify_ssl, timeout=10.0) as client:
                        response = await client.post(
                            url,
                            content=raw_payload.encode("utf-8"),
                            headers=cls._default_headers(token),
                        )
                        if response.status_code == 401:
                            fresh_token = await cls.authenticate(force_refresh=True)
                            if fresh_token:
                                response = await client.post(
                                    url,
                                    content=raw_payload.encode("utf-8"),
                                    headers=cls._default_headers(fresh_token),
                                )
                        if response.status_code == 200:
                            data = response.json()
                            raw_bank_response = data if isinstance(data, dict) else {}
                            candidate_id = str(
                                raw_bank_response.get("id")
                                or raw_bank_response.get("qrId")
                                or ""
                            ).strip()
                            candidate_img = str(
                                raw_bank_response.get("qr")
                                or raw_bank_response.get("qr_image")
                                or ""
                            ).strip()
                            if candidate_id and candidate_img:
                                qr_id = candidate_id
                                qr_image_base64 = candidate_img
                                logger.info(
                                    f"QrBnb FastAPI: QR BNB real generado (qrId={qr_id}, ref={clean_order_id})."
                                )
                            else:
                                logger.warning(
                                    f"QrBnb FastAPI: Respuesta BNB sin qrId/imagen: {raw_bank_response}"
                                )
                        else:
                            logger.warning(
                                f"QrBnb FastAPI: Error HTTP {response.status_code} en getQRWithImageAsync: {response.text}"
                            )
                except Exception as exc:
                    logger.warning(f"QrBnb FastAPI: Excepción llamando getQRWithImageAsync: {exc}")

        mock_error: str | None = None
        if not qr_id or not qr_image_base64:
            is_mock = True
            mock_error = "Bank payment gateway unavailable"
            logger.warning(
                f"QrBnb FastAPI: Gateway BNB falló o no disponible para orden '{clean_order_id}'. "
                f"Generando QR mock de desarrollo. Error: {mock_error}"
            )
            qr_id = f"bnb_{uuid.uuid4().hex[:12]}"
            emv_payload = cls.build_emvco_simple_qr(amount=num_amount, order_id=clean_order_id)
            qr_image_base64 = cls._generate_fallback_png_base64(emv_payload)
            raw_bank_response = {
                "success": False,
                "qrId": qr_id,
                "expirationDate": exp_date_str,
                "gloss": legal_gloss,
                "mock": True,
                "error": mock_error,
            }

        safe_metadata = dict(metadata or {})
        safe_metadata.setdefault("order_id", clean_order_id)
        safe_metadata.setdefault("channel", "iot_totem")

        if db.ecommerce_pool is not None:
            try:
                async with db.ecommerce_pool.acquire() as conn:
                    await cls.ensure_table_schema(conn)
                    await conn.execute(
                        """
                        INSERT INTO bnb_qr_payments (
                            code, qr_id, external_qr_id, reference_id,
                            amount, currency, gloss, url, qr_image_base64,
                            status, metadata, bnb_blob, expiration_date,
                            created_at, updated_at
                        )
                        VALUES (
                            $1, $1, $1, $2,
                            $3, $4, $5, $6, $6,
                            'PENDING', $7::jsonb, $8, $9,
                            CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
                        )
                        ON CONFLICT (code) DO UPDATE
                        SET qr_id = EXCLUDED.qr_id,
                            reference_id = EXCLUDED.reference_id,
                            amount = EXCLUDED.amount,
                            gloss = EXCLUDED.gloss,
                            url = EXCLUDED.url,
                            qr_image_base64 = EXCLUDED.qr_image_base64,
                            metadata = EXCLUDED.metadata,
                            updated_at = CURRENT_TIMESTAMP
                        """,
                        qr_id,
                        clean_order_id,
                        num_amount,
                        settings.BNB_CURRENCY or "BOB",
                        legal_gloss,
                        qr_image_base64,
                        json.dumps(safe_metadata, ensure_ascii=False),
                        json.dumps(raw_bank_response, ensure_ascii=False),
                        exp_date_dt,
                    )
            except Exception as exc:
                logger.warning(f"QrBnb FastAPI: No se pudo persistir bnb_qr_payments para {clean_order_id}: {exc}")

        result = {
            "qr_id": qr_id,
            "reference_id": clean_order_id,
            "amount": num_amount,
            "currency": settings.BNB_CURRENCY or "BOB",
            "gloss": legal_gloss,
            "qr_image_base64": qr_image_base64,
            "status": "PENDING",
            "metadata": safe_metadata,
            "mock": is_mock,
        }
        if is_mock:
            result["error"] = mock_error or "Bank payment gateway unavailable"

        return result

    @classmethod
    async def get_qr_image_base64_for_order(
        cls,
        order_uuid: str,
        amount: float | int = 120.0,
    ) -> str | None:
        """
        Obtiene qr_image_base64 desde ecommerce_db.bnb_qr_payments para la orden indicada,
        o lo genera y persiste si aún no existe.
        """
        record = await cls.generate_and_persist_qr(
            order_id=order_uuid,
            amount=amount,
            metadata={"order_id": str(order_uuid), "source": "iot_qr_image_endpoint"},
            force_new=False,
        )
        return record.get("qr_image_base64")

    @classmethod
    async def mark_payment_confirmed(
        cls,
        order_or_qr_id: str,
        voucher_id: str | None = None,
    ) -> bool:
        """
        Actualiza el registro en ecommerce_db.bnb_qr_payments a status = 'PAID' y paid_at = CURRENT_TIMESTAMP.
        """
        if db.ecommerce_pool is None or not order_or_qr_id:
            return False

        clean_id = str(order_or_qr_id).strip()
        effective_voucher = voucher_id or f"V-IOT-{int(time.time())}"

        try:
            async with db.ecommerce_pool.acquire() as conn:
                await cls.ensure_table_schema(conn)
                rows = await conn.fetch(
                    """
                    UPDATE bnb_qr_payments
                    SET status = 'PAID',
                        paid_at = CURRENT_TIMESTAMP,
                        payment_date = CURRENT_TIMESTAMP,
                        voucher_id = COALESCE(voucher_id, $2),
                        updated_at = CURRENT_TIMESTAMP
                    WHERE reference_id = $1
                       OR qr_id = $1
                       OR code = $1
                       OR external_qr_id = $1
                    RETURNING id
                    """,
                    clean_id,
                    effective_voucher,
                )
                return len(rows) > 0
        except Exception as exc:
            logger.warning(f"QrBnb FastAPI: No se pudo actualizar bnb_qr_payments a PAID para {clean_id}: {exc}")
            return False
