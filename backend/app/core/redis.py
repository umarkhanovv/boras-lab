"""Async Redis client utilities.

Provides a singleton ``RedisClient`` that wraps ``redis.asyncio.Redis`` and offers
convenient ``get``, ``set``, ``delete`` and ``incr`` helpers.  The ``get_redis``
function is a FastAPI dependency that yields the client and ensures a graceful
disconnect on shutdown.
"""

from __future__ import annotations

import json
from typing import Any, AsyncGenerator, Optional

import redis.asyncio as redis
from redis.asyncio.client import Redis

from ..core.config import get_settings


class RedisClient:
    """A thin wrapper around ``redis.asyncio.Redis`` providing common helpers.

    The client is instantiated once per process (singleton) via ``get_instance``.
    """

    _instance: Optional["RedisClient"] = None

    def __init__(self, url: str) -> None:
        self._url = url
        self._client: Optional[Redis] = None

    @classmethod
    def get_instance(cls) -> "RedisClient":
        if cls._instance is None:
            settings = get_settings()
            cls._instance = cls(settings.REDIS_URL)
        return cls._instance

    async def connect(self) -> None:
        if self._client is None:
            self._client = redis.from_url(self._url, encoding="utf-8", decode_responses=True)
            # Perform a simple ping to verify connectivity
            await self._client.ping()

    async def disconnect(self) -> None:
        if self._client is not None:
            await self._client.close()
            self._client = None

    async def ping(self) -> bool:
        if self._client is None:
            await self.connect()
        try:
            return await self._client.ping()
        except Exception:  # pragma: no cover – defensive
            return False

    # Helper methods -------------------------------------------------------
    async def get(self, key: str) -> Optional[str]:
        if self._client is None:
            await self.connect()
        return await self._client.get(key)

    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        if self._client is None:
            await self.connect()
        val = json.dumps(value) if not isinstance(value, str) else value
        if ttl:
            return await self._client.set(key, val, ex=ttl)
        return await self._client.set(key, val)

    async def delete(self, key: str) -> int:
        if self._client is None:
            await self.connect()
        return await self._client.delete(key)

    async def incr(self, key: str, amount: int = 1) -> int:
        if self._client is None:
            await self.connect()
        return await self._client.incr(key, amount)


async def get_redis() -> AsyncGenerator[RedisClient, None]:
    """FastAPI dependency yielding a connected ``RedisClient``.

    The client is disconnected automatically when the request finishes.
    """
    client = RedisClient.get_instance()
    await client.connect()
    try:
        yield client
    finally:
        await client.disconnect()
