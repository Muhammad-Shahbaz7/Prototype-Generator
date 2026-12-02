import logging
import threading
import time
import uuid
from collections import defaultdict, deque
from typing import Callable, Deque, Dict, Tuple
from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("protogen.http")


class MetricsCollector:
    """Thread-safe in-memory HTTP metrics collector."""

    def __init__(self):
        self._lock = threading.Lock()
        self.total_requests = 0
        self.rate_limited_requests = 0
        self.total_latency_ms = 0.0
        self.status_counts: Dict[int, int] = defaultdict(int)

    def record(self, status_code: int, latency_ms: float) -> None:
        with self._lock:
            self.total_requests += 1
            self.total_latency_ms += latency_ms
            self.status_counts[status_code] += 1
            if status_code == 429:
                self.rate_limited_requests += 1

    def snapshot(self) -> Dict[str, object]:
        with self._lock:
            avg = round(self.total_latency_ms / self.total_requests, 2) if self.total_requests else 0.0
            return {
                "total_requests": self.total_requests,
                "rate_limited_requests": self.rate_limited_requests,
                "avg_latency_ms": avg,
                "status_counts": {str(k): v for k, v in sorted(self.status_counts.items())},
            }

    def prometheus_text(self) -> str:
        snap = self.snapshot()
        lines = [
            "# HELP protogen_http_requests_total Total HTTP requests processed",
            "# TYPE protogen_http_requests_total counter",
            f'protogen_http_requests_total {snap["total_requests"]}',
            "# HELP protogen_http_rate_limited_total Total HTTP 429 rate-limited requests",
            "# TYPE protogen_http_rate_limited_total counter",
            f'protogen_http_rate_limited_total {snap["rate_limited_requests"]}',
            "# HELP protogen_http_latency_avg_ms Average HTTP request latency in milliseconds",
            "# TYPE protogen_http_latency_avg_ms gauge",
            f'protogen_http_latency_avg_ms {snap["avg_latency_ms"]}',
            "# HELP protogen_http_responses_by_status HTTP responses grouped by status code",
            "# TYPE protogen_http_responses_by_status counter",
        ]
        for code, count in snap["status_counts"].items():
            lines.append(f'protogen_http_responses_by_status{{status="{code}"}} {count}')
        return "\n".join(lines) + "\n"


metrics_collector = MetricsCollector()


class RequestObservabilityMiddleware(BaseHTTPMiddleware):
    """Attach correlation request ID and response timing headers."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
        request.state.request_id = request_id
        start = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
        metrics_collector.record(response.status_code, elapsed_ms)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time-Ms"] = str(elapsed_ms)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; img-src 'self' data: https:;",
        )
        logger.info("%s %s -> %s (%.2fms) [%s]", request.method, request.url.path, response.status_code, elapsed_ms, request_id)
        return response


class SlidingWindowRateLimiter:
    """Thread-safe in-memory sliding window rate limiter keyed by (bucket, client_ip)."""

    def __init__(self, window_seconds: int = 60):
        self.window_seconds = window_seconds
        self._hits: Dict[Tuple[str, str], Deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, bucket: str, client_ip: str, max_requests: int, now: float | None = None) -> Tuple[bool, int]:
        ts = now if now is not None else time.monotonic()
        cutoff = ts - self.window_seconds
        key = (bucket, client_ip)
        with self._lock:
            q = self._hits[key]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= max_requests:
                retry_after = max(1, int(self.window_seconds - (ts - q[0])))
                return False, retry_after
            q.append(ts)
            return True, 0


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Apply rate limits on authentication and AI generation endpoints."""

    def __init__(
        self,
        app,
        limiter: SlidingWindowRateLimiter,
        auth_limit: int,
        ai_limit: int,
        public_limit: int = 15,
        enabled: bool = True,
    ):
        super().__init__(app)
        self.limiter = limiter
        self.auth_limit = auth_limit
        self.ai_limit = ai_limit
        self.public_limit = public_limit
        self.enabled = enabled

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        if not self.enabled or request.method == "OPTIONS":
            return await call_next(request)

        path = request.url.path
        client_ip = request.client.host if request.client else "unknown"

        bucket = None
        limit = 0
        if "/auth/login" in path or "/auth/register" in path:
            bucket = "auth"
            limit = self.auth_limit
        elif "/ai/" in path:
            bucket = "ai"
            limit = self.ai_limit
        elif "/public/prototypes/" in path and request.method == "POST":
            bucket = "public"
            limit = self.public_limit

        if bucket:
            allowed, retry_after = self.limiter.allow(bucket, client_ip, limit)
            if not allowed:
                return JSONResponse(
                    status_code=429,
                    content={"detail": f"Rate limit exceeded for {bucket} endpoints. Retry after {retry_after}s."},
                    headers={"Retry-After": str(retry_after)},
                )

        return await call_next(request)


class LoginAttemptTracker:
    """Thread-safe brute-force login tracker with temporary cooldown lockout."""

    def __init__(self, max_attempts: int = 5, lockout_seconds: int = 300):
        self.max_attempts = max_attempts
        self.lockout_seconds = lockout_seconds
        self._lock = threading.Lock()
        self._failures: Dict[str, Deque[float]] = defaultdict(deque)
        self._locked_until: Dict[str, float] = {}

    def check_locked(self, email: str, now: float | None = None) -> int:
        ts = now if now is not None else time.monotonic()
        key = (email or "").strip().lower()
        with self._lock:
            unlock_at = self._locked_until.get(key)
            if unlock_at is None:
                return 0
            if ts >= unlock_at:
                del self._locked_until[key]
                self._failures.pop(key, None)
                return 0
            return max(1, int(unlock_at - ts))

    def record_failure(self, email: str, now: float | None = None) -> int:
        ts = now if now is not None else time.monotonic()
        key = (email or "").strip().lower()
        cutoff = ts - self.lockout_seconds
        with self._lock:
            q = self._failures[key]
            while q and q[0] <= cutoff:
                q.popleft()
            q.append(ts)
            if len(q) >= self.max_attempts:
                self._locked_until[key] = ts + self.lockout_seconds
                return self.lockout_seconds
            return 0

    def clear(self, email: str) -> None:
        key = (email or "").strip().lower()
        with self._lock:
            self._failures.pop(key, None)
            self._locked_until.pop(key, None)


login_tracker = LoginAttemptTracker()
