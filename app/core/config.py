try:
    from pydantic_settings import BaseSettings
except ImportError:
    from pydantic import BaseSettings
from typing import Dict, Any, ClassVar
import os

class Settings(BaseSettings):
    # Redis Configuration
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = "redis"
    
    # Application Configuration
    APP_NAME: str = "Live Chat Support System"
    DEBUG: bool = True
    
    # Working Hours (24-hour format)
    WORKING_HOURS_START: int = 9  # 9 AM
    WORKING_HOURS_END: int = 18   # 6 PM
    WORKING_DAYS: list = [0, 1, 2, 3, 4]  # Monday to Friday (0=Monday)
    
    # Timeout Settings (in seconds)
    ACCEPTABLE_IDLE_TIME: int = 300  # 5 minutes
    QUEUE_WAIT_TIME_THRESHOLD: int = 600  # 10 minutes
    AGENT_RESPONSE_TIMEOUT: int = 180  # 3 minutes
    
    # Queue Configuration
    MAX_QUEUE_SIZE: int = 100
    MAX_CHATS_PER_AGENT: int = 5
    
    # Message Templates
    CHAT_MESSAGES: Dict[str, str] = {
        "chat.queue_added": "Added to queue. An agent will be with you shortly.",
        "chat.connecting_to_agent": "Connecting you to an agent...",
        "chat.agent_connected": "Hi! Your agent is here. How can I help you today?",
        "chat.user_unavailable": "It looks like you're no longer available. Chat ended.",
        "chat.technical_glitch": "We're experiencing technical difficulties with our system.",
        "chat.agent_not_responding": "Your agent is currently not responding.",
        "chat.user_connection_failed": "Unable to connect to user due to technical issues.",
        "chat.agent_connection_failed": "Unable to connect to agent due to technical issues.",
        "chat.try_again": "Please try again later.",
        "chat.queue_timeout": "This is taking longer than expected. Would you like to continue waiting or end the chat?"
    }
    
    # Event Types
    EVENT_TYPES: ClassVar[Dict[str, str]] = {
        "REQUEST_RAISED": "request_raised",
        "QUEUE_ENTRY": "queue_entry",
        "QUEUE_TIMEOUT": "queue_timeout",
        "AGENT_SWITCHED": "agent_switched",
        "FIRST_RESPONSE": "first_response",
        "AGENT_RESPONSE": "agent_response",
        "USER_RESPONSE": "user_response",
        "USER_DISCONNECT_UNEXPECTED": "user_disconnect_unexpected",
        "AGENT_DISCONNECT_UNEXPECTED": "agent_disconnect_unexpected",
        "USER_CONNECTION_FAILED": "user_connection_failed",
        "AGENT_CONNECTION_FAILED": "agent_connection_failed",
        "TECHNICAL_GLITCH_DETECTED": "technical_glitch_detected",
        "CHAT_COMPLETION": "chat_completion"
    }
    
    class Config:
        env_file = ".env"

settings = Settings()