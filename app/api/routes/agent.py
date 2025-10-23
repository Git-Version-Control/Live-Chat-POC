from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from typing import List, Optional
from app.models.schemas import (
    Agent, AgentStatus, ClaimChatRequest, UpdateAgentStatusRequest,
    CompleteChatRequest, TransferChatRequest, ChatResponse, AgentDashboardData
)
from app.services.queue_manager import queue_manager
from app.services.event_tracker import event_tracker
from app.services.socket_manager import socket_manager
from app.core.config import settings

router = APIRouter()

@router.post("/register", response_model=ChatResponse)
async def register_agent(agent: Agent):
    """Register a new agent in the system"""
    try:
        success = await queue_manager.register_agent(agent)
        
        if success:
            await event_tracker.track_event(f"agent_{agent.agent_id}", "agent_registered", f"Agent {agent.name} registered")
            
            return ChatResponse(
                success=True,
                message="Agent registered successfully",
                data={"agent_id": agent.agent_id, "name": agent.name}
            )
        else:
            raise HTTPException(status_code=400, detail="Failed to register agent")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

@router.put("/status", response_model=ChatResponse)
async def update_agent_status(request: UpdateAgentStatusRequest):
    """Update agent status (available, away, busy, offline)"""
    try:
        success = await queue_manager.update_agent_status(request.agent_id, request.status)
        
        if success:
            return ChatResponse(
                success=True,
                message=f"Agent status updated to {request.status.value}",
                data={"agent_id": request.agent_id, "status": request.status.value}
            )
        else:
            raise HTTPException(status_code=404, detail="Agent not found")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update status: {str(e)}")

