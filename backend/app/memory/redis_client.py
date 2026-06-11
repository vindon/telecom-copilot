"""Short-term memory using Redis (conversation state, rate limits, temp context)."""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

import redis.asyncio as redis

from app.config import settings


class RedisMemory:
    def __init__(self):
        self.client: redis.Redis = redis.from_url(settings.redis_url, decode_responses=True)

    async def get_conversation(self, session_id: str) -> List[Dict[str, str]]:
        key = f"conv:{session_id}"
        raw = await self.client.get(key)
        if not raw:
            return []
        return json.loads(raw)

    async def append_message(self, session_id: str, role: str, content: str, max_turns: int = 50) -> None:
        key = f"conv:{session_id}"
        conv = await self.get_conversation(session_id)
        conv.append({"role": role, "content": content})
        if len(conv) > max_turns * 2:
            conv = conv[-max_turns * 2 :]
        await self.client.set(key, json.dumps(conv), ex=60 * 60 * 24 * 7)  # 7 days

    async def get_rate_limit(self, key: str) -> int:
        val = await self.client.get(f"rl:{key}")
        return int(val) if val else 0

    async def incr_rate_limit(self, key: str, window_seconds: int = 60) -> int:
        rkey = f"rl:{key}"
        val = await self.client.incr(rkey)
        if val == 1:
            await self.client.expire(rkey, window_seconds)
        return val

    async def set_temp(self, session_id: str, field: str, value: Any, ttl: int = 3600) -> None:
        await self.client.set(f"tmp:{session_id}:{field}", json.dumps(value), ex=ttl)

    async def get_temp(self, session_id: str, field: str) -> Any:
        raw = await self.client.get(f"tmp:{session_id}:{field}")
        return json.loads(raw) if raw else None

    async def clear_session(self, session_id: str) -> None:
        keys = await self.client.keys(f"*{session_id}*")
        if keys:
            await self.client.delete(*keys)


redis_memory = RedisMemory()
