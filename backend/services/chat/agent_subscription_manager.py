"""
Agent Queue Subscription Manager using Redis Keyspace Notifications.
Manages agent subscriptions to product queues and automatically notifies agents
of queue changes through Redis keyspace events.
"""

import asyncio
import json
from datetime import datetime, timezone
from typing import Dict, Set, Optional

from config.config import queue_config
from core.logger import get_logger
from infrastructure.redis.client import RedisClient
from .queue_manager import ChatQueueManager

logger = get_logger(f"{__name__}.AgentQueueSubscriptionManager")

class AgentQueueSubscriptionManager:
    """
    Manages agent subscriptions to product queues using Redis keyspace notifications.
    Automatically broadcasts queue changes to subscribed agents.
    """
    
    def __init__(self):
        # Map of agent_email to their accessible product_ids
        self.agent_products: Dict[str, Set[str]] = {}
        # Map of agent_email to their WebSocket sid
        self.agent_sessions: Dict[str, str] = {}
        # Map of product_id to set of subscribed agent_emails
        self.product_agents: Dict[str, Set[str]] = {}
        
        self._keyspace_client = None
        self._redis_client = None
        self._pubsub = None
        self._running = False
        self._sio = None
        self._keyspace_listener_task = None
        
    async def start(self, sio=None):
        """Start the subscription manager and keyspace listener."""
        if self._running:
            return
            
        try:
            if sio is None:
                from sockets.socket_server import sio as default_sio
                self._sio = default_sio
            else:
                self._sio = sio
                
            # Get Redis clients
            self._keyspace_client = await RedisClient.get_pubsub_client("agent_queue_keyspace")
            self._redis_client = await RedisClient.get_client()
            
            # Enable keyspace notifications for list operations
            
            self._running = True
            # Start listening for keyspace events
            self._keyspace_listener_task = asyncio.create_task(self._listen_keyspace_events())
            
            logger.info("AgentQueueSubscriptionManager started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start AgentQueueSubscriptionManager: {e}")
            raise
            
    async def stop(self):
        """Stop the subscription manager."""
        self._running = False
        if self._pubsub:
            await self._pubsub.unsubscribe()
            await self._pubsub.close()
            
        if self._keyspace_client:
            await self._keyspace_client.close()
            
        if self._redis_client:
            await self._redis_client.close()
        
        if self._keyspace_listener_task:
            self._keyspace_listener_task.cancel()
            self._keyspace_listener_task = None
            
        self.agent_products.clear()
        self.agent_sessions.clear()
        self.product_agents.clear()
        
        logger.info("AgentQueueSubscriptionManager stopped")
        logger.info("AgentQueueSubscriptionManager stopped")
        
    async def register_agent(self, agent_email: str, sid: str, product_ids: list):
        """
        Register an agent with their accessible products.
        
        Args:
            agent_email: Agent's email identifier
            sid: WebSocket session ID
            product_ids: List of product IDs the agent can access
        """
        try:
            # Convert to set for faster lookups
            product_set = set(str(pid) for pid in product_ids)
            
            # Remove agent from old product mappings if exists
            if agent_email in self.agent_products:
                self._unregister_agent_products(agent_email)
            
            # Register agent
            self.agent_products[agent_email] = product_set
            self.agent_sessions[agent_email] = sid
            
            # Update product -> agents mapping
            for product_id in product_set:
                if product_id not in self.product_agents:
                    self.product_agents[product_id] = set()
                self.product_agents[product_id].add(agent_email)
            
            logger.info(f"Registered agent {agent_email} for products: {product_set}")
            
            # Send initial queue data to agent
            await self._send_initial_queue_data(agent_email, sid, product_set)
            
        except Exception as e:
            logger.error(f"Failed to register agent {agent_email}: {e}")
            raise
            
    async def unregister_agent(self, agent_email: str):
        """
        Unregister an agent from all subscriptions.
        
        Args:
            agent_email: Agent's email identifier
        """
        try:
            self._unregister_agent_products(agent_email)
            
            if agent_email in self.agent_sessions:
                del self.agent_sessions[agent_email]
                
            logger.info(f"Unregistered agent {agent_email}")
            
        except Exception as e:
            logger.error(f"Failed to unregister agent {agent_email}: {e}")
            
    def _unregister_agent_products(self, agent_email: str):
        """Remove agent from product mappings."""
        if agent_email in self.agent_products:
            for product_id in self.agent_products[agent_email]:
                if product_id in self.product_agents:
                    self.product_agents[product_id].discard(agent_email)
                    if not self.product_agents[product_id]:
                        del self.product_agents[product_id]
            del self.agent_products[agent_email]
            
    async def _send_initial_queue_data(self, agent_email: str, sid: str, product_ids: Set[str]):
        """Send initial queue data for all agent's products."""
        try:
            all_queues = {}
            
            for product_id in product_ids:
                try:
                    queue_items = await ChatQueueManager.get_queue_items(
                        product_id, self._redis_client
                    )
                    all_queues[product_id] = {
                        "queue": queue_items,
                        "queue_length": len(queue_items)
                    }
                except Exception as e:
                    logger.error(f"Error getting initial queue for product {product_id}: {e}")
                    all_queues[product_id] = {
                        "queue": [],
                        "queue_length": 0,
                        "error": str(e)
                    }
            return all_queues
            
        except Exception as e:
            logger.error(f"Failed to send initial queue data to {agent_email}: {e}")
            return None
            
    async def _listen_keyspace_events(self):
        """Listen for Redis keyspace events on queue keys."""
        try:
            self._pubsub = self._keyspace_client.pubsub()
            
            # Subscribe to keyspace events for chat_queue pattern
            pattern = f"__keyspace@0__:{queue_config.QUEUE_PREFIX}:*"
            await self._pubsub.psubscribe(pattern)
            
            logger.info(f"Subscribed to keyspace pattern: {pattern}")
            
            async for message in self._pubsub.listen():
                if not self._running:
                    break
                    
                if message["type"] != "pmessage":
                    continue
                    
                await self._handle_keyspace_event(message)
                
        except Exception as e:
            logger.error(f"Error in keyspace event listener: {e}")
            
    async def _handle_keyspace_event(self, message):
        """
        Handle keyspace events for queue operations.
        
        Args:
            message: Redis pubsub message with format:
            - channel: "__keyspace@0__:chat_queue:product_1"
            - data: operation name like "lpush", "lrem", etc.
        """
        try:
            # Extract operation and key from message
            channel = message["channel"].decode() if isinstance(message["channel"], bytes) else message["channel"]
            operation = message["data"].decode() if isinstance(message["data"], bytes) else message["data"]
            
            # Extract key from channel: "__keyspace@0__:chat_queue:product_1" -> "chat_queue:product_1"
            if not channel.startswith("__keyspace@0__:"):
                return
                
            key = channel[len("__keyspace@0__:"):]
            
            # Check if it's a queue key
            if not key.startswith(queue_config.QUEUE_PREFIX + ":"):
                return
                
            # Extract product_id from key
            product_id = key[len(queue_config.QUEUE_PREFIX) + 1:]
            
            # Only process list operations that affect queue
            relevant_ops = ["lpush", "rpush", "lrem", "lpop", "rpop", "lset", "ltrim"]
            if operation.lower() not in relevant_ops:
                return
                
            # Check if any agents are subscribed to this product
            if product_id not in self.product_agents:
                return
                
            logger.info(f"Queue change detected for product {product_id}: {operation} on key {key}")
            
            # Notify all subscribed agents
            await self._notify_product_agents(product_id)
            
        except Exception as e:
            logger.error(f"Error handling keyspace event: {e}")
            
    async def _notify_product_agents(self, product_id: str):
        """
        Notify all agents subscribed to a product about queue changes.
        
        Args:
            product_id: The product whose queue changed
        """
        try:
            if product_id not in self.product_agents:
                return
                
            # Get current queue data
            queue_items = await ChatQueueManager.get_queue_items(
                product_id, self._redis_client
            )
            
            # Prepare notification data
            notification_data = {
                "product_id": product_id,
                "queue": queue_items,
                "queue_length": len(queue_items),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            # Send to all subscribed agents
            notified_count = 0
            for agent_email in self.product_agents[product_id]:
                if agent_email in self.agent_sessions:
                    sid = self.agent_sessions[agent_email]
                    await self._sio.emit("queue_updated", notification_data, to=sid)
                    notified_count += 1
                    
            logger.info(f"Notified {notified_count} agents about product {product_id} queue change")
            
        except Exception as e:
            logger.error(f"Error notifying agents for product {product_id}: {e}")
            
    def get_agent_products(self, agent_email: str) -> Optional[Set[str]]:
        """Get products accessible by an agent."""
        return self.agent_products.get(agent_email)
        
    def is_agent_authorized(self, agent_email: str, product_id: str) -> bool:
        """Check if agent is authorized for a product."""
        if agent_email not in self.agent_products:
            return False
        return str(product_id) in self.agent_products[agent_email]

    def get_agents_for_product(self, product_id: str) -> Set[str]:
        """Get all agents subscribed to a product."""
        return self.product_agents.get(str(product_id), set())
    
    def get_sid_for_agent(self, agent_email: str) -> Optional[str]:
        """Get WebSocket session ID for an agent."""
        return self.agent_sessions.get(agent_email)
# Global instance
agent_subscription_manager = AgentQueueSubscriptionManager()