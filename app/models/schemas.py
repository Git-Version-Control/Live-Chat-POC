from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import uuid

class AgentStatus(str, Enum):
    AVAILABLE = "available"
    AWAY = "away"
    BUSY = "busy"
    OFFLINE = "offline"

class ChatStatus(str, Enum):
    PENDING = "pending"
    QUEUED = "queued"
    ASSIGNED = "assigned"
    ACTIVE = "active"
    COMPLETED = "completed"
    EXPIRED = "expired"

class ResolutionStatus(str, Enum):
    RESOLVED = "resolved"
    UNRESOLVED = "unresolved"

class UserStatus(str, Enum):
    WAITING = "waiting"
    CONNECTED = "connected"
    CHATTING = "chatting"
    IDLE = "idle"
    DISCONNECTED = "disconnected"

class ChatMessage(BaseModel):
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    chat_id: str
    sender_id: str
    sender_type: str  # "user" or "agent"
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    is_system_message: bool = False

class ChatEvent(BaseModel):
    event_type: str
    event_timestamp: datetime = Field(default_factory=datetime.utcnow)
    event_message: Optional[str] = None

class ChatRequest(BaseModel):
    chat_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str
    user_email: str
    title: str
    description: str
    chat_history: List[ChatMessage] = []
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    status: ChatStatus = ChatStatus.PENDING
    assigned_agent_id: Optional[str] = None
    queue_position: Optional[int] = None
    user_status: UserStatus = UserStatus.WAITING

class Agent(BaseModel):
    agent_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: str
    status: AgentStatus = AgentStatus.OFFLINE
    current_chats: List[str] = []
    max_concurrent_chats: int = 5
    products: List[str] = []  # Products this agent can handle
    last_seen: datetime = Field(default_factory=datetime.utcnow)

class ChatEventLog(BaseModel):
    chat_id: str
    live_chat_events: List[ChatEvent] = []

class ChatResolution(BaseModel):
    chat_id: str
    status: ResolutionStatus
    completion_time: datetime = Field(default_factory=datetime.utcnow)
    agent_notes: Optional[str] = None

class QueueInfo(BaseModel):
    position: int
    estimated_wait_time: int  # in seconds
    total_queue_length: int

class ChatMetrics(BaseModel):
    chat_id: str
    queue_time: Optional[int] = None  # seconds
    turnaround_time: Optional[int] = None  # seconds
    total_duration: Optional[int] = None  # seconds
    first_response_time: Optional[int] = None  # seconds

# Request/Response Models
class StartChatRequest(BaseModel):
    product_id: str
    user_email: str
    title: str
    description: str
    chat_history: Optional[List[Dict[str, Any]]] = []

class SendMessageRequest(BaseModel):
    chat_id: str
    message: str
    sender_id: str
    sender_type: str

class ClaimChatRequest(BaseModel):
    chat_id: str
    agent_id: str

class UpdateAgentStatusRequest(BaseModel):
    agent_id: str
    status: AgentStatus

class CompleteChatRequest(BaseModel):
    chat_id: str
    agent_id: str
    resolution_status: ResolutionStatus
    agent_notes: Optional[str] = None

class TransferChatRequest(BaseModel):
    chat_id: str
    from_agent_id: str
    to_agent_id: str
    context_note: Optional[str] = None

# Response Models
class ChatResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None

class QueueStatusResponse(BaseModel):
    chat_id: str
    queue_info: QueueInfo
    estimated_wait_time: str
    status_message: str

class AgentDashboardData(BaseModel):
    agent: Agent
    active_chats: List[ChatRequest]
    queued_chats: List[ChatRequest]
    metrics: Dict[str, Any]

# Socket Event Models
class SocketEvent(BaseModel):
    event_type: str
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    chat_id: Optional[str] = None
    user_id: Optional[str] = None
    agent_id: Optional[str] = None