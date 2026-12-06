import asyncio
import json
import logging
import math
import secrets
import time
import uuid
from array import array
from typing import Dict
from fastapi import Request, WebSocket
from core.config import settings

logger = logging.getLogger(__name__)
MAX_AUDIO_BUFFER_BYTES = 1024 * 1024


class IoTConnectionManager:
    """
    Gestor de conexiones WebSocket para dispositivos ESP32 y monitores de simulación.
    """

    def __init__(self) -> None:
        self.device_connections: Dict[str, WebSocket] = {}
        self.monitor_connections: Dict[str, WebSocket] = {}
        self.audio_buffers: Dict[str, bytearray] = {}
        self.device_telemetry: Dict[str, dict] = {}
        self._last_live_noise_update: Dict[str, float] = {}
        self.last_pending_order: Dict[str, str] = {
            "order_id": "ORD-SIM-001",
            "amount": "Bs. 120.00",
        }

    @property
    def active_connections(self) -> Dict[str, WebSocket]:
        """
        Vista combinada de dispositivos físicos y monitores web conectados.
        """
        return {**self.device_connections, **self.monitor_connections}

    def validate_token(self, websocket: WebSocket) -> bool:
        """
        Valida el token del dispositivo únicamente desde headers para evitar filtrarlo en URLs y logs.
        """
        header_token = websocket.headers.get("x-device-token") or websocket.headers.get("x-iot-token")
        provided_token = header_token
        expected_token = settings.IOT_DEVICE_TOKEN
        return bool(
            provided_token
            and provided_token.isascii()
            and secrets.compare_digest(provided_token.encode("ascii"), expected_token.encode("ascii"))
        )

    def validate_request_token(self, request: Request) -> bool:
        """
        Valida el token del dispositivo en el header X-Device-Token o X-IoT-Token.
        """
        header_token = request.headers.get("x-device-token") or request.headers.get("x-iot-token")
        provided_token = header_token
        expected_token = settings.IOT_DEVICE_TOKEN
        return bool(
            provided_token
            and provided_token.isascii()
            and secrets.compare_digest(provided_token.encode("ascii"), expected_token.encode("ascii"))
        )

    async def connect(self, websocket: WebSocket) -> str:
        """
        Acepta la conexión WebSocket y clasifica al cliente como dispositivo físico o monitor.
        """
        await websocket.accept()
        client_id = str(uuid.uuid4())
        role = (websocket.query_params.get("role") or "").lower().strip()
        if role == "monitor":
            self.monitor_connections[client_id] = websocket
            logger.info(
                f"Monitor IoT conectado: {client_id} "
                f"(Dispositivos: {len(self.device_connections)}, Monitores: {len(self.monitor_connections)})"
            )
        else:
            self.device_connections[client_id] = websocket
            logger.info(
                f"Dispositivo IoT conectado: {client_id} "
                f"(Dispositivos: {len(self.device_connections)}, Monitores: {len(self.monitor_connections)})"
            )
        self.audio_buffers[client_id] = bytearray()
        return client_id

    def disconnect(self, client_id: str) -> None:
        """
        Elimina un cliente desconectado y libera su buffer de audio.
        """
        was_device = self.device_connections.pop(client_id, None) is not None
        was_monitor = self.monitor_connections.pop(client_id, None) is not None
        self.audio_buffers.pop(client_id, None)
        self.device_telemetry.pop(client_id, None)
        self._last_live_noise_update.pop(client_id, None)
        if was_device or was_monitor:
            logger.info(
                f"Cliente IoT desconectado: {client_id} "
                f"(Dispositivos: {len(self.device_connections)}, Monitores: {len(self.monitor_connections)})"
            )

    def update_telemetry(self, client_id: str, data: dict) -> None:
        """
        Almacena métricas de telemetría reportadas por un dispositivo físico ESP32.
        """
        previous = self.device_telemetry.get(client_id, {})
        self.device_telemetry[client_id] = {
            "temperature": data.get("temperature"),
            "wifi_rssi": data.get("wifi_rssi"),
            "free_heap": data.get("free_heap"),
            "audio_peak": data.get("audio_peak"),
            "ambient_noise": data.get("ambient_noise"),
            "noise_gate_threshold": data.get(
                "noise_gate_threshold", previous.get("noise_gate_threshold")
            ),
            "device_id": data.get("device_id") or "ESP32-S3-TOTEM",
            "timestamp": data.get("timestamp"),
        }

    def update_live_noise(self, client_id: str, device_id: str, level: int, threshold: int) -> bool:
        """Actualiza el último nivel del MAX4466 sin persistir una fila en la base."""
        now = time.monotonic()
        previous_update = self._last_live_noise_update.get(client_id, 0.0)
        if now - previous_update < 0.5:
            return False

        telemetry = self.device_telemetry.setdefault(client_id, {})
        telemetry.update({
            "ambient_noise": level,
            "noise_gate_threshold": threshold,
            "device_id": device_id,
            "timestamp": now,
        })
        self._last_live_noise_update[client_id] = now
        return True

    def update_live_temperature(self, client_id: str, device_id: str, temperature: float) -> None:
        """Actualiza en memoria la última lectura del sensor interno del ESP32."""
        telemetry = self.device_telemetry.setdefault(client_id, {})
        telemetry.update({
            "temperature": temperature,
            "device_id": device_id,
            "temperature_timestamp": time.time(),
        })

    def get_active_telemetry(self) -> list[dict]:
        """
        Genera la telemetría viva para el dashboard basada en dispositivos actualmente conectados.
        """
        if not self.device_connections:
            return [
                {
                    "id": "status",
                    "nombre": "Estado de Tótems IoT",
                    "valor": "0 conectados (Standby)",
                    "estado": "Alerta",
                    "icono": "chip",
                },
                {
                    "id": "wifi",
                    "nombre": "Conexión Gateway WebSocket",
                    "valor": "En espera de hardware",
                    "estado": "Normal",
                    "icono": "wifi",
                },
                {
                    "id": "tft",
                    "nombre": "Pantalla ST7789 (240x240)",
                    "valor": "Standby (Sin señal)",
                    "estado": "Normal",
                    "icono": "screen",
                },
                {
                    "id": "audio",
                    "nombre": "Audio INMP441 + MAX4466",
                    "valor": "Filtro ambiente en espera",
                    "estado": "Normal",
                    "icono": "mic",
                },
                {
                    "id": "heap",
                    "nombre": "Memoria RAM Heap Libre",
                    "valor": "En espera",
                    "estado": "Normal",
                    "icono": "chip",
                },
                {
                    "id": "ambient-noise",
                    "nombre": "Ruido ambiente MAX4466",
                    "valor": "En espera",
                    "estado": "Normal",
                    "icono": "mic",
                },
            ]

        # Tomar telemetría del último dispositivo conectado
        latest_telem = {}
        for c_id in self.device_connections:
            if c_id in self.device_telemetry:
                latest_telem = self.device_telemetry[c_id]
                break

        temp_raw = latest_telem.get("temperature")
        temp_val = f"{temp_raw:.1f} °C (SoC)" if temp_raw is not None else "Sin lectura reportada"
        rssi_raw = latest_telem.get("wifi_rssi")
        rssi_val = f"Conectado ({rssi_raw} dBm)" if rssi_raw is not None else "Sin lectura reportada"
        heap_raw = latest_telem.get("free_heap")
        heap_val = f"{heap_raw // 1024} KB libres" if heap_raw is not None else "Sin lectura reportada"
        noise_raw = latest_telem.get("ambient_noise")
        noise_val = f"{noise_raw} / 65535 ADC" if noise_raw is not None else "Sin lectura reportada"

        return [
            {
                "id": "temp",
                "nombre": "Temperatura del ESP32",
                "valor": temp_val,
                "estado": "Normal",
                "icono": "thermometer",
            },
            {
                "id": "wifi",
                "nombre": "Conexión Wi-Fi / Gateway",
                "valor": rssi_val,
                "estado": "Activo",
                "icono": "wifi",
            },
            {
                "id": "tft",
                "nombre": "Pantalla ST7789 (240x240)",
                "valor": "Operativa (IPS SPI)",
                "estado": "Normal",
                "icono": "screen",
            },
            {
                "id": "audio",
                "nombre": "Audio INMP441 + MAX4466",
                "valor": "16 kHz Mono DMA Activo",
                "estado": "Normal",
                "icono": "mic",
            },
            {
                "id": "heap",
                "nombre": "Memoria RAM Heap Libre",
                "valor": heap_val,
                "estado": "Normal",
                "icono": "chip",
            },
            {
                "id": "ambient-noise",
                "nombre": "Ruido ambiente MAX4466",
                "valor": noise_val,
                "estado": "Normal",
                "icono": "mic",
            },
        ]

    def append_audio(self, client_id: str, data: bytes) -> bool:
        """
        Agrega un fragmento binario PCM al buffer de audio del cliente.
        """
        if client_id not in self.audio_buffers:
            self.audio_buffers[client_id] = bytearray()
        if len(self.audio_buffers[client_id]) + len(data) > MAX_AUDIO_BUFFER_BYTES:
            self.audio_buffers[client_id] = bytearray()
            return False
        self.audio_buffers[client_id].extend(data)
        return True

    def clear_audio(self, client_id: str) -> bytes:
        """
        Obtiene los bytes acumulados en el buffer del cliente y reinicia el buffer.
        """
        buffered = bytes(self.audio_buffers.get(client_id, bytearray()))
        self.audio_buffers[client_id] = bytearray()
        return buffered

    async def broadcast_event(self, payload: dict) -> int:
        """
        Envía un evento JSON por texto a todos los dispositivos y monitores conectados.
        Elimina conexiones inactivas y retorna la cantidad de destinatarios exitosos.
        """
        message = json.dumps(payload, ensure_ascii=False)
        dead_clients = []
        recipients = 0

        for client_id, ws in list(self.active_connections.items()):
            try:
                await ws.send_text(message)
                recipients += 1
            except Exception as exc:
                logger.warning(f"Error enviando evento a {client_id}: {exc}")
                dead_clients.append(client_id)

        for client_id in dead_clients:
            self.disconnect(client_id)

        return recipients

    async def broadcast_to_monitors(self, payload: dict) -> int:
        """Envía eventos de supervisión solo a dashboards web autenticados."""
        message = json.dumps(payload, ensure_ascii=False)
        dead_clients = []
        recipients = 0

        for client_id, ws in list(self.monitor_connections.items()):
            try:
                await ws.send_text(message)
                recipients += 1
            except Exception as exc:
                logger.warning("Error enviando telemetría en vivo al monitor %s: %s", client_id, exc)
                dead_clients.append(client_id)

        for client_id in dead_clients:
            self.disconnect(client_id)

        return recipients

    async def broadcast_pcm_audio(self, pcm_bytes: bytes, chunk_size: int = 2048) -> int:
        """
        Transmite tramas binarias de audio PCM 16kHz 16-bit mono en fragmentos a monitores web (dashboard).
        Los dispositivos físicos ESP32 sin altavoz no reciben este flujo masivo para no saturar su buffer de red MicroPython.
        """
        if not pcm_bytes or not self.monitor_connections:
            return 0

        chunks = [pcm_bytes[i : i + chunk_size] for i in range(0, len(pcm_bytes), chunk_size)]
        dead_clients = []
        recipients = 0

        for client_id, ws in list(self.monitor_connections.items()):
            try:
                for chunk in chunks:
                    await ws.send_bytes(chunk)
                recipients += 1
            except Exception as exc:
                logger.warning(f"Error transmitiendo audio PCM a monitor {client_id}: {exc}")
                dead_clients.append(client_id)

        for client_id in dead_clients:
            self.disconnect(client_id)

        return recipients

    async def send_image_to_devices(
        self,
        rgb565_bytes: bytes,
        kind: str = "product",
        chunk_size: int = 1024,
    ) -> int:
        """
        Transmite una imagen RGB565 completa (240x240, 115,200 bytes) a todos los dispositivos físicos ESP32.
        Envía primero un frame de texto {"type": "IMAGE_BEGIN", "size": N, "kind": kind} y luego los trozos binarios.
        NO se envía a monitores web para no colisionar con el stream de audio Web Audio API.
        """
        if not rgb565_bytes or not self.device_connections:
            return 0

        header_payload = json.dumps(
            {"type": "IMAGE_BEGIN", "size": len(rgb565_bytes), "kind": kind},
            ensure_ascii=False,
        )
        chunks = [rgb565_bytes[i : i + chunk_size] for i in range(0, len(rgb565_bytes), chunk_size)]
        dead_clients = []
        recipients = 0

        for client_id, ws in list(self.device_connections.items()):
            try:
                await ws.send_text(header_payload)
                for chunk in chunks:
                    await ws.send_bytes(chunk)
                    await asyncio.sleep(0.015)
                recipients += 1
                logger.info(
                    f"Imagen RGB565 ({kind}, {len(rgb565_bytes)} bytes, {len(chunks)} chunks) "
                    f"transmitida con éxito al dispositivo físico {client_id}"
                )
            except Exception as exc:
                logger.warning(f"Error transmitiendo imagen RGB565 a dispositivo físico {client_id}: {exc}")
                dead_clients.append(client_id)

        for client_id in dead_clients:
            self.disconnect(client_id)

        return recipients

    @staticmethod
    def generate_modulated_test_pcm(duration_sec: float = 1.2, sample_rate: int = 16000) -> bytes:
        """
        Genera una onda sinusoidal PCM de 16 bits little-endian mono (portadora de 440Hz
        modulada por una envolvente de 4Hz) para probar Lip-Sync por RMS y salida I2S.
        """
        num_samples = int(duration_sec * sample_rate)
        samples = array("h")
        two_pi = 2.0 * math.pi

        for i in range(num_samples):
            t = i / sample_rate
            envelope = 0.5 * (1.0 - math.cos(two_pi * 4.0 * t))
            carrier = math.sin(two_pi * 440.0 * t)
            sample_val = int(envelope * carrier * 24000)
            samples.append(sample_val)

        return samples.tobytes()


iot_manager = IoTConnectionManager()
