import json
from infrastructure.redis.client import RedisClient
from core.logger import get_logger
from services.data.key_config import KeyConfig

logger = get_logger(__name__)


class InitialData:
    """Class to handle loading initial data from JSON file into Redis."""

    @staticmethod
    async def load_data(
        json_file_path: str = "data.json", force_reload: bool = False
    ) -> bool:
        """
        Load data from JSON file into Redis.

        Args:
            json_file_path: Path to the JSON file
            force_reload: If True, will reload data even if it exists in Redis

        Returns:
            bool: True if data was loaded successfully
        """
        try:
            redis_client = await RedisClient.get_client("data_loader")

            # Check if data already exists in Redis
            if not force_reload and await redis_client.exists(
                KeyConfig.DATA_LOADED_KEY
            ):
                logger.info(
                    "Data already loaded in Redis. Set force_reload=True to reload."
                )
                return True

            with open(json_file_path, "r") as file:
                data = json.load(file)

            users_data = data.get("users", [])
            products_data = data.get("products", [])
            chats_data = data.get("chats", [])

            await InitialData._store_users(redis_client, users_data)

            await InitialData._store_products(redis_client, products_data)

            await InitialData._store_chats(redis_client, chats_data)

            await redis_client.set(KeyConfig.DATA_LOADED_KEY, "true", ex=86400)

            logger.info(f"Successfully loaded data from {json_file_path} into Redis")
            return True

        except Exception as e:
            logger.error(f"Error loading data into Redis: {e}", exc_info=True)
            return False

    @staticmethod
    async def _store_users(redis_client, users_data: list) -> None:
        """Store users data in Redis."""
        # Clear existing users data
        await redis_client.delete(KeyConfig.USERS_LIST)
        await redis_client.delete(KeyConfig.USERS_BY_EMAIL)

        # Store all users as a list
        if users_data:
            await redis_client.set(KeyConfig.USERS_LIST, json.dumps(users_data))

        # Store users by email for quick lookup
        for user in users_data:
            user_email = user.get("user_email")
            if user_email:
                await redis_client.set(
                    KeyConfig.get_user_key(user_email), json.dumps(user)
                )

    @staticmethod
    async def _store_products(redis_client, products_data: list) -> None:
        """Store products data in Redis."""
        # Clear existing products data
        await redis_client.delete(KeyConfig.PRODUCTS_LIST)
        await redis_client.delete(KeyConfig.PRODUCTS_BY_ID)

        # Store all products as a list
        if products_data:
            await redis_client.set(KeyConfig.PRODUCTS_LIST, json.dumps(products_data))

        # Store products by ID for quick lookup
        for product in products_data:
            product_id = str(product.get("product_id"))
            if product_id:
                await redis_client.set(
                    KeyConfig.get_product_key(product_id), json.dumps(product)
                )

    @staticmethod
    async def _store_chats(redis_client, chats_data: list) -> None:
        """Store chats data in Redis."""
        # Clear existing chats data
        await redis_client.delete(KeyConfig.CHATS_LIST)

        # Store all chats as a list
        if chats_data:
            await redis_client.set(KeyConfig.CHATS_LIST, json.dumps(chats_data))

        # Store individual chats by ID
        for chat in chats_data:
            chat_id = chat.get("chat_id")
            if chat_id:
                await redis_client.set(
                    KeyConfig.get_chat_key(chat_id), json.dumps(chat)
                )
