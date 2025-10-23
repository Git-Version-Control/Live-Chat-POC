from datetime import datetime, timezone
from ..socket_server import sio
from core.logger import get_logger
from services.chat.queue_manager import ChatQueueManager
from services.chat.agent_subscription_manager import agent_subscription_manager
from core.dependencies import get_redis_client
import core.messages.chat as CHAT
from pydantic_models import AgentClaimRequest
from services.chat.queue_manager import queue_config

logger = get_logger("agent-socket-events")

# Define constants for error messages
AGENT_EMAIL_REQUIRED = "Agent email is required"
PRODUCT_IDS_REQUIRED = "Product IDs are required"
ACCESS_DENIED = "Access denied for this product"

# Map of chat_id to agent_email for tracking claimed chats
claimed_chats = {}


@sio.on("agent_connect")
async def handle_agent_connect(sid: str, data):
    """
    Agent connects to the system and registers for automatic queue updates.
    """
    try:
        logger.info(f"Agent connection attempt: {sid}")
        agent_email = data.get("agent_email")
        product_ids = data.get("product_ids", [])

        if not agent_email:
            await sio.emit("error", {"message": AGENT_EMAIL_REQUIRED}, to=sid)
            return

        if not product_ids:
            await sio.emit("error", {"message": PRODUCT_IDS_REQUIRED}, to=sid)
            return

        # Register agent with subscription manager
        queued_request=await agent_subscription_manager.register_agent(
            agent_email=agent_email, sid=sid, product_ids=product_ids
        )

        await sio.emit(
            "agent_connected",
            {
                "status": "success",
                "message": f"Agent {agent_email} connected successfully",
                "queued_request": queued_request,
            },
            to=sid,
        )

        logger.info(f"Agent {agent_email} connected for products: {product_ids}")

    except Exception as e:
        logger.error(f"Error in agent_connect: {e}")
        await sio.emit("error", {"message": str(e)}, to=sid)


@sio.on("agent_disconnect")
async def handle_agent_disconnect(sid: str, data):
    """
    Agent disconnects from the system.
    """
    try:
        agent_email = data.get("agent_email")

        if agent_email:
            await agent_subscription_manager.unregister_agent(agent_email)

        logger.info(f"Agent disconnected: {agent_email}")

    except Exception as e:
        logger.error(f"Error in agent_disconnect: {e}")


