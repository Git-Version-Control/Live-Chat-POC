import redis.asyncio as redis
from app.core.config import settings
import json
from typing import Any, Optional

class RedisClient:
    def __init__(self):
        self.redis: Optional[redis.Redis] = None
        
    async def connect(self):
        """Initialize Redis connection"""
        self.redis = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD if settings.REDIS_PASSWORD else None,
            decode_responses=True
        )
        try:
            await self.redis.ping()
            print("✅ Redis connected successfully")
        except Exception as e:
            print(f"❌ Redis connection failed: {e}")
            raise
    
    async def disconnect(self):
        """Close Redis connection"""
        if self.redis:
            await self.redis.close()
    
    async def ping(self) -> bool:
        """Check Redis connection"""
        try:
            return await self.redis.ping()
        except:
            return False
    
    # Queue Operations
    async def lpush(self, key: str, value: Any) -> int:
        """Add item to the left of list"""
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        return await self.redis.lpush(key, value)
    
    async def rpop(self, key: str) -> Optional[str]:
        """Remove and return item from right of list"""
        result = await self.redis.rpop(key)
        return result
    
    async def llen(self, key: str) -> int:
        """Get list length"""
        return await self.redis.llen(key)
    
    async def lrange(self, key: str, start: int = 0, end: int = -1) -> list:
        """Get list range"""
        return await self.redis.lrange(key, start, end)
    
    async def lrem(self, key: str, count: int, value: Any) -> int:
        """Remove items from list"""
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        return await self.redis.lrem(key, count, value)
    
    # Hash Operations
    async def hset(self, key: str, field: str, value: Any) -> int:
        """Set hash field"""
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        return await self.redis.hset(key, field, value)
    
    async def hget(self, key: str, field: str) -> Optional[str]:
        """Get hash field"""
        return await self.redis.hget(key, field)
    
    async def hgetall(self, key: str) -> dict:
        """Get all hash fields"""
        return await self.redis.hgetall(key)
    
    async def hdel(self, key: str, *fields: str) -> int:
        """Delete hash fields"""
        return await self.redis.hdel(key, *fields)
    
    async def hexists(self, key: str, field: str) -> bool:
        """Check if hash field exists"""
        return await self.redis.hexists(key, field)
    
    # String Operations
    async def set(self, key: str, value: Any, ex: Optional[int] = None) -> bool:
        """Set string value"""
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        return await self.redis.set(key, value, ex=ex)
    
    async def get(self, key: str) -> Optional[str]:
        """Get string value"""
        return await self.redis.get(key)
    
    async def delete(self, *keys: str) -> int:
        """Delete keys"""
        return await self.redis.delete(*keys)
    
    async def exists(self, key: str) -> bool:
        """Check if key exists"""
        return await self.redis.exists(key)
    
    # Set Operations
    async def sadd(self, key: str, *values: Any) -> int:
        """Add to set"""
        return await self.redis.sadd(key, *values)
    
    async def srem(self, key: str, *values: Any) -> int:
        """Remove from set"""
        return await self.redis.srem(key, *values)
    
    async def smembers(self, key: str) -> set:
        """Get set members"""
        return await self.redis.smembers(key)
    
    async def sismember(self, key: str, value: Any) -> bool:
        """Check set membership"""
        return await self.redis.sismember(key, value)

redis_client = RedisClient()