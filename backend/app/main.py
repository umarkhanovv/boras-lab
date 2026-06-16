"""FastAPI application factory.

The ``create_app`` function builds the FastAPI instance, registers CORS and the
custom middleware, and sets up lifespan events for database and Redis
connections.  Only two routes are required for Phase 1:

* ``GET /health`` – returns service health status.
* ``GET /`` – redirects to the automatically generated OpenAPI docs.
"""

from __future__ import annotations

from fastapi import FastAPI, Depends, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware

from .core.config import get_settings
from .core.database import init_db
from .core.redis import RedisClient
from .middleware.logging import LoggingMiddleware
from .middleware.rate_limit import RateLimitMiddleware
from .api import v1  # placeholder router – currently empty
from .websocket.redis_listener import get_redis_subscriber


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="BORAS Lab API",
        version="0.1.0",
        debug=settings.DEBUG,
        docs_url="/docs",
        redoc_url=None,
    )

    # CORS – allow origins defined in the env file
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Custom middleware
    app.add_middleware(LoggingMiddleware)
    app.add_middleware(RateLimitMiddleware)

    # Lifespan events – connect DB and Redis on startup, disconnect on shutdown
    @app.on_event("startup")
    async def on_startup() -> None:
        db_ok = await init_db()
        redis_ok = await RedisClient.get_instance().ping()
        app.state.startup_status = {"db": db_ok, "redis": redis_ok}
        # Start Redis subscriber background task
        subscriber = await get_redis_subscriber()
        await subscriber.start()
        app.state.redis_subscriber = subscriber
    @app.on_event("shutdown")
    async def on_shutdown() -> None:
        # Stop Redis subscriber if running
        subscriber = getattr(app.state, "redis_subscriber", None)
        if subscriber:
            await subscriber.stop()
        await RedisClient.get_instance().disconnect()

    # Mount API router with /api/v1 prefix
    app.include_router(v1.router, prefix="/api/v1")

    @app.get("/health")
    async def health() -> JSONResponse:
        status = getattr(app.state, "startup_status", {"db": False, "redis": False})
        return JSONResponse({"status": "ok", "db": status.get("db", False), "redis": status.get("redis", False)})

    @app.get("/")
    async def root() -> RedirectResponse:
        return RedirectResponse(url="/docs")

    return app
app = create_app()


# When running ``python -m app.main`` during development
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:create_app", host="0.0.0.0", port=8000, reload=True)