@sio.on("get_queue")
async def handle_get_queue(sid: str, data):
    """
    Agent requests the current queue for a specific product.
    """
    try:
        product_id = data.get("product_id")
        agent_email = data.get("agent_email")

        if not product_id:
            await sio.emit("error", {"message": "Product ID is required"}, to=sid)
            return

        if not agent_email:
            await sio.emit("error", {"message": AGENT_EMAIL_REQUIRED}, to=sid)
            return

        # Check authorization
        if not agent_subscription_manager.is_agent_authorized(
            agent_email=agent_email, product_id=product_id
        ):
            await sio.emit("error", {"message": ACCESS_DENIED}, to=sid)
            return

        redis_client = await get_redis_client()
        queue_items = await ChatQueueManager.get_queue_items(
            product_id=str(product_id), redis_client=redis_client
        )

        await sio.emit(
            "queue_data",
            {
                "product_id": product_id,
                "queue": queue_items,
                "queue_length": len(queue_items),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
            to=sid,
        )

    except Exception as e:
        logger.error(f"Error in get_queue: {e}")
        await sio.emit("error", {"message": str(e)}, to=sid)


@sio.on("get_all_queues")
async def handle_get_all_queues(sid: str, data):
    """
    Agent requests all queues for their accessible products.
    """
    try:
        agent_email = data.get("agent_email")

        if not agent_email:
            await sio.emit("error", {"message": "Agent email is required"}, to=sid)
            return

        product_ids = agent_subscription_manager.get_agent_products(agent_email)
        if not product_ids:
            await sio.emit("error", {"message": "No products accessible"}, to=sid)
            return

        redis_client = await get_redis_client()
        all_queues = {}
        conversations = []
        for product_id in product_ids:
            try:
                queue_items = await ChatQueueManager.get_queue_items(
                    str(product_id), redis_client
                )
                conversations.extend(queue_items)
                all_queues[str(product_id)] = {
                    "queue": queue_items,
                    "queue_length": len(queue_items),
                }
            except Exception as e:
                logger.error(f"Error getting queue for product {product_id}: {e}")
                all_queues[str(product_id)] = {
                    "queue": [],
                    "queue_length": 0,
                    "error": str(e),
                }

        await sio.emit(
            "agent_conversations",
            {
                "conversations": conversations,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
            to=sid,
        )

    except Exception as e:
        logger.error(f"Error in get_all_queues: {e}")
        await sio.emit("error", {"message": str(e)}, to=sid)


@sio.on("claim_request")
async def handle_claim_request(sid: str, data):
    """
    Agent claims a chat request.
    Updates the request status and notifies the user.
    """
    logger.info("=============== Claim Request Received ===============")
    try:
        claim_request = AgentClaimRequest(**data)
        logger.info(
            f"Agent {claim_request.agent_email} claiming chat {claim_request.chat_id}"
        )

        # Check authorization
        if not agent_subscription_manager.is_agent_authorized(
            claim_request.agent_email, claim_request.product_id
        ):
            await sio.emit("error", {"message": ACCESS_DENIED}, to=sid)
            return

        redis_client = await get_redis_client()

        # Claim the chat request
        success = await ChatQueueManager.claim_request(
            chat_id=claim_request.chat_id,
            product_id=str(claim_request.product_id),
            agent_email=claim_request.agent_email,
            redis_client=redis_client,
        )
        if not success:
            await sio.emit("claim_error", {"message": "Claim failed"}, to=sid)
            return

        # Manage expiry and claim keys
        await ChatQueueManager.manage_claim_keys(
            chat_id=claim_request.chat_id,
            agent_email=claim_request.agent_email,
            redis_client=redis_client,
        )

        # Enter the chat room
        sio.enter_room(sid, claim_request.chat_id)
        logger.info(f"Agent {sid} joined room {claim_request.chat_id}")

        # Notify the agent and user
        await sio.emit(
            "claim_confirmed",
            {
                "status": "success",
                "message": f"Chat {claim_request.chat_id} claimed successfully",
                "chat_id": claim_request.chat_id,
            },
            to=sid,
        )

        # # Ensure acknowledgment of the event
        # ack_received = await sio.call("claim_confirmed_ack", timeout=5, to=sid)
        # if not ack_received:
        #     logger.warning(
        #         f"Acknowledgment not received for claim_confirmed event to {sid}"
        #     )

        await sio.emit(
            "chat_status",
            CHAT.CONNECTING_TO_AGENT,
            room=claim_request.chat_id,
            skip_sid=sid,
        )

    except Exception as e:
        logger.error(f"Error in claim_request: {e}", exc_info=True)
        await sio.emit("claim_error", {"message": str(e)}, to=sid)


@sio.on("start_chat")
async def handle_start_chat(sid: str, data):
    """
    Agent starts the chat with user after claiming.
    """
    try:
        chat_id = data.get("chat_id")

        if not chat_id or chat_id not in claimed_chats:
            await sio.emit(
                "error", {"message": "Invalid chat ID or chat not claimed"}, to=sid
            )
            return

        rooms = sio.rooms(sid)
        if chat_id not in rooms:
            await sio.emit("error", {"message": "Agent not in chat room"}, to=sid)
            return

        redis_client = await get_redis_client()
        await ChatQueueManager.mark_as_connected(chat_id, redis_client)

        # Send chat status to everyone in the room including the agent
        await sio.emit("chat_status", CHAT.AGENT_CONNECTED, room=chat_id, skip_sid=sid)

        await sio.emit(
            "chat_started",
            {
                "status": "success",
                "message": "Chat session started",
                "chat_id": chat_id,
            },
            to=sid,
        )

    except Exception as e:
        logger.error(f"Error in start_chat: {e}")
        await sio.emit("error", {"message": str(e)}, to=sid)


@sio.on("chat_message")
async def handle_chat_message(sid: str, data):
    """
    Handle message exchange between agent and user.
    """
    try:
        chat_id = data.get("chat_id")
        message = data.get("message")
        role = data.get("role")

        if not chat_id or not message:
            return

        # Check if sender is in the room
        rooms = sio.rooms(sid)
        if chat_id not in rooms:
            logger.warning(f"Sender {sid} not in room {chat_id}, adding them to room")
            sio.enter_room(sid, chat_id)

        # Send the message to everyone in the room
        await sio.emit(
            "new_message",
            {
                "chat_id": chat_id,
                "message": message,
                "role": role,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
            room=chat_id,
            skip_sid=sid,
        )

    except Exception as e:
        logger.error(f"Error in chat_message: {e}")

        # # Try to ensure the message gets to at least one recipient if possible
        # try:
        #     if role == "CUSTOMER_SUPPORT" and data.get("agent_email"):
        #         target_sid = active_agents.get(data.get("agent_email"))
        #         if target_sid:
        #             await sio.emit("new_message", {
        #                 "chat_id": chat_id,
        #                 "message": message,
        #                 "role": role,
        #                 "timestamp": datetime.now(timezone.utc).isoformat()
        #             }, to=target_sid)
        # except Exception as fallback_error:
        #     logger.error(f"Failed to send message via fallback: {fallback_error}")
        logger.error(f"Error in chat_message: {e}")
        logger.error(f"Error in chat_message: {e}")
