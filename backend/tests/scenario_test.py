#!/usr/bin/env python3
"""
Test scenario: Add 3 chats with different behaviors
- 2 chats with product_id 101 
- 1 chat with product_id 102
- Different expiry behaviors: auto-expire, user-extend, auto-expire
"""

import socketio
import asyncio
from datetime import datetime
import sys
import os

# Add the backend path to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

async def scenario_test():
    sio = socketio.AsyncClient()
    
    @sio.event
    async def connect():
        print("✅ Connected to server!")

    @sio.on("queue_added")
    async def on_queue_added(data):
        print(f"📝 QUEUE ADDED: {data}")

    @sio.on("queue_error") 
    async def on_queue_error(data):
        print(f"❌ QUEUE ERROR: {data}")

    @sio.on("chat_expiry_warning")
    async def on_expiry_warning(data):
        chat_id = data.get("chat_id")
        print(f"🚨 EXPIRY WARNING for {chat_id}: {data}")
        
        # Extend only chats with "extend" in the name
        if "extend" in chat_id:
            print(f"🔄 Extending {chat_id}...")
            await sio.emit("extend_chat_session", {
                "chat_id": chat_id,
                "extend": True,
                "additional_minutes": 5
            })
        else:
            print(f"⏹️ Letting {chat_id} expire naturally")

    @sio.on("session_extended")
    async def on_session_extended(data):
        print(f"✅ SESSION EXTENDED: {data}")

    @sio.on("extension_error")
    async def on_extension_error(data):
        print(f"❌ EXTENSION ERROR: {data}")

    try:
        await sio.connect("http://localhost:7779")
        
        # Chat 1: Product 101, will expire (6 minutes, warning at 1 minute)
        chat1 = {
            "chat_id": "scenario-expire-101-001",
            "title": "Will Expire - Product 101",
            "description": "This chat will expire automatically",
            "product": {
                "product_id": 101,
                "product_name": "Product 101",
                "is_ready": True
            },
            "participants": [
                {
                    "id": "user1",
                    "user_email": "user1@example.com",
                    "role": "USER"
                }
            ],
            "messages": [
                {
                    "role": "USER",
                    "content": "Help with Product 101 issue",
                    "message_id": 1,
                    "time_stamp": "2023-10-01T10:00:00Z",
                    "type": "text",
                    "suggestions": None,
                    "citations": None,
                    "is_liked": None
                }
            ],
            "status": "QUEUED",
            "updated_at": datetime.now().isoformat(),
            "customer_satisfaction": None,
            "live_chat_raised_at": None,
            "expiry_minutes": 6,
        }

        # Chat 2: Product 101, will be extended (6 minutes, warning at 1 minute)
        chat2 = {
            "chat_id": "scenario-extend-101-002",
            "title": "Will Extend - Product 101",
            "description": "This chat will be extended by user",
            "product": {
                "product_id": 101,
                "product_name": "Product 101",
                "is_ready": True
            },
            "participants": [
                {
                    "id": "user2",
                    "user_email": "user2@example.com",
                    "role": "USER"
                }
            ],
            "messages": [
                {
                    "role": "USER",
                    "content": "Another Product 101 issue",
                    "message_id": 1,
                    "time_stamp": "2023-10-01T10:05:00Z",
                    "type": "text",
                    "suggestions": None,
                    "citations": None,
                    "is_liked": None
                }
            ],
            "status": "QUEUED",
            "updated_at": datetime.now().isoformat(),
            "customer_satisfaction": None,
            "live_chat_raised_at": None,
            "expiry_minutes": 6
        }

        # Chat 3: Product 102, will expire (7 minutes, warning at 2 minutes)
        chat3 = {
            "chat_id": "scenario-expire-102-003",
            "title": "Will Expire - Product 102",
            "description": "This chat for different product will expire",
            "product": {
                "product_id": 102,
                "product_name": "Product 102",
                "is_ready": True
            },
            "participants": [
                {
                    "id": "user3",
                    "user_email": "user3@example.com",
                    "role": "USER"
                }
            ],
            "messages": [
                {
                    "role": "USER",
                    "content": "Issue with Product 102",
                    "message_id": 1,
                    "time_stamp": "2023-10-01T10:10:00Z",
                    "type": "text",
                    "suggestions": None,
                    "citations": None,
                    "is_liked": None
                }
            ],
            "status": "QUEUED",
            "updated_at": datetime.now().isoformat(),
            "customer_satisfaction": None,
            "live_chat_raised_at": None,
            "expiry_minutes": 7
        }
        
        chats = [chat1, chat2, chat3]
        
        print("📤 Adding 3 scenario chats...")
        print("="*60)
        
        for i, chat in enumerate(chats, 1):
            print(f"📝 Adding Chat {i}: {chat['chat_id']}")
            print(f"   Product: {chat['product']['product_id']}")
            print(f"   Expiry: {chat['expiry_minutes']} minutes")
            print(f"   Behavior: {'Will extend' if 'extend' in chat['chat_id'] else 'Will expire'}")
            
            await sio.emit("join_chat_queue", chat)
            await sio.sleep(1)  # Small delay between adds
            print()
        
        print("✅ All chats added!")
        print("🔍 Monitoring for expiry warnings...")
        print("⏰ Warnings expected:")
        print("   - scenario-expire-101-001: ~5 minutes")
        print("   - scenario-extend-101-002: ~5 minutes (will extend)")
        print("   - scenario-expire-102-003: ~5 minutes")
        print()
        
        # Monitor for 8 minutes to see warnings and extensions
        monitor_time = 8 * 60  # 8 minutes
        print(f"⏳ Monitoring for {monitor_time//60} minutes...")
        
        start_time = asyncio.get_event_loop().time()
        while asyncio.get_event_loop().time() - start_time < monitor_time:
            await sio.sleep(30)  # Check every 30 seconds
            elapsed = int(asyncio.get_event_loop().time() - start_time)
            remaining = (monitor_time - elapsed) // 60
            print(f"⏰ Elapsed: {elapsed//60}m{elapsed%60:02d}s, Remaining: ~{remaining}m")
        
        print("📊 Monitoring complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await sio.disconnect()
        print("👋 Disconnected")

if __name__ == "__main__":
    print("🎭 Chat Expiry Scenario Test")
    print("="*60)
    print("Scenario:")
    print("• Chat 1: Product 101 - Will expire naturally")
    print("• Chat 2: Product 101 - Will be extended by user")
    print("• Chat 3: Product 102 - Will expire naturally")
    print("="*60)
    
    try:
        asyncio.run(scenario_test())
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")