class KeyConfig:
    USERS_LIST = "users:list"
    USERS_BY_EMAIL = "user"
    PRODUCTS_LIST = "products:list"
    PRODUCTS_BY_ID = "product"
    CHATS_LIST = "chats:list"
    CHAT_PREFIX = "chat:"
    DATA_LOADED_KEY = "data:loaded"

    @staticmethod
    def get_chat_key(chat_id: str) -> str:
        return f"{KeyConfig.CHAT_PREFIX}{chat_id}"

    @staticmethod
    def get_user_key(user_email: str) -> str:
        return f"{KeyConfig.USERS_BY_EMAIL}:{user_email}"
    
    @staticmethod
    def get_product_key(product_id: str) -> str:
        return f"{KeyConfig.PRODUCTS_BY_ID}:{product_id}"
