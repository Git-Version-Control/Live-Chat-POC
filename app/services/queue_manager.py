import json
import asyncio
from datetime import datetime, timedelta
from typing import List, Optional, Dict
from app.core.redis_client import redis_client
from app.models.schemas import ChatRequest, Agent, QueueInfo, ChatStatus, AgentStatus
from app.core.config import settings

class QueueManager:
    def __init__(self):
        self.CHAT_QUEUE_KEY = "chat_queue"
        self.AGENTS_KEY = "agents"
        self.ACTIVE_CHATS_KEY = "active_chats"
        self.CHAT_DATA_KEY = "chat_data"
        self.AGENT_CHATS_KEY = "agent_chats"
        
    async def initialize(self):
        """Initialize queue manager"""
        print("🔄 Queue Manager initialized")
    
    async def add_to_queue(self, chat_request: ChatRequest) -> QueueInfo:
        """Add chat request to queue"""
        chat_data = chat_request.dict()
        chat_data['timestamp'] = chat_data['timestamp'].isoformat()
        
        # Store chat data
        await redis_client.hset(self.CHAT_DATA_KEY, chat_request.chat_id, json.dumps(chat_data))
        
        # Add to queue
        queue_data = {
            "chat_id": chat_request.chat_id,
            "product_id": chat_request.product_id,
            "user_email": chat_request.user_email,
            "timestamp": datetime.utcnow().isoformat(),
            "priority": 1  # Can be enhanced for priority queuing
        }
        
        await redis_client.lpush(self.CHAT_QUEUE_KEY, json.dumps(queue_data))
        
        # Get queue position
        queue_length = await redis_client.llen(self.CHAT_QUEUE_KEY)
        position = queue_length
        
        # Update chat status
        chat_request.status = ChatStatus.QUEUED
        chat_request.queue_position = position
        await self.update_chat_data(chat_request)
        
        return QueueInfo(
            position=position,
            estimated_wait_time=position * 120,  # 2 minutes per position estimate
            total_queue_length=queue_length
        )
    
    async def get_next_chat(self, agent_id: str, product_ids: List[str] = None) -> Optional[ChatRequest]:
        """Get next chat from queue for agent"""
        queue_items = await redis_client.lrange(self.CHAT_QUEUE_KEY, 0, -1)
        
        for i, item in enumerate(queue_items):
            try:
                queue_data = json.loads(item)
                chat_id = queue_data.get('chat_id')
                product_id = queue_data.get('product_id')
                
                # Check if agent can handle this product
                if product_ids and product_id not in product_ids:
                    continue
                
                # Remove from queue
                await redis_client.lrem(self.CHAT_QUEUE_KEY, 1, item)
                
                # Get full chat data
                chat_data_str = await redis_client.hget(self.CHAT_DATA_KEY, chat_id)
                if chat_data_str:
                    chat_data = json.loads(chat_data_str)
                    chat_data['timestamp'] = datetime.fromisoformat(chat_data['timestamp'])
                    chat_request = ChatRequest(**chat_data)
                    
                    # Assign to agent
                    chat_request.assigned_agent_id = agent_id
                    chat_request.status = ChatStatus.ASSIGNED
                    await self.update_chat_data(chat_request)
                    
                    # Add to agent's active chats
                    await redis_client.sadd(f"{self.AGENT_CHATS_KEY}:{agent_id}", chat_id)
                    
                    return chat_request
                    
            except json.JSONDecodeError:
                continue
        
        return None
    
    async def remove_from_queue(self, chat_id: str) -> bool:
        """Remove specific chat from queue"""
        queue_items = await redis_client.lrange(self.CHAT_QUEUE_KEY, 0, -1)
        
        for item in queue_items:
            try:
                queue_data = json.loads(item)
                if queue_data.get('chat_id') == chat_id:
                    await redis_client.lrem(self.CHAT_QUEUE_KEY, 1, item)
                    return True
            except json.JSONDecodeError:
                continue
        
        return False
    
    async def get_queue_status(self, chat_id: str) -> Optional[QueueInfo]:
        """Get queue status for specific chat"""
        queue_items = await redis_client.lrange(self.CHAT_QUEUE_KEY, 0, -1)
        
        for i, item in enumerate(queue_items):
            try:
                queue_data = json.loads(item)
                if queue_data.get('chat_id') == chat_id:
                    queue_length = len(queue_items)
                    position = i + 1
                    
                    return QueueInfo(
                        position=position,
                        estimated_wait_time=position * 120,
                        total_queue_length=queue_length
                    )
            except json.JSONDecodeError:
                continue
        
        return None
    
    async def get_queued_chats(self, limit: int = 50) -> List[Dict]:
        """Get all queued chats for agents"""
        queue_items = await redis_client.lrange(self.CHAT_QUEUE_KEY, 0, limit-1)
        queued_chats = []
        
        for i, item in enumerate(queue_items):
            try:
                queue_data = json.loads(item)
                chat_id = queue_data.get('chat_id')
                
                # Get full chat data
                chat_data_str = await redis_client.hget(self.CHAT_DATA_KEY, chat_id)
                if chat_data_str:
                    chat_data = json.loads(chat_data_str)
                    chat_data['queue_position'] = i + 1
                    chat_data['waiting_time'] = self._calculate_waiting_time(
                        datetime.fromisoformat(queue_data.get('timestamp'))
                    )
                    queued_chats.append(chat_data)
                    
            except (json.JSONDecodeError, KeyError):
                continue
        
        return queued_chats
    
    async def register_agent(self, agent: Agent) -> bool:
        """Register agent in the system"""
        agent_data = agent.dict()
        agent_data['last_seen'] = agent_data['last_seen'].isoformat()
        
        await redis_client.hset(self.AGENTS_KEY, agent.agent_id, json.dumps(agent_data))
        
        # Initialize agent's chat set
        await redis_client.delete(f"{self.AGENT_CHATS_KEY}:{agent.agent_id}")
        
        return True
    
    async def update_agent_status(self, agent_id: str, status: AgentStatus) -> bool:
        """Update agent status"""
        agent_data_str = await redis_client.hget(self.AGENTS_KEY, agent_id)
        if not agent_data_str:
            return False
        
        agent_data = json.loads(agent_data_str)
        agent_data['status'] = status.value
        agent_data['last_seen'] = datetime.utcnow().isoformat()
        
        await redis_client.hset(self.AGENTS_KEY, agent_id, json.dumps(agent_data))
        return True
    
    async def get_available_agents(self, product_id: str = None) -> List[Agent]:
        """Get available agents for a product"""
        all_agents = await redis_client.hgetall(self.AGENTS_KEY)
        available_agents = []
        
        for agent_id, agent_data_str in all_agents.items():
            try:
                agent_data = json.loads(agent_data_str)
                agent_data['last_seen'] = datetime.fromisoformat(agent_data['last_seen'])
                agent = Agent(**agent_data)
                
                if agent.status == AgentStatus.AVAILABLE:
                    if not product_id or product_id in agent.products:
                        # Check current chat load
                        current_chats = await redis_client.smembers(f"{self.AGENT_CHATS_KEY}:{agent_id}")
                        if len(current_chats) < agent.max_concurrent_chats:
                            available_agents.append(agent)
                            
            except (json.JSONDecodeError, KeyError):
                continue
        
        return available_agents
    
    async def assign_chat_to_agent(self, chat_id: str, agent_id: str) -> bool:
        """Assign chat to specific agent"""
        # Get chat data
        chat_data_str = await redis_client.hget(self.CHAT_DATA_KEY, chat_id)
        if not chat_data_str:
            return False
        
        chat_data = json.loads(chat_data_str)
        chat_data['assigned_agent_id'] = agent_id
        chat_data['status'] = ChatStatus.ASSIGNED.value
        
        await redis_client.hset(self.CHAT_DATA_KEY, chat_id, json.dumps(chat_data))
        
        # Add to agent's active chats
        await redis_client.sadd(f"{self.AGENT_CHATS_KEY}:{agent_id}", chat_id)
        
        return True
    
    async def complete_chat(self, chat_id: str, agent_id: str) -> bool:
        """Mark chat as completed"""
        # Update chat status
        chat_data_str = await redis_client.hget(self.CHAT_DATA_KEY, chat_id)
        if not chat_data_str:
            return False
        
        chat_data = json.loads(chat_data_str)
        chat_data['status'] = ChatStatus.COMPLETED.value
        
        await redis_client.hset(self.CHAT_DATA_KEY, chat_id, json.dumps(chat_data))
        
        # Remove from agent's active chats
        await redis_client.srem(f"{self.AGENT_CHATS_KEY}:{agent_id}", chat_id)
        
        return True
    
    async def transfer_chat(self, chat_id: str, from_agent_id: str, to_agent_id: str) -> bool:
        """Transfer chat between agents"""
        # Remove from source agent
        await redis_client.srem(f"{self.AGENT_CHATS_KEY}:{from_agent_id}", chat_id)
        
        # Add to target agent
        await redis_client.sadd(f"{self.AGENT_CHATS_KEY}:{to_agent_id}", chat_id)
        
        # Update chat data
        chat_data_str = await redis_client.hget(self.CHAT_DATA_KEY, chat_id)
        if chat_data_str:
            chat_data = json.loads(chat_data_str)
            chat_data['assigned_agent_id'] = to_agent_id
            await redis_client.hset(self.CHAT_DATA_KEY, chat_id, json.dumps(chat_data))
        
        return True
    
    async def get_agent_chats(self, agent_id: str) -> List[ChatRequest]:
        """Get all active chats for an agent"""
        chat_ids = await redis_client.smembers(f"{self.AGENT_CHATS_KEY}:{agent_id}")
        chats = []
        
        for chat_id in chat_ids:
            chat_data_str = await redis_client.hget(self.CHAT_DATA_KEY, chat_id)
            if chat_data_str:
                try:
                    chat_data = json.loads(chat_data_str)
                    chat_data['timestamp'] = datetime.fromisoformat(chat_data['timestamp'])
                    chats.append(ChatRequest(**chat_data))
                except (json.JSONDecodeError, KeyError):
                    continue
        
        return chats
    
    async def update_chat_data(self, chat_request: ChatRequest):
        """Update chat data in Redis"""
        chat_data = chat_request.dict()
        chat_data['timestamp'] = chat_data['timestamp'].isoformat()
        await redis_client.hset(self.CHAT_DATA_KEY, chat_request.chat_id, json.dumps(chat_data))
    
    async def get_chat_data(self, chat_id: str) -> Optional[ChatRequest]:
        """Get chat data by ID"""
        chat_data_str = await redis_client.hget(self.CHAT_DATA_KEY, chat_id)
        if not chat_data_str:
            return None
        
        try:
            chat_data = json.loads(chat_data_str)
            chat_data['timestamp'] = datetime.fromisoformat(chat_data['timestamp'])
            return ChatRequest(**chat_data)
        except (json.JSONDecodeError, KeyError):
            return None
    
    def _calculate_waiting_time(self, timestamp: datetime) -> int:
        """Calculate waiting time in seconds"""
        return int((datetime.utcnow() - timestamp).total_seconds())
    
    async def cleanup_expired_chats(self):
        """Remove expired chats from queue"""
        queue_items = await redis_client.lrange(self.CHAT_QUEUE_KEY, 0, -1)
        current_time = datetime.utcnow()
        
        for item in queue_items:
            try:
                queue_data = json.loads(item)
                timestamp = datetime.fromisoformat(queue_data.get('timestamp'))
                
                # If chat is older than threshold, mark as expired
                if (current_time - timestamp).total_seconds() > settings.QUEUE_WAIT_TIME_THRESHOLD:
                    chat_id = queue_data.get('chat_id')
                    await redis_client.lrem(self.CHAT_QUEUE_KEY, 1, item)
                    
                    # Update chat status to expired
                    chat_data_str = await redis_client.hget(self.CHAT_DATA_KEY, chat_id)
                    if chat_data_str:
                        chat_data = json.loads(chat_data_str)
                        chat_data['status'] = ChatStatus.EXPIRED.value
                        await redis_client.hset(self.CHAT_DATA_KEY, chat_id, json.dumps(chat_data))
                        
            except (json.JSONDecodeError, KeyError):
                continue

queue_manager = QueueManager()