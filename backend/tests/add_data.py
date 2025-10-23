import socketio
import asyncio
import uuid
import random
from datetime import datetime, timedelta

sio = socketio.AsyncClient()
PRODUCT_IDS = ["101", "102", "103"]

@sio.event
async def connect():
    print("✅ Connected to the server!")

@sio.event
async def disconnect():
    print("Disconnected from the server.")

@sio.on("queue_added")
async def on_queue_added(data):
    print(f"queue_added event received: {data}")

@sio.on("queue_error")
async def on_queue_error(data):
    print("Queue error received:", data)

def generate_fake_chat(product_id: str) -> dict:
    chat_id = str(uuid.uuid4())
    expiry_minutes = random.choice([10, 15, 20, 25, 30])
    lc_raised_timestamp = datetime.now() - timedelta(minutes=random.randint(0, expiry_minutes - 5))

    return {
        "chat_id": chat_id,
        "product_id": product_id,
        "user_email": f"user{random.randint(1,100)}@domain.com",
        "title": "Device not responding",
        "description": "Issue with the device operation.",
        "chat_history": [],
        "lc_raised_timestamp": lc_raised_timestamp.isoformat(),
        "expiry_minutes": expiry_minutes
    }

async def main():
    await sio.connect("http://localhost:7779")  # Change if needed
    print(" Sending join_chat_queue events...")

    for product_id in PRODUCT_IDS:
        for _ in range(5):  # Create 5 chats per product
            chat_data = generate_fake_chat(product_id)
            await sio.emit("join_chat_queue", chat_data)
            await asyncio.sleep(0.1)  # Tiny delay to simulate real user pacing

    print("All test chats sent. Waiting for events...")
    await sio.wait()

asyncio.run(main())
