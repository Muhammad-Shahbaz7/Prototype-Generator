import logging
import threading
import time
from typing import Optional

from backend.app.core.config import settings

logger = logging.getLogger("protogen.redis")


class DistributedStateStore:
    """
    Optional Redis-backed coordination store for multi-worker deployments
    with automatic thread-safe in-memory fallback.
    """

    def __init__(self, redis_url: Optional[str] = None):
        self._lock = threading.Lock()
        self._kv: dict[str, tuple[str, float]] = {}
        self._client = None

        target_url = redis_url or settings.REDIS_URL
        if target_url:
            try:
                import redis  # type: ignore

                client = redis.from_url(target_url, decode_responses=True, socket_connect_timeout=1.5)
                client.ping()
                self._client = client
                logger.info("Connected DistributedStateStore to Redis.")
            except Exception as exc:
                logger.info("Redis unavailable (%s); using in-memory DistributedStateStore fallback.", exc)

    @property
    def backend_name(self) -> str:
        return "redis" if self._client is not None else "memory"

    def set_flag(self, key: str, value: str, ttl_seconds: int) -> None:
        if self._client is not None:
            try:
                self._client.setex(key, ttl_seconds, value)
                return
            except Exception:
                pass
        with self._lock:
            self._kv[key] = (value, time.monotonic() + ttl_seconds)

    def get_flag(self, key: str) -> Optional[str]:
        if self._client is not None:
            try:
                return self._client.get(key)
            except Exception:
                pass
        now = time.monotonic()
        with self._lock:
            entry = self._kv.get(key)
            if not entry:
                return None
            val, exp = entry
            if now >= exp:
                del self._kv[key]
                return None
            return val


state_store = DistributedStateStore()
