import socketio

sio = socketio.AsyncServer(
    cors_allowed_origins="*", async_mode="asgi", logger=True, engineio_logger=True, 
)