@router.get("/dashboard/{agent_id}")
async def get_agent_dashboard(agent_id: str):
    """
    Get agent dashboard data
    Agent Dashboard Features: Multi-user handling (WhatsApp-style interface)
    """
    try:
        # Get agent's active chats
        active_chats = await queue_manager.get_agent_chats(agent_id)
        
        # Get queued chats visible to agent
        queued_chats = await queue_manager.get_queued_chats(limit=20)
        
        # Get agent info
        agent_data_str = await queue_manager.redis_client.hget("agents", agent_id)
        if not agent_data_str:
            raise HTTPException(status_code=404, detail="Agent not found")
        
        import json
        agent_data = json.loads(agent_data_str)
        agent_data['last_seen'] = datetime.fromisoformat(agent_data['last_seen'])
        agent = Agent(**agent_data)
        
        # Calculate some basic metrics
        total_active = len(active_chats)
        total_queued = len(queued_chats)
        
        dashboard_data = {
            "agent": agent.dict(),
            "active_chats": [chat.dict() for chat in active_chats],
            "queued_chats": queued_chats,
            "summary": {
                "active_chats_count": total_active,
                "queued_chats_count": total_queued,
                "capacity_used": f"{total_active}/{agent.max_concurrent_chats}",
                "status": agent.status.value
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return ChatResponse(
            success=True,
            message="Dashboard data retrieved successfully",
            data=dashboard_data
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get dashboard: {str(e)}")

@router.post("/claim-chat", response_model=ChatResponse)
async def claim_chat(request: ClaimChatRequest):
    """
    Agent claims a chat from queue
    Scenario 2.2: First Chat of the Day Arrives & 2.3: Multiple Agents Attempt to Claim Same Chat
    """
    try:
        # Check if agent can take more chats
        agent_chats = await queue_manager.get_agent_chats(request.agent_id)
        if len(agent_chats) >= 5:  # Max concurrent chats
            return ChatResponse(
                success=False,
                message="Cannot claim chat: Maximum concurrent chats reached",
                data={"max_chats": 5, "current_chats": len(agent_chats)}
            )
        
        # Attempt to claim the chat
        success = await queue_manager.assign_chat_to_agent(request.chat_id, request.agent_id)
        
        if success:
            # Track event
            await event_tracker.track_event(request.chat_id, "agent_assigned", f"Chat claimed by agent {request.agent_id}")
            
            # Get chat details
            chat_data = await queue_manager.get_chat_data(request.chat_id)
            
            return ChatResponse(
                success=True,
                message="Chat claimed successfully",
                data={
                    "chat_id": request.chat_id,
                    "agent_id": request.agent_id,
                    "chat_details": chat_data.dict() if chat_data else None
                }
            )
        else:
            # Scenario 2.3: Chat was already claimed by another agent
            return ChatResponse(
                success=False,
                message="This chat was already claimed by another agent",
                data={"chat_id": request.chat_id}
            )
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to claim chat: {str(e)}")

@router.post("/complete-chat", response_model=ChatResponse)
async def complete_chat(request: CompleteChatRequest):
    """
    Complete a chat session
    Scenario 1.2: Successful Completion & 2.4: Chat Completion
    """
    try:
        # Verify agent owns this chat
        agent_chats = await queue_manager.get_agent_chats(request.agent_id)
        chat_ids = [chat.chat_id for chat in agent_chats]
        
        if request.chat_id not in chat_ids:
            raise HTTPException(status_code=403, detail="Agent is not assigned to this chat")
        
        # Complete the chat
        success = await queue_manager.complete_chat(request.chat_id, request.agent_id)
        
        if success:
            # Track completion event
            await event_tracker.track_event(
                request.chat_id, 
                "chat_completion", 
                f"Chat completed - {request.resolution_status.value}"
            )
            
            # Store resolution details if needed
            resolution_data = {
                "resolution_status": request.resolution_status.value,
                "agent_notes": request.agent_notes,
                "completed_by": request.agent_id,
                "completion_time": datetime.utcnow().isoformat()
            }
            
            return ChatResponse(
                success=True,
                message="Chat completed successfully",
                data={
                    "chat_id": request.chat_id,
                    "resolution": resolution_data
                }
            )
        else:
            raise HTTPException(status_code=400, detail="Failed to complete chat")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to complete chat: {str(e)}")

@router.post("/transfer-chat", response_model=ChatResponse)
async def transfer_chat(request: TransferChatRequest):
    """
    Transfer chat to another agent
    Scenario 2.7: Agent Switch
    """
    try:
        # Verify source agent owns this chat
        source_chats = await queue_manager.get_agent_chats(request.from_agent_id)
        chat_ids = [chat.chat_id for chat in source_chats]
        
        if request.chat_id not in chat_ids:
            raise HTTPException(status_code=403, detail="Source agent is not assigned to this chat")
        
        # Check if target agent can take more chats
        target_chats = await queue_manager.get_agent_chats(request.to_agent_id)
        if len(target_chats) >= 5:  # Max concurrent chats
            return ChatResponse(
                success=False,
                message="Cannot transfer chat: Target agent has reached maximum concurrent chats",
                data={"target_agent_id": request.to_agent_id}
            )
        
        # Transfer the chat
        success = await queue_manager.transfer_chat(
            request.chat_id, 
            request.from_agent_id, 
            request.to_agent_id
        )
        
        if success:
            # Track transfer events
            await event_tracker.track_event(
                request.chat_id, 
                "agent_switched", 
                f"Chat transferred from {request.from_agent_id} to {request.to_agent_id}"
            )
            
            if request.context_note:
                await event_tracker.track_event(
                    request.chat_id,
                    "switch_context_added",
                    f"Transfer context: {request.context_note}"
                )
            
            return ChatResponse(
                success=True,
                message="Chat transferred successfully",
                data={
                    "chat_id": request.chat_id,
                    "from_agent_id": request.from_agent_id,
                    "to_agent_id": request.to_agent_id,
                    "context_note": request.context_note
                }
            )
        else:
            raise HTTPException(status_code=400, detail="Failed to transfer chat")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to transfer chat: {str(e)}")

@router.get("/available/{product_id}")
async def get_available_agents(product_id: str):
    """Get available agents for a specific product"""
    try:
        agents = await queue_manager.get_available_agents(product_id)
        
        agents_data = []
        for agent in agents:
            agent_chats = await queue_manager.get_agent_chats(agent.agent_id)
            agents_data.append({
                "agent_id": agent.agent_id,
                "name": agent.name,
                "status": agent.status.value,
                "current_chats": len(agent_chats),
                "max_chats": agent.max_concurrent_chats,
                "products": agent.products,
                "last_seen": agent.last_seen.isoformat()
            })
        
        return {
            "success": True,
            "data": {
                "product_id": product_id,
                "available_agents": agents_data,
                "total_available": len(agents_data)
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get available agents: {str(e)}")

@router.get("/queue")
async def get_agent_queue_view():
    """
    Get queue view for agents
    Shows all queued chats with details for agent selection
    """
    try:
        queued_chats = await queue_manager.get_queued_chats(limit=50)
        
        # Enhance with additional details
        enhanced_chats = []
        for chat in queued_chats:
            # Get events to calculate waiting time more accurately
            events = await event_tracker.get_events(chat.get('chat_id', ''))
            
            enhanced_chat = {
                **chat,
                "events_count": len(events.get('live_chat_events', [])),
                "formatted_wait_time": format_wait_time(chat.get('waiting_time', 0))
            }
            enhanced_chats.append(enhanced_chat)
        
        return {
            "success": True,
            "data": {
                "queued_chats": enhanced_chats,
                "total_in_queue": len(enhanced_chats),
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get queue view: {str(e)}")

@router.get("/chat-history/{chat_id}")
async def get_chat_history(chat_id: str, agent_id: str):
    """Get full chat history for an agent"""
    try:
        # Verify agent has access to this chat
        agent_chats = await queue_manager.get_agent_chats(agent_id)
        chat_ids = [chat.chat_id for chat in agent_chats]
        
        if chat_id not in chat_ids:
            raise HTTPException(status_code=403, detail="Agent does not have access to this chat")
        
        # Get chat data
        chat_data = await queue_manager.get_chat_data(chat_id)
        if not chat_data:
            raise HTTPException(status_code=404, detail="Chat not found")
        
        # Get events timeline
        timeline = await event_tracker.get_chat_timeline(chat_id)
        
        return ChatResponse(
            success=True,
            message="Chat history retrieved successfully",
            data={
                "chat": chat_data.dict(),
                "timeline": timeline,
                "agent_id": agent_id
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get chat history: {str(e)}")

def format_wait_time(seconds: int) -> str:
    """Format waiting time in a human-readable format"""
    if seconds < 60:
        return f"{seconds}s"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes}m"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours}h {minutes}m"