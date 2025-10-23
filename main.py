import asyncio
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import socketio
from app.core.config import settings
from app.api.routes import chat, agent, admin
from app.core.redis_client import redis_client
from app.services.socket_manager import socket_manager
from app.services.queue_manager import queue_manager
from app.services.event_tracker import event_tracker
from app.services.timeout_handler import timeout_handler

app = FastAPI(
    title="Live Chat Support System",
    description="Multi-user live support system with agent assignment and queue management",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins="*",
    logger=True,
    engineio_logger=True
)

socket_app = socketio.ASGIApp(sio, app)

# Mount static files
app.mount("/templates", StaticFiles(directory="templates"), name="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(chat.router, prefix="/api/v1/chat", tags=["chat"])
app.include_router(agent.router, prefix="/api/v1/agent", tags=["agent"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["admin"])

@app.on_event("startup")
async def startup_event():
    await redis_client.connect()
    await socket_manager.initialize(sio)
    await queue_manager.initialize()
    await event_tracker.initialize()
    
    # Start timeout handler in background
    import asyncio
    asyncio.create_task(timeout_handler.start())
    
    # Initialize mock data for testing
    from app.utils.mock_data import initialize_mock_data
    await initialize_mock_data()
    
    print("Live Chat System Started Successfully!")

@app.on_event("shutdown")
async def shutdown_event():
    await timeout_handler.stop()
    await redis_client.disconnect()
    print("Live Chat System Shutdown Complete!")

@app.get("/")
async def root():
    return {"message": "Live Chat Support System API", "status": "running"}

@app.get("/health")
async def health_check():
    redis_status = await redis_client.ping()
    return {
        "status": "healthy",
        "redis": "connected" if redis_status else "disconnected",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:socket_app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )