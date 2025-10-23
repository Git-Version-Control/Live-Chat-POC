from fastapi import APIRouter, HTTPException
from datetime import datetime, timedelta
from typing import List, Optional
from app.services.queue_manager import queue_manager
from app.services.event_tracker import event_tracker
from app.core.config import settings
from app.models.schemas import ChatResponse

router = APIRouter()

@router.get("/system/status")
async def get_system_status():
    """Get overall system status and health"""
    try:
        # Get Redis status
        redis_status = await queue_manager.redis_client.ping()
        
        # Get queue stats
        queued_chats = await queue_manager.get_queued_chats()
        
        # Get agents stats
        all_agents = await queue_manager.redis_client.hgetall("agents")
        
        online_agents = 0
        available_agents = 0
        total_active_chats = 0
        
        for agent_id, agent_data_str in all_agents.items():
            try:
                import json
                agent_data = json.loads(agent_data_str)
                if agent_data.get('status') in ['available', 'busy']:
                    online_agents += 1
                if agent_data.get('status') == 'available':
                    available_agents += 1
                
                # Count active chats for this agent
                active_chats = await queue_manager.get_agent_chats(agent_id)
                total_active_chats += len(active_chats)
                
            except (json.JSONDecodeError, KeyError):
                continue
        
        # Get global metrics
        global_metrics = await event_tracker.get_global_metrics()
        
        return {
            "system_status": "healthy" if redis_status else "unhealthy",
            "redis_connected": redis_status,
            "timestamp": datetime.utcnow().isoformat(),
            "queue_stats": {
                "total_queued": len(queued_chats),
                "oldest_wait_time": max([chat.get('waiting_time', 0) for chat in queued_chats]) if queued_chats else 0
            },
            "agent_stats": {
                "total_registered": len(all_agents),
                "online": online_agents,
                "available": available_agents,
                "total_active_chats": total_active_chats
            },
            "metrics": global_metrics,
            "working_hours": {
                "start": settings.WORKING_HOURS_START,
                "end": settings.WORKING_HOURS_END,
                "currently_open": datetime.now().hour >= settings.WORKING_HOURS_START and datetime.now().hour < settings.WORKING_HOURS_END
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get system status: {str(e)}")

@router.get("/analytics/dashboard")
async def get_analytics_dashboard(days: int = 7):
    """Get analytics dashboard data for the last N days"""
    try:
        # Get global metrics
        global_metrics = await event_tracker.get_global_metrics()
        
        # Get all chat events for analysis
        all_events = await queue_manager.redis_client.hgetall("chat_events")
        
        # Analyze events by date
        daily_stats = {}
        total_chats_by_status = {"completed": 0, "expired": 0, "active": 0}
        
        for chat_id, events_data in all_events.items():
            try:
                import json
                events = json.loads(events_data)
                
                for event in events.get("live_chat_events", []):
                    event_date = datetime.fromisoformat(event["event_timestamp"]).date()
                    
                    if event_date not in daily_stats:
                        daily_stats[event_date] = {
                            "requests": 0,
                            "completions": 0,
                            "timeouts": 0
                        }
                    
                    if event["event_type"] == "request_raised":
                        daily_stats[event_date]["requests"] += 1
                    elif event["event_type"] == "chat_completion":
                        daily_stats[event_date]["completions"] += 1
                        total_chats_by_status["completed"] += 1
                    elif event["event_type"] == "queue_timeout":
                        daily_stats[event_date]["timeouts"] += 1
                        total_chats_by_status["expired"] += 1
                        
            except (json.JSONDecodeError, KeyError):
                continue
        
        # Convert daily stats to list format
        daily_list = []
        for date, stats in sorted(daily_stats.items()):
            daily_list.append({
                "date": date.isoformat(),
                "requests": stats["requests"],
                "completions": stats["completions"],
                "timeouts": stats["timeouts"],
                "completion_rate": (stats["completions"] / stats["requests"]) * 100 if stats["requests"] > 0 else 0
            })
        
        return {
            "success": True,
            "data": {
                "global_metrics": global_metrics,
                "daily_stats": daily_list[-days:],  # Last N days
                "chat_status_breakdown": total_chats_by_status,
                "analysis_period": f"Last {days} days",
                "generated_at": datetime.utcnow().isoformat()
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get analytics: {str(e)}")

@router.get("/reports/export")
async def export_chat_data(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    include_events: bool = True,
    include_metrics: bool = True
):
    """Export chat data for analysis"""
    try:
        # Parse dates if provided
        start_dt = datetime.fromisoformat(start_date) if start_date else None
        end_dt = datetime.fromisoformat(end_date) if end_date else None
        
        # Get all chat data
        all_chats = await queue_manager.redis_client.hgetall("chat_data")
        export_data = {
            "export_info": {
                "generated_at": datetime.utcnow().isoformat(),
                "start_date": start_date,
                "end_date": end_date,
                "total_chats": 0,
                "filters_applied": bool(start_date or end_date)
            },
            "chats": []
        }
        
        for chat_id, chat_data_str in all_chats.items():
            try:
                import json
                chat_data = json.loads(chat_data_str)
                chat_timestamp = datetime.fromisoformat(chat_data.get('timestamp', ''))
                
                # Apply date filters
                if start_dt and chat_timestamp < start_dt:
                    continue
                if end_dt and chat_timestamp > end_dt:
                    continue
                
                chat_export = {
                    "chat_id": chat_id,
                    "chat_data": chat_data
                }
                
                if include_events:
                    events = await event_tracker.get_events(chat_id)
                    chat_export["events"] = events
                
                if include_metrics:
                    metrics = await event_tracker.get_metrics(chat_id)
                    chat_export["metrics"] = metrics.dict() if metrics else None
                
                export_data["chats"].append(chat_export)
                export_data["export_info"]["total_chats"] += 1
                
            except (json.JSONDecodeError, KeyError):
                continue
        
        return export_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export data: {str(e)}")

@router.post("/maintenance/cleanup")
async def cleanup_old_data(days_old: int = 30):
    """Clean up old chat data and events"""
    try:
        # Cleanup old events
        await event_tracker.cleanup_old_events(days_old)
        
        # Cleanup old chat data
        cutoff_date = datetime.utcnow() - timedelta(days=days_old)
        all_chats = await queue_manager.redis_client.hgetall("chat_data")
        
        deleted_count = 0
        for chat_id, chat_data_str in all_chats.items():
            try:
                import json
                chat_data = json.loads(chat_data_str)
                chat_timestamp = datetime.fromisoformat(chat_data.get('timestamp', ''))
                
                if chat_timestamp < cutoff_date:
                    # Delete chat data
                    await queue_manager.redis_client.hdel("chat_data", chat_id)
                    deleted_count += 1
                    
            except (json.JSONDecodeError, KeyError):
                continue
        
        return ChatResponse(
            success=True,
            message=f"Cleanup completed. Deleted {deleted_count} old chat records.",
            data={
                "deleted_chats": deleted_count,
                "cutoff_date": cutoff_date.isoformat(),
                "days_old": days_old
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cleanup failed: {str(e)}")

@router.get("/config")
async def get_system_config():
    """Get current system configuration"""
    return {
        "working_hours": {
            "start": settings.WORKING_HOURS_START,
            "end": settings.WORKING_HOURS_END,
            "working_days": settings.WORKING_DAYS
        },
        "timeouts": {
            "acceptable_idle_time": settings.ACCEPTABLE_IDLE_TIME,
            "queue_wait_time_threshold": settings.QUEUE_WAIT_TIME_THRESHOLD,
            "agent_response_timeout": settings.AGENT_RESPONSE_TIMEOUT
        },
        "queue_settings": {
            "max_queue_size": settings.MAX_QUEUE_SIZE,
            "max_chats_per_agent": settings.MAX_CHATS_PER_AGENT
        },
        "message_templates": settings.CHAT_MESSAGES,
        "event_types": settings.EVENT_TYPES
    }

@router.put("/config/working-hours")
async def update_working_hours(start_hour: int, end_hour: int, working_days: List[int]):
    """Update working hours configuration"""
    try:
        if not (0 <= start_hour <= 23) or not (0 <= end_hour <= 23):
            raise HTTPException(status_code=400, detail="Hours must be between 0 and 23")
        
        if not all(0 <= day <= 6 for day in working_days):
            raise HTTPException(status_code=400, detail="Working days must be between 0 (Monday) and 6 (Sunday)")
        
        # Update configuration (in a real app, you'd persist this)
        settings.WORKING_HOURS_START = start_hour
        settings.WORKING_HOURS_END = end_hour
        settings.WORKING_DAYS = working_days
        
        return ChatResponse(
            success=True,
            message="Working hours updated successfully",
            data={
                "start_hour": start_hour,
                "end_hour": end_hour,
                "working_days": working_days
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update working hours: {str(e)}")

@router.get("/agents/all")
async def get_all_agents():
    """Get all registered agents with their current status"""
    try:
        all_agents = await queue_manager.redis_client.hgetall("agents")
        agents_list = []
        
        for agent_id, agent_data_str in all_agents.items():
            try:
                import json
                agent_data = json.loads(agent_data_str)
                agent_data['last_seen'] = datetime.fromisoformat(agent_data['last_seen'])
                
                # Get current active chats
                active_chats = await queue_manager.get_agent_chats(agent_id)
                
                agent_info = {
                    **agent_data,
                    "last_seen": agent_data['last_seen'].isoformat(),
                    "current_active_chats": len(active_chats),
                    "active_chat_ids": [chat.chat_id for chat in active_chats]
                }
                agents_list.append(agent_info)
                
            except (json.JSONDecodeError, KeyError):
                continue
        
        return {
            "success": True,
            "data": {
                "agents": agents_list,
                "total_agents": len(agents_list),
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get agents: {str(e)}")