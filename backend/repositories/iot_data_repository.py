"""Persistence for IoT device registry, events, and numeric measurements."""

import json
import re
from decimal import Decimal, InvalidOperation


_DEVICE_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}$")
_EVENT_TYPES = {
    "device_connected",
    "device_disconnected",
    "person_in",
    "person_out",
    "speech_started",
    "speech_ended",
}
_METRIC_RULES = {
    "temperature": ("C", Decimal("-40"), Decimal("125")),
    "wifi_rssi": ("dBm", Decimal("-127"), Decimal("0")),
    "free_heap": ("bytes", Decimal("0"), Decimal("4294967295")),
    "audio_peak": ("level", Decimal("0"), Decimal("65535")),
    "ambient_noise": ("adc", Decimal("0"), Decimal("65535")),
}


class IoTDataRepository:
    """Stores only validated metadata and measurements; never stores raw audio/video."""

    @staticmethod
    async def _set_node_scope(connection, device_id: str) -> None:
        """Restrict this transaction to the authenticated node's database role and row scope."""
        await connection.execute("SET LOCAL ROLE volito_iot_node")
        await connection.execute(
            "SELECT set_config('volito.device_id', $1, true)",
            device_id,
        )

    @staticmethod
    async def _set_dashboard_scope(connection) -> None:
        """Use the read-only IoT role for dashboard aggregates."""
        await connection.execute("SET LOCAL ROLE volito_iot_dashboard")

    @staticmethod
    def validate_device_id(device_id: str) -> str:
        normalized = str(device_id or "").strip()
        if not _DEVICE_ID_PATTERN.fullmatch(normalized):
            raise ValueError("Identificador de dispositivo inválido")
        return normalized

    @staticmethod
    def _json_object(value: dict | None) -> str:
        if value is None:
            value = {}
        if not isinstance(value, dict):
            raise ValueError("Los metadatos deben ser un objeto JSON")
        encoded = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
        if len(encoded.encode("utf-8")) > 2048:
            raise ValueError("Los metadatos superan el límite permitido")
        return encoded

    @classmethod
    async def record_event(
        cls,
        pool,
        *,
        device_id: str,
        event_type: str,
        value: int | float | Decimal | None = None,
        unit: str | None = None,
        metadata: dict | None = None,
    ) -> None:
        if pool is None:
            raise RuntimeError("La conexión a PostgreSQL no está disponible")

        device_id = cls.validate_device_id(device_id)
        if event_type not in _EVENT_TYPES:
            raise ValueError("Tipo de evento IoT no permitido")
        if value is not None:
            try:
                value = Decimal(str(value))
            except (InvalidOperation, ValueError) as exc:
                raise ValueError("Valor de evento inválido") from exc
            if not value.is_finite() or value < Decimal("-1000000000") or value > Decimal("1000000000"):
                raise ValueError("Valor de evento fuera de rango")
        if unit is not None and (not isinstance(unit, str) or len(unit) > 24):
            raise ValueError("Unidad de evento inválida")

        metadata_json = cls._json_object(metadata)
        status = "offline" if event_type == "device_disconnected" else "online"

        async with pool.acquire() as connection:
            async with connection.transaction():
                await cls._set_node_scope(connection, device_id)
                await connection.execute(
                    """
                    INSERT INTO iot_devices (device_id, status, last_seen_at, updated_at)
                    VALUES ($1, $2, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                    ON CONFLICT (device_id) DO UPDATE
                    SET status = EXCLUDED.status,
                        last_seen_at = CURRENT_TIMESTAMP,
                        updated_at = CURRENT_TIMESTAMP
                    """,
                    device_id,
                    status,
                )
                await connection.execute(
                    """
                    INSERT INTO iot_events (device_id, event_type, value, unit, metadata)
                    VALUES ($1, $2, $3, $4, $5::jsonb)
                    """,
                    device_id,
                    event_type,
                    value,
                    unit,
                    metadata_json,
                )

    @classmethod
    async def record_measurements(cls, pool, *, device_id: str, data: dict) -> int:
        if pool is None:
            raise RuntimeError("La conexión a PostgreSQL no está disponible")
        if not isinstance(data, dict):
            raise ValueError("La telemetría debe ser un objeto JSON")

        device_id = cls.validate_device_id(device_id)
        rows = []
        for metric, (unit, minimum, maximum) in _METRIC_RULES.items():
            raw_value = data.get(metric)
            if raw_value is None:
                continue
            if isinstance(raw_value, bool):
                raise ValueError(f"Métrica inválida: {metric}")
            try:
                numeric_value = Decimal(str(raw_value))
            except (InvalidOperation, ValueError) as exc:
                raise ValueError(f"Métrica inválida: {metric}") from exc
            if not numeric_value.is_finite() or not minimum <= numeric_value <= maximum:
                raise ValueError(f"Métrica fuera de rango: {metric}")
            rows.append((device_id, metric, numeric_value, unit))

        if not rows:
            return 0

        async with pool.acquire() as connection:
            async with connection.transaction():
                await cls._set_node_scope(connection, device_id)
                await connection.execute(
                    """
                    INSERT INTO iot_devices (device_id, status, last_seen_at, updated_at)
                    VALUES ($1, 'online', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                    ON CONFLICT (device_id) DO UPDATE
                    SET status = 'online',
                        last_seen_at = CURRENT_TIMESTAMP,
                        updated_at = CURRENT_TIMESTAMP
                    """,
                    device_id,
                )
                await connection.executemany(
                    """
                    INSERT INTO iot_measurements (device_id, metric, value, unit)
                    VALUES ($1, $2, $3, $4)
                    """,
                    rows,
                )
        return len(rows)

    @staticmethod
    async def get_people_counts(pool) -> dict:
        if pool is None:
            raise RuntimeError("La conexión a PostgreSQL no está disponible")

        async with pool.acquire() as connection:
            async with connection.transaction():
                await IoTDataRepository._set_dashboard_scope(connection)
                row = await connection.fetchrow(
                    """
                    SELECT
                        COUNT(*) FILTER (WHERE event_type = 'person_in') AS total_in,
                        COUNT(*) FILTER (WHERE event_type = 'person_out') AS total_out,
                        (
                            SELECT event_type
                            FROM iot_events
                            WHERE event_type IN ('person_in', 'person_out')
                            ORDER BY occurred_at DESC, id DESC
                            LIMIT 1
                        ) AS latest_event,
                        (
                            SELECT EXTRACT(EPOCH FROM occurred_at)::double precision
                            FROM iot_events
                            WHERE event_type IN ('person_in', 'person_out')
                            ORDER BY occurred_at DESC, id DESC
                            LIMIT 1
                        ) AS last_timestamp
                    FROM iot_events
                    WHERE event_type IN ('person_in', 'person_out')
                    """
                )

        total_in = int(row["total_in"] or 0)
        total_out = int(row["total_out"] or 0)
        latest_event = row["latest_event"]
        return {
            "total_in": total_in,
            "total_out": total_out,
            "current_occupancy": max(0, total_in - total_out),
            "last_event": "IN" if latest_event == "person_in" else "OUT" if latest_event == "person_out" else None,
            "last_timestamp": row["last_timestamp"],
        }

    @staticmethod
    async def get_temperature_history(pool, *, minutes: int = 60, limit: int = 600) -> list[dict]:
        """Returns recent temperature samples for the authenticated dashboard role."""
        if pool is None:
            raise RuntimeError("La conexión a PostgreSQL no está disponible")
        if type(minutes) is not int or not 5 <= minutes <= 1440:
            raise ValueError("El rango de historial debe estar entre 5 y 1440 minutos")

        async with pool.acquire() as connection:
            async with connection.transaction():
                await IoTDataRepository._set_dashboard_scope(connection)
                rows = await connection.fetch(
                    """
                    SELECT device_id, value::double precision AS value, unit, measured_at
                    FROM iot_measurements
                    WHERE metric = 'temperature'
                      AND measured_at >= CURRENT_TIMESTAMP - ($1::integer * INTERVAL '1 minute')
                    ORDER BY measured_at DESC, id DESC
                    LIMIT $2
                    """,
                    minutes,
                    limit,
                )

        return [
            {
                "device_id": str(row["device_id"]),
                "value": float(row["value"]),
                "unit": str(row["unit"]),
                "measured_at": row["measured_at"].isoformat(),
            }
            for row in reversed(rows)
        ]
