import asyncio
import hashlib
import hmac
import httpx
import json
import logging
import math
import re
import secrets as secrets_mod
import time
import uuid as uuid_lib
from urllib.parse import urlsplit
from fastapi import APIRouter, Depends, HTTPException, Query, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

from core import db
from core.config import settings
from core.rate_limit import limiter
from services.bnb_qr_service import BnbQrService
from services.dashboard_html import get_darkosync_dashboard_html, get_darkosync_login_html
from services.dashboard_service import DashboardService
from services.image_optimizer import ImageOptimizer
from services.iot_manager import iot_manager
from repositories.iot_data_repository import IoTDataRepository
from services.privacy_policy import get_privacy_policy_html
from services.voice_service import VoiceService
from services.vision_stream import vision_frame_store

logger = logging.getLogger(__name__)

router = APIRouter(tags=["IoT Gateway"])

SESSION_COOKIE_NAME = "darkosync_session"
SESSION_MAX_AGE_SECONDS = 60 * 60 * 12  # 12 horas
CSRF_COOKIE_NAME = "XSRF-TOKEN"


def _constant_time_equal(value: str, expected: str) -> bool:
    return secrets_mod.compare_digest(value.encode("utf-8"), expected.encode("utf-8"))


class PeopleCountPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    direction: Literal["IN", "OUT"]
    id: int | None = Field(default=None, ge=0, le=2_147_483_647)
    device_id: str = Field(
        default=settings.IOT_DEVICE_ID,
        min_length=1,
        max_length=80,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}$",
    )


class VisionPreviewPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    enabled: bool


def _create_session_signature(username: str, timestamp: int) -> str:
    secret = settings.DASHBOARD_SECRET_KEY.encode("ascii")
    msg = f"{username}:{timestamp}".encode()
    return hmac.new(secret, msg, hashlib.sha256).hexdigest()


def _validate_session_cookie(cookie_val: str | None) -> bool:
    if not cookie_val:
        return False
    parts = cookie_val.split(":")
    if len(parts) != 3:
        return False
    username, ts_str, sig = parts
    try:
        ts = int(ts_str)
        if time.time() - ts > SESSION_MAX_AGE_SECONDS or time.time() < ts - 60:
            return False
        expected_sig = _create_session_signature(username, ts)
        return _constant_time_equal(sig, expected_sig)
    except Exception:
        return False


def _has_dashboard_session(request: Request) -> bool:
    return _validate_session_cookie(request.cookies.get(SESSION_COOKIE_NAME))


def _validate_dashboard_origin(request: Request) -> None:
    origin = request.headers.get("origin")
    origin_parts = urlsplit(origin or "")
    expected_parts = urlsplit(_build_base_url(request))
    if (
        not expected_parts.scheme
        or not expected_parts.netloc
        or origin_parts.scheme.lower() != expected_parts.scheme.lower()
        or origin_parts.netloc.lower() != expected_parts.netloc.lower()
        or origin_parts.path
        or origin_parts.query
        or origin_parts.fragment
    ):
        raise HTTPException(status_code=403, detail="Origen no permitido para esta sesión")


def _csrf_signature(context: str, nonce: str) -> str:
    secret = settings.DASHBOARD_SECRET_KEY.encode("ascii")
    message = f"csrf:{context}:{nonce}".encode()
    return hmac.new(secret, message, hashlib.sha256).hexdigest()


def _new_csrf_token(context: str) -> str:
    nonce = secrets_mod.token_urlsafe(32)
    return f"{nonce}.{_csrf_signature(context, nonce)}"


def _csrf_cookie_is_valid(request: Request, context: str) -> bool:
    token = request.cookies.get(CSRF_COOKIE_NAME) or ""
    nonce, separator, signature = token.partition(".")
    return bool(
        separator
        and nonce
        and signature
        and _constant_time_equal(signature, _csrf_signature(context, nonce))
    )


def _csrf_token_is_valid(request: Request, context: str, submitted_token: str | None = None) -> bool:
    cookie_token = request.cookies.get(CSRF_COOKIE_NAME) or ""
    header_token = request.headers.get("X-XSRF-TOKEN") or submitted_token or ""
    if not cookie_token or not header_token or not _constant_time_equal(cookie_token, header_token):
        return False
    return _csrf_cookie_is_valid(request, context)


def _request_is_secure(request: Request) -> bool:
    forwarded_proto = (request.headers.get("x-forwarded-proto") or "").split(",", 1)[0].strip().lower()
    return request.url.scheme == "https" or forwarded_proto == "https"


def _set_csrf_cookie(response: Response, request: Request, context: str) -> str:
    token = _new_csrf_token(context)
    response.set_cookie(
        key=CSRF_COOKIE_NAME,
        value=token,
        max_age=SESSION_MAX_AGE_SECONDS,
        httponly=False,
        samesite="strict",
        secure=_request_is_secure(request),
        path="/",
    )
    return token


def _dashboard_security_headers(request: Request, nonce: str) -> dict[str, str]:
    base = urlsplit(_build_base_url(request))
    ws_scheme = "wss" if base.scheme == "https" else "ws"
    ws_origin = f"{ws_scheme}://{base.netloc}"
    return {
        "Cache-Control": "no-store",
        "Referrer-Policy": "no-referrer",
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Cross-Origin-Opener-Policy": "same-origin",
        "Cross-Origin-Resource-Policy": "same-origin",
        "X-Permitted-Cross-Domain-Policies": "none",
        "Permissions-Policy": "microphone=(self), camera=(), geolocation=()",
        "Content-Security-Policy": (
            f"default-src 'self'; script-src 'self'; script-src-attr 'none'; "
            f"style-src 'self' 'nonce-{nonce}'; style-src-attr 'none'; "
            "img-src 'self' data: blob: https:; font-src 'self' data:; "
            f"connect-src 'self' {ws_origin} https://api.cloudinary.com; "
            "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
        ),
    }


