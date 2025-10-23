from pydantic import BaseModel
from typing import Optional, List, Union, Literal
from datetime import datetime
from enum import Enum


class QueueStatusEnum(Enum):
    HEALTHY = "HEALTHY"
    UNHEALTHY = "UNHEALTHY"
    DEGRADED = "DEGRADED"
    QUEUED = "QUEUED"
    ACTIVE = "ACTIVE"


class Role(Enum):
    USER = "USER"
    CUSTOMER_SUPPORT = "CUSTOMER_SUPPORT"
    ASSISTANT = "ASSISTANT"


class ChatStatus(Enum):
    INITIAL = "INITIAL"
    PRODUCT_SELECTED = "PRODUCT_SELECTED"
    ESCALATED_TO_HUMAN = "ESCALATED_TO_HUMAN"
    RESOLVED = "RESOLVED"
    SWITCHED_PRODUCT = "SWITCHED_PRODUCT"
    CHAT_ENDED_WITHOUT_RESOLUTION = "CHAT_ENDED_WITHOUT_RESOLUTION"
    RAISE_TICKET = "RAISE_TICKET"
    QUEUED = "QUEUED"
    LIVE_CHAT = "LIVE_CHAT"
    EMAIL_SUPPORT = "EMAIL_SUPPORT"
    PUZZLE = "PUZZLE"
    ERROR = "ERROR"


class ProductOverview(BaseModel):
    product_id: int
    product_name: str
    is_ready: Optional[bool] = None


class Citation(BaseModel):
    id: str
    text: str
    page_no: int
    source_title: str
    source_type: Literal["FILE", "WEB"]
    link: Optional[str] = None
    search_score: Optional[float] = None
    server_message_id: Optional[int] = None


class Suggestion(BaseModel):
    suggestion: Optional[str] = None
    suggestionId: Union[str, int]
    action: Optional[
        Literal[
            "PRODUCT_SELECT",
            "LIKE_FEEDBACK",
            "DISLIKE_FEEDBACK",
            "CONTINUE_CHAT",
            "RESOLVED",
            "CLOSE_SESSION_WITHOUT_RESOLUTION",
            "EMAIL_SUPPORT",
            "RAISE_TICKET",
            "LIVE_CHAT",
            "PUZZLE",
        ]
    ] = None
    disabled: Optional[bool] = None


class Message(BaseModel):
    role: str  # ChatRole which is UserRole
    content: str  # Simplified from string | React.ReactNode
    message_id: int
    time_stamp: str
    type: Literal["text", "image", "file", "video", "audio"]
    suggestions: Optional[List[Suggestion]] = None
    citations: Optional[List[Citation]] = None
    is_liked: Optional[Literal["neutral", "positive", "negative"]] = None


class UserStatus(Enum):
    AVAILABLE = "AVAILABLE"
    AWAY = "AWAY"
    BUSY = "BUSY"
    OFFLINE = "OFFLINE"


class Participant(BaseModel):
    id: str
    user_email: str
    role: str  # UserRole
    status: UserStatus = UserStatus.OFFLINE


class Conversation(BaseModel):
    chat_id: str
    title: str
    description: str
    product: ProductOverview
    participants: List[Participant]
    messages: List[Message]
    status: ChatStatus
    updated_at: str
    customer_satisfaction: Optional[float] = None
    live_chat_raised_at: Optional[str] = None
    expiry_minutes: int = 30


# export type AgentStatus = "available" | "away" | "busy" | "offline";


class User(BaseModel):
    user_email: str
    user_id: str
    role: Role
    products: list[ProductOverview]
    status: UserStatus = UserStatus.OFFLINE


class Data(BaseModel):
    users: list[User]
    products: list[ProductOverview]
    chat: list[Conversation]


class ChatEnqueuedResult(BaseModel):
    chat_id: str
    product_id: str
    position: int
    estimated_wait_time: int
    queue_length: int
    timestamp: datetime


class QueueStats(BaseModel):
    product_id: str
    queue_length: int
    estimated_wait_time: int
    max_queue_size: int
    queue_utilization: float
    oldest_request_timestamp: Optional[datetime]
    timestamp: datetime
    status: str
    error: Optional[str] = None


Chat = Conversation


class AgentClaimRequest(BaseModel):
    chat_id: str
    product_id: int  # or str, depending on how it's used
    agent_email: str
