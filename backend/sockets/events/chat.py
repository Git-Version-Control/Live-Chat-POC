from datetime import datetime, timezone
from services.chat.queue_manager import ChatQueueManager
from pydantic_models import Conversation, ChatStatus
from services.chat.pubsub_manager import ChatPubSubManager
import core.messages.chat as CHAT
from core.dependencies import get_redis_client
from ..socket_server import sio
from core.logger import get_logger

logger = get_logger("socket-event")
chat_pubsub_manager = ChatPubSubManager()


@sio.on("connect")
async def connect(sid, env):
    logger.info("New Client Connected to This id :" + " " + str(sid))


@sio.on("disconnect")
async def disconnect(sid):
    logger.info("Client Disconnected: " + " " + str(sid))


@sio.on("join-room")
async def handle_join_room(sid: str, data):
    """
    Client emits 'join-room' with room ID to join a specific chat room.
    """
    logger.info(f"User {sid} attempting to join room with data: {data}")
    room_id = data.get("room_id")
    if room_id:
        await sio.enter_room(sid, room_id)
        logger.info(f"User {sid} joined room {room_id}")
    else:
        logger.warning(f"User {sid} attempted to join room without a valid room_id")


@sio.on("join_chat_queue")
async def handle_join_chat_queue(sid: str, data):
    """
    Client emits 'join_chat_queue' with metadata to join chat queue.
    Server pushes to Redis queue and emits response when ready.
    """
    room = data.get("chat_id", "unknown")
    try:
        logger.info(f"\n ===================join_chat_queue event received from {sid}")
        # logger.info(f"Data: {data}")

        def update_chat_request(chat_request: Conversation):
            """
            Update chat request with additional metadata.
            """
            chat_request.live_chat_raised_at = datetime.now(timezone.utc).strftime(
                "%Y-%m-%dT%H:%M:%SZ"
            )
            chat_request.status = ChatStatus.QUEUED
            return chat_request

        # Attempt to get Redis client
        redis_client = await get_redis_client()

        if redis_client:
            try:
                chat_req_obj = Conversation(**data)
                # logger.info(
                #     f"Data validation successful for chat_id: {chat_req_obj.chat_id}"
                # )
                chat_req_obj = update_chat_request(chat_req_obj)
                # logger.info(f"Updated chat request: {chat_req_obj}")

                room = chat_req_obj.chat_id
                sio.enter_room(sid=sid, room=room)
                logger.info(f"User {sid} added to room {room}")

                queue_result = await ChatQueueManager.add_to_queue(
                    chat_request=chat_req_obj,
                    product_id=str(chat_req_obj.product.product_id),
                    redis_client=redis_client,
                )
                # logger.info(f"Queue result: {queue_result}")

                await sio.emit(event="queue_added", data=CHAT.QUEUE_ADDED, room=room)
                logger.info(f"Sent queue_added response to room {room}")

            except Exception as redis_error:
                logger.error(f"Redis error: {redis_error}")
                response = {
                    "status": "success",
                    "message": "Queue request received (Redis unavailable)",
                    "chat_id": data.get("chat_id", "unknown"),
                    "position": 1,
                    "estimated_wait": "2-3 minutes",
                }
                sio.enter_room(sid, room)
                await sio.emit(event="queue_added", data=response, room=room)
                logger.info(f"Sent fallback queue_added response to room {room}")

        else:
            logger.error("Failed to establish Redis connection.")
            # Handle the scenario when Redis client is not available

    except Exception as e:
        logger.error(f"Error in handle_join_queue: {e}")
        await sio.emit("queue_error", {"error": str(e)}, room=room)


@sio.on("extend_chat_session")
async def handle_extend_chat_session(sid: str, data):
    """
    Handle user request to extend chat session.
    Expected data: {"chat_id": "string", "extend": true/false}
    """
    try:
        logger.info(f"extend_chat_session event received from {sid}")
        logger.info(f"Data: {data}")

        chat_id = data.get("chat_id")
        extend = data.get("extend", False)

        if not chat_id:
            await sio.emit(
                "extension_error", {"error": "chat_id is required"}, room=chat_id
            )
            return

        if extend:
            # Extend the session by 30 minutes (default)
            additional_minutes = data.get("additional_minutes", 30)
            success = await chat_pubsub_manager.extend_chat_session(
                chat_id, additional_minutes
            )

            if success:
                await sio.emit(
                    "session_extended",
                    {
                        "chat_id": chat_id,
                        "message": f"Session extended by {additional_minutes} minutes",
                        "additional_minutes": additional_minutes,
                    },
                    room=chat_id,
                )
            else:
                await sio.emit(
                    "extension_error",
                    {
                        "chat_id": chat_id,
                        "error": "Failed to extend session. Session may have already expired.",
                    },
                    room=chat_id,
                )
                logger.warning(f"Failed to extend chat session {chat_id}")
        else:
            # User chose not to extend - session will expire naturally
            await sio.emit(
                "session_not_extended",
                {
                    "chat_id": chat_id,
                    "message": "Session will expire as scheduled. Thank you!",
                },
                room=chat_id,
            )
            logger.info(f"User chose not to extend chat session {chat_id}")

    except Exception as e:
        logger.error(f"Error in handle_extend_chat_session: {e}")
        await sio.emit("extension_error", {"error": str(e)}, room=chat_id)
