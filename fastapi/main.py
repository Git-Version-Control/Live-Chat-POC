from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from websocket_manager import WebSocketConnectionManager

app = FastAPI()
manger=WebSocketConnectionManager()
@app.get("/")
def read_root():
    return {"Hello": "World"}   

# @app.websocket("/ws")
# async def websocket_endpoint(websocket: WebSocket):
#     await websocket.accept()
#     print("WebSocket accepted", websocket)
#     try:
#         while True:
#             data = await websocket.receive_text()
#             await websocket.send_text(f"Message text was: {data}")
#             # return data #The function returns immediately after the first messag and connection is closed
#     except WebSocketDisconnect:
#         print("WebSocket disconnected") 

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    
    await manger.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            print(f"Message text was: {data}")
            sec_websocket_key = websocket.headers.get('sec-websocket-key')
            await manger.broadcast(f"Message from {sec_websocket_key} was: {data}")
    except WebSocketDisconnect:
        manger.disconnect(websocket)