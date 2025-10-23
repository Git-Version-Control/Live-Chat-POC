from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timedelta
from typing import List, Optional
from app.models.schemas import (
    StartChatRequest, ChatResponse, QueueStatusResponse, 
    ChatRequest, QueueInfo, ChatStatus
)
from app.services.queue_manager import queue_manager
from app.services.event_tracker import event_tracker
from app.services.socket_manager import socket_manager
from app.core.config import settings
from app.utils.working_hours import is_working_hours

router = APIRouter()

@router.post("/start", response_model=ChatResponse)
async def start_chat(request: StartChatRequest):
    """
    Start a new chat session
    Scenario 1: During Working Hours & At least one agent is registered for that product
    """
    try:
        # Check working hours
        if not is_working_hours():
            return ChatResponse(
                success=False,
                message="Live chat is currently unavailable. Please try again during working hours.",
                data={"working_hours": f"{settings.WORKING_HOURS_START}:00 - {settings.WORKING_HOURS_END}:00"}
            )
        
        # Check if agents are available for the product
        available_agents = await queue_manager.get_available_agents(request.product_id)
        if not available_agents:
            # Check if any agents are registered for this product (even if offline)
            # For now, we'll assume agents exist. You can enhance this logic.
            pass
        
        # Create chat request
        chat_request = ChatRequest(
            product_id=request.product_id,
            user_email=request.user_email,
            title=request.title,
            description=request.description,
            chat_history=[]
        )
        
        # Track initial events
        await event_tracker.track_event(chat_request.chat_id, "request_raised", "Initial request timestamp")
        await event_tracker.track_event(chat_request.chat_id, "queue_entry", "User added to queue")
        
        # Add to queue
        queue_info = await queue_manager.add_to_queue(chat_request)
        
        # Notify user via Socket.IO if connected
        await socket_manager.notify_user_added_to_queue(chat_request.chat_id, queue_info.dict())
        
        return ChatResponse(
            success=True,
            message="Chat request created successfully. You have been added to the queue.",
            data={
                "chat_id": chat_request.chat_id,
                "queue_info": queue_info.dict(),
                "status_message": settings.CHAT_MESSAGES["chat.queue_added"]
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start chat: {str(e)}")

@router.get("/queue-status/{chat_id}", response_model=QueueStatusResponse)
async def get_queue_status(chat_id: str):
    """Get current queue status for a chat"""
    try:
        queue_info = await queue_manager.get_queue_status(chat_id)
        if not queue_info:
            raise HTTPException(status_code=404, detail="Chat not found in queue")
        
        # Format estimated wait time
        wait_minutes = queue_info.estimated_wait_time // 60
        wait_time_str = f"Approximately {wait_minutes} minutes"
        
        return QueueStatusResponse(
            chat_id=chat_id,
            queue_info=queue_info,
            estimated_wait_time=wait_time_str,
            status_message=f"You are #{queue_info.position} in the queue. {wait_time_str} remaining."
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get queue status: {str(e)}")

@router.get("/chat/{chat_id}")
async def get_chat_details(chat_id: str):
    """Get chat details and history"""
    try:
        chat_data = await queue_manager.get_chat_data(chat_id)
        if not chat_data:
            raise HTTPException(status_code=404, detail="Chat not found")
        
        # Get events timeline
        timeline = await event_tracker.get_chat_timeline(chat_id)
        
        # Get metrics
        metrics = await event_tracker.get_metrics(chat_id)
        
        return ChatResponse(
            success=True,
            message="Chat details retrieved successfully",
            data={
                "chat": chat_data.dict(),
                "timeline": timeline,
                "metrics": metrics.dict() if metrics else None
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get chat details: {str(e)}")

@router.post("/end/{chat_id}")
async def end_chat(chat_id: str, reason: str = "user_requested"):
    """End a chat session"""
    try:
        chat_data = await queue_manager.get_chat_data(chat_id)
        if not chat_data:
            raise HTTPException(status_code=404, detail="Chat not found")
        
        # Remove from queue if still queued
        if chat_data.status == ChatStatus.QUEUED:
            await queue_manager.remove_from_queue(chat_id)
        
        # Complete the chat
        if chat_data.assigned_agent_id:
            await queue_manager.complete_chat(chat_id, chat_data.assigned_agent_id)
        
        # Track completion event
        await event_tracker.track_event(chat_id, "chat_completion", f"Chat ended - {reason}")
        
        return ChatResponse(
            success=True,
            message="Chat ended successfully",
            data={"chat_id": chat_id, "reason": reason}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to end chat: {str(e)}")

@router.get("/working-hours")
async def get_working_hours():
    """Get working hours information"""
    return {
        "working_hours": {
            "start": settings.WORKING_HOURS_START,
            "end": settings.WORKING_HOURS_END,
            "days": settings.WORKING_DAYS,
            "current_status": "open" if is_working_hours() else "closed"
        },
        "current_time": datetime.now().isoformat(),
        "timezone": "UTC"
    }

@router.get("/queue/status")
async def get_global_queue_status():
    """Get global queue status"""
    try:
        queued_chats = await queue_manager.get_queued_chats()
        
        return {
            "queue_length": len(queued_chats),
            "oldest_request": queued_chats[0] if queued_chats else None,
            "average_wait_time": sum(chat.get("waiting_time", 0) for chat in queued_chats) // len(queued_chats) if queued_chats else 0,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get queue status: {str(e)}")

@router.post("/timeout/{chat_id}")
async def handle_queue_timeout(chat_id: str, extend_wait: bool = False):
    """
    Handle queue timeout scenario
    Scenario 1.7: Queue Timeout
    """
    try:
        if extend_wait:
            # User chose to extend wait time
            await event_tracker.track_event(chat_id, "queue_wait_extended", "User chose to extend wait time")
            
            return ChatResponse(
                success=True,
                message="Wait time extended. You will remain in the queue.",
                data={"chat_id": chat_id, "action": "extended"}
            )
        else:
            # User chose to end chat or auto-end due to no response
            await queue_manager.remove_from_queue(chat_id)
            await event_tracker.track_event(chat_id, "queue_timeout", "User removed from queue due to timeout")
            
            return ChatResponse(
                success=True,
                message="Chat ended due to queue timeout.",
                data={"chat_id": chat_id, "action": "ended"}
            )
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to handle timeout: {str(e)}")

@router.get("/metrics/global")
async def get_global_metrics():
    """Get global chat metrics"""
    try:
        metrics = await event_tracker.get_global_metrics()
        return {
            "success": True,
            "data": metrics,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {str(e)}")