"""
Chat expiry pub/sub management service.
Handles Redis pub/sub for chat expiry warnings and final expiry events.
"""

import json
from config.config import queue_config
from core.logger import get_logger
from infrastructure.redis.client import RedisClient
from .agent_subscription_manager import agent_subscription_manager

logger = get_logger(f"{__name__}.ChatPubSubManager")

CHAT_EXPIRY_WARNING_EVENT = "chat_expiry_warning"

class ChatPubSubManager:
    def __init__(self):
        self._pubsub_client = None
        self._running = False
        self._listener = None
        self._sio = None
        self._redis_client = None

    async def start(self, sio=None):
        if self._running:
            return
        try:
            if not self._redis_client:
                self._redis_client = await RedisClient.get_client()

            if sio is None:
                from sockets.socket_server import sio as default_sio
                self._sio = default_sio
            else:
                self._sio = sio

            self._pubsub_client = await RedisClient.get_pubsub_client("chat_expiry")
            self._running = True
            await self._listen_for_expiry_events()
        except Exception as e:
            logger.error(f"Failed to start chat pub/sub manager: {e}")
            raise

    async def stop(self):
        self._running = False
        if self._listener:
            await self._listener.unsubscribe()
        if self._pubsub_client:
            await self._pubsub_client.close()
        if hasattr(self, '_redis_client') and self._redis_client:
            await self._redis_client.close()
        self._listener = None
        self._pubsub_client = None
        self._redis_client = None

    async def _handle_event(self, key: str, chat_id:str):
        handlers = {
            queue_config.CHAT_WARN_PREFIX: self._handle_expiry_warning,
            queue_config.CHAT_PREFIX: self._handle_final_expiry,
        }
        
        for prefix, handler in handlers.items():
            if key.startswith(prefix):
                await handler(chat_id)
                break

    async def _listen_for_expiry_events(self):
        try:
            pubsub = self._pubsub_client.pubsub()
            await pubsub.psubscribe("__keyevent@0__:expired")
            self._listener = pubsub
            logger.info("Subscribed to Redis keyspace notifications for expired keys.")

            async for message in pubsub.listen():
                if not self._running:
                    logger.info("Listener stopped as _running is set to False.")
                    break
                logger.debug(f"Received message: {message}")
                if message["type"] != "pmessage":
                    continue
                expired_key = message["data"]
                chat_id = expired_key.split(":")[1]
                logger.info(f"Processing expired key: {expired_key}, chat_id: {chat_id}")
                await self._handle_event(key=expired_key, chat_id=chat_id)
        except Exception as e:
            logger.error(f"Error in expiry event listener: {str(e)}")

    async def _handle_expiry_warning(self, chat_id: str):
        try:
            chat_key = queue_config.get_chat_key(chat_id)
            chat_data_json = await self._redis_client.get(chat_key)
            if not chat_data_json:
                return

            if chat_id and self._sio:
                await self._sio.emit(
                    CHAT_EXPIRY_WARNING_EVENT,
                    {
                        "chat_id": chat_id,
                        "message": "Your session will expire in 5 minutes. Do you want to extend or end the session?",
                        "expires_in_minutes": 5,
                        "can_extend": True
                    },
                    room=chat_id
                )
                chat_meta_key = queue_config.get_chat_meta_key(chat_id)
                product_id = await self._redis_client.hget(chat_meta_key, 'product_id')
                agents = agent_subscription_manager.get_agents_for_product(product_id)
                for agent in agents:
                    await self._sio.emit(
                        CHAT_EXPIRY_WARNING_EVENT,
                        {
                            "chat_id": chat_id,
                            "message": "A chat session is about to expire. Please check the session.",
                            "expires_in_minutes": 5,
                            "can_extend": False
                        },
                        sid=agent_subscription_manager.get_sid_for_agent(agent)
                    )

        except Exception as e:
            logger.error(f"Error handling expiry warning for chat {chat_id}: {str(e)}")

    async def _handle_final_expiry(self, chat_id: str):
        try:
            chat_meta_key = queue_config.get_chat_meta_key(chat_id)
            chat_warn_key = queue_config.get_chat_warn_key(chat_id)

            chat_meta = await self._redis_client.hgetall(chat_meta_key)
            if not chat_meta:
                return

            product_id = chat_meta.get('product_id')
            if product_id:
                await self._remove_chat_from_queue(product_id, chat_id)

            await self._redis_client.delete(chat_meta_key)
            await self._redis_client.delete(chat_warn_key)
        except Exception as e:
            logger.error(f"Error handling final expiry for chat {chat_id}: {str(e)}")

    async def extend_chat_session(self, chat_id: str, additional_minutes: int = 30) -> bool:
        try:
            if not self._redis_client:
                self._redis_client = await RedisClient.get_client()
            chat_key = queue_config.get_chat_key(chat_id)
            chat_warn_key = queue_config.get_chat_warn_key(chat_id)

            chat_data_json = await self._redis_client.get(chat_key)
            if not chat_data_json:
                return False

            additional_seconds = additional_minutes * 60
            current_ttl = await self._redis_client.ttl(chat_key)
            if current_ttl > 0:
                new_ttl = current_ttl + additional_seconds
                await self._redis_client.expire(chat_key, new_ttl)
                warning_ttl = max(1, new_ttl - (5 * 60))
                await self._redis_client.setex(chat_warn_key, warning_ttl, "warn")
                return True
            else:
                return False
        except Exception as e:
            logger.error(f"Error extending chat session {chat_id}:{str(e)}")
            return False

    async def _remove_chat_from_queue(self, product_id: str, chat_id: str):
        try:
            queue_key = queue_config.get_queue_key(product_id)
            queue_items = await self._redis_client.lrange(queue_key, 0, -1)
            for item_json in queue_items:
                item = json.loads(item_json)
                if item.get('chat_id') == chat_id:
                    await self._redis_client.lrem(queue_key, 1, item_json)
                    break
        except Exception as e:
            logger.error(f"Error removing chat {chat_id} from queue for product {product_id}: {str(e)}")
