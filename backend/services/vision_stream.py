"""Ephemeral in-memory store for the latest annotated VisionAI frame."""

import asyncio
import time


class VisionFrameStore:
    """Keeps only the newest frame and drops it when the camera goes quiet."""

    def __init__(self, max_age_seconds: float = 5.0) -> None:
        self._lock = asyncio.Lock()
        self._frame: bytes | None = None
        self._sequence = 0
        self._published_at = 0.0
        self._max_age_seconds = max_age_seconds
        self._preview_until = 0.0

    async def request_preview(self, enabled: bool, lease_seconds: float = 12.0) -> None:
        async with self._lock:
            self._preview_until = time.monotonic() + lease_seconds if enabled else 0.0
            if not enabled:
                self._frame = None
                self._published_at = 0.0

    async def preview_requested(self) -> bool:
        async with self._lock:
            return time.monotonic() < self._preview_until

    async def publish(self, frame: bytes) -> int | None:
        async with self._lock:
            if time.monotonic() >= self._preview_until:
                return None
            self._sequence += 1
            self._frame = bytes(frame)
            self._published_at = time.monotonic()
            return self._sequence

    async def latest(self) -> tuple[int, bytes] | None:
        async with self._lock:
            if time.monotonic() >= self._preview_until:
                self._frame = None
                self._published_at = 0.0
                return None
            if self._frame is None:
                return None
            if time.monotonic() - self._published_at > self._max_age_seconds:
                self._frame = None
                self._published_at = 0.0
                return None
            return self._sequence, self._frame


vision_frame_store = VisionFrameStore()
