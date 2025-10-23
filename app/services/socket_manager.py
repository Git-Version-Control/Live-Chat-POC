import asyncio
import json
from datetime import datetime
from typing import Dict, List, Optional
import socketio
from app.models.schemas import ChatMessage, SocketEvent, ChatRequest, Agent
from app.services.queue_manager import queue_manager
from app.services.event_tracker import event_tracker
from app.core.config import settings

class SocketManager:
    def __init__(self):
        self.sio: Optional[socketio.AsyncServer] = None
        self.connected_users: Dict[str, str] = {}  # chat_id -> socket_id
        self.connected_agents: Dict[str, str] = {}  # agent_id -> socket_id
        self.agent_rooms: Dict[str, str] = {}  # agent_id -> room_id
        
    async def initialize(self, sio: socketio.AsyncServer):
        """Initialize socket manager with socketio server instance"""
        self.sio = sio
        await self._register_handlers()
        print("🔌 Socket Manager initialized")
    
    async def _register_handlers(self):
        """Register all socket event handlers"""
        
        @self.sio.event
        async def connect(sid, environ):
            print(f"👤 Client connected: {sid}")
            await self.sio.emit('connected', {'message': 'Connected to live chat system'}, room=sid)
        
        @self.sio.event
        async def disconnect(sid):
            print(f"👋 Client disconnected: {sid}")
            await self._handle_disconnect(sid)
        
        @self.sio.event
        async def join_user_room(sid, data):
            """User joins their chat room"""
            try:
                chat_id = data.get('chat_id')
                user_email = data.get('user_email')
                
                if not chat_id or not user_email:
                    await self.sio.emit('error', {'message': 'Missing chat_id or user_email'}, room=sid)
                    return
                
                # Join user to their chat room
                await self.sio.enter_room(sid, f"chat_{chat_id}")
                self.connected_users[chat_id] = sid
                
                print(f"👤 User {user_email} joined chat room: chat_{chat_id}")
                
                # Emit join confirmation
                await self.sio.emit('room_joined', {
                    'chat_id': chat_id,
                    'room': f"chat_{chat_id}",
                    'message': 'Successfully joined chat room'
                }, room=sid)
                
            except Exception as e:
                print(f"Error in join_user_room: {e}")
                await self.sio.emit('error', {'message': 'Failed to join room'}, room=sid)
        
        @self.sio.event
        async def join_agent_room(sid, data):
            """Agent joins the system"""
            try:
                agent_id = data.get('agent_id')
                
                if not agent_id:
                    await self.sio.emit('error', {'message': 'Missing agent_id'}, room=sid)
                    return
                
                # Join agent to general agent room
                await self.sio.enter_room(sid, "agents")
                self.connected_agents[agent_id] = sid
                self.agent_rooms[agent_id] = "agents"
                
                # Update agent status to available
                await queue_manager.update_agent_status(agent_id, "available")
                
                print(f"👨‍💼 Agent {agent_id} joined agent room")
                
                # Send agent dashboard data
                dashboard_data = await self._get_agent_dashboard_data(agent_id)
                await self.sio.emit('agent_dashboard_update', dashboard_data, room=sid)
                
                # Notify other agents
                await self.sio.emit('agent_status_update', {
                    'agent_id': agent_id,
                    'status': 'available',
                    'timestamp': datetime.utcnow().isoformat()
                }, room="agents")
                
            except Exception as e:
                print(f"Error in join_agent_room: {e}")
                await self.sio.emit('error', {'message': 'Failed to join agent room'}, room=sid)
        
        @self.sio.event
        async def send_message(sid, data):
            """Handle message sending"""
            try:
                chat_id = data.get('chat_id')
                message = data.get('message')
                sender_id = data.get('sender_id')
                sender_type = data.get('sender_type')  # 'user' or 'agent'
                
                if not all([chat_id, message, sender_id, sender_type]):
                    await self.sio.emit('error', {'message': 'Missing required fields'}, room=sid)
                    return
                
                # Create message object
                chat_message = ChatMessage(
                    chat_id=chat_id,
                    sender_id=sender_id,
                    sender_type=sender_type,
                    message=message
                )
                
                # Store message (you might want to implement message storage)
                await self._store_message(chat_message)
                
                # Emit message to chat room
                await self.sio.emit('new_message', {
                    'message_id': chat_message.message_id,
                    'chat_id': chat_id,
                    'sender_id': sender_id,
                    'sender_type': sender_type,
                    'message': message,
                    'timestamp': chat_message.timestamp.isoformat()
                }, room=f"chat_{chat_id}")
                
                # Track event
                if sender_type == 'agent':
                    # Check if this is first response
                    chat_data = await queue_manager.get_chat_data(chat_id)
                    if chat_data:
                        await event_tracker.track_event(chat_id, "agent_response", "Agent sent message")
                        
                        # Check for first response
                        events = await event_tracker.get_events(chat_id)
                        has_first_response = any(e['event_type'] == 'first_response' for e in events.get('live_chat_events', []))
                        if not has_first_response:
                            await event_tracker.track_event(chat_id, "first_response", "Agent provided first response")
                else:
                    await event_tracker.track_event(chat_id, "user_response", "User replied to agent")
                
                print(f"💬 Message sent in chat {chat_id} by {sender_type} {sender_id}")
                
            except Exception as e:
                print(f"Error in send_message: {e}")
                await self.sio.emit('error', {'message': 'Failed to send message'}, room=sid)
        
        @self.sio.event
        async def claim_chat(sid, data):
            """Agent claims a chat from queue"""
            try:
                chat_id = data.get('chat_id')
                agent_id = data.get('agent_id')
                
                if not chat_id or not agent_id:
                    await self.sio.emit('error', {'message': 'Missing chat_id or agent_id'}, room=sid)
                    return
                
                # Attempt to claim chat
                success = await queue_manager.assign_chat_to_agent(chat_id, agent_id)
                
                if success:
                    # Join agent to chat room
                    await self.sio.enter_room(sid, f"chat_{chat_id}")
                    
                    # Notify user that agent is connecting
                    user_sid = self.connected_users.get(chat_id)
                    if user_sid:
                        await self.sio.emit('system_message', {
                            'message': settings.CHAT_MESSAGES["chat.connecting_to_agent"],
                            'timestamp': datetime.utcnow().isoformat()
                        }, room=user_sid)
                        
                        # After a short delay, notify that agent is connected
                        await asyncio.sleep(1)
                        await self.sio.emit('system_message', {
                            'message': settings.CHAT_MESSAGES["chat.agent_connected"],
                            'timestamp': datetime.utcnow().isoformat()
                        }, room=f"chat_{chat_id}")
                    
                    # Track event
                    await event_tracker.track_event(chat_id, "agent_assigned", f"Chat claimed by agent {agent_id}")
                    
                    # Update all agents' dashboards
                    await self._broadcast_queue_update()
                    
                    await self.sio.emit('chat_claimed', {
                        'chat_id': chat_id,
                        'agent_id': agent_id,
                        'success': True
                    }, room=sid)
                    
                    print(f"✅ Chat {chat_id} claimed by agent {agent_id}")
                    
                else:
                    await self.sio.emit('chat_claim_failed', {
                        'chat_id': chat_id,
                        'message': 'Chat already claimed by another agent'
                    }, room=sid)
                
            except Exception as e:
                print(f"Error in claim_chat: {e}")
                await self.sio.emit('error', {'message': 'Failed to claim chat'}, room=sid)
        
        @self.sio.event
        async def complete_chat(sid, data):
            """Agent completes a chat"""
            try:
                chat_id = data.get('chat_id')
                agent_id = data.get('agent_id')
                resolution_status = data.get('resolution_status', 'resolved')
                agent_notes = data.get('agent_notes', '')
                
                if not chat_id or not agent_id:
                    await self.sio.emit('error', {'message': 'Missing chat_id or agent_id'}, room=sid)
                    return
                
                # Complete chat
                success = await queue_manager.complete_chat(chat_id, agent_id)
                
                if success:
                    # Track completion event
                    await event_tracker.track_event(chat_id, "chat_completion", 
                                                  f"Chat ended - {resolution_status}")
                    
                    # Notify user
                    await self.sio.emit('chat_completed', {
                        'chat_id': chat_id,
                        'resolution_status': resolution_status,
                        'message': 'Chat has been completed. Thank you!'
                    }, room=f"chat_{chat_id}")
                    
                    # Update agent dashboard
                    dashboard_data = await self._get_agent_dashboard_data(agent_id)
                    await self.sio.emit('agent_dashboard_update', dashboard_data, room=sid)
                    
                    print(f"✅ Chat {chat_id} completed by agent {agent_id}")
                    
                else:
                    await self.sio.emit('error', {'message': 'Failed to complete chat'}, room=sid)
                
            except Exception as e:
                print(f"Error in complete_chat: {e}")
                await self.sio.emit('error', {'message': 'Failed to complete chat'}, room=sid)
        
        @self.sio.event
        async def typing_start(sid, data):
            """Handle typing indicator start"""
            chat_id = data.get('chat_id')
            sender_id = data.get('sender_id')
            sender_type = data.get('sender_type')
            
            if chat_id and sender_id:
                await self.sio.emit('typing_start', {
                    'chat_id': chat_id,
                    'sender_id': sender_id,
                    'sender_type': sender_type
                }, room=f"chat_{chat_id}")
        
        @self.sio.event
        async def typing_stop(sid, data):
            """Handle typing indicator stop"""
            chat_id = data.get('chat_id')
            sender_id = data.get('sender_id')
            sender_type = data.get('sender_type')
            
            if chat_id and sender_id:
                await self.sio.emit('typing_stop', {
                    'chat_id': chat_id,
                    'sender_id': sender_id,
                    'sender_type': sender_type
                }, room=f"chat_{chat_id}")
        
        @self.sio.event
        async def agent_status_update(sid, data):
            """Update agent status"""
            try:
                agent_id = data.get('agent_id')
                status = data.get('status')
                
                if not agent_id or not status:
                    await self.sio.emit('error', {'message': 'Missing agent_id or status'}, room=sid)
                    return
                
                await queue_manager.update_agent_status(agent_id, status)
                
                # Broadcast status update to all agents
                await self.sio.emit('agent_status_update', {
                    'agent_id': agent_id,
                    'status': status,
                    'timestamp': datetime.utcnow().isoformat()
                }, room="agents")
                
            except Exception as e:
                print(f"Error in agent_status_update: {e}")
                await self.sio.emit('error', {'message': 'Failed to update status'}, room=sid)
    
    async def _handle_disconnect(self, sid: str):
        """Handle client disconnection"""
        # Find and remove from connected users
        chat_id_to_remove = None
        for chat_id, socket_id in self.connected_users.items():
            if socket_id == sid:
                chat_id_to_remove = chat_id
                break
        
        if chat_id_to_remove:
            del self.connected_users[chat_id_to_remove]
            # Track unexpected disconnect
            await event_tracker.track_event(chat_id_to_remove, "user_disconnect_unexpected", 
                                          "User disconnected unexpectedly")
        
        # Find and remove from connected agents
        agent_id_to_remove = None
        for agent_id, socket_id in self.connected_agents.items():
            if socket_id == sid:
                agent_id_to_remove = agent_id
                break
        
        if agent_id_to_remove:
            del self.connected_agents[agent_id_to_remove]
            if agent_id_to_remove in self.agent_rooms:
                del self.agent_rooms[agent_id_to_remove]
            
            # Update agent status to offline
            await queue_manager.update_agent_status(agent_id_to_remove, "offline")
            
            # Notify other agents
            await self.sio.emit('agent_status_update', {
                'agent_id': agent_id_to_remove,
                'status': 'offline',
                'timestamp': datetime.utcnow().isoformat()
            }, room="agents")
    
    async def _store_message(self, message: ChatMessage):
        """Store message in Redis"""
        # You can implement message storage logic here
        # For now, we'll just track it as an event
        pass
    
    async def _get_agent_dashboard_data(self, agent_id: str) -> dict:
        """Get dashboard data for agent"""
        try:
            # Get agent's active chats
            active_chats = await queue_manager.get_agent_chats(agent_id)
            
            # Get queued chats
            queued_chats = await queue_manager.get_queued_chats()
            
            return {
                'agent_id': agent_id,
                'active_chats': [chat.dict() for chat in active_chats],
                'queued_chats': queued_chats,
                'queue_count': len(queued_chats),
                'active_count': len(active_chats)
            }
        except Exception as e:
            print(f"Error getting agent dashboard data: {e}")
            return {'agent_id': agent_id, 'error': str(e)}
    
    async def _broadcast_queue_update(self):
        """Broadcast queue updates to all agents"""
        try:
            queued_chats = await queue_manager.get_queued_chats()
            await self.sio.emit('queue_update', {
                'queued_chats': queued_chats,
                'queue_count': len(queued_chats),
                'timestamp': datetime.utcnow().isoformat()
            }, room="agents")
        except Exception as e:
            print(f"Error broadcasting queue update: {e}")
    
    async def notify_user_added_to_queue(self, chat_id: str, queue_info: dict):
        """Notify user they've been added to queue"""
        user_sid = self.connected_users.get(chat_id)
        if user_sid:
            await self.sio.emit('queue_status', {
                'message': settings.CHAT_MESSAGES["chat.queue_added"],
                'queue_info': queue_info,
                'timestamp': datetime.utcnow().isoformat()
            }, room=user_sid)
    
    async def notify_queue_timeout(self, chat_id: str):
        """Notify user of queue timeout"""
        user_sid = self.connected_users.get(chat_id)
        if user_sid:
            await self.sio.emit('queue_timeout', {
                'message': settings.CHAT_MESSAGES["chat.queue_timeout"],
                'timestamp': datetime.utcnow().isoformat()
            }, room=user_sid)
    
    async def notify_technical_glitch(self, chat_id: str):
        """Notify user of technical glitch"""
        await self.sio.emit('technical_glitch', {
            'message': settings.CHAT_MESSAGES["chat.technical_glitch"],
            'timestamp': datetime.utcnow().isoformat()
        }, room=f"chat_{chat_id}")

socket_manager = SocketManager()