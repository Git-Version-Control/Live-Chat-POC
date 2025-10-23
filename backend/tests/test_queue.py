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

async def main():
    await sio.connect("http://localhost:7779")  
    print("Sending join_queue events for multiple products...")

    current_time = datetime.now().isoformat()

    test_data = [
        {
            "chat_id": "c001e8f4-8b6d-4d3a-9f1a-2a6b8e8f4c03",
            "title": "Apollo not powering on",
            "description": "The Apollo device does not power on even after charging for hours.",
            "product": {"product_id": 101, "product_name": "Apollo"},
            "participants": [
                {"id": "U001", "user_email": "user1@apollo.com", "role": "USER"},
                {"id": "U002", "user_email": "user2@apollo.com", "role": "USER"},
            ],
            "messages": [
                {"role": "USER", "content": "Hi, my Apollo device is not powering on.", "messageId": 1, "timeStamp": "2023-10-01T10:00:00Z", "type": "text"},
                {"role": "ASSISTANT", "content": "Have you tried charging it with a different cable?", "messageId": 2, "timeStamp": "2023-10-01T10:01:00Z", "type": "text"},
            ],
            "status": "PRODUCT_SELECTED",
            "updatedAt": current_time,
            "customerSatisfaction": None,
            "liveChatRaisedAt": current_time,
            "expiry_minutes": 30,
        },
        {
            "chat_id": "c002e8f4-8b6d-4d3a-9f1a-2a6b8e8f4c04",
            "title": "Hades overheating",
            "description": "The Hades device gets extremely hot after 10 minutes of use.",
            "product": {"product_id": 102, "product_name": "Hades"},
            "participants": [
                {"id": "U003", "user_email": "user1@hades.com", "role": "USER"},
                {"id": "U004", "user_email": "user2@hades.com", "role": "USER"},
                {"id": "U005", "user_email": "user3@hades.com", "role": "USER"},
            ],
            "messages": [
                {"role": "USER", "content": "Hi, my Hades device overheats quickly.", "messageId": 1, "timeStamp": "2023-10-02T11:00:00Z", "type": "text"},
                {"role": "ASSISTANT", "content": "Is it in a high-temperature environment?", "messageId": 2, "timeStamp": "2023-10-02T11:01:00Z", "type": "text"},
            ],
            "status": "PRODUCT_SELECTED",
            "updatedAt": current_time,
            "customerSatisfaction": None,
            "liveChatRaisedAt": current_time,
            "expiry_minutes": 30,
        },
        {
            "chat_id": "c003e8f4-8b6d-4d3a-9f1a-2a6b8e8f4c05",
            "title": "Hermes connectivity issues",
            "description": "The Hermes device frequently disconnects from Wi-Fi.",
            "product": {"product_id": 103, "product_name": "Hermes"},
            "participants": [
                {"id": "U006", "user_email": "user1@hermes.com", "role": "USER"},
                {"id": "U007", "user_email": "user2@hermes.com", "role": "USER"},
            ],
            "messages": [
                {"role": "USER", "content": "Hi, my Hermes device keeps disconnecting from Wi-Fi.", "messageId": 1, "timeStamp": "2023-10-03T12:00:00Z", "type": "text"},
                {"role": "ASSISTANT", "content": "Have you tried restarting your router?", "messageId": 2, "timeStamp": "2023-10-03T12:01:00Z", "type": "text"},
            ],
            "status": "PRODUCT_SELECTED",
            "updatedAt": current_time,
            "customerSatisfaction": None,
            "liveChatRaisedAt": current_time,
            "expiry_minutes": 30,
        },
    ]

    # Emit join_chat_queue events for each product
    for data in test_data:
        await sio.emit("join_chat_queue", data)
        print(f"Sent join_chat_queue event for chat_id: {data['chat_id']}")

    await sio.wait()

import asyncio
asyncio.run(main())