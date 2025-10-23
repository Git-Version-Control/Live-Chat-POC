"""
Test script for keyspace notification-based agent queue updates.
Verifies that Redis keyspace events trigger automatic WebSocket notifications.
"""

import asyncio
import socketio
from datetime import datetime, timezone
import json
import uuid

class TestKeyspaceQueueUpdates:
    def __init__(self):
        self.sio = socketio.AsyncClient()
        self.notifications_received = []
        self.test_results = {
            'queue_removal': False,
            'expiry_listener_disabled': False,
            'agent_joined_room': False,
            'claim_successful': False
        }
        self.setup_event_handlers()
        
    def setup_event_handlers(self):
        @self.sio.on('agent_connected')
        async def on_agent_connected(data):
            print(f"✅ Agent connected: {data}")
            
        @self.sio.on('initial_queue_data')
        async def on_initial_queue_data(data):
            print(f"📊 Initial queue data received: {len(data['queues'])} products")
            for product_id, queue_info in data['queues'].items():
                print(f"  - Product {product_id}: {queue_info['queue_length']} items")
            
        @self.sio.on('queue_updated')
        async def on_queue_updated(data):
            print(f"🔄 KEYSPACE NOTIFICATION: Product {data['product_id']}, New length: {data['queue_length']}")
            self.notifications_received.append({
                'product_id': data['product_id'],
                'queue_length': data['queue_length'],
                'timestamp': data['timestamp']
            })
            
        @self.sio.on('queue_added')
        async def on_queue_added(data):
            print(f"✅ Queue Added: {data}")
            
        @self.sio.on('queue_error')
        async def on_queue_error(data):
            print(f"❌ Queue Error: {data}")
            
        @self.sio.on('claim_confirmed')
        async def on_claim_confirmed(data):
            print(f"✅ Claim confirmed: {data}")
            self.test_results['claim_successful'] = True
            
        @self.sio.on('error')
        async def on_error(data):
            print(f"❌ Error: {data}")
            
    async def test_agent_connection_with_keyspace(self):
        """Test agent connection and keyspace subscription"""
        try:
            print("🔌 Connecting to WebSocket server...")
            await self.sio.connect('http://localhost:7779', socketio_path='/socket.io/')
            
            # Connect agent with multiple products
            agent_data = {
                "agent_email": "keyspace.test@example.com",
                "product_ids": ["101", "102"]
            }
            
            print(f"👤 Connecting agent with keyspace subscriptions: {agent_data}")
            await self.sio.emit('agent_connect', agent_data)
            
            # Wait for connection and initial data
            await asyncio.sleep(3)
            
            return True
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            return False
            
    async def simulate_queue_changes(self):
        """Simulate queue changes by using join_chat_queue socket events"""
        try:
            print("🔧 Simulating realistic queue operations using join_chat_queue events...")
            
            current_time = datetime.now(timezone.utc).isoformat()
            
            # Create multiple realistic test chat scenarios
            test_chat_scenarios = [
                {
                    "chat_id": "c002e8f4-8b6d-4d3a-9f1a-2a6b8e8f4c02",
                    "title": "Apollo Power Issues",
                    "description": "Device not powering on after charging",
                    "product": {"product_id": "101", "product_name": "Apollo"},
                    "participants": [
                        {"id": str(uuid.uuid4()), "user_email": "customer1@example.com", "role": "USER"}
                    ],
                    "messages": [
                        {
                            "role": "USER",
                            "content": "My Apollo device won't turn on. I've tried charging it overnight.",
                            "message_id": 1,
                            "time_stamp": current_time,
                            "type": "text"
                        }
                    ],
                    "status": "PRODUCT_SELECTED",
                    "updated_at": current_time,
                    "customer_satisfaction": None,
                    "live_chat_raised_at": current_time,
                    "expiry_minutes": 30
                },
                {
                    "chat_id": str(uuid.uuid4()),
                    "title": "Hades Overheating Problem",
                    "description": "Device gets extremely hot during use",
                    "product": {"product_id": "102", "product_name": "Hades"},
                    "participants": [
                        {"id": str(uuid.uuid4()), "user_email": "customer2@example.com", "role": "USER"}
                    ],
                    "messages": [
                        {
                            "role": "USER",
                            "content": "My Hades device is overheating after 10 minutes of use. Is this normal?",
                            "message_id": 1,
                            "time_stamp": current_time,
                            "type": "text"
                        }
                    ],
                    "status": "PRODUCT_SELECTED",
                    "updated_at": current_time,
                    "customer_satisfaction": None,
                    "live_chat_raised_at": current_time,
                    "expiry_minutes": 30
                },
                {
                    "chat_id": str(uuid.uuid4()),
                    "title": "Apollo Connectivity Issues",
                    "description": "Unable to connect to mobile app",
                    "product": {"product_id": "101", "product_name": "Apollo"},
                    "participants": [
                        {"id": str(uuid.uuid4()), "user_email": "customer3@example.com", "role": "USER"}
                    ],
                    "messages": [
                        {
                            "role": "USER",
                            "content": "I can't get my Apollo to connect to the mobile app. The pairing fails every time.",
                            "message_id": 1,
                            "time_stamp": current_time,
                            "type": "text"
                        }
                    ],
                    "status": "PRODUCT_SELECTED",
                    "updated_at": current_time,
                    "customer_satisfaction": None,
                    "live_chat_raised_at": current_time,
                    "expiry_minutes": 30
                }
            ]
            
            # Emit join_chat_queue events to simulate realistic queue additions
            for i, chat_data in enumerate(test_chat_scenarios):
                print(f"📝 Sending join_chat_queue event #{i+1}: {chat_data['title']}")
                await self.sio.emit("join_chat_queue", chat_data)
                await asyncio.sleep(3)  # Wait for processing and keyspace notifications
                
            print("✅ All join_chat_queue events sent successfully")
            
            # Wait a bit more to ensure all notifications are received
            await asyncio.sleep(5)
            
            # Now test claiming functionality
            await self.test_claim_request()
            
            return True
            
        except Exception as e:
            print(f"❌ Queue simulation failed: {e}")
            return False
            
    async def test_claim_request(self):
        """Test claiming a request and verify all requirements are met"""
        try:
            print("🎯 Testing claim request functionality...")
            
            # Get current queue to find a chat to claim
            await self.sio.emit("get_queue", {
                "product_id": "101",
                "agent_email": "keyspace.test@example.com"
            })
            
            await asyncio.sleep(2)
            
            # Simulate claiming the first available request
            test_chat_id = "c002e8f4-8b6d-4d3a-9f1a-2a6b8e8f4c02"
            
            @self.sio.on('queue_data')
            async def on_queue_data_for_claim(data):
                nonlocal test_chat_id
                print(f"📊 Queue data for claiming: {data['queue_length']} items")
                if data['queue_length'] > 0:
                    test_chat_id = data['queue'][0]['chat_id']
                    print(f"🎯 Will claim chat: {test_chat_id}")
            
            await asyncio.sleep(2)
            
            if test_chat_id:
                print(f"🔄 Claiming request: {test_chat_id}")
                await self.sio.emit('claim_request', {
                    'chat_id': test_chat_id,
                    'product_id': "101",
                    'agent_email': "keyspace.test@example.com"
                })
                
                await asyncio.sleep(3)
                
                if self.test_results['claim_successful']:
                    print("✅ Claim was successful")
                else:
                    print("❌ Claim was not successful")
            else:
                print("⚠️  No chat available to claim for testing")
                
            return True
            
        except Exception as e:
            print(f"❌ Claim test failed: {e}")
            return False
            
    async def verify_keyspace_notifications(self):
        """Verify that keyspace notifications were received"""
        print("🔍 Checking received notifications...")
        
        if len(self.notifications_received) >= 2:  # Should have received multiple notifications
            print(f"✅ SUCCESS: Received {len(self.notifications_received)} keyspace notifications")
            for i, notification in enumerate(self.notifications_received):
                print(f"   {i+1}. Product: {notification['product_id']}, Length: {notification['queue_length']}")
            return True
        else:
            print(f"❌ FAILED: Expected at least 2 notifications, got {len(self.notifications_received)}")
            return False
            
    async def verify_claim_requirements(self):
        """Verify that all claim requirements are satisfied"""
        print("✅ Verifying claim requirements...")
        
        requirements = [
            ('Request removed from queue', self.test_results['queue_removal']),
            ('Expiry listener disabled/removed', self.test_results['expiry_listener_disabled']),
            ('Agent joined user room', self.test_results['agent_joined_room']),
            ('Claim was successful', self.test_results['claim_successful'])
        ]
        
        all_passed = True
        for requirement, passed in requirements:
            status = "✅ PASSED" if passed else "❌ FAILED"
            print(f"   {requirement}: {status}")
            if not passed:
                all_passed = False
                
        if all_passed:
            print("✅ All claim requirements satisfied!")
        else:
            print("❌ Some claim requirements not satisfied")
            
        return all_passed
            
    async def run_keyspace_test(self):
        """Run the complete keyspace notification test"""
        print("🚀 Starting Keyspace Notification Test")
        print("=" * 60)
        
        tests = [
            ("Agent Connection with Keyspace", self.test_agent_connection_with_keyspace),
            ("Simulate Queue Changes via join_chat_queue", self.simulate_queue_changes),
            ("Verify Keyspace Notifications", self.verify_keyspace_notifications),
            ("Verify Claim Requirements", self.verify_claim_requirements)
        ]
        
        results = []
        for test_name, test_func in tests:
            print(f"\n▶️  Running {test_name}...")
            try:
                result = await test_func()
                results.append((test_name, result))
                status = "✅ PASSED" if result else "❌ FAILED"
                print(f"   {status}")
            except Exception as e:
                print(f"   ❌ FAILED - {e}")
                results.append((test_name, False))
                
        print("\n" + "=" * 60)
        print("📋 Keyspace Notification Test Results:")
        for test_name, result in results:
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"  {test_name}: {status}")
            
        overall_success = all(result for _, result in results)
        print(f"\n🎯 Overall Test Result: {'✅ SUCCESS' if overall_success else '❌ FAILED'}")
        
        await self.sio.disconnect()
        return overall_success

async def main():
    """Main test function"""
    tester = TestKeyspaceQueueUpdates()
    success = await tester.run_keyspace_test()
    return success

if __name__ == "__main__":
    result = asyncio.run(main())
    exit(0 if result else 1)