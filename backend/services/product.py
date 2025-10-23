import json
from typing import Dict, Any, Optional, List

from redis import Redis

from core.logger import get_logger
from services.data.key_config import KeyConfig

logger = get_logger(__name__)


class ProductService:
    """Service for managing product data in Redis."""

    @staticmethod
    async def get_all_products(redis_client: Redis) -> List[Dict[str, Any]]:
        """Retrieve all products from Redis."""
        products_json = await redis_client.get(KeyConfig.PRODUCTS_LIST)
        return json.loads(products_json) if products_json else []

    @staticmethod
    async def get_product_by_id(
        product_id: str, redis_client: Redis
    ) -> Optional[Dict[str, Any]]:
        """Retrieve a specific product by ID."""
        product_json = await redis_client.hget(
            KeyConfig.PRODUCTS_BY_ID, str(product_id)
        )
        return json.loads(product_json) if product_json else None

    @staticmethod
    async def create_product(product_data: Dict[str, Any], redis_client: Redis) -> bool:
        """Create a new product in Redis."""
        try:
            product_id = str(product_data.get("product_id"))

            if not product_id:
                logger.error("Cannot create product without product_id")
                return False

            # Check if product already exists
            existing_product = await ProductService.get_product_by_id(product_id)
            if existing_product:
                logger.warning(f"Product with ID {product_id} already exists")
                return False

            # Add to products by ID hash
            await redis_client.hset(
                KeyConfig.PRODUCTS_BY_ID, product_id, json.dumps(product_data)
            )

            # Update the products list
            products = await ProductService.get_all_products()
            products.append(product_data)
            await redis_client.set(KeyConfig.PRODUCTS_LIST, json.dumps(products))

            logger.info(f"Successfully created product with ID {product_id}")
            return True

        except Exception as e:
            logger.error(f"Error creating product: {e}", exc_info=True)
            return False

    @staticmethod
    async def update_product(
        product_id: str, product_data: Dict[str, Any], redis_client: Redis
    ) -> bool:
        """Update an existing product in Redis."""
        try:
            product_id = str(product_id)

            # Check if product exists
            existing_product = await ProductService.get_product_by_id(product_id)
            if not existing_product:
                logger.warning(f"Product with ID {product_id} not found")
                return False

            # Ensure we don't change the product ID
            if (
                product_data.get("product_id")
                and str(product_data["product_id"]) != product_id
            ):
                logger.error("Cannot change product ID through update method")
                return False

            # Update product data
            updated_product = {**existing_product, **product_data}
            updated_product["product_id"] = product_id  # Ensure ID stays the same

            # Update in hash
            await redis_client.hset(
                KeyConfig.PRODUCTS_BY_ID, product_id, json.dumps(updated_product)
            )

            # Update in list
            products = await ProductService.get_all_products()
            updated_products = [
                updated_product if str(p.get("product_id")) == product_id else p
                for p in products
            ]
            await redis_client.set(
                KeyConfig.PRODUCTS_LIST, json.dumps(updated_products)
            )

            logger.info(f"Successfully updated product with ID {product_id}")
            return True

        except Exception as e:
            logger.error(f"Error updating product: {e}", exc_info=True)
            return False

    @staticmethod
    async def delete_product(product_id: str, redis_client: Redis) -> bool:
        """Delete a product from Redis."""
        try:
            product_id = str(product_id)

            # Check if product exists
            existing_product = await ProductService.get_product_by_id(product_id)
            if not existing_product:
                logger.warning(f"Product with ID {product_id} not found")
                return False

            # Remove from hash
            await redis_client.hdel(KeyConfig.PRODUCTS_BY_ID, product_id)

            # Remove from list
            products = await ProductService.get_all_products()
            updated_products = [
                p for p in products if str(p.get("product_id")) != product_id
            ]
            await redis_client.set(
                KeyConfig.PRODUCTS_LIST, json.dumps(updated_products)
            )

            logger.info(f"Successfully deleted product with ID {product_id}")
            return True

        except Exception as e:
            logger.error(f"Error deleting product: {e}", exc_info=True)
            return False
