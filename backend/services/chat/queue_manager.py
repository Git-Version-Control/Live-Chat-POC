"""
Queue management service for Redis-based chat queues.
Handles product-specific queue operations with FIFO ordering.
"""

import json
from datetime import datetime, timezone
import asyncio
import redis

from config.config import queue_config
from pydantic_models import Conversation, ChatEnqueuedResult, QueueStatusEnum
from core.logger import get_logger

from .exceptions import QueueOperationError, QueueFullError
from redis.asyncio import Redis

logger = get_logger(f"{__name__}.QueueManager")


class ChatQueueManager:
    """
    Manages chat request queues with product-based routing.

    Features:
    - FIFO queue operations per product
    - Position tracking and estimation
    - Queue statistics and monitoring
    - Atomic operations with Redis pipelines
    """

    @staticmethod
    async def _handle_pubsub_and_expiry(
        chat_request: Conversation, product_id: str, chat_data: str, redis_client: Redis
    ):
        """
        Handle pub/sub notifications and expiry metadata for the chat request.
        """
        expiry_seconds = chat_request.expiry_minutes * 60
        chat_key = queue_config.get_chat_key(chat_request.chat_id)
        chat_warn_key = queue_config.get_chat_warn_key(chat_request.chat_id)
        chat_meta_key = queue_config.get_chat_meta_key(chat_request.chat_id)

        # Set chat expiry
        await redis_client.setex(chat_key, expiry_seconds, chat_data)

        # Calculate warning seconds
        # Calculate warning seconds - send warning at T-5min for longer expirations
        # or at T-5s for shorter ones
        warning_seconds = (
            expiry_seconds - (5 * 60) if expiry_seconds >= (6 * 60) else 10
        )
        await redis_client.setex(chat_warn_key, warning_seconds, "warn")

        # Set metadata
        await redis_client.hset(chat_meta_key, mapping={"product_id": product_id})

    @staticmethod
    async def add_to_queue(
        chat_request: Conversation, product_id: str, redis_client: Redis
    ) -> ChatEnqueuedResult:
        """
        Add chat request to product-specific queue.
        If the product_id already exists, append to its array of dicts.
        Otherwise, create a new array for this product_id.
        """
        try:
            queue_key = queue_config.get_queue_key(product_id)

            # Serialize chat request
            chat_data = chat_request.model_dump_json(
                exclude_none=True, exclude_unset=True
            )

            # Use pipeline for atomic operations
            pipe = redis_client.pipeline()

            # Push the serialized chat data to the queue (Redis list)
            pipe.rpush(queue_key, chat_data)

            # Get the updated queue size
            pipe.llen(queue_key)

            # Handle pub/sub and expiry metadata in a separate helper
            await ChatQueueManager._handle_pubsub_and_expiry(
                chat_request=chat_request,
                product_id=product_id,
                chat_data=chat_data,
                redis_client=redis_client,
            )

            # Execute pipeline
            results = await pipe.execute()
            queue_size = results[1]

            result = ChatEnqueuedResult(
                chat_id=chat_request.chat_id,
                product_id=str(product_id),
                position=queue_size,
                estimated_wait_time=queue_size * 5,
                queue_length=queue_size,
                timestamp=datetime.now(timezone.utc),
            )

            logger.log_redis_operation(
                "add_to_queue",
                True,
                chat_id=chat_request.chat_id,
                product_id=product_id,
                position=queue_size,
                queue_length=queue_size,
            )

            return result

        except (QueueFullError, QueueOperationError):
            raise
        except Exception as e:
            logger.log_redis_operation(
                "add_to_queue",
                False,
                chat_id=chat_request.chat_id,
                product_id=product_id,
                error=str(e),
            )
            raise QueueOperationError(
                f"Failed to add chat to queue: {e}", "add_to_queue", e
            )

    @staticmethod
    async def get_queue_items(product_id: str, redis_client: Redis) -> list:
        """
        Retrieve all queued chat requests for a specific product.

        Args:
            product_id: The product identifier
            redis_client: Redis client instance

        Returns:
            List of chat requests in queue order
        """
        try:
            queue_key = queue_config.get_queue_key(product_id)

            queue_items = await redis_client.lrange(queue_key, 0, -1)

            result = []
            current_time = datetime.now(timezone.utc)

            for item_json in queue_items:
                item = json.loads(item_json)
                if "live_chat_raised_at" in item:
                    try:
                        raised_time_str = item["live_chat_raised_at"]
                        # Check if timestamp already has timezone info
                        if (
                            raised_time_str.endswith("Z")
                            or "+" in raised_time_str
                            or "T" in raised_time_str
                            and raised_time_str[-1] == "Z"
                        ):
                            # It has timezone info, use fromisoformat directly
                            raised_time = datetime.fromisoformat(
                                raised_time_str.replace("Z", "+00:00")
                            )
                        else:
                            # No timezone info, assume UTC
                            raised_time = datetime.fromisoformat(
                                raised_time_str
                            ).replace(tzinfo=timezone.utc)

                        waiting_time = (current_time - raised_time).total_seconds()
                    except (ValueError, TypeError):
                        waiting_time = 0
                else:
                    waiting_time = 0

                # item["waiting_time_seconds"] = int(waiting_time)
                result.append(item)

            logger.log_redis_operation(
                "get_queue_items",
                True,
                product_id=product_id,
                queue_length=len(result),
            )

            return result

        except Exception as e:
            logger.log_redis_operation(
                "get_queue_items",
                False,
                product_id=product_id,
                error=str(e),
            )
            raise QueueOperationError(
                f"Failed to get queue items: {e}", "get_queue_items", e
            )

    @staticmethod
    async def claim_request(
        chat_id: str, product_id: str, agent_email: str, redis_client: Redis
    ) -> bool:
        """
        Claim a chat request from the queue.

        Args:
            chat_id: The chat identifier to claim
            product_id: The product identifier
            agent_email: Email of the claiming agent
            redis_client: Redis client instance

        Returns:
            True if claim was successful, False otherwise
        """
        logger.info(
            f"Attempting to claim chat request: chat_id={chat_id}, product_id={product_id}, agent_email={agent_email}"
        )
        try:
            queue_key = queue_config.get_queue_key(product_id)

            pipe = redis_client.pipeline()

            found = False
            queue_items = await redis_client.lrange(queue_key, 0, -1)

            logger.debug(
                f"Fetched {len(queue_items)} items from queue {queue_key} for claim_request"
            )

            for i, item_json in enumerate(queue_items):
                item = json.loads(item_json)

                if item["chat_id"] == chat_id:
                    logger.info(
                        f"Found chat_id={chat_id} in queue. Preparing to claim."
                    )
                    pipe.lrem(queue_key, 1, item_json)
                    logger.info(f"Removing chat_id={chat_id} from queue {queue_key}")
                    # Update chat status and agent assignment in Redis (assume chat_key is a string key, not a hash)
                    chat_key = queue_config.get_chat_key(chat_id)
                    chat_data = await redis_client.get(chat_key)
                    if not chat_data:
                        logger.warning(
                            f"Chat request not found in Redis: chat_id={chat_id}, product_id={product_id}"
                        )
                        return False
                    try:
                        chat_obj = json.loads(chat_data)
                    except Exception as e:
                        logger.error(
                            f"Failed to decode chat data for chat_id={chat_id}: {e}"
                        )
                        raise QueueOperationError(
                            f"Failed to decode chat data: {e}", "claim_request", e
                        )
                    chat_obj["status"] = QueueStatusEnum.ACTIVE.value
                    chat_obj["agent_email"] = agent_email
                    chat_obj["updated_at"] = datetime.now(timezone.utc).isoformat()
                    logger.info(
                        f"Updating chat data for chat_id={chat_id} with agent_email={agent_email}"
                    )
                    pipe.set(chat_key, json.dumps(chat_obj))
                    found = True
                    break

            if not found:
                logger.warning(
                    f"Chat request not found in queue: chat_id={chat_id}, product_id={product_id}"
                )
                logger.log_redis_operation(
                    "claim_request",
                    False,
                    chat_id=chat_id,
                    product_id=product_id,
                    agent_email=agent_email,
                    error="Chat request not found in queue",
                )
                return False

            # Ensure pipeline execution and proper error handling
            await pipe.execute()
            logger.info(
                f"Successfully claimed chat request: chat_id={chat_id}, product_id={product_id}, agent_email={agent_email}"
            )
            logger.log_redis_operation(
                "claim_request",
                True,
                chat_id=chat_id,
                product_id=product_id,
                agent_email=agent_email,
            )

            return True
        except redis.exceptions.RedisError as e:
            logger.error(f"Redis error during claim_request: {e}")
            raise QueueOperationError(
                f"Failed to claim chat request: {e}", "claim_request", e
            )
        except Exception as e:
            logger.error(f"Error during claim_request: {e}")
            raise QueueOperationError(
                f"Failed to claim chat request: {e}", "claim_request", e
            )

    @staticmethod
    async def mark_as_connected(chat_id: str, redis_client: Redis) -> bool:
        """
        Mark a chat as actively connected between user and agent.

        Args:
            chat_id: The chat identifier
            redis_client: Redis client instance

        Returns:
            True if successful, False otherwise
        """
        try:
            session_key = queue_config.get_session_key(chat_id)

            session_data_json = await redis_client.get(session_key)

            if not session_data_json:
                logger.log_redis_operation(
                    "mark_as_connected",
                    False,
                    chat_id=chat_id,
                    error="Chat session not found",
                )
                return False

            session_data = json.loads(session_data_json)
            session_data["status"] = QueueStatusEnum.ACTIVE.value
            session_data["connected_timestamp"] = datetime.now(timezone.utc).isoformat()

            await redis_client.set(
                session_key,
                json.dumps(session_data),
                ex=queue_config.TTL,  # Refresh TTL
            )

            logger.log_redis_operation(
                "mark_as_connected",
                True,
                chat_id=chat_id,
            )

            return True

        except Exception as e:
            logger.log_redis_operation(
                "mark_as_connected",
                False,
                chat_id=chat_id,
                error=str(e),
            )
            raise QueueOperationError(
                f"Failed to mark chat as connected: {e}", "mark_as_connected", e
            )

    @staticmethod
    async def manage_claim_keys(chat_id: str, agent_email: str, redis_client: Redis):
        """
        Manage expiry and claim keys for a claimed chat.

        Args:
            chat_id: The chat identifier
            agent_email: Email of the claiming agent
            redis_client: Redis client instance
        """
        try:
            expiry_key = queue_config.get_expiry_key(chat_id)
            warn_key = queue_config.get_chat_warn_key(chat_id)
            claim_key = queue_config.get_claim_key(agent_email)

            # Initialize existing_claimed before usage
            existing_claimed = await redis_client.lrange(claim_key, 0, -1)

            # Use asyncio.gather for concurrent Redis operations
            await asyncio.gather(
                redis_client.delete(expiry_key),
                redis_client.delete(warn_key),
            )

            # Append to existing list or create new list for claimed chats
            # Ensure chat_id is unique in the claimed list
            if chat_id.encode() not in existing_claimed:
                await redis_client.rpush(claim_key, chat_id)

            logger.info(
                f"Managed claim keys for chat_id={chat_id}, agent_email={agent_email}"
            )
        except redis.exceptions.RedisError as e:
            logger.error(
                f"Redis error managing claim keys for chat_id={chat_id}, agent_email={agent_email}: {e}"
            )
            raise QueueOperationError(
                f"Failed to manage claim keys: {e}", "manage_claim_keys", e
            )
        except Exception as e:
            logger.error(
                f"Error managing claim keys for chat_id={chat_id}, agent_email={agent_email}: {e}"
            )
            raise QueueOperationError(
                f"Failed to manage claim keys: {e}", "manage_claim_keys", e
            )
