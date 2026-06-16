"""Simple Redis‑backed rate limiting middleware.

Limits each client IP to 100 requests per minute.  The limit is bypassed when the
application is running in development mode (``settings.is_development``).  When
the limit is exceeded a ``429`` JSON response is returned.
"""

from __future__ import annotations

import json
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from ..core.config import get_settings
from ..core.redis import RedisClient

RATE_LIMIT = 100  # requests per minute per IP
WINDOW_SECONDS = 60


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        settings = get_settings()
        if settings.is_development:
            # Skip rate limiting in dev for a smoother workflow
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        redis_client = RedisClient.get_instance()
        await redis_client.connect()

        key = f"rl:{client_ip}"
        # Increment the counter atomically and set TTL if this is the first hit
        current = await redis_client.incr(key)
        if current == 1:
            await redis_client._client.expire(key, WINDOW_SECONDS)  # type: ignore

        if current > RATE_LIMIT:
            ttl = await redis_client._client.ttl(key)  # type: ignore
            retry_after = ttl if ttl > 0 else WINDOW_SECONDS
            return JSONResponse(
                status_code=429,
                content={"error": "rate_limit_exceeded", "retry_after": retry_after},
            )

        response = await call_next(request)
        return response
