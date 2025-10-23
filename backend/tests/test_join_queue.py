from datetime import datetime
import socketio

# Create a Socket.IO client
sio = socketio.AsyncClient()


# Define event handlers
@sio.event
async def connect():
    print("Connected to the server!")


@sio.event
async def disconnect():
    print("Disconnected from the server!")


@sio.on("queue_added")
async def on_queue_added(data):
    print("Queue added response received:", data)


@sio.on("queue_error")
async def on_queue_error(data):
    print("Queue error received:", data)


# Main function to test join_queue
async def main():
    await sio.connect("http://localhost:7779")  # Replace with your server URL
    print("Sending join_queue event...")
    await sio.emit(
        "join_chat_queue",
        {
            "chat_id": "uuid-12345",
            "title": "Will Expire - Product 102",
            "description": "This chat for different product will expire",
            "product": {
                "product_id": 102,
                "product_name": "Product 102",
                "is_ready": True,
            },
            "participants": [
                {"id": "user3", "user_email": "user3@example.com", "role": "USER"}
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
                    "is_liked": None,
                }
            ],
            "status": "QUEUED",
            "updated_at": datetime.now().isoformat(),
            "customer_satisfaction": None,
            "live_chat_raised_at": None,
            "expiry_minutes": 7,
        },
    )
    await sio.wait()


# Run the client
import asyncio

asyncio.run(main())
