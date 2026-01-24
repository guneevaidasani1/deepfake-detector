"""
WebSocket handler for real-time deepfake detection
Receives 1-second media blobs and returns probability scores
"""

import json
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from ..processors.video_processor import VideoProcessor
from ..processors.audio_processor import AudioProcessor
from ..models.fusion import FusionEngine

router = APIRouter()

# Initialize processors and models
video_processor = VideoProcessor()
audio_processor = AudioProcessor()
fusion_engine = FusionEngine()


class ConnectionManager:
    """Manage active WebSocket connections"""
    
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
    
    async def send_result(self, websocket: WebSocket, data: dict):
        await websocket.send_json(data)


manager = ConnectionManager()


@router.websocket("/ws/detect")
async def websocket_detect(websocket: WebSocket):
    """
    WebSocket endpoint for real-time deepfake detection
    
    Expects: Binary blob (webm/mp4 chunk from MediaRecorder)
    Returns: JSON with probability scores
    """
    await manager.connect(websocket)
    
    try:
        while True:
            # Receive binary media blob
            data = await websocket.receive_bytes()
            
            # Process in parallel for lower latency
            video_task = asyncio.create_task(
                asyncio.to_thread(video_processor.process, data)
            )
            audio_task = asyncio.create_task(
                asyncio.to_thread(audio_processor.process, data)
            )
            
            # Wait for both to complete
            video_score, video_confidence = await video_task
            audio_score, audio_confidence = await audio_task
            
            # Fuse scores
            result = fusion_engine.fuse(
                video_score=video_score,
                video_confidence=video_confidence,
                audio_score=audio_score,
                audio_confidence=audio_confidence
            )
            
            # Send result back
            await manager.send_result(websocket, {
                "probability": result["probability"],
                "verdict": result["verdict"],
                "confidence": result["confidence"],
                "details": {
                    "video": {
                        "score": video_score,
                        "confidence": video_confidence
                    },
                    "audio": {
                        "score": audio_score,
                        "confidence": audio_confidence
                    }
                },
                "timestamp": asyncio.get_event_loop().time()
            })
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        await websocket.send_json({"error": str(e)})
        manager.disconnect(websocket)
