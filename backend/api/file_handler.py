"""
File analysis REST API endpoint
Uses real ML models for deepfake detection
"""

import time
from fastapi import APIRouter, File, UploadFile, HTTPException
from pydantic import BaseModel, HttpUrl
from processors.video_processor import VideoProcessor
from processors.audio_processor import AudioProcessor
from processors.url_downloader import url_downloader, URLDownloader
from models.fusion import FusionEngine

router = APIRouter(prefix="/api", tags=["analysis"])

# Initialize processors and fusion engine (singleton pattern)
video_processor = VideoProcessor()
audio_processor = AudioProcessor()
fusion_engine = FusionEngine()


class URLAnalysisRequest(BaseModel):
    """Request model for URL-based analysis"""
    url: str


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
        audio_confidence=audio_confidence,
        is_image=not is_video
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


@router.post("/analyze-url")
async def analyze_url(request: URLAnalysisRequest):
    """
    Analyze a video from a URL for deepfake detection
    Supports: YouTube, Instagram, TikTok, Twitter/X, Facebook, and more
    """
    url = request.url.strip()
    
    # Validate URL format
    if not url:
        raise HTTPException(status_code=400, detail="URL is required")
    
    if not URLDownloader.is_valid_url(url):
        raise HTTPException(
            status_code=400,
            detail="Invalid or unsupported URL. Supported platforms: YouTube, Instagram, TikTok, Twitter/X, Facebook, Vimeo, Reddit, Dailymotion"
        )
    
    try:
        # Download video from URL
        video_bytes, metadata = url_downloader.download(url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to download video: {str(e)}"
        )
    
    # Process video through the video model
    video_score, video_confidence = video_processor.process(video_bytes)
    
    # Process audio
    audio_score, audio_confidence = audio_processor.process(video_bytes)
    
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
        "source_url": url,
        "video_title": metadata.get("title", "Unknown"),
        "platform": metadata.get("platform", "Unknown"),
        "file_type": "video"
    }


@router.get("/supported-platforms")
async def get_supported_platforms():
    """Get list of supported video platforms"""
    return {
        "platforms": URLDownloader.SUPPORTED_PLATFORMS,
        "note": "Most video platforms are supported via yt-dlp"
    }

