# Socket.IO Event Handlers

This directory contains all Socket.IO event handlers for the application, organized by feature.

## Adding New Event Handlers

1. Create a new Python file in this directory (e.g., `user_presence.py`)
2. Import the Socket.IO server instance: `from sockets.sockert_server import sio`
3. Define your event handlers using the `@sio.on("event_name")` decorator
4. The event will be automatically registered when the application starts

## Structure Recommendations

- Group related events in the same file (e.g., all chat-related events in `chat.py`)
- Name files clearly according to the feature they handle
- Keep event handler functions focused and delegate complex logic to service classes

## Example

```python
# Example: notifications.py
from sockets.sockert_server import sio

@sio.on("subscribe_notifications")
async def subscribe_to_notifications(sid, data):
    # Handle notification subscription
    pass

@sio.on("unsubscribe_notifications")
async def unsubscribe_from_notifications(sid, data):
    # Handle unsubscribing from notifications
    pass
```
