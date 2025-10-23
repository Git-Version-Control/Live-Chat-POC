"""
Example usage of the unified RedisClient for Redis operations.
"""

import asyncio
import json
from datetime import datetime
from typing import Dict, Any, List

from backend.infrastructure.redis.client import RedisClient
from backend.config.logger import get_logger

logger = get_logger("redis_client_example")


async def handle_message(message):
    """Example message handler for PubSub messages"""
    logger.info(f"Received message: {message}")
    # Process message here...


async def chat_example():
    """Example of chat operations with the unified RedisClient"""
    try:
        # Get Redis client - automatically connects if needed
        redis = await RedisClient.get_client()

        # Store a chat message
        room_id = "room123"
        message_key = f"chat:{room_id}:messages"
        message_data = {
            "sender_id": "user456",
            "content": "Hello from unified Redis client!",
            "type": "text",
            "timestamp": datetime.now().isoformat(),
        }

        # Store in sorted set with timestamp as score
        timestamp_score = datetime.now().timestamp()
        await redis.zadd(message_key, {json.dumps(message_data): timestamp_score})

        # Set TTL (7 days)
        await redis.expire(message_key, 7 * 24 * 60 * 60)

        # Get messages in reverse chronological order
        messages = await redis.zrevrange(message_key, 0, 9)

        result = []
        for msg_json in messages:
            try:
                result.append(json.loads(msg_json))
            except json.JSONDecodeError:
                continue

        logger.info(f"Retrieved {len(result)} messages")

        # User session management
        user_id = "user456"
        socket_id = "socket789"

        session_data = {
            "socket_id": socket_id,
            "last_seen": datetime.now().isoformat(),
            "rooms": [room_id],
        }

        # Store user session
        await redis.hset(f"user:{user_id}:session", mapping=session_data)

        # Add to online users set
        await redis.sadd("users:online", user_id)

        # Publish a message using the helper method
        await RedisClient.publish_message(
            f"room:{room_id}",
            {
                "event": "new_message",
                "data": {
                    "sender_id": user_id,
                    "content": "This is a real-time message!",
                    "timestamp": datetime.now().isoformat(),
                },
            },
        )

        # Set up message listener (will run for 5 seconds)
        logger.info(f"Listening for messages on room:{room_id} for 5 seconds...")
        await RedisClient.listen_for_messages(
            f"room:{room_id}", handle_message, timeout=5
        )

        # Check Redis health
        health = await RedisClient.health_check()
        logger.info(f"Redis health: {health['status']}")

    finally:
        # Close all connections when done
        await RedisClient.close_all()
        logger.info("Redis connections closed")


if __name__ == "__main__":
    asyncio.run(chat_example())
