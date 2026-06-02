from common_fastapi import app
import websocket_server
import uvicorn
# from websocket_server import manager

@app.get("/")
def home():
    return {"message": "Hello, FastAPI!"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=4003)