"""
Simple monitoring server for API control
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
import subprocess
import asyncio
import os
import socket
from pathlib import Path

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CommandRequest(BaseModel):
    api_name: str
    action: str  # start, stop, restart

# API configurations
API_CONFIGS = {
    "text-to-sfx": {
        "port": 9876,
        "dir": Path(__file__).parent.parent / "text-to-sfx",
        "start_cmd": ["uv", "run", "python", "-m", "api.main"],
        "name": "Text-to-SFX API"
    },
    "whisper-align": {
        "port": 8765,
        "dir": Path(__file__).parent.parent / "whisper-align-api",
        "start_cmd": ["uv", "run", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8765"],
        "name": "Whisper Align API"
    }
}

def is_port_in_use(port):
    """Check if a port is in use by trying to connect to it"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1)
    try:
        result = sock.connect_ex(('localhost', port))
        sock.close()
        return result == 0
    except:
        return False

def kill_process_on_port(port):
    """Kill process listening on a specific port using lsof"""
    try:
        # Use lsof to find and kill process
        result = subprocess.run(
            f"lsof -ti:{port} | xargs kill -9",
            shell=True,
            capture_output=True,
            text=True
        )
        return result.returncode == 0
    except:
        return False

@app.get("/")
async def serve_monitor():
    """Serve the monitoring HTML page"""
    return FileResponse('api-monitor.html')

@app.get("/api/status/{api_name}")
async def check_status(api_name: str):
    """Check if an API is running"""
    if api_name not in API_CONFIGS:
        raise HTTPException(status_code=404, detail="API not found")
    
    config = API_CONFIGS[api_name]
    is_running = is_port_in_use(config["port"])
    
    return {
        "api": api_name,
        "running": is_running,
        "port": config["port"],
        "name": config["name"]
    }

@app.post("/api/control")
async def control_api(request: CommandRequest):
    """Control API (start/stop/restart)"""
    if request.api_name not in API_CONFIGS:
        raise HTTPException(status_code=404, detail="API not found")
    
    config = API_CONFIGS[request.api_name]
    
    if request.action == "start":
        if is_port_in_use(config["port"]):
            return {"status": "already_running", "message": f"{config['name']} is already running"}
        
        # Start the API
        process = subprocess.Popen(
            config["start_cmd"],
            cwd=config["dir"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Wait a bit for the server to start
        await asyncio.sleep(3)
        
        if is_port_in_use(config["port"]):
            return {"status": "started", "message": f"{config['name']} started successfully"}
        else:
            return {"status": "failed", "message": f"Failed to start {config['name']}"}
    
    elif request.action == "stop":
        if not is_port_in_use(config["port"]):
            return {"status": "not_running", "message": f"{config['name']} is not running"}
        
        if kill_process_on_port(config["port"]):
            return {"status": "stopped", "message": f"{config['name']} stopped successfully"}
        else:
            return {"status": "failed", "message": f"Failed to stop {config['name']}"}
    
    elif request.action == "restart":
        # Stop first
        if is_port_in_use(config["port"]):
            kill_process_on_port(config["port"])
            await asyncio.sleep(1)
        
        # Then start
        process = subprocess.Popen(
            config["start_cmd"],
            cwd=config["dir"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        await asyncio.sleep(3)
        
        if is_port_in_use(config["port"]):
            return {"status": "restarted", "message": f"{config['name']} restarted successfully"}
        else:
            return {"status": "failed", "message": f"Failed to restart {config['name']}"}
    
    else:
        raise HTTPException(status_code=400, detail="Invalid action")

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting API Monitor Server on http://localhost:7500")
    print("📊 Open http://localhost:7500 in your browser to view the monitor")
    uvicorn.run(app, host="0.0.0.0", port=7500)