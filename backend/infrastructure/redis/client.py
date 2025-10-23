"""
Unified Redis client with connection management, health checking, and client factory functionality.
This combines the previous BaseRedisClient and RedisFactory into a single, cohesive solution.
"""

from datetime import datetime, timezone
from typing import Dict, Any, Optional, ClassVar, Callable
import json
import asyncio

import redis.asyncio as redis
from redis.exceptions import RedisError

from config import config
from core.logger import get_logger
from pydantic_models import QueueStatusEnum


class RedisConnectionError(Exception):
    """Raised when Redis connection fails."""

    def __init__(self, message: str, original_error: Exception = None):
        super().__init__(message)
        self.original_error = original_error


class RedisClient:
    """
    Unified Redis client providing connection management, health checking, and client factory
    functionality. Implemented as a singleton for efficient connection pooling with support
    for multiple named client instances.
    """

    # Class variables for singleton
    _instance: ClassVar[Optional["RedisClient"]] = None
    _named_instances: ClassVar[Dict[str, "RedisClient"]] = {}

    # Connection pool for sharing across client instances
    _pool: ClassVar[Optional[redis.ConnectionPool]] = None

    def __new__(cls, name: str = "default"):
        """
        Singleton implementation with support for named instances.

        Args:
            name: Identifier for the client instance
        """
        # Return existing instance if it exists
        if name == "default" and cls._instance is not None:
            return cls._instance
        if name != "default" and name in cls._named_instances:
            return cls._named_instances[name]

        # Create new instance
        instance = super(RedisClient, cls).__new__(cls)
        instance._initialized = False
        instance._name = name

        # Store instance
        if name == "default":
            cls._instance = instance
        else:
            cls._named_instances[name] = instance

        return instance

    def __init__(self, name: str = "default"):
        """Initialize the Redis client instance."""
        if getattr(self, "_initialized", False):
            return

        self._name = name
        self._redis: Optional[redis.Redis] = None
        self._pubsub_redis: Optional[redis.Redis] = None
        self.logger = get_logger(f"{__name__}.RedisClient.{name}")
        self._connected = False
        self._initialized = True

    @property
    def is_connected(self) -> bool:
        """Check if Redis client is connected."""
        return self._connected and self._redis is not None

    @property
    def name(self) -> str:
        """Get the name of this client instance."""
        return self._name

    async def connect(self) -> "RedisClient":
        """
        Initialize Redis connection with connection pooling.

        Returns:
            Self for method chaining

        Raises:
            RedisConnectionError: If connection fails
        """
        if self.is_connected:
            return self

        try:
            url = config.redis_config.URL

            # Create shared connection pool if it doesn't exist
            if RedisClient._pool is None:
                RedisClient._pool = redis.ConnectionPool.from_url(
                    url,
                    db=config.redis_config.DB,
                    password=config.redis_config.PASSWORD,
                    max_connections=config.redis_config.MAX_CONNECTIONS,
                    socket_connect_timeout=config.redis_config.SOCKET_CONNECT_TIMEOUT,
                    decode_responses=True,
                    retry_on_timeout=True,
                )

            # Create main Redis client
            self._redis = redis.Redis(connection_pool=RedisClient._pool)

            # Create separate client for PubSub to avoid blocking issues
            self._pubsub_redis = redis.Redis(connection_pool=RedisClient._pool)

            # Test connection
            await self._redis.ping()
            self._connected = True

            self.logger.info(
                "Redis connection established",
                extra={
                    "client_name": self._name,
                    "url": url,
                    "db": config.redis_config.DB,
                },
            )
            return self

        except (RedisError, OSError) as e:
            self.logger.error(
                "Failed to connect to Redis",
                extra={"client_name": self._name, "error": str(e)},
                exc_info=True,
            )
            raise RedisConnectionError(f"Failed to connect to Redis: {e}", e)
        except Exception as e:
            self.logger.error(
                "Unexpected error during Redis connection",
                extra={"client_name": self._name, "error": str(e)},
                exc_info=True,
            )
            raise RedisConnectionError(f"Unexpected error: {e}", e)

    async def disconnect(self) -> None:
        """Close Redis connection for this client instance."""
        if not self._connected:
            return

        try:
            if self._redis:
                await self._redis.close()
            if self._pubsub_redis and self._pubsub_redis != self._redis:
                await self._pubsub_redis.close()

            self._connected = False
            self.logger.info(f"Redis client '{self._name}' connection closed")

        except Exception as e:
            self.logger.error(
                "Error during Redis disconnect",
                extra={"client_name": self._name, "error": str(e)},
                exc_info=True,
            )
        finally:
            self._redis = None
            self._pubsub_redis = None
            self._connected = False

    # ==================== FACTORY METHODS ====================

    @classmethod
    async def get_client(cls, name: str = "default") -> redis.Redis:
        """
        Get a Redis client by name, creating and connecting it if necessary.

        Args:
            name: Identifier for the client instance

        Returns:
            redis.Redis: The Redis client object

        Example:
            redis_client = await RedisClient.get_client()
            await redis_client.set("key", "value")
        """
        instance = cls(name)
        if not instance.is_connected:
            await instance.connect()
        return instance._redis

    @classmethod
    async def get_pubsub_client(cls, name: str = "pubsub") -> redis.Redis:
        """
        Get a Redis client for PubSub operations.

        Args:
            name: Identifier for the client instance

        Returns:
            redis.Redis: The Redis client object for PubSub

        Example:
            pubsub_client = await RedisClient.get_pubsub_client()
            pubsub = pubsub_client.pubsub()
            await pubsub.subscribe("channel")
        """
        instance = cls(name)
        if not instance.is_connected:
            await instance.connect()
        return instance._pubsub_redis

    @classmethod
    async def close_all(cls) -> None:
        """
        Close all Redis connections.
        Should be called during application shutdown.
        """
        # Close default instance
        if cls._instance and cls._instance.is_connected:
            await cls._instance.disconnect()

        # Close all named instances
        for name, instance in cls._named_instances.items():
            if instance.is_connected:
                await instance.disconnect()

        # Clear instances
        cls._named_instances.clear()
        cls._instance = None

        # Clear pool
        cls._pool = None

    # ==================== HELPER METHODS ====================

    @classmethod
    async def publish_message(
        cls, channel: str, message: Dict[Any, Any], client_name: str = "pubsub"
    ):
        """
        Publish a message to a Redis channel.

        Args:
            channel: The channel to publish to
            message: The message to publish (will be JSON serialized)
            client_name: Name of the client to use
        """
        redis_client = await cls.get_pubsub_client(client_name)
        await redis_client.publish(channel, json.dumps(message))

    @classmethod
    async def subscribe_to_channel(cls, channel: str, client_name: str = "pubsub"):
        """
        Subscribe to a Redis channel.

        Args:
            channel: The channel to subscribe to
            client_name: Name of the client to use

        Returns:
            The PubSub object for receiving messages
        """
        redis_client = await cls.get_pubsub_client(client_name)
        pubsub = redis_client.pubsub()
        await pubsub.subscribe(channel)
        return pubsub

    @classmethod
    async def listen_for_messages(
        cls, channel: str, callback: Callable, timeout: float = None
    ):
        """
        Listen for messages on a channel and process them with a callback.

        Args:
            channel: The channel to listen on
            callback: Async function to call with each message
            timeout: Optional timeout in seconds (None = listen forever)
        """
        pubsub = await cls.subscribe_to_channel(channel)
        start_time = datetime.now().timestamp()

        try:
            while True:
                # Check timeout if specified
                if timeout and (datetime.now().timestamp() - start_time > timeout):
                    break

                message = await pubsub.get_message(
                    ignore_subscribe_messages=True, timeout=1.0
                )
                if message:
                    await callback(message)
                await asyncio.sleep(0.01)  # Small delay to avoid busy waiting
        finally:
            await pubsub.unsubscribe(channel)

    # ==================== CONFIGURATION ====================

    @classmethod
    async def setup_keyspace_notifications(cls, client_name: str = "setup") -> bool:
        """
        Configure Redis for keyspace notifications.
        This enables pub/sub events when keys expire.
        
        Args:
            client_name: Name of the client to use for setup
            
        Returns:
            bool: True if setup was successful
        """
        try:
            redis_client = await cls.get_client(client_name)
            
            # Enable keyspace notifications for expired keys
            # K = keyspace events, E = expired events, A = all events
            await redis_client.config_set("notify-keyspace-events", "KEA")
            
            # Verify the configuration
            config = await redis_client.config_get("notify-keyspace-events")
            
            instance = cls(client_name)
            instance.logger.info(f"Redis keyspace notifications configured: {config}")
            
            return True
            
        except Exception as e:
            instance = cls(client_name)
            instance.logger.error(f"Failed to setup Redis keyspace notifications: {e}")
            return False

    @classmethod
    async def verify_keyspace_notifications(cls, client_name: str = "verify") -> bool:
        """
        Verify that Redis is properly configured for keyspace notifications.
        
        Args:
            client_name: Name of the client to use for verification
            
        Returns:
            bool: True if notifications are properly configured
        """
        try:
            redis_client = await cls.get_client(client_name)
            
            # Check keyspace notification settings
            config = await redis_client.config_get("notify-keyspace-events")
            notifications = config.get("notify-keyspace-events", "")
            
            instance = cls(client_name)
            
            if "E" in notifications and "K" in notifications:
                instance.logger.info("Redis keyspace notifications are properly configured")
                return True
            else:
                instance.logger.warning(f"Redis keyspace notifications may not be configured correctly: {notifications}")
                return False
                
        except Exception as e:
            instance = cls(client_name)
            instance.logger.error(f"Failed to verify Redis keyspace notifications: {e}")
            return False

    # ==================== HEALTH CHECK ====================

    @classmethod
    async def health_check(cls, client_name: str = "default") -> Dict[str, Any]:
        """
        Perform Redis health check.

        Args:
            client_name: Name of the client to check

        Returns:
            Dict containing health status and metrics
        """
        instance = cls(client_name)

        try:
            if not instance.is_connected:
                await instance.connect()

            redis_client = instance._redis

            start_time = datetime.now(timezone.utc)
            await redis_client.ping()
            end_time = datetime.now(timezone.utc)

            response_time = (end_time - start_time).total_seconds() * 1000

            info = await redis_client.info()

            test_key = f"health_check_test:{client_name}"
            await redis_client.set(test_key, "test", ex=5)
            test_value = await redis_client.get(test_key)
            await redis_client.delete(test_key)

            operation_success = test_value == "test"

            health_data = {
                "status": QueueStatusEnum.HEALTHY.value
                if operation_success
                else QueueStatusEnum.DEGRADED.value,
                "client_name": client_name,
                "response_time_ms": round(response_time, 2),
                "connected_clients": info.get("connected_clients", 0),
                "used_memory_human": info.get("used_memory_human", "unknown"),
                "redis_version": info.get("redis_version", "unknown"),
                "uptime_in_seconds": info.get("uptime_in_seconds", 0),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "test_operation_success": operation_success,
            }

            instance.logger.info(
                "Redis health check completed",
                extra={
                    "client_name": client_name,
                    "status": health_data["status"],
                    "response_time_ms": health_data["response_time_ms"],
                },
            )

            return health_data

        except Exception as e:
            error_data = {
                "status": QueueStatusEnum.UNHEALTHY.value,
                "client_name": client_name,
                "error": str(e),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

            instance.logger.error(
                "Redis health check failed",
                extra={"client_name": client_name, "error": str(e)},
                exc_info=True,
            )

            return error_data
