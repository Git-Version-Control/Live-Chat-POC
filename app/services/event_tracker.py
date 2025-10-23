import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from app.core.redis_client import redis_client
from app.models.schemas import ChatEvent, ChatEventLog, ChatMetrics
from app.core.config import settings

class EventTracker:
    def __init__(self):
        self.EVENTS_KEY = "chat_events"
        self.METRICS_KEY = "chat_metrics"
        
    async def initialize(self):
        """Initialize event tracker"""
        print("📊 Event Tracker initialized")
    
    async def track_event(self, chat_id: str, event_type: str, event_message: str = None) -> bool:
        """Track a chat event"""
        try:
            event = ChatEvent(
                event_type=event_type,
                event_message=event_message
            )
            
            # Get existing events
            events_data = await redis_client.hget(self.EVENTS_KEY, chat_id)
            if events_data:
                events_log = json.loads(events_data)
            else:
                events_log = {
                    "chat_id": chat_id,
                    "live_chat_events": []
                }
            
            # Add new event
            event_dict = {
                "event_type": event.event_type,
                "event_timestamp": event.event_timestamp.isoformat(),
                "event_message": event.event_message
            }
            events_log["live_chat_events"].append(event_dict)
            
            # Store updated events
            await redis_client.hset(self.EVENTS_KEY, chat_id, json.dumps(events_log))
            
            # Update metrics
            await self._update_metrics(chat_id, event_type, event.event_timestamp)
            
            print(f"📝 Event tracked: {event_type} for chat {chat_id}")
            return True
            
        except Exception as e:
            print(f"Error tracking event: {e}")
            return False
    
    async def get_events(self, chat_id: str) -> Dict:
        """Get all events for a chat"""
        events_data = await redis_client.hget(self.EVENTS_KEY, chat_id)
        if events_data:
            return json.loads(events_data)
        return {"chat_id": chat_id, "live_chat_events": []}
    
    async def get_metrics(self, chat_id: str) -> Optional[ChatMetrics]:
        """Get calculated metrics for a chat"""
        metrics_data = await redis_client.hget(self.METRICS_KEY, chat_id)
        if metrics_data:
            try:
                metrics_dict = json.loads(metrics_data)
                return ChatMetrics(**metrics_dict)
            except Exception as e:
                print(f"Error parsing metrics: {e}")
                return None
        return None
    
    async def _update_metrics(self, chat_id: str, event_type: str, event_timestamp: datetime):
        """Update calculated metrics based on events"""
        try:
            # Get existing metrics
            metrics_data = await redis_client.hget(self.METRICS_KEY, chat_id)
            if metrics_data:
                metrics = json.loads(metrics_data)
            else:
                metrics = {
                    "chat_id": chat_id,
                    "queue_time": None,
                    "turnaround_time": None,
                    "total_duration": None,
                    "first_response_time": None
                }
            
            # Get all events for calculations
            events = await self.get_events(chat_id)
            events_list = events.get("live_chat_events", [])
            
            # Find specific events
            request_raised_time = None
            queue_entry_time = None
            first_response_time = None
            chat_completion_time = None
            
            for event in events_list:
                timestamp = datetime.fromisoformat(event["event_timestamp"])
                event_type = event["event_type"]
                
                if event_type == "request_raised":
                    request_raised_time = timestamp
                elif event_type == "queue_entry":
                    queue_entry_time = timestamp
                elif event_type == "first_response":
                    first_response_time = timestamp
                elif event_type == "chat_completion":
                    chat_completion_time = timestamp
            
            # Calculate metrics
            if request_raised_time and first_response_time:
                metrics["queue_time"] = int((first_response_time - request_raised_time).total_seconds())
                metrics["first_response_time"] = int((first_response_time - request_raised_time).total_seconds())
            
            if first_response_time and chat_completion_time:
                metrics["turnaround_time"] = int((chat_completion_time - first_response_time).total_seconds())
            
            if request_raised_time and chat_completion_time:
                metrics["total_duration"] = int((chat_completion_time - request_raised_time).total_seconds())
            
            # Store updated metrics
            await redis_client.hset(self.METRICS_KEY, chat_id, json.dumps(metrics))
            
        except Exception as e:
            print(f"Error updating metrics: {e}")
    
    async def get_global_metrics(self, start_date: datetime = None, end_date: datetime = None) -> Dict:
        """Get global metrics across all chats"""
        try:
            all_metrics = await redis_client.hgetall(self.METRICS_KEY)
            
            total_chats = 0
            total_queue_time = 0
            total_turnaround_time = 0
            queue_timeout_count = 0
            completed_chats = 0
            
            for chat_id, metrics_data in all_metrics.items():
                try:
                    metrics = json.loads(metrics_data)
                    total_chats += 1
                    
                    if metrics.get("queue_time"):
                        total_queue_time += metrics["queue_time"]
                    
                    if metrics.get("turnaround_time"):
                        total_turnaround_time += metrics["turnaround_time"]
                        completed_chats += 1
                    
                    # Check for queue timeout events
                    events = await self.get_events(chat_id)
                    for event in events.get("live_chat_events", []):
                        if event["event_type"] == "queue_timeout":
                            queue_timeout_count += 1
                            break
                            
                except Exception as e:
                    continue
            
            # Calculate averages
            avg_queue_time = total_queue_time / total_chats if total_chats > 0 else 0
            avg_turnaround_time = total_turnaround_time / completed_chats if completed_chats > 0 else 0
            queue_timeout_rate = (queue_timeout_count / total_chats * 100) if total_chats > 0 else 0
            
            return {
                "total_chats": total_chats,
                "completed_chats": completed_chats,
                "avg_queue_time_seconds": round(avg_queue_time, 2),
                "avg_turnaround_time_seconds": round(avg_turnaround_time, 2),
                "queue_timeout_count": queue_timeout_count,
                "queue_timeout_rate_percent": round(queue_timeout_rate, 2)
            }
            
        except Exception as e:
            print(f"Error calculating global metrics: {e}")
            return {}
    
    async def get_chat_timeline(self, chat_id: str) -> List[Dict]:
        """Get complete timeline of events for a chat"""
        events = await self.get_events(chat_id)
        timeline = []
        
        for event in events.get("live_chat_events", []):
            timeline.append({
                "event_type": event["event_type"],
                "timestamp": event["event_timestamp"],
                "message": event.get("event_message", ""),
                "formatted_time": datetime.fromisoformat(event["event_timestamp"]).strftime("%Y-%m-%d %H:%M:%S UTC")
            })
        
        # Sort by timestamp
        timeline.sort(key=lambda x: x["timestamp"])
        return timeline
    
    async def cleanup_old_events(self, days_old: int = 30):
        """Clean up events older than specified days"""
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days_old)
            all_events = await redis_client.hgetall(self.EVENTS_KEY)
            
            for chat_id, events_data in all_events.items():
                try:
                    events = json.loads(events_data)
                    filtered_events = []
                    
                    for event in events.get("live_chat_events", []):
                        event_time = datetime.fromisoformat(event["event_timestamp"])
                        if event_time > cutoff_date:
                            filtered_events.append(event)
                    
                    if not filtered_events:
                        # Remove entire event log if no events remain
                        await redis_client.hdel(self.EVENTS_KEY, chat_id)
                        await redis_client.hdel(self.METRICS_KEY, chat_id)
                    else:
                        # Update with filtered events
                        events["live_chat_events"] = filtered_events
                        await redis_client.hset(self.EVENTS_KEY, chat_id, json.dumps(events))
                        
                except Exception as e:
                    continue
                    
            print(f"🧹 Cleaned up events older than {days_old} days")
            
        except Exception as e:
            print(f"Error cleaning up old events: {e}")
    
    async def export_events(self, chat_ids: List[str] = None) -> Dict:
        """Export events for analysis"""
        try:
            if chat_ids:
                # Export specific chats
                export_data = {}
                for chat_id in chat_ids:
                    events = await self.get_events(chat_id)
                    metrics = await self.get_metrics(chat_id)
                    export_data[chat_id] = {
                        "events": events,
                        "metrics": metrics.dict() if metrics else None
                    }
            else:
                # Export all events
                all_events = await redis_client.hgetall(self.EVENTS_KEY)
                export_data = {}
                
                for chat_id, events_data in all_events.items():
                    events = json.loads(events_data)
                    metrics = await self.get_metrics(chat_id)
                    export_data[chat_id] = {
                        "events": events,
                        "metrics": metrics.dict() if metrics else None
                    }
            
            return {
                "export_timestamp": datetime.utcnow().isoformat(),
                "total_chats": len(export_data),
                "data": export_data
            }
            
        except Exception as e:
            print(f"Error exporting events: {e}")
            return {}

event_tracker = EventTracker()