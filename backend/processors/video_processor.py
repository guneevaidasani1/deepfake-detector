"""
Video Processor for Deepfake Detection
Extracts and preprocesses frames from video blobs using OpenCV
"""

import cv2
import numpy as np
import tempfile
import os
from typing import Tuple

# Lazy load the model to avoid circular imports
_video_model = None


def get_video_model():
    global _video_model
    if _video_model is None:
        from models.video_model import VideoDeepfakeModel
        _video_model = VideoDeepfakeModel()
    return _video_model


class VideoProcessor:
    """
    Process video blobs for deepfake detection
    - Extract frames from video chunks
    - Detect and crop faces
    - Preprocess for model inference
    """
    
    def __init__(self, target_size: Tuple[int, int] = (224, 224)):
        self.target_size = target_size
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
    
    def extract_frames(self, video_bytes: bytes, max_frames: int = 5) -> list:
        """Extract frames from video blob"""
        frames = []
        
        # Write bytes to temp file for OpenCV
        with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as f:
            f.write(video_bytes)
            temp_path = f.name
        
        try:
            cap = cv2.VideoCapture(temp_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            if total_frames == 0:
                cap.release()
                return frames
            
            # Sample frames evenly
            frame_indices = np.linspace(0, total_frames - 1, max_frames, dtype=int)
            
            for idx in frame_indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                ret, frame = cap.read()
                if ret:
                    frames.append(frame)
            
            cap.release()
        finally:
            os.unlink(temp_path)
        
        return frames
    
    def detect_face(self, frame: np.ndarray) -> np.ndarray:
        """Detect and crop face from frame"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60)
        )
        
        if len(faces) > 0:
            # Get largest face
            x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
            # Add padding
            pad = int(0.2 * w)
            x1 = max(0, x - pad)
            y1 = max(0, y - pad)
            x2 = min(frame.shape[1], x + w + pad)
            y2 = min(frame.shape[0], y + h + pad)
            return frame[y1:y2, x1:x2]
        
        # Return center crop if no face detected
        h, w = frame.shape[:2]
        size = min(h, w)
        start_x = (w - size) // 2
        start_y = (h - size) // 2
        return frame[start_y:start_y+size, start_x:start_x+size]
    
    def preprocess_frame(self, frame: np.ndarray) -> np.ndarray:
        """Preprocess frame for model input"""
        # Resize
        frame = cv2.resize(frame, self.target_size)
        # BGR to RGB
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        # Normalize to [0, 1]
        frame = frame.astype(np.float32) / 255.0
        # ImageNet normalization
        mean = np.array([0.485, 0.456, 0.406])
        std = np.array([0.229, 0.224, 0.225])
        frame = (frame - mean) / std
        # HWC to CHW
        frame = np.transpose(frame, (2, 0, 1))
        return frame
    
    def process(self, video_bytes: bytes) -> Tuple[float, float]:
        """
        Main processing pipeline
        Returns: (deepfake_probability, confidence)
        """
        try:
            # Extract frames
            frames = self.extract_frames(video_bytes)
            
            if not frames:
                return 0.5, 0.0  # Uncertain if no frames
            
            # Process each frame
            processed_frames = []
            for frame in frames:
                face = self.detect_face(frame)
                processed = self.preprocess_frame(face)
                processed_frames.append(processed)
            
            # Stack into batch
            batch = np.stack(processed_frames, axis=0)
            
            # Run inference
            model = get_video_model()
            scores = model.predict(batch)
            
            # Aggregate scores (average with confidence based on variance)
            mean_score = float(np.mean(scores))
            confidence = float(1.0 - np.std(scores))  # Lower variance = higher confidence
            
            return mean_score, max(0.0, min(1.0, confidence))
            
        except Exception as e:
            print(f"Video processing error: {e}")
            return 0.5, 0.0
