"""
File analysis REST API endpoint
Uses real ML models for deepfake detection
"""

import time
from fastapi import APIRouter, File, UploadFile, HTTPException
from processors.video_processor import VideoProcessor
from processors.audio_processor import AudioProcessor
from models.fusion import FusionEngine

router = APIRouter(prefix="/api", tags=["analysis"])

# Initialize processors and fusion engine (singleton pattern)
video_processor = VideoProcessor()
audio_processor = AudioProcessor()
fusion_engine = FusionEngine()


@router.post("/analyze")
async def analyze_file(file: UploadFile = File(...)):
    """
    Analyze an uploaded file for deepfake detection
    Uses VideoDeepfakeModel (EfficientNet-B0) and AudioDeepfakeModel (Mel-CNN)
    """
    # Validate file type
    content_type = file.content_type or ""
    if not (content_type.startswith("image/") or content_type.startswith("video/")):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {content_type}. Please upload an image or video."
        )
    
    # Read file
    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Empty file uploaded")
    
    is_video = content_type.startswith("video/")
    
    # Process video/image through the video model
    video_score, video_confidence = video_processor.process(content)
    
    # Process audio only for videos
    if is_video:
        audio_score, audio_confidence = audio_processor.process(content)
    else:
        audio_score = 0.5
        audio_confidence = 0.0
    
    # Fuse results using the fusion engine
    result = fusion_engine.fuse(
        video_score=video_score,
        video_confidence=video_confidence,
        audio_score=audio_score,
        audio_confidence=audio_confidence
    )
    
    return {
        "probability": result["probability"],
        "verdict": result["verdict"],
        "confidence": result["confidence"],
        "details": {
            "video": {
                "score": round(video_score, 4),
                "confidence": round(video_confidence, 4)
            },
            "audio": {
                "score": round(audio_score, 4),
                "confidence": round(audio_confidence, 4)
            }
        },
        "timestamp": time.time(),
        "filename": file.filename,
        "file_type": "video" if is_video else "image"
    }
