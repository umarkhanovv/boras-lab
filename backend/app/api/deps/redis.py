# Stub for redis dependency
import asyncio

class FakeRedis:
    async def get(self, key: str):
        return "0"
    async def set(self, key: str, value: str):
        pass
    async def publish(self, channel: str, message: str):
        pass

async def get_redis():
    return FakeRedis()