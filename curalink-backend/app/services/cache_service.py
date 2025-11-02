"""
Redis Caching Service for CuraLink
Advanced caching with real-time capabilities
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional, Union
from datetime import datetime, timedelta
import pickle
import hashlib

import redis.asyncio as redis
from redis.asyncio import ConnectionPool

from app.core.config import settings

logger = logging.getLogger(__name__)

class CacheService:
    """
    Advanced Redis caching service with real-time features
    """
    
    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
        self.pubsub: Optional[redis.client.PubSub] = None
        self.connection_pool: Optional[ConnectionPool] = None
        self._connected = False
        
        # Cache configuration
        self.default_ttl = settings.REDIS_CACHE_TTL
        self.key_prefix = "curalink:"
        
        # Real-time channels
        self.channels = {
            'user_updates': f"{self.key_prefix}user_updates",
            'medical_data': f"{self.key_prefix}medical_data",
            'research_updates': f"{self.key_prefix}research_updates",
            'notifications': f"{self.key_prefix}notifications",
        }
        
        # Cache statistics
        self.stats = {
            'hits': 0,
            'misses': 0,
            'sets': 0,
            'deletes': 0,
            'errors': 0
        }
    
    async def connect(self):
        """Initialize Redis connection"""
        if self._connected:
            return
            
        try:
            # Create connection pool
            self.connection_pool = ConnectionPool.from_url(
                settings.REDIS_URL,
                max_connections=20,
                retry_on_timeout=True
            )
            
            # Create Redis client
            self.redis_client = redis.Redis(
                connection_pool=self.connection_pool,
                decode_responses=False  # Handle binary data
            )
            
            # Test connection
            await self.redis_client.ping()
            self._connected = True
            
            logger.info("Redis cache service connected successfully")
            
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            self._connected = False
            raise
    
    async def disconnect(self):
        """Close Redis connections"""
        if self.redis_client:
            await self.redis_client.close()
        if self.connection_pool:
            await self.connection_pool.disconnect()
        self._connected = False
        logger.info("Redis cache service disconnected")
    
    def _make_key(self, key: str) -> str:
        """Create namespaced cache key"""
        return f"{self.key_prefix}{key}"
    
    def _serialize(self, value: Any) -> bytes:
        """Serialize value for Redis storage"""
        try:
            if isinstance(value, (str, int, float, bool)):
                return str(value).encode('utf-8')
            elif isinstance(value, (dict, list)):
                return json.dumps(value, default=str).encode('utf-8')
            else:
                return pickle.dumps(value)
        except Exception as e:
            logger.error(f"Serialization error: {e}")
            raise
    
    def _deserialize(self, value: bytes) -> Any:
        """Deserialize value from Redis storage"""
        try:
            # Try JSON first
            try:
                return json.loads(value.decode('utf-8'))
            except (json.JSONDecodeError, UnicodeDecodeError):
                # Fallback to pickle
                return pickle.loads(value)
        except Exception as e:
            logger.error(f"Deserialization error: {e}")
            return value.decode('utf-8') if isinstance(value, bytes) else value
    
    async def get(self, key: str, default: Any = None) -> Any:
        """Get value from cache"""
        if not self._connected:
            await self.connect()
        
        try:
            cache_key = self._make_key(key)
            value = await self.redis_client.get(cache_key)
            
            if value is None:
                self.stats['misses'] += 1
                return default
            
            self.stats['hits'] += 1
            return self._deserialize(value)
            
        except Exception as e:
            self.stats['errors'] += 1
            logger.error(f"Cache get error for key {key}: {e}")
            return default
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache with optional TTL"""
        if not self._connected:
            await self.connect()
        
        try:
            cache_key = self._make_key(key)
            serialized_value = self._serialize(value)
            expire_time = ttl or self.default_ttl
            
            result = await self.redis_client.setex(
                cache_key,
                expire_time,
                serialized_value
            )
            
            if result:
                self.stats['sets'] += 1
            
            return bool(result)
            
        except Exception as e:
            self.stats['errors'] += 1
            logger.error(f"Cache set error for key {key}: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete key from cache"""
        if not self._connected:
            await self.connect()
        
        try:
            cache_key = self._make_key(key)
            result = await self.redis_client.delete(cache_key)
            
            if result:
                self.stats['deletes'] += 1
            
            return bool(result)
            
        except Exception as e:
            self.stats['errors'] += 1
            logger.error(f"Cache delete error for key {key}: {e}")
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in cache"""
        if not self._connected:
            await self.connect()
        
        try:
            cache_key = self._make_key(key)
            return bool(await self.redis_client.exists(cache_key))
        except Exception as e:
            logger.error(f"Cache exists error for key {key}: {e}")
            return False
    
    async def expire(self, key: str, ttl: int) -> bool:
        """Set expiration for existing key"""
        if not self._connected:
            await self.connect()
        
        try:
            cache_key = self._make_key(key)
            return bool(await self.redis_client.expire(cache_key, ttl))
        except Exception as e:
            logger.error(f"Cache expire error for key {key}: {e}")
            return False
    
    async def get_ttl(self, key: str) -> int:
        """Get time-to-live for key"""
        if not self._connected:
            await self.connect()
        
        try:
            cache_key = self._make_key(key)
            return await self.redis_client.ttl(cache_key)
        except Exception as e:
            logger.error(f"Cache TTL error for key {key}: {e}")
            return -1
    
    # Advanced caching methods
    async def get_or_set(self, key: str, factory_func, ttl: Optional[int] = None) -> Any:
        """Get value from cache or set using factory function"""
        value = await self.get(key)
        
        if value is None:
            value = await factory_func()
            await self.set(key, value, ttl)
        
        return value
    
    async def get_many(self, keys: List[str]) -> Dict[str, Any]:
        """Get multiple values from cache"""
        if not self._connected:
            await self.connect()
        
        try:
            cache_keys = [self._make_key(key) for key in keys]
            values = await self.redis_client.mget(cache_keys)
            
            result = {}
            for i, key in enumerate(keys):
                if values[i] is not None:
                    result[key] = self._deserialize(values[i])
                    self.stats['hits'] += 1
                else:
                    self.stats['misses'] += 1
            
            return result
            
        except Exception as e:
            self.stats['errors'] += 1
            logger.error(f"Cache get_many error: {e}")
            return {}
    
    async def set_many(self, data: Dict[str, Any], ttl: Optional[int] = None) -> bool:
        """Set multiple values in cache"""
        if not self._connected:
            await self.connect()
        
        try:
            pipe = self.redis_client.pipeline()
            
            for key, value in data.items():
                cache_key = self._make_key(key)
                serialized_value = self._serialize(value)
                expire_time = ttl or self.default_ttl
                pipe.setex(cache_key, expire_time, serialized_value)
            
            results = await pipe.execute()
            success_count = sum(1 for result in results if result)
            
            self.stats['sets'] += success_count
            return success_count == len(data)
            
        except Exception as e:
            self.stats['errors'] += 1
            logger.error(f"Cache set_many error: {e}")
            return False
    
    async def increment(self, key: str, amount: int = 1) -> int:
        """Increment numeric value"""
        if not self._connected:
            await self.connect()
        
        try:
            cache_key = self._make_key(key)
            return await self.redis_client.incrby(cache_key, amount)
        except Exception as e:
            logger.error(f"Cache increment error for key {key}: {e}")
            return 0
    
    async def decrement(self, key: str, amount: int = 1) -> int:
        """Decrement numeric value"""
        if not self._connected:
            await self.connect()
        
        try:
            cache_key = self._make_key(key)
            return await self.redis_client.decrby(cache_key, amount)
        except Exception as e:
            logger.error(f"Cache decrement error for key {key}: {e}")
            return 0
    
    # Real-time features
    async def publish(self, channel: str, message: Dict[str, Any]) -> bool:
        """Publish message to Redis channel"""
        if not self._connected:
            await self.connect()
        
        try:
            channel_name = self.channels.get(channel, f"{self.key_prefix}{channel}")
            serialized_message = json.dumps(message, default=str)
            
            result = await self.redis_client.publish(channel_name, serialized_message)
            return result > 0
            
        except Exception as e:
            logger.error(f"Cache publish error: {e}")
            return False
    
    async def subscribe(self, channels: List[str], callback):
        """Subscribe to Redis channels"""
        if not self._connected:
            await self.connect()
        
        try:
            channel_names = [self.channels.get(ch, f"{self.key_prefix}{ch}") for ch in channels]
            self.pubsub = self.redis_client.pubsub()
            
            await self.pubsub.subscribe(*channel_names)
            
            # Listen for messages
            async for message in self.pubsub.listen():
                if message['type'] == 'message':
                    try:
                        data = json.loads(message['data'].decode('utf-8'))
                        await callback(data)
                    except Exception as e:
                        logger.error(f"Message processing error: {e}")
                        
        except Exception as e:
            logger.error(f"Cache subscribe error: {e}")
            raise
    
    async def unsubscribe(self, channels: List[str] = None):
        """Unsubscribe from Redis channels"""
        if self.pubsub:
            try:
                if channels:
                    channel_names = [self.channels.get(ch, f"{self.key_prefix}{ch}") for ch in channels]
                    await self.pubsub.unsubscribe(*channel_names)
                else:
                    await self.pubsub.unsubscribe()
            except Exception as e:
                logger.error(f"Cache unsubscribe error: {e}")
    
    # Cache warming and invalidation
    async def warm_cache(self, data: Dict[str, Any], ttl: Optional[int] = None):
        """Warm cache with initial data"""
        logger.info(f"Warming cache with {len(data)} items")
        await self.set_many(data, ttl)
    
    async def invalidate_pattern(self, pattern: str) -> int:
        """Invalidate keys matching pattern"""
        if not self._connected:
            await self.connect()
        
        try:
            cache_pattern = self._make_key(pattern)
            keys = await self.redis_client.keys(cache_pattern)
            
            if keys:
                deleted = await self.redis_client.delete(*keys)
                self.stats['deletes'] += deleted
                return deleted
            
            return 0
            
        except Exception as e:
            self.stats['errors'] += 1
            logger.error(f"Cache invalidation error: {e}")
            return 0
    
    # Statistics and monitoring
    async def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_requests = self.stats['hits'] + self.stats['misses']
        hit_rate = self.stats['hits'] / max(total_requests, 1)
        
        redis_info = {}
        if self._connected and self.redis_client:
            try:
                redis_info = await self.redis_client.info()
            except Exception as e:
                logger.error(f"Failed to get Redis info: {e}")
        
        return {
            'connected': self._connected,
            'stats': self.stats.copy(),
            'hit_rate': round(hit_rate, 4),
            'total_requests': total_requests,
            'redis_info': {
                'used_memory': redis_info.get('used_memory_human'),
                'connected_clients': redis_info.get('connected_clients'),
                'total_commands_processed': redis_info.get('total_commands_processed'),
            }
        }
    
    async def reset_stats(self):
        """Reset cache statistics"""
        self.stats = {
            'hits': 0,
            'misses': 0,
            'sets': 0,
            'deletes': 0,
            'errors': 0
        }
    
    # Health check
    async def health_check(self) -> Dict[str, Any]:
        """Perform health check"""
        try:
            if not self._connected:
                await self.connect()
            
            # Test Redis operations
            test_key = f"{self.key_prefix}health_check"
            await self.redis_client.set(test_key, "test", ex=10)
            value = await self.redis_client.get(test_key)
            await self.redis_client.delete(test_key)
            
            is_healthy = value == b"test"
            
            return {
                'status': 'healthy' if is_healthy else 'unhealthy',
                'connected': self._connected,
                'timestamp': datetime.utcnow().isoformat(),
                'response_time': 0  # Could be measured with time.time()
            }
            
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {
                'status': 'unhealthy',
                'connected': self._connected,
                'error': str(e),
                'timestamp': datetime.utcnow().isoformat()
            }

# Global cache service instance
cache_service = CacheService()
