"""Redis WebSocket listener stub for development."""
import asyncio


import json

class RedisSubscriber:
    async def start(self) -> None:
        """Start background listening task."""
        pass

    async def stop(self) -> None:
        """Stop background task."""
        pass

async def publish(redis, channel: str, payload: dict) -> None:
    """Publish a JSON payload to a Redis channel.

    Args:
        redis: An async Redis client (e.g., aioredis). Must implement ``publish``.
        channel: The Redis Pub/Sub channel name.
        payload: The message payload to send; will be JSON‑encoded.
    """
    message = json.dumps(payload)
    await redis.publish(channel, message)

async def get_redis_subscriber() -> RedisSubscriber:
    return RedisSubscriber()
    async def start(self) -> None:
        """Start background listening task."""
        pass

    async def stop(self) -> None:
        """Stop background task."""
        pass


async def get_redis_subscriber() -> RedisSubscriber:
    return RedisSubscriber()