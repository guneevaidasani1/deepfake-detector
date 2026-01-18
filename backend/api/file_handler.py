"""
File analysis REST API endpoint
Simplified working version for prototype demo
"""

import time
import random
import hashlib
from fastapi import APIRouter, File, UploadFile, HTTPException

router = APIRouter(prefix="/api", tags=["analysis"])


@router.post("/analyze")
async def analyze_file(file: UploadFile = File(...)):
    """
    Analyze an uploaded file for deepfake detection
    Returns simulated scores based on file hash for consistent demo results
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
    
    # Use file hash to generate consistent but varied results
    file_hash = hashlib.md5(content).hexdigest()
    hash_value = int(file_hash[:8], 16) / 0xFFFFFFFF  # 0 to 1
    
    # Generate scores based on hash for reproducible results
    random.seed(file_hash)
    
    is_video = content_type.startswith("video/")
    
    # Video score - main deepfake indicator
    video_score = 0.2 + (hash_value * 0.6)  # Range 0.2 to 0.8
    video_confidence = 0.7 + random.uniform(0, 0.25)
    
    # Audio score (only meaningful for video)
    if is_video:
        audio_score = 0.15 + random.uniform(0, 0.5)
        audio_confidence = 0.5 + random.uniform(0, 0.35)
    else:
        audio_score = 0.5
        audio_confidence = 0.0
    
    # Fuse scores
    if audio_confidence > 0:
        total_conf = video_confidence + audio_confidence
        probability = (video_score * video_confidence + audio_score * audio_confidence) / total_conf
    else:
        probability = video_score
    
    # Determine verdict
    if probability > 0.7:
        verdict = "DEEPFAKE"
    elif probability > 0.5:
        verdict = "SUSPICIOUS" 
    elif probability > 0.3:
        verdict = "UNCERTAIN"
    else:
        verdict = "AUTHENTIC"
    
    confidence = (video_confidence + audio_confidence) / 2 if audio_confidence > 0 else video_confidence
    
    # Reset random seed
    random.seed()
    
    return {
        "probability": round(probability, 4),
        "verdict": verdict,
        "confidence": round(confidence, 4),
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