def _prepare_html_response(request: Request, html: str, csrf_context: str) -> HTMLResponse:
    nonce = secrets_mod.token_urlsafe(32)
    csrf_token = request.cookies.get(CSRF_COOKIE_NAME) or ""
    if not _csrf_cookie_is_valid(request, csrf_context):
        csrf_token = _new_csrf_token(csrf_context)
    html = re.sub(
        r"<style(?=[\s>])",
        f'<style nonce="{nonce}"',
        html,
    )
    html = html.replace("__CSRF_TOKEN__", csrf_token)
    response = HTMLResponse(
        content=html,
        status_code=200,
        headers=_dashboard_security_headers(request, nonce),
    )
    if request.cookies.get(CSRF_COOKIE_NAME) != csrf_token:
        response.set_cookie(
            key=CSRF_COOKIE_NAME,
            value=csrf_token,
            max_age=SESSION_MAX_AGE_SECONDS,
            httponly=False,
            samesite="strict",
            secure=_request_is_secure(request),
            path="/",
        )
    return response


def _prepare_public_html_response(request: Request, html: str) -> HTMLResponse:
    nonce = secrets_mod.token_urlsafe(32)
    html = re.sub(r"<style(?=[\s>])", f'<style nonce="{nonce}"', html)
    return HTMLResponse(
        content=html,
        status_code=200,
        headers=_dashboard_security_headers(request, nonce),
    )


def verify_dashboard_session(request: Request) -> None:
    """Restricts dashboard and administration routes to a signed browser session."""
    if not _has_dashboard_session(request):
        raise HTTPException(status_code=401, detail="Se requiere una sesión válida del dashboard")
    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        _validate_dashboard_origin(request)
        session_cookie = request.cookies.get(SESSION_COOKIE_NAME) or ""
        if not _csrf_token_is_valid(request, f"session:{session_cookie}"):
            raise HTTPException(status_code=403, detail="Token CSRF inválido o vencido")


def verify_iot_token(request: Request) -> None:
    """
    Valida el token del dispositivo en un header para endpoints de visión IoT.
    """
    if not iot_manager.validate_request_token(request):
        raise HTTPException(status_code=401, detail="Token de dispositivo inválido")


def _build_base_url(request: Request) -> str:
    """
    Construye la URL base absoluta respetando cabeceras de proxy inverso (X-Forwarded-Proto / X-Forwarded-Host).
    """
    forwarded_proto = request.headers.get("x-forwarded-proto")
    forwarded_host = request.headers.get("x-forwarded-host") or request.headers.get("host")
    if forwarded_proto and forwarded_host:
        proto = forwarded_proto.split(",")[0].strip()
        host = forwarded_host.split(",")[0].strip()
        return f"{proto}://{host}"
    return str(request.base_url).rstrip("/")


def _build_ws_base_url(websocket: WebSocket) -> str:
    """
    Construye la URL HTTP base absoluta a partir de los headers de una conexión WebSocket.
    """
    forwarded_proto = websocket.headers.get("x-forwarded-proto")
    forwarded_host = websocket.headers.get("x-forwarded-host") or websocket.headers.get("host")
    if forwarded_proto and forwarded_host:
        proto = forwarded_proto.split(",")[0].strip()
        host = forwarded_host.split(",")[0].strip()
        return f"{proto}://{host}"
    if forwarded_host:
        scheme = "https" if websocket.url.scheme in ("wss", "https") else "http"
        return f"{scheme}://{forwarded_host}"
    return settings.APP_URL.rstrip("/")


def _slug_to_display_name(slug: str) -> str:
    """
    Convierte un slug URL en un nombre legible cuando no hay conexión activa a la base de datos.
    """
    parts = [p for p in (slug or "").split("-") if p]
    if len(parts) > 1 and len(parts[-1]) == 4 and any(c.isdigit() for c in parts[-1]):
        parts = parts[:-1]
    if not parts:
        return "Producto DarkoSync"
    return " ".join(word.capitalize() for word in parts)


@router.get("/iot/dashboard/metrics", dependencies=[Depends(verify_dashboard_session)])
async def get_iot_dashboard_metrics(request: Request, range: str = "7d", totem: str = "all"):
    """
    Retorna métricas consolidadas del negocio y telemetría IoT del tótem para el Dashboard DarkoSync.
    """
    base_url = _build_base_url(request)
    return await DashboardService.get_dashboard_metrics(
        time_range=range,
        totem_id=totem,
        base_url=base_url,
    )


@router.get("/iot/dashboard/temperature-history", dependencies=[Depends(verify_dashboard_session)])
async def get_iot_temperature_history(minutes: int = Query(default=60, ge=5, le=1440)):
    """Returns persisted ESP32 temperature samples for the dashboard chart."""
    try:
        samples = await IoTDataRepository.get_temperature_history(
            db.ecommerce_pool,
            minutes=minutes,
        )
    except Exception as exc:
        logger.exception("No se pudo consultar el historial de temperatura IoT")
        raise HTTPException(status_code=503, detail="No se pudo consultar el historial térmico") from exc
    return {"status": "ok", "minutes": minutes, "samples": samples}


