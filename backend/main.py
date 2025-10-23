# Socket_io.py file
import uvicorn
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import socketio
from sockets.socket_server import sio
from api import user
from infrastructure.redis.client import RedisClient
from services.chat.pubsub_manager import ChatPubSubManager
from services.chat.agent_subscription_manager import agent_subscription_manager
from services.data.initial_data import InitialData

# Import the events package to register all event handlers automatically
from sockets import events


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    print("Setting up Redis for pub/sub...")
    await RedisClient.setup_keyspace_notifications()
    
    print("Loading initial data into Redis...")
    data_loaded = await InitialData.load_data()
    if data_loaded:
        print("Initial data loaded successfully")
    else:
        print("Warning: Failed to load initial data")

    chat_pubsub_manager = ChatPubSubManager()

    print("Starting chat pub/sub manager...")
    asyncio.create_task(chat_pubsub_manager.start())
    
    print("Starting agent subscription manager...")  
    asyncio.create_task(agent_subscription_manager.start())
    
    yield
    # Shutdown
    print("Stopping chat pub/sub manager...")
    await chat_pubsub_manager.stop()
    
    print("Stopping agent subscription manager...")
    await agent_subscription_manager.stop()


# Fast API application
app = FastAPI(lifespan=lifespan)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow requests from localhost:7777
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# Include API routes
app.include_router(router=user.router, prefix="/api")


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "message": "Backend server running with Socket.IO",
        "sockets": len(sio.manager.rooms.get("/", {})),
        "events": list(sio.handlers.keys()),
    }


# Create the combined ASGI app with Socket.IO and FastAPI
socket_app = socketio.ASGIApp(sio, app)


if __name__ == "__main__":
    print("🚀 Starting FastAPI + Socket.IO server...")
    uvicorn.run(socket_app, host="127.0.0.1", port=7779)
    # uvicorn main:socket_app --reload --host 127.0.0.1 --port 7777
