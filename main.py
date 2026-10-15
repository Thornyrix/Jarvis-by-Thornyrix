import asyncio
import json
import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

import config
import system_control
import commander
import tts_engine

app = FastAPI(title="J.A.R.V.I.S. Terminal System", version="3.4")

# Mount static asset directories
app.mount("/static", StaticFiles(directory=str(config.STATIC_DIR)), name="static")
app.mount("/audio_cache", StaticFiles(directory=str(config.AUDIO_CACHE_DIR)), name="audio_cache")
app.mount("/screenshots", StaticFiles(directory=str(config.SCREENSHOTS_DIR)), name="screenshots")

@app.get("/")
async def root():
    """Serve the holographic HUD interface."""
    return FileResponse(str(config.STATIC_DIR / "index.html"))

class CommandRequest(BaseModel):
    command: str

@app.post("/api/command")
async def execute_api_command(req: CommandRequest):
    """REST API endpoint to process user command and return audio URL."""
    result = commander.parse_and_execute(req.command)
    audio_url = await tts_engine.generate_speech(result["response_text"])
    return {
        "status": "success",
        "command": req.command,
        "response_text": result["response_text"],
        "action_type": result["action_type"],
        "payload": result["payload"],
        "audio_url": audio_url
    }

@app.get("/api/telemetry")
async def get_telemetry():
    """Retrieve instant system health and diagnostics."""
    return system_control.get_system_telemetry()

# WebSocket Manager for real-time bi-directional telemetry and audio feedback
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast_telemetry(self, data: dict):
        dead_connections = []
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps({
                    "type": "telemetry",
                    "data": data
                }))
            except Exception:
                dead_connections.append(connection)
        for dc in dead_connections:
            self.disconnect(dc)

manager = ConnectionManager()

# Background telemetry broadcaster
async def telemetry_loop():
    while True:
        try:
            if manager.active_connections:
                data = system_control.get_system_telemetry()
                await manager.broadcast_telemetry(data)
        except Exception as e:
            print(f"[Telemetry Error] {e}")
        await asyncio.sleep(2)

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(telemetry_loop())
    print(f"[{config.ASSISTANT_NAME}] Core online. Listening on http://{config.HOST}:{config.PORT}")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    # Send initial welcome telemetry and greeting
    init_telemetry = system_control.get_system_telemetry()
    await websocket.send_text(json.dumps({
        "type": "telemetry",
        "data": init_telemetry
    }))

    try:
        while True:
            raw_msg = await websocket.receive_text()
            data = json.loads(raw_msg)
            msg_type = data.get("type")

            if msg_type == "command":
                user_cmd = data.get("text", "").strip()
                if not user_cmd:
                    continue

                # Process command
                exec_result = commander.parse_and_execute(user_cmd)
                
                # Generate edge-tts audio
                audio_url = await tts_engine.generate_speech(exec_result["response_text"])

                # Send response back to HUD
                await websocket.send_text(json.dumps({
                    "type": "response",
                    "command": user_cmd,
                    "response_text": exec_result["response_text"],
                    "action_type": exec_result["action_type"],
                    "payload": exec_result["payload"],
                    "audio_url": audio_url
                }))

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"[WebSocket Error] {e}")
        manager.disconnect(websocket)

if __name__ == "__main__":
    uvicorn.run("main:app", host=config.HOST, port=config.PORT, reload=False)