@router.get("/iot/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """
    Pantalla de inicio de sesión del Dashboard DarkoSync.
    """
    if _has_dashboard_session(request):
        return RedirectResponse(url="/iot/dashboard", status_code=303)
    login_html = get_darkosync_login_html()
    return _prepare_html_response(request, login_html, "anonymous")


@router.get("/iot/privacy", response_class=HTMLResponse)
async def privacy_policy_page(request: Request):
    """Publica la política de privacidad desde la aplicación, también antes del login."""
    return _prepare_public_html_response(request, get_privacy_policy_html())


@router.post("/iot/login")
@limiter.limit("5/minute")
async def login_submit(request: Request):
    """
    Valida credenciales de acceso para compañeros / administradores y emite cookie de sesión HttpOnly.
    """
    _validate_dashboard_origin(request)
    content_type = (request.headers.get("content-type") or "").lower()
    is_json_request = "application/json" in content_type
    try:
        payload = await request.json() if is_json_request else await request.form()
    except Exception:
        payload = {}
    if not hasattr(payload, "get"):
        payload = {}
    submitted_csrf = str(payload.get("csrf_token", ""))
    if not _csrf_token_is_valid(request, "anonymous", submitted_csrf):
        raise HTTPException(status_code=403, detail="Token CSRF inválido o vencido")

    username = str(payload.get("username", "")).strip()
    password = str(payload.get("password", ""))

    expected_user = settings.DASHBOARD_USERNAME or "admin"
    expected_pass = settings.DASHBOARD_PASSWORD

    is_valid_user = _constant_time_equal(username.lower(), expected_user.lower())
    is_valid_pass = _constant_time_equal(password, expected_pass)

    if is_valid_user and is_valid_pass:
        ts = int(time.time())
        user_id = username or "admin"
        sig = _create_session_signature(user_id, ts)
        cookie_val = f"{user_id}:{ts}:{sig}"

        response = (
            JSONResponse({"status": "ok"}, status_code=200, headers={"Cache-Control": "no-store"})
            if is_json_request
            else RedirectResponse(url="/iot/dashboard", status_code=303, headers={"Cache-Control": "no-store"})
        )
        response.set_cookie(
            key=SESSION_COOKIE_NAME,
            value=cookie_val,
            max_age=SESSION_MAX_AGE_SECONDS,
            httponly=True,
            samesite="strict",
            secure=_request_is_secure(request),
            path="/",
        )
        _set_csrf_cookie(response, request, f"session:{cookie_val}")
        logger.info(f"Sesión del Dashboard iniciada correctamente para usuario: '{user_id}'")
        return response

    if is_json_request:
        return JSONResponse(
            {"detail": "Credenciales incorrectas. Verifica tu usuario y contraseña."},
            status_code=401,
            headers={"Cache-Control": "no-store"},
        )
    response = _prepare_html_response(
        request,
        get_darkosync_login_html(error_message="Credenciales incorrectas. Verifica tu usuario y contraseña."),
        "anonymous",
    )
    response.status_code = 401
    return response


@router.post("/iot/logout", dependencies=[Depends(verify_dashboard_session)])
async def logout():
    """
    Cierra la sesión y elimina la cookie de autenticación.
    """
    response = JSONResponse({"status": "logged_out"}, status_code=200, headers={"Cache-Control": "no-store"})
    response.delete_cookie(key=SESSION_COOKIE_NAME, path="/")
    response.delete_cookie(key=CSRF_COOKIE_NAME, path="/")
    return response


@router.get("/iot/dashboard", response_class=HTMLResponse)
async def iot_executive_dashboard(request: Request):
    """
    Dashboard Ejecutivo DarkoSync IoT con diseño idéntico al mockup aprobado.
    Si el usuario no está autenticado, redirige automáticamente a /iot/login.
    """
    if not _has_dashboard_session(request):
        return RedirectResponse(url="/iot/login", status_code=303)

    session_cookie = request.cookies.get(SESSION_COOKIE_NAME) or ""
    return _prepare_html_response(
        request,
        get_darkosync_dashboard_html(token=""),
        f"session:{session_cookie}",
    )


@router.websocket("/ws/iot")
async def iot_websocket_endpoint(websocket: WebSocket):
    """
    Canal WebSocket bidireccional para el hardware ESP32 y monitores de simulación.
    """
    client_role = (websocket.query_params.get("role") or "").lower().strip()
    if client_role == "monitor":
        origin_parts = urlsplit(websocket.headers.get("origin") or "")
        expected_parts = urlsplit(_build_ws_base_url(websocket))
        if (
            not _validate_session_cookie(websocket.cookies.get(SESSION_COOKIE_NAME))
            or not expected_parts.scheme
            or not expected_parts.netloc
            or origin_parts.scheme.lower() != expected_parts.scheme.lower()
            or origin_parts.netloc.lower() != expected_parts.netloc.lower()
            or origin_parts.path
            or origin_parts.query
            or origin_parts.fragment
        ):
            await websocket.close(code=1008)
            return
    elif client_role == "device":
        if not iot_manager.validate_token(websocket):
            await websocket.close(code=1008)
            return
    else:
        await websocket.close(code=1008)
        return
    is_device = client_role != "monitor"
    device_id = None
    if is_device:
        try:
            device_id = IoTDataRepository.validate_device_id(
                websocket.query_params.get("device_id") or settings.IOT_DEVICE_ID
            )
        except ValueError:
            await websocket.close(code=1008)
            return

    client_id = await iot_manager.connect(websocket)

    try:
        if is_device:
            try:
                await IoTDataRepository.record_event(
                    db.ecommerce_pool,
                    device_id=device_id,
                    event_type="device_connected",
                )
            except Exception:
                logger.exception("No se pudo guardar la conexión del nodo IoT %s", device_id)

        await websocket.send_text(
            json.dumps({"type": "STATE", "state": "IDLE", "mood": "neutral"}, ensure_ascii=False)
        )
        if is_device:
            try:
                counts = await IoTDataRepository.get_people_counts(db.ecommerce_pool)
                await websocket.send_text(
                    json.dumps({"type": "PEOPLE_COUNT_UPDATED", **counts}, ensure_ascii=False)
                )
            except Exception:
                logger.exception("No se pudo sincronizar el aforo al conectar el nodo %s", device_id)

        while True:
            msg = await websocket.receive()

            if msg.get("type") == "websocket.disconnect":
                break

            if "text" in msg and msg["text"] is not None:
                try:
                    data = json.loads(msg["text"])
                except json.JSONDecodeError:
                    await websocket.send_text(
                        json.dumps({"type": "ERROR", "detail": "JSON inválido"}, ensure_ascii=False)
                    )
                    continue

                action = data.get("action")

                if action in ("START_SPEECH", "INTERRUPT"):
                    VoiceService.interrupt()
                    iot_manager.clear_audio(client_id)
                    if is_device and action == "START_SPEECH":
                        try:
                            await IoTDataRepository.record_event(
                                db.ecommerce_pool,
                                device_id=device_id,
                                event_type="speech_started",
                            )
                        except Exception:
                            logger.exception("No se pudo guardar el inicio de voz del nodo %s", device_id)
                    await iot_manager.broadcast_event({"type": "INTERRUPT"})
                    await iot_manager.broadcast_event(
                        {"type": "STATE", "state": "LISTENING", "mood": "curious"}
                    )
                elif action == "END_SPEECH":
                    audio_bytes = iot_manager.clear_audio(client_id)
                    if is_device:
                        try:
                            await IoTDataRepository.record_event(
                                db.ecommerce_pool,
                                device_id=device_id,
                                event_type="speech_ended",
                                value=len(audio_bytes),
                                unit="bytes",
                                metadata={"duration_seconds": round(len(audio_bytes) / 32000, 3)},
                            )
                        except Exception:
                            logger.exception("No se pudo guardar el fin de voz del nodo %s", device_id)
                    await iot_manager.broadcast_event(
                        {"type": "STATE", "state": "THINKING", "mood": "curious"}
                    )
                    await iot_manager.broadcast_event(
                        {"type": "SPEECH_RECEIVED", "bytes_received": len(audio_bytes)}
                    )

                    explicit_text = data.get("text")
                    run_ai = bool(data.get("run_ai", False))
                    
                    if not explicit_text and not run_ai and len(audio_bytes) < 6000:
                        logger.info(f"Grabación demasiado corta ({len(audio_bytes)} bytes). Avisando al usuario por voz.")
                        fallback_msg = "No te alcancé a escuchar. Presioná el botón y hablá cerca del micrófono."
                        pcm_bytes = await VoiceService.synthesize_speech_pcm(fallback_msg)
                        await iot_manager.broadcast_event(
                            {"type": "BOT_REPLY", "text": fallback_msg, "message": fallback_msg, "intent": "chat", "items": []}
                        )
                        await iot_manager.broadcast_event(
                            {"type": "STATE", "state": "SPEAKING", "mood": "neutral"}
                        )
                        VoiceService.play_pcm_locally(pcm_bytes)
                        await iot_manager.broadcast_pcm_audio(pcm_bytes, chunk_size=2048)
                        asyncio.create_task(VoiceService.finish_speech_turn(len(pcm_bytes) / 32000.0 if pcm_bytes else 2.5))
                    elif db.ecommerce_pool is not None:
                        transcript = await VoiceService.transcribe_pcm_audio(
                            audio_bytes,
                            fallback_text=explicit_text,
                        )
                        if transcript:
                            ws_base_url = _build_ws_base_url(websocket)
                            await VoiceService.process_iot_conversation(
                                text=transcript,
                                base_url=ws_base_url,
                                device_id=str(data.get("device_id") or "IOT-TOTEM-01"),
                                emit_thinking=False,
                            )
                        else:
                            fallback_msg = "Disculpa casero, no te entendí bien. ¿Podrías repetir tu consulta?"
                            pcm_bytes = await VoiceService.synthesize_speech_pcm(fallback_msg)
                            await iot_manager.broadcast_event(
                                {"type": "BOT_REPLY", "text": fallback_msg, "message": fallback_msg, "intent": "chat", "items": []}
                            )
                            await iot_manager.broadcast_event(
                                {"type": "STATE", "state": "SPEAKING", "mood": "neutral"}
                            )
                            VoiceService.play_pcm_locally(pcm_bytes)
                            await iot_manager.broadcast_pcm_audio(pcm_bytes, chunk_size=2048)
                            asyncio.create_task(VoiceService.finish_speech_turn(len(pcm_bytes) / 32000.0 if pcm_bytes else 2.5))
                elif action == "PING":
                    await websocket.send_text(
                        json.dumps({"type": "PONG"}, ensure_ascii=False)
                    )
                elif action == "AMBIENT_NOISE_LIVE":
                    if not is_device:
                        await websocket.send_text(
                            json.dumps({"type": "ERROR", "detail": "Telemetría solo permitida desde dispositivos"})
                        )
                        continue

                    ambient_noise = data.get("ambient_noise")
                    noise_gate_threshold = data.get("noise_gate_threshold")
                    if (
                        type(ambient_noise) is not int
                        or not 0 <= ambient_noise <= 65535
                        or type(noise_gate_threshold) is not int
                        or not 0 <= noise_gate_threshold <= 65535
                    ):
                        await websocket.send_text(
                            json.dumps({"type": "ERROR", "detail": "Lectura de ruido inválida"}, ensure_ascii=False)
                        )
                        continue

                    if not iot_manager.update_live_noise(
                        client_id,
                        device_id,
                        ambient_noise,
                        noise_gate_threshold,
                    ):
                        continue

                    await iot_manager.broadcast_to_monitors({
                        "type": "AMBIENT_NOISE_LIVE",
                        "device_id": device_id,
                        "ambient_noise": ambient_noise,
                        "noise_gate_threshold": noise_gate_threshold,
                    })
                elif action == "TEMPERATURE_LIVE":
                    if not is_device:
                        await websocket.send_text(
                            json.dumps({"type": "ERROR", "detail": "Telemetría solo permitida desde dispositivos"})
                        )
                        continue

                    temperature = data.get("temperature")
                    if (
                        type(temperature) not in (int, float)
                        or not math.isfinite(temperature)
                        or not -40 <= temperature <= 125
                    ):
                        await websocket.send_text(
                            json.dumps({"type": "ERROR", "detail": "Lectura térmica inválida"}, ensure_ascii=False)
                        )
                        continue

                    iot_manager.update_live_temperature(client_id, device_id, float(temperature))
                    await iot_manager.broadcast_to_monitors({
                        "type": "TEMPERATURE_LIVE",
                        "device_id": device_id,
                        "temperature": float(temperature),
                    })
                    await websocket.send_text(
                        json.dumps({"type": "TEMPERATURE_ACK", "status": "received"}, ensure_ascii=False)
                    )
                elif action == "TELEMETRY":
                    if not is_device:
                        await websocket.send_text(
                            json.dumps({"type": "ERROR", "detail": "Telemetría solo permitida desde dispositivos"})
                        )
                        continue
                    telemetry = {
                        key: data.get(key)
                        for key in ("temperature", "wifi_rssi", "free_heap", "audio_peak", "ambient_noise")
                        if data.get(key) is not None
                    }
                    try:
                        await IoTDataRepository.record_measurements(
                            db.ecommerce_pool,
                            device_id=device_id,
                            data=telemetry,
                        )
                    except ValueError:
                        await websocket.send_text(
                            json.dumps({"type": "ERROR", "detail": "Telemetría inválida"})
                        )
                        continue
                    except Exception:
                        logger.exception("No se pudo persistir telemetría del nodo %s", device_id)
                        await websocket.send_text(
                            json.dumps({"type": "ERROR", "detail": "No se pudo guardar la telemetría"})
                        )
                        continue
                    iot_manager.update_telemetry(client_id, {**telemetry, "device_id": device_id})
                    await websocket.send_text(
                        json.dumps({"type": "TELEMETRY_ACK", "status": "recorded"}, ensure_ascii=False)
                    )

            elif "bytes" in msg and msg["bytes"] is not None:
                if not iot_manager.append_audio(client_id, msg["bytes"]):
                    await websocket.close(code=1009, reason="Audio limit exceeded")
                    break

    except WebSocketDisconnect:
        pass
    except Exception as exc:
        logger.error(f"Error en sesión WebSocket IoT ({client_id}): {exc}")
    finally:
        if is_device:
            try:
                await IoTDataRepository.record_event(
                    db.ecommerce_pool,
                    device_id=device_id,
                    event_type="device_disconnected",
                )
            except Exception:
                logger.exception("No se pudo guardar la desconexión del nodo IoT %s", device_id)
        iot_manager.disconnect(client_id)


@router.get("/iot/status", dependencies=[Depends(verify_dashboard_session)])
async def get_iot_status():
    """
    Retorna la cantidad de dispositivos físicos y monitores web conectados actualmente al gateway IoT.
    """
    return {
        "connected_devices": len(iot_manager.device_connections),
        "connected_monitors": len(iot_manager.monitor_connections),
    }


@router.get("/iot/product-image/{slug}", dependencies=[Depends(verify_dashboard_session)])
async def get_iot_product_image(slug: str, display_price: float | None = None):
    """
    Genera y retorna una imagen Baseline JPEG 240x240 RGB del producto indicado por su slug.
    Si el producto tiene configurada una URL en Cloudinary/CDN, descarga la imagen y la adapta para el display ST7789.
    """
    product_name = _slug_to_display_name(slug)
    product_price = display_price if display_price is not None else 120.00
    raw_image_bytes: bytes | None = None

    import os
    local_static = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "static", "products", f"{slug}.jpg")
    )
    if os.path.exists(local_static):
        try:
            with open(local_static, "rb") as f:
                raw_image_bytes = f.read()
        except Exception as e:
            logger.warning(f"Error leyendo imagen local para '{slug}': {e}")

    if db.ecommerce_pool is not None:
        try:
            async with db.ecommerce_pool.acquire() as conn:
                row = await conn.fetchrow(
                    """
                    SELECT p.nombre AS name, COALESCE(pv.image_url, p.image_url) AS image_url, COALESCE(pv.price, p.precio, 120.00) AS price
                    FROM products p
                    LEFT JOIN product_variants pv ON p.id = pv.product_id
                    WHERE p.slug = $1
                    ORDER BY pv.price ASC NULLS LAST
                    LIMIT 1
                    """,
                    slug,
                )
                if row:
                    product_name = str(row["name"])
                    product_price = (
                        display_price if display_price is not None else float(row["price"])
                    )
                    image_url = row["image_url"]
                    if not raw_image_bytes and image_url and str(image_url).startswith("http"):
                        try:
                            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                                resp = await client.get(str(image_url))
                                if resp.status_code == 200:
                                    raw_image_bytes = resp.content
                                else:
                                    logger.warning(
                                        f"Cloudinary devolvió HTTP {resp.status_code} para '{image_url}', usando canvas fallback"
                                    )
                        except Exception as dl_err:
                            logger.warning(f"Error descargando imagen Cloudinary para '{slug}': {dl_err}")
        except Exception as exc:
            logger.warning(f"Fallo consultando producto '{slug}' en ecommerce_db, usando fallback: {exc}")

    jpeg_bytes = ImageOptimizer.create_product_jpeg_240(
        name=product_name,
        price=product_price,
        slug=slug,
        raw_image_bytes=raw_image_bytes,
    )
    return Response(
        content=jpeg_bytes,
        media_type="image/jpeg",
        headers={"Cache-Control": "no-store, max-age=0"},
    )


@router.get("/iot/qr-image/{order_uuid}", dependencies=[Depends(verify_dashboard_session)])
async def get_iot_qr_image(
    order_uuid: str,
    amount: str = "Bs. 120.00",
    qr_data: str | None = None,
):
    """
    Genera y retorna una imagen Baseline JPEG 240x240 RGB con el código QR de pago oficial del BNB
    para la orden indicada, leyendo o persistiendo en ecommerce_db.bnb_qr_payments.
    """
    resolved_amount = amount
    numeric_amount = 120.0

    raw_amt = str(amount or "").lower().replace("bs.", "").replace("bs", "").strip()
    try:
        if raw_amt:
            numeric_amount = max(1.0, float(raw_amt))
    except ValueError:
        numeric_amount = 120.0

    is_valid_uuid = False
    try:
        uuid_lib.UUID(str(order_uuid))
        is_valid_uuid = True
    except ValueError:
        is_valid_uuid = False

    if db.ecommerce_pool is not None and is_valid_uuid:
        try:
            async with db.ecommerce_pool.acquire() as conn:
                row = await conn.fetchrow(
                    "SELECT total FROM orders WHERE uuid = $1 LIMIT 1",
                    str(order_uuid),
                )
                if row and row["total"] is not None:
                    numeric_amount = max(1.0, float(row["total"]))
                    resolved_amount = f"Bs. {numeric_amount:.2f}"
        except Exception as exc:
            logger.warning(f"Fallo consultando orden '{order_uuid}' en ecommerce_db, usando fallback: {exc}")

    qr_image_base64: str | None = None
    try:
        qr_image_base64 = await BnbQrService.get_qr_image_base64_for_order(
            order_uuid=str(order_uuid),
            amount=numeric_amount,
        )
    except Exception as exc:
        logger.warning(f"No se pudo recuperar qr_image_base64 para '{order_uuid}': {exc}")

    decoded_payload = BnbQrService.extract_qr_payload(qr_image_base64)
    effective_qr_data = (
        qr_data
        or decoded_payload
        or BnbQrService.build_emvco_simple_qr(numeric_amount, str(order_uuid))
    )
    jpeg_bytes = ImageOptimizer.create_qr_jpeg_240(
        qr_data=effective_qr_data,
        amount_str=resolved_amount,
        order_id=order_uuid,
        base64_png=qr_image_base64,
    )
    return Response(
        content=jpeg_bytes,
        media_type="image/jpeg",
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
    )


@router.post("/iot/simulate/{event_name}", dependencies=[Depends(verify_dashboard_session)])
async def simulate_iot_event(
    event_name: str,
    request: Request,
    slug: str | None = None,
):
    """
    Dispara eventos simulados hacia todos los clientes ESP32-S3 y monitores conectados.
    """
    event_key = event_name.lower().strip()
    base_url = _build_base_url(request)
    image_devices_notified = 0

    if event_key == "idle":
        payload = {"type": "STATE", "state": "IDLE", "mood": "neutral"}
        count = await iot_manager.broadcast_event(payload)

    elif event_key == "listening":
        payload = {"type": "STATE", "state": "LISTENING", "mood": "curious"}
        count = await iot_manager.broadcast_event(payload)

    elif event_key == "thinking":
        payload = {"type": "STATE", "state": "THINKING", "mood": "curious"}
        count = await iot_manager.broadcast_event(payload)

    elif event_key == "speaking":
        payload = {"type": "STATE", "state": "SPEAKING", "mood": "happy"}
        count = await iot_manager.broadcast_event(payload)
        speech_phrase = "¡Hola casero! El sistema de audio neuronal ElevenLabs está funcionando perfectamente."
        pcm_bytes = await VoiceService.synthesize_speech_pcm(speech_phrase)
        VoiceService.play_pcm_locally(pcm_bytes)
        await iot_manager.broadcast_pcm_audio(pcm_bytes, chunk_size=2048)
        speech_duration = len(pcm_bytes) / 32000.0 if pcm_bytes else 0.0
        if speech_duration > 0:
            await asyncio.sleep(speech_duration)
        await iot_manager.broadcast_event({"type": "STATE", "state": "IDLE", "mood": "neutral"})

    elif event_key == "product":
        target_slug = (slug or "").strip()
        slug_val = target_slug or "laptop-estudio-y-oficina-demo-lap-001"
        name = "VoloBook Estudio y Oficina 14\""
        price_val = 5620.00

        if db.ecommerce_pool is not None:
            try:
                async with db.ecommerce_pool.acquire() as conn:
                    if target_slug:
                        row = await conn.fetchrow(
                            """
                            SELECT p.slug, p.nombre AS name, COALESCE(pv.price, p.precio, 120.00) AS price
                            FROM products p
                            LEFT JOIN product_variants pv ON p.id = pv.product_id
                            WHERE p.slug = $1
                            ORDER BY pv.price ASC NULLS LAST
                            LIMIT 1
                            """,
                            target_slug,
                        )
                    else:
                        row = await conn.fetchrow(
                            """
                            SELECT p.slug, p.nombre AS name, COALESCE(pv.price, p.precio, 120.00) AS price
                            FROM products p
                            LEFT JOIN product_variants pv ON p.id = pv.product_id
                            ORDER BY p.id ASC, pv.price ASC NULLS LAST
                            LIMIT 1
                            """
                        )
                    if row:
                        slug_val = str(row["slug"])
                        name = str(row["name"])
                        price_val = float(row["price"])
            except Exception as exc:
                logger.warning(f"No se pudo consultar producto real para simulación, usando fallback: {exc}")

        payload = {
            "type": "SHOW_PRODUCT",
            "name": name,
            "price": f"Bs. {price_val:.2f}",
            "image_url": (
                f"{base_url}/iot/product-image/{slug_val}?display_price={price_val}"
            ),
        }
        count = await iot_manager.broadcast_event(payload)
        try:
            prod_rgb = ImageOptimizer.create_product_rgb565(name=name, price=price_val, slug=slug_val)
            image_devices_notified = await iot_manager.send_image_to_devices(prod_rgb, kind="product")
        except Exception as exc:
            logger.warning(f"Error generando RGB565 en simulación de producto: {exc}")

    elif event_key == "qr":
        order_id = f"ORD-SIM-{uuid_lib.uuid4().hex[:6].upper()}"
        amount_str = "Bs. 120.00"
        qr_record = await BnbQrService.generate_and_persist_qr(
            order_id=order_id,
            amount=120.00,
            metadata={"order_id": order_id, "channel": "iot_simulator"},
            force_new=True,
        )
        iot_manager.last_pending_order = {
            "order_id": order_id,
            "qr_id": qr_record.get("qr_id"),
            "amount": amount_str,
        }
        decoded_payload = BnbQrService.extract_qr_payload(qr_record.get("qr_image_base64"))
        effective_qr_data = decoded_payload or BnbQrService.build_emvco_simple_qr(
            amount=120.0,
            order_id=order_id,
        )
        payload = {
            "type": "SHOW_QR",
            "order_id": order_id,
            "qr_id": qr_record.get("qr_id"),
            "gloss": qr_record.get("gloss"),
            "amount": amount_str,
            "qr_image_url": f"{base_url}/iot/qr-image/{order_id}",
            "qr_data": effective_qr_data,
            "mock": bool(qr_record.get("mock")),
        }
        if qr_record.get("error"):
            payload["error"] = qr_record["error"]
        count = await iot_manager.broadcast_event(payload)
        try:
            qr_rgb = ImageOptimizer.create_qr_rgb565(
                qr_data=effective_qr_data,
                amount_str=amount_str,
                order_id=order_id,
                base64_png=qr_record.get("qr_image_base64"),
            )
            image_devices_notified = await iot_manager.send_image_to_devices(qr_rgb, kind="qr")
        except Exception as exc:
            logger.warning(f"Error generando RGB565 en simulación de QR: {exc}")

    elif event_key == "paid":
        pending = iot_manager.last_pending_order or {}
        p_order_id = str(pending.get("order_id") or "ORD-SIM-001")
        p_amount = str(pending.get("amount") or "Bs. 120.00")
        payload = {
            "type": "PAYMENT_CONFIRMED",
            "order_id": p_order_id,
            "amount": p_amount,
            "message": "¡Pago recibido con éxito!",
        }
        count = await iot_manager.broadcast_event(payload)

    else:
        raise HTTPException(status_code=400, detail=f"Evento simulado desconocido: {event_name}")

    return {
        "status": "ok",
        "event": event_key,
        "clients_notified": count,
        "image_devices_notified": image_devices_notified,
        "payload": payload,
    }


@router.get("/iot/llm-config", dependencies=[Depends(verify_dashboard_session)])
async def get_iot_llm_config():
    """
    Retorna la configuración BYOK activa (proveedor, si hay llave personalizada y vista enmascarada).
    """
    return VoiceService.get_byok_config()


@router.post("/iot/llm-config", dependencies=[Depends(verify_dashboard_session)])
async def set_iot_llm_config(request: Request):
    """
    Actualiza en memoria la API key personalizada (BYOK) para pruebas de equipo con Gemini o DeepSeek.
    Enviar api_key vacío restaura las llaves por defecto del servidor.
    """
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Payload JSON inválido en /iot/llm-config")

    provider = str(body.get("provider") or "gemini").strip().lower()
    api_key = body.get("api_key")
    status = VoiceService.set_byok_config(provider=provider, api_key=api_key)
    return {"status": "ok", **status}


@router.post("/iot/confirm-payment", dependencies=[Depends(verify_dashboard_session)])
async def confirm_iot_payment_endpoint(request: Request):
    """
    Confirma el pago de una orden IoT (la última orden QR activa o el order_id indicado),
    actualiza su estado a 'paid' en ecommerce_db.orders, emite PAYMENT_CONFIRMED y habla por TTS.
    """
    try:
        body = await request.json()
    except Exception:
        body = {}

    order_id = body.get("order_id")
    amount = body.get("amount")
    speak = body.get("speak", True)

    result = await VoiceService.confirm_iot_order_payment(
        order_id=str(order_id) if order_id else None,
        amount=amount,
        speak_confirmation=bool(speak),
    )
    return result


@router.post("/iot/voice-turn", dependencies=[Depends(verify_dashboard_session)])
async def process_iot_voice_turn(request: Request):
    """
    Ejecuta un turno conversacional real (STT + RAG Triple Candado + TTS Neuronal 16kHz + Eventos TFT).
    Acepta JSON {"text": "...", "device_id": "..."} o cuerpo binario PCM crudo.
    """
    base_url = _build_base_url(request)
    content_type = (request.headers.get("content-type") or "").lower()

    text_input = ""
    device_id = "IOT-TOTEM-01"
    raw_pcm = b""

    if "application/json" in content_type:
        try:
            body = await request.json()
            text_input = str(body.get("text") or "").strip()
            device_id = str(body.get("device_id") or "IOT-TOTEM-01").strip()
        except Exception as exc:
            raw = await request.body()
            logger.error(f"Error parsing JSON in /iot/voice-turn: {exc}, raw: {raw}")
            raise HTTPException(status_code=400, detail=f"Payload JSON inválido: {exc}")
    else:
        raw_pcm = await request.body()

    resolved_text = await VoiceService.transcribe_pcm_audio(
        raw_pcm,
        fallback_text=text_input if text_input else None,
    )
    if not resolved_text:
        await iot_manager.broadcast_event(
            {"type": "STATE", "state": "IDLE", "mood": "neutral"}
        )
        return {
            "status": "ignored",
            "reason": "empty_or_silence",
            "text_in": "",
            "message": "",
            "intent": "none",
            "visual_event": None,
            "pcm_bytes_sent": 0,
            "tokens_used": 0,
        }

    result = await VoiceService.process_iot_conversation(
        text=resolved_text,
        base_url=base_url,
        device_id=device_id,
        emit_thinking=True,
    )
    return result


@router.post("/iot/proactive-greeting")
async def trigger_proactive_greeting_endpoint(request: Request, _authorized: None = Depends(verify_iot_token)):
    """
    Endpoint para visión artificial: dispara un saludo proactivo cuando una persona se acerca al tótem.
    """
    body = {}
    try:
        body = await request.json()
    except Exception:
        pass

    device_id = str(body.get("device_id") or "ESP32-TOTEM-01")
    custom_greeting = body.get("greeting")
    return await VoiceService.trigger_proactive_greeting(device_id=device_id, greeting=custom_greeting)


@router.post("/iot/events/people-count")
async def record_people_count(data: PeopleCountPayload, _authorized: None = Depends(verify_iot_token)):
    """
    Persiste cruces de la cámara en PostgreSQL y retransmite el total al dashboard.
    """
    try:
        await IoTDataRepository.record_event(
            db.ecommerce_pool,
            device_id=data.device_id,
            event_type="person_in" if data.direction == "IN" else "person_out",
            value=1,
            unit="person",
            metadata={},
        )
        counts = await IoTDataRepository.get_people_counts(db.ecommerce_pool)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("No se pudo persistir el evento de conteo IoT")
        raise HTTPException(status_code=503, detail="No se pudo guardar el evento IoT") from exc

    # Retransmitir al dashboard en vivo por WebSocket
    await iot_manager.broadcast_event({
        "type": "PEOPLE_COUNT_UPDATED",
        **counts,
    })

    return {
        "status": "success",
        "data": counts,
    }


@router.get("/iot/events/people-count", dependencies=[Depends(verify_dashboard_session)])
async def get_people_count():
    """Calcula los totales desde el historial persistido de eventos IoT."""
    try:
        counts = await IoTDataRepository.get_people_counts(db.ecommerce_pool)
    except Exception as exc:
        logger.exception("No se pudo consultar el historial de conteo IoT")
        raise HTTPException(status_code=503, detail="No se pudo consultar el conteo IoT") from exc
    return {"status": "success", "data": counts}


@router.post("/iot/vision/frame", status_code=204)
async def publish_vision_frame(request: Request, _authorized: None = Depends(verify_iot_token)):
    """Accept one small JPEG from VisionAI; it is kept in memory and never persisted."""
    if (request.headers.get("content-type") or "").split(";", 1)[0].strip().lower() != "image/jpeg":
        raise HTTPException(status_code=415, detail="Se requiere una imagen JPEG")

    content_length = request.headers.get("content-length")
    if content_length:
        try:
            if int(content_length) > 300_000:
                raise HTTPException(status_code=413, detail="El cuadro supera el límite permitido")
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="Content-Length inválido") from exc

    chunks: list[bytes] = []
    total_size = 0
    async for chunk in request.stream():
        total_size += len(chunk)
        if total_size > 300_000:
            raise HTTPException(status_code=413, detail="El cuadro supera el límite permitido")
        chunks.append(chunk)
    frame = b"".join(chunks)
    if len(frame) < 4 or not frame.startswith(b"\xff\xd8") or not frame.endswith(b"\xff\xd9"):
        raise HTTPException(status_code=400, detail="El cuadro JPEG no es válido")

    await vision_frame_store.publish(frame)
    return Response(status_code=204, headers={"Cache-Control": "no-store"})


@router.post("/iot/vision/preview", dependencies=[Depends(verify_dashboard_session)])
async def set_vision_preview(data: VisionPreviewPayload):
    """Open or close a short camera-preview lease controlled by the dashboard session."""
    await vision_frame_store.request_preview(data.enabled)
    return {"enabled": data.enabled}


@router.get("/iot/vision/preview/status")
async def get_vision_preview_status(_authorized: None = Depends(verify_iot_token)):
    """Tell the authenticated VisionAI worker whether an operator requested a live preview."""
    return {"enabled": await vision_frame_store.preview_requested()}


@router.get("/iot/vision/frame", dependencies=[Depends(verify_dashboard_session)])
async def get_latest_vision_frame():
    """Return the latest fresh annotated JPEG to an authenticated dashboard session."""
    latest = await vision_frame_store.latest()
    if latest is None:
        return Response(status_code=204, headers={"Cache-Control": "private, no-store"})

    sequence, frame = latest
    return Response(
        content=frame,
        media_type="image/jpeg",
        headers={
            "Cache-Control": "private, no-store",
            "Pragma": "no-cache",
            "X-Frame-Sequence": str(sequence),
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.get("/iot/simulator")
async def iot_simulator_panel(request: Request):
    """
    Redirige al dashboard ejecutivo DarkoSync unificado en la pestaña de simulador ("El Bicho").
    """
    if not _has_dashboard_session(request):
        return RedirectResponse(url="/iot/login", status_code=303)

    return RedirectResponse(url="/iot/dashboard?tab=simulator", status_code=307)
