import json
from typing import Dict, Any, Optional, List

from redis import Redis

from core.logger import get_logger
from services.data.key_config import KeyConfig
from pydantic_models import (
    User,
    ProductOverview,
    Conversation,
    Message,
    Participant,
    UserStatus,
)

logger = get_logger(__name__)


class UserService:
    """Service for managing user data in Redis."""

    @staticmethod
    async def get_all_users(
        redis_client: Redis, status: Optional[UserStatus] = None
    ) -> List[User]:
        users_json = await redis_client.get(KeyConfig.USERS_LIST)
        users_data = json.loads(users_json) if users_json else []

        # Filter by status if provided
        if status:
            users_data = [
                user for user in users_data if user.get("status", "") == status.value
            ]

        users = [
            User(
                user_id=user["user_id"],
                user_email=user["user_email"],
                role=user["role"],
                status=user["status"],
                products=[
                    ProductOverview(
                        product_id=product["product_id"],
                        product_name=product["product_name"],
                    )
                    for product in user.get("products", [])
                ],
            )
            for user in users_data
        ]
        return users

    @staticmethod
    async def get_user_by_email(
        redis_client: Redis, email: str
    ) -> Optional[Dict[str, Any]]:
        """Retrieve a specific user by email."""
        user_json = await redis_client.hget(KeyConfig.USERS_BY_EMAIL, email)
        return json.loads(user_json) if user_json else None

    @staticmethod
    async def create_user(redis_client: Redis, user_data: Dict[str, Any]) -> bool:
        """Create a new user in Redis."""
        try:
            user_email = user_data.get("user_email")

            if not user_email:
                logger.error("Cannot create user without email")
                return False

            # Check if user already exists
            existing_user = await UserService.get_user_by_email(user_email)
            if existing_user:
                logger.warning(f"User with email {user_email} already exists")
                return False

            # Add to users by email hash
            await redis_client.hset(
                KeyConfig.USERS_BY_EMAIL, user_email, json.dumps(user_data)
            )

            # Update the users list
            users = await UserService.get_all_users()
            users.append(user_data)
            await redis_client.set(KeyConfig.USERS_LIST, json.dumps(users))

            logger.info(f"Successfully created user with email {user_email}")
            return True

        except Exception as e:
            logger.error(f"Error creating user: {e}", exc_info=True)
            return False

    @staticmethod
    async def update_user(
        redis_client: Redis, user_email: str, user_data: Dict[str, Any]
    ) -> bool:
        """Update an existing user in Redis."""
        try:
            # Check if user exists
            existing_user = await UserService.get_user_by_email(user_email)
            if not existing_user:
                logger.warning(f"User with email {user_email} not found")
                return False

            # Ensure we don't change the email key
            if user_data.get("user_email") and user_data["user_email"] != user_email:
                logger.error("Cannot change user email through update method")
                return False

            # Update user data
            updated_user = {**existing_user, **user_data}
            updated_user["user_email"] = user_email  # Ensure email stays the same

            # Update in hash
            await redis_client.hset(
                KeyConfig.USERS_BY_EMAIL, user_email, json.dumps(updated_user)
            )

            # Update in list
            users = await UserService.get_all_users()
            updated_users = [
                updated_user if u.get("user_email") == user_email else u for u in users
            ]
            await redis_client.set(KeyConfig.USERS_LIST, json.dumps(updated_users))

            logger.info(f"Successfully updated user with email {user_email}")
            return True

        except Exception as e:
            logger.error(f"Error updating user: {e}", exc_info=True)
            return False

    @staticmethod
    async def delete_user(user_email: str, redis_client: Redis) -> bool:
        """Delete a user from Redis."""
        try:
            # Check if user exists
            existing_user = await UserService.get_user_by_email(
                redis_client, user_email
            )
            if not existing_user:
                logger.warning(f"User with email {user_email} not found")
                return False

            # Remove from hash
            await redis_client.hdel(KeyConfig.USERS_BY_EMAIL, user_email)

            # Remove from list
            users = await UserService.get_all_users()
            updated_users = [u for u in users if u.get("user_email") != user_email]
            await redis_client.set(KeyConfig.USERS_LIST, json.dumps(updated_users))

            logger.info(f"Successfully deleted user with email {user_email}")
            return True

        except Exception as e:
            logger.error(f"Error deleting user: {e}", exc_info=True)
            return False

    @staticmethod
    async def get_chats_from_redis(redis_client: Redis) -> list:
        """Retrieve chats from Redis."""
        chats_json = await redis_client.get(KeyConfig.CHATS_LIST)
        return json.loads(chats_json) if chats_json else []

    @staticmethod
    async def get_chats_for_user(redis_client, user_email: str) -> list:
        """Retrieve all chats for a specific user."""
        chats = await UserService.get_chats_from_redis(redis_client)
        user_chats = []

        for chat in chats:
            participants = chat.get("participants", [])
            for participant in participants:
                if participant.get("user_email") == user_email:
                    user_chats.append(chat)
                    break

        chat_data = [
            Conversation(
                chat_id=chat["chat_id"],
                title=chat["title"],
                description=chat["description"],
                product=ProductOverview(
                    product_id=chat["product"]["product_id"],
                    product_name=chat["product"]["product_name"],
                ),
                participants=[
                    Participant(
                        id=participant["id"],
                        user_email=participant["user_email"],
                        role=participant["role"],
                        status=UserStatus(participant.get("status", "OFFLINE")),
                    )
                    for participant in chat.get("participants", [])
                ],
                messages=[
                    Message(
                        role=message["role"],
                        content=message["content"],
                        message_id=message["message_id"],
                        time_stamp=message["time_stamp"],
                        type=message["type"],
                    )
                    for message in chat.get("messages", [])
                ],
                status=chat.get("status", "product_selected"),
                updated_at=chat.get("updated_at"),
                customer_satisfaction=chat.get("customer_satisfaction"),
                live_chat_raised_at=chat.get("live_chat_raised_at"),
            )
            for chat in user_chats
        ]

        return chat_data
