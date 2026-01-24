"""
Real-Time Deepfake Detection API
FastAPI server with WebSocket support and Intel OpenVINO inference
"""

import sys
import os

# Ensure backend directory is in path for absolute imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.websocket_handler import router as ws_router
from api.file_handler import router as file_router

app = FastAPI(
    title="Deepfake Detection API",
    description="Real-time multimodal deepfake detection using Intel OpenVINO",
    version="1.0.0"
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(ws_router)
app.include_router(file_router)


@app.get("/")
async def root():
    return {"status": "online", "service": "Deepfake Detection API"}


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "inference_engine": "OpenVINO",
        "models": {
            "video": "EfficientNet-B0",
            "audio": "Mel-CNN"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
