"""
Configuration management for the chat application.
Handles environment variables and application settings.
"""
import os
from typing import Optional
from dotenv import load_dotenv
load_dotenv()

class RedisConfig:
    """Redis configuration settings."""

    URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    PASSWORD: Optional[str] = os.getenv("REDIS_PASSWORD", None)
    DB: int = int(os.getenv("REDIS_DB", 0))
    MAX_CONNECTIONS: int = int(os.getenv("REDIS_MAX_CONNECTIONS", 20))
    RETRY_ON_TIMEOUT: bool = os.getenv("REDIS_RETRY_ON_TIMEOUT", "True").lower() == "true"
    SOCKET_CONNECT_TIMEOUT: int = int(os.getenv("REDIS_SOCKET_CONNECT_TIMEOUT", 5))
    SOCKET_KEEPALIVE: bool = os.getenv("REDIS_SOCKET_KEEPALIVE", "True").lower() == "true"
    HEALTH_CHECK_INTERVAL: int = int(os.getenv("REDIS_HEALTH_CHECK_INTERVAL", 30))

class QueueConfig:
    """Queue management configuration."""

    TTL: int = int(os.getenv("CHAT_QUEUE_TTL", 3600))  # 1 hour
    MAX_SIZE: int = int(os.getenv("MAX_QUEUE_SIZE", 100))
    CLEANUP_INTERVAL: int = int(os.getenv("QUEUE_CLEANUP_INTERVAL", 300))  # 5 minutes

    # Queue key patterns
    QUEUE_PREFIX = "chat_queue"
    POSITION_PREFIX = "queue_position"
    CHAT_SESSION_PREFIX = "chat_session"
    AGENT_STATUS_PREFIX = "agent_status"
    EXPIRY_PREFIX = "chat_expiry_index"
    CHAT_META_PREFIX = "chat_meta"
    CHAT_PREFIX = "chat"
    CHAT_WARN_PREFIX = "chat_warn"
    AGENT_CLAIM_PREFIX = "agent_claim"

    @classmethod
    def get_queue_key(cls, product_id: str) -> str:
        """Generate Redis key for product queue."""
        return f"{cls.QUEUE_PREFIX}:{product_id}"

    @classmethod
    def get_position_key(cls, chat_id: str) -> str:
        """Generate Redis key for chat position."""
        return f"{cls.POSITION_PREFIX}:{chat_id}"

    @classmethod
    def get_session_key(cls, chat_id: str) -> str:
        """Generate Redis key for chat session."""
        return f"{cls.CHAT_SESSION_PREFIX}:{chat_id}"

    @classmethod
    def get_agent_key(cls, agent_id: str) -> str:
        """Generate Redis key for agent status."""
        return f"{cls.AGENT_STATUS_PREFIX}:{agent_id}"
    
    @classmethod
    def get_expiry_key(cls, product_id: str) -> str:
        """Generate Redis key for chat expiry tracking."""
        return f"{cls.EXPIRY_PREFIX}:{product_id}"
    
    @classmethod
    def get_chat_key(cls, chat_id: str) -> str: 
        """Generate Redis key for chat data."""
        return f"{cls.CHAT_PREFIX}:{chat_id}"
    
    @classmethod
    def get_chat_warn_key(cls, chat_id: str) -> str:
        """Generate Redis key for chat warning."""
        return f"{cls.CHAT_WARN_PREFIX}:{chat_id}"
    
    @classmethod
    def get_chat_meta_key(cls, chat_id: str) -> str:
        """Generate Redis key for chat metadata."""
        return f"{cls.CHAT_META_PREFIX}:{chat_id}"

    @classmethod
    def get_claim_key(cls, agent_email: str) -> str:
        """Generate Redis key for claimed chats by agent."""
        return f"{cls.AGENT_CLAIM_PREFIX}:{agent_email}"

class AppConfig:
    """General application configuration."""

    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    # CORS settings
    CORS_ORIGINS: list = ["http://localhost:3000"]

    # WebSocket settings
    WEBSOCKET_TIMEOUT: int = int(os.getenv("WEBSOCKET_TIMEOUT", 30))


# Export configuration instances
redis_config = RedisConfig()
queue_config = QueueConfig()
app_config = AppConfig()