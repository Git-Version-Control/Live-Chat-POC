import asyncio
from datetime import datetime, timedelta
from app.models.schemas import Agent, ChatRequest, AgentStatus
from app.services.queue_manager import queue_manager
from app.services.event_tracker import event_tracker

async def create_mock_agents():
    """Create mock agents for testing"""
    mock_agents = [
        Agent(
            agent_id="agent_001",
            name="Alice Johnson",
            email="alice@company.com",
            status=AgentStatus.AVAILABLE,
            products=["product_1", "product_2"],
            max_concurrent_chats=5
        ),
        Agent(
            agent_id="agent_002", 
            name="Bob Smith",
            email="bob@company.com",
            status=AgentStatus.AVAILABLE,
            products=["product_1", "product_3"],
            max_concurrent_chats=3
        ),
        Agent(
            agent_id="agent_003",
            name="Carol Wilson",
            email="carol@company.com", 
            status=AgentStatus.AWAY,
            products=["product_2", "product_3"],
            max_concurrent_chats=4
        ),
        Agent(
            agent_id="agent_004",
            name="David Brown",
            email="david@company.com",
            status=AgentStatus.OFFLINE,
            products=["product_1", "product_2", "product_3"],
            max_concurrent_chats=5
        )
    ]
    
    for agent in mock_agents:
        await queue_manager.register_agent(agent)
        print(f"✅ Created mock agent: {agent.name} ({agent.agent_id})")
    
    return mock_agents

async def create_mock_chat_requests():
    """Create mock chat requests for testing"""
    mock_requests = [
        ChatRequest(
            product_id="product_1",
            user_email="user1@example.com",
            title="Login Issue",
            description="I cannot log into my account. Getting error message.",
            timestamp=datetime.utcnow() - timedelta(minutes=15)
        ),
        ChatRequest(
            product_id="product_2", 
            user_email="user2@example.com",
            title="Payment Problem",
            description="My payment was declined but money was deducted.",
            timestamp=datetime.utcnow() - timedelta(minutes=8)
        ),
        ChatRequest(
            product_id="product_1",
            user_email="user3@example.com", 
            title="Feature Request",
            description="Can you add dark mode to the application?",
            timestamp=datetime.utcnow() - timedelta(minutes=3)
        ),
        ChatRequest(
            product_id="product_3",
            user_email="user4@example.com",
            title="Bug Report", 
            description="The application crashes when I try to upload files.",
            timestamp=datetime.utcnow() - timedelta(minutes=1)
        )
    ]
    
    for request in mock_requests:
        # Add to queue and track events
        await event_tracker.track_event(request.chat_id, "request_raised", "Initial request timestamp")
        await event_tracker.track_event(request.chat_id, "queue_entry", "User added to queue")
        
        queue_info = await queue_manager.add_to_queue(request)
        print(f"✅ Created mock chat request: {request.title} (Position: {queue_info.position})")
    
    return mock_requests

async def create_mock_completed_chats():
    """Create mock completed chats with full event history for metrics"""
    completed_chats = []
    
    for i in range(5):
        base_time = datetime.utcnow() - timedelta(hours=i+1)
        
        chat_request = ChatRequest(
            product_id=f"product_{(i % 3) + 1}",
            user_email=f"completed_user_{i+1}@example.com",
            title=f"Completed Issue #{i+1}",
            description=f"This is a completed chat session for testing metrics.",
            timestamp=base_time
        )
        
        # Simulate full chat lifecycle
        await event_tracker.track_event(chat_request.chat_id, "request_raised", "Initial request", )
        
        # Add some delay for queue time
        queue_time = base_time + timedelta(minutes=2)
        await event_tracker.track_event(chat_request.chat_id, "queue_entry", "User added to queue")
        
        # Agent assignment
        assign_time = base_time + timedelta(minutes=5)
        await event_tracker.track_event(chat_request.chat_id, "agent_assigned", f"Chat assigned to agent_00{(i % 2) + 1}")
        
        # First response
        first_response_time = base_time + timedelta(minutes=7)
        await event_tracker.track_event(chat_request.chat_id, "first_response", "Agent provided first response")
        
        # Some back and forth
        for j in range(3):
            user_response_time = first_response_time + timedelta(minutes=2*j+1)
            agent_response_time = first_response_time + timedelta(minutes=2*j+2)
            
            await event_tracker.track_event(chat_request.chat_id, "user_response", "User replied")
            await event_tracker.track_event(chat_request.chat_id, "agent_response", "Agent responded")
        
        # Completion
        completion_time = base_time + timedelta(minutes=20)
        await event_tracker.track_event(chat_request.chat_id, "chat_completion", "Chat ended - resolved")
        
        # Mark as completed
        await queue_manager.update_chat_data(chat_request)
        completed_chats.append(chat_request)
        
        print(f"✅ Created mock completed chat: {chat_request.title}")
    
    return completed_chats

async def initialize_mock_data():
    """Initialize all mock data"""
    print("🔄 Initializing mock data...")
    
    try:
        # Create agents first
        agents = await create_mock_agents()
        
        # Create active chat requests
        requests = await create_mock_chat_requests()
        
        # Create completed chats for metrics
        completed = await create_mock_completed_chats()
        
        print(f"✅ Mock data initialized successfully!")
        print(f"   - {len(agents)} agents created")
        print(f"   - {len(requests)} active chat requests")
        print(f"   - {len(completed)} completed chats for metrics")
        
        return {
            "agents": agents,
            "active_requests": requests,
            "completed_chats": completed
        }
        
    except Exception as e:
        print(f"❌ Failed to initialize mock data: {e}")
        raise

# Product definitions for reference
MOCK_PRODUCTS = {
    "product_1": {
        "id": "product_1",
        "name": "Customer Portal",
        "description": "Main customer-facing application"
    },
    "product_2": {
        "id": "product_2", 
        "name": "Payment Gateway",
        "description": "Payment processing system"
    },
    "product_3": {
        "id": "product_3",
        "name": "Mobile App",
        "description": "iOS and Android mobile application"
    }
}

async def get_mock_products():
    """Get available products"""
    return MOCK_PRODUCTS