import asyncio
from datetime import datetime, timedelta
from typing import Dict, List
from app.core.redis_client import redis_client
from app.services.queue_manager import queue_manager
from app.services.event_tracker import event_tracker
from app.services.socket_manager import socket_manager
from app.core.config import settings

class TimeoutHandler:
    def __init__(self):
        self.running = False
        self.check_interval = 30  # Check every 30 seconds
        
    async def start(self):
        """Start the timeout monitoring service"""
        self.running = True
        print("⏰ Timeout Handler started")
        
        while self.running:
            try:
                await self._check_queue_timeouts()
                await self._check_agent_timeouts()
                await self._check_user_idle_timeouts()
                await asyncio.sleep(self.check_interval)
            except Exception as e:
                print(f"Error in timeout handler: {e}")
                await asyncio.sleep(self.check_interval)
    
    async def stop(self):
        """Stop the timeout monitoring service"""
        self.running = False
        print("⏰ Timeout Handler stopped")
    
    async def _check_queue_timeouts(self):
        """
        Check for queue timeouts
        Scenario 1.7: Queue Timeout
        """
        try:
            queued_chats = await queue_manager.get_queued_chats()
            current_time = datetime.utcnow()
            
            for chat in queued_chats:
                try:
                    chat_id = chat.get('chat_id')
                    if not chat_id:
                        continue
                    
                    # Calculate waiting time
                    timestamp_str = chat.get('timestamp')
                    if timestamp_str:
                        chat_timestamp = datetime.fromisoformat(timestamp_str)
                        waiting_time = (current_time - chat_timestamp).total_seconds()
                        
                        # Check if exceeded threshold
                        if waiting_time >= settings.QUEUE_WAIT_TIME_THRESHOLD:
                            await self._handle_queue_timeout(chat_id, waiting_time)
                            
                except Exception as e:
                    print(f"Error checking queue timeout for chat: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error in _check_queue_timeouts: {e}")
    
    async def _handle_queue_timeout(self, chat_id: str, waiting_time: int):
        """Handle a queue timeout event"""
        try:
            # Track timeout event
            await event_tracker.track_event(
                chat_id, 
                "queue_timeout",
                f"Queue wait time exceeded threshold: {waiting_time}s"
            )
            
            # Notify user via socket
            await socket_manager.notify_queue_timeout(chat_id)
            
            # For now, we'll keep the chat in queue but mark the timeout
            # In a real implementation, you might want to:
            # 1. Remove from queue after a certain time
            # 2. Send email notification
            # 3. Create a callback request
            
            print(f"⏰ Queue timeout handled for chat {chat_id} (waited {waiting_time}s)")
            
        except Exception as e:
            print(f"Error handling queue timeout: {e}")
    
    async def _check_agent_timeouts(self):
        """
        Check for agent response timeouts
        Scenario 1.3: Agent Unresponsive
        """
        try:
            # Get all active chats
            all_agents = await redis_client.hgetall("agents")
            
            for agent_id, agent_data_str in all_agents.items():
                try:
                    import json
                    agent_data = json.loads(agent_data_str)
                    
                    if agent_data.get('status') in ['available', 'busy']:
                        active_chats = await queue_manager.get_agent_chats(agent_id)
                        
                        for chat in active_chats:
                            await self._check_agent_response_timeout(chat.chat_id, agent_id)
                            
                except Exception as e:
                    continue
                    
        except Exception as e:
            print(f"Error in _check_agent_timeouts: {e}")
    
    async def _check_agent_response_timeout(self, chat_id: str, agent_id: str):
        """Check if agent hasn't responded within acceptable time"""
        try:
            # Get chat events to find last agent response
            events = await event_tracker.get_events(chat_id)
            current_time = datetime.utcnow()
            
            last_agent_response = None
            last_user_response = None
            
            for event in events.get('live_chat_events', []):
                event_time = datetime.fromisoformat(event['event_timestamp'])
                event_type = event['event_type']
                
                if event_type == 'agent_response':
                    if not last_agent_response or event_time > last_agent_response:
                        last_agent_response = event_time
                elif event_type == 'user_response':
                    if not last_user_response or event_time > last_user_response:
                        last_user_response = event_time
            
            # Check if user responded after agent and agent hasn't replied
            if (last_user_response and 
                (not last_agent_response or last_user_response > last_agent_response)):
                
                time_since_user_message = (current_time - last_user_response).total_seconds()
                
                if time_since_user_message >= settings.AGENT_RESPONSE_TIMEOUT:
                    await self._handle_agent_timeout(chat_id, agent_id, time_since_user_message)
                    
        except Exception as e:
            print(f"Error checking agent timeout: {e}")
    
    async def _handle_agent_timeout(self, chat_id: str, agent_id: str, timeout_duration: int):
        """Handle agent response timeout"""
        try:
            # Track timeout event
            await event_tracker.track_event(
                chat_id,
                "agent_disconnect_unexpected", 
                f"Agent unresponsive for {timeout_duration}s"
            )
            
            # Notify user about agent not responding
            await socket_manager.sio.emit('system_message', {
                'message': settings.CHAT_MESSAGES["chat.agent_not_responding"],
                'timestamp': datetime.utcnow().isoformat()
            }, room=f"chat_{chat_id}")
            
            # You could implement agent reassignment here
            # For now, we'll just log it
            print(f"⏰ Agent timeout: {agent_id} unresponsive in chat {chat_id} for {timeout_duration}s")
            
        except Exception as e:
            print(f"Error handling agent timeout: {e}")
    
    async def _check_user_idle_timeouts(self):
        """
        Check for user idle timeouts
        Scenario 1.1: User Idle Timeout
        """
        try:
            # This would require tracking user activity
            # For now, we'll implement a basic version
            all_chats = await redis_client.hgetall("chat_data")
            current_time = datetime.utcnow()
            
            for chat_id, chat_data_str in all_chats.items():
                try:
                    import json
                    chat_data = json.loads(chat_data_str)
                    
                    if chat_data.get('status') == 'active':
                        await self._check_user_idle(chat_id, current_time)
                        
                except Exception as e:
                    continue
                    
        except Exception as e:
            print(f"Error in _check_user_idle_timeouts: {e}")
    
    async def _check_user_idle(self, chat_id: str, current_time: datetime):
        """Check if user has been idle too long"""
        try:
            events = await event_tracker.get_events(chat_id)
            last_user_activity = None
            
            for event in events.get('live_chat_events', []):
                if event['event_type'] in ['user_response', 'user_connect']:
                    event_time = datetime.fromisoformat(event['event_timestamp'])
                    if not last_user_activity or event_time > last_user_activity:
                        last_user_activity = event_time
            
            if last_user_activity:
                idle_time = (current_time - last_user_activity).total_seconds()
                
                if idle_time >= settings.ACCEPTABLE_IDLE_TIME:
                    await self._handle_user_idle_timeout(chat_id, idle_time)
                    
        except Exception as e:
            print(f"Error checking user idle: {e}")
    
    async def _handle_user_idle_timeout(self, chat_id: str, idle_time: int):
        """Handle user idle timeout"""
        try:
            # Get chat data to find assigned agent
            chat_data = await queue_manager.get_chat_data(chat_id)
            if not chat_data or not chat_data.assigned_agent_id:
                return
            
            # Track timeout event
            await event_tracker.track_event(
                chat_id,
                "user_disconnect_unexpected",
                f"User idle for {idle_time}s - marked as unavailable"
            )
            
            # Notify agent that user is unavailable
            await socket_manager.sio.emit('system_message', {
                'message': settings.CHAT_MESSAGES["chat.user_unavailable"],
                'timestamp': datetime.utcnow().isoformat()
            }, room=f"chat_{chat_id}")
            
            # Complete the chat
            await queue_manager.complete_chat(chat_id, chat_data.assigned_agent_id)
            
            # Track completion
            await event_tracker.track_event(chat_id, "chat_completion", "Chat ended - user unavailable")
            
            print(f"⏰ User idle timeout: {chat_id} marked as unavailable after {idle_time}s")
            
        except Exception as e:
            print(f"Error handling user idle timeout: {e}")
    
    async def handle_technical_glitch(self, chat_id: str, error_details: str):
        """
        Handle technical glitch scenarios
        Scenario 1.4: Technical Glitch (System Issues)
        """
        try:
            # Track technical glitch event
            await event_tracker.track_event(
                chat_id,
                "technical_glitch_detected",
                f"System issue: {error_details}"
            )
            
            # Notify users about technical issues
            await socket_manager.notify_technical_glitch(chat_id)
            
            # End the chat due to technical issues
            chat_data = await queue_manager.get_chat_data(chat_id)
            if chat_data and chat_data.assigned_agent_id:
                await queue_manager.complete_chat(chat_id, chat_data.assigned_agent_id)
            
            # Track completion
            await event_tracker.track_event(chat_id, "chat_completion", "Chat ended - technical glitch")
            
            print(f"🔧 Technical glitch handled for chat {chat_id}: {error_details}")
            
        except Exception as e:
            print(f"Error handling technical glitch: {e}")

timeout_handler = TimeoutHandler()