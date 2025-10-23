import asyncio
import socketio

# Create a Socket.IO client for the agent
agent_sio = socketio.AsyncClient()

@agent_sio.event
async def connect():
    print("Agent connected to the server!")

@agent_sio.event
async def disconnect():
    print("Agent disconnected from the server!")

@agent_sio.on("agent_connected")
async def on_agent_connected(data):
    print("Agent connected response:", data)

@agent_sio.on("queue_data")
async def on_queue_data(data):
    print(f"Received queue data for product {data['product_id']}:")
    print(f"Queue length: {data['queue_length']}")
    
    for i, item in enumerate(data['queue']):
       
        print(f"\n{i+1}. Chat ID: {item['chat_id']}")
        print(f"   Title: {item['title']}")
        print(f"   Description: {item['description']}")
        print(f"   User: {item['participants'][0]['user_email']}")
        print(f"   Waiting time: {item['waiting_time_seconds']} seconds")
        print(f"   Status: {item['status']}")
    
    # If there are items in the queue, claim the first one
    if data['queue_length'] > 0:
        first_item = data['queue'][0]
        print(f"\nClaiming chat {first_item['chat_id']}...")
        await agent_sio.emit('claim_request', {
            'chat_id': first_item['chat_id'],
            'product_id': data['product_id'],
            'agent_email': 'athena@eg.dk'
        })


@agent_sio.on("claim_confirmed")
async def on_claim_confirmed(data):
    print("Claim confirmed:", data)
    print("Starting chat with user...")
    await agent_sio.emit('start_chat', {
        'chat_id': data['chat_id']
    })



@agent_sio.on("error")
async def on_error(data):
    print("Error:", data)


async def main():
    await agent_sio.connect("http://localhost:7779")
    
    await agent_sio.emit("agent_connect", {
        "agent_email": "athena123@eg.dk"
    })
    
    await asyncio.sleep(2)
    
    await agent_sio.emit("get_queue", {
        "product_id": 103
    })

    # # Send a claim_request event
    # claim_data = {
    # "chat_id": "c001e8f4-8b6d-4d3a-9f1a-2a6b8e8f4c333",
    # "product_id": 103,
    # "agent_email": "athena@eg.dk"
    # }
    # await agent_sio.emit("claim_request", claim_data)

    await asyncio.sleep(600)  # 10 minutes

if __name__ == "__main__":
    asyncio.run(main())
