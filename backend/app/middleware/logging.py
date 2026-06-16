"""Request logging middleware for FastAPI.

Logs each incoming request with the HTTP method, path, response status code and
execution time in milliseconds.  The ``/health`` endpoint is excluded to avoid
noise during health‑check polling.
"""

from __future__ import annotations

import logging
import time
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

# Configure a module‑level logger – the application can configure handlers
logger = logging.getLogger("boras.middleware.logging")
logger.setLevel(logging.INFO)


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        if request.url.path == "/health":
            # Bypass logging for health checks to keep logs clean
            return await call_next(request)

        start_time = time.time()
        response = await call_next(request)
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "%s %s - %s (%.2f ms)",
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
        )
        return response
