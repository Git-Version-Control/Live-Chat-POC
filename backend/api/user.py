from fastapi import APIRouter, Depends
from typing import Optional, List
from pydantic import BaseModel
from core.dependencies import get_redis_client
from services.user import UserService
from pydantic_models import User, Conversation, UserStatus

router = APIRouter()


class UserResponse(BaseModel):
    users: List[User]


class UserAIChatsResponse(BaseModel):
    chats: List[Conversation]


@router.get("/users", response_model=UserResponse)
async def get_users(status: Optional[UserStatus] = None, redis_client=Depends(get_redis_client)):

    users_data = await UserService.get_all_users(redis_client, status)
    return UserResponse(users=users_data)


@router.get("/users/chats/{user_email}", response_model=UserAIChatsResponse)
async def get_ai_chat_users(user_email: str, redis_client=Depends(get_redis_client)):
    print(user_email)
    chat_data = await UserService.get_chats_for_user(redis_client, user_email)
    return UserAIChatsResponse(chats=chat_data)
