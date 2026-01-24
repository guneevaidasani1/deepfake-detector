"""
Multimodal Fusion Engine
Combines video and audio deepfake scores with confidence weighting
"""

from typing import Dict


class FusionEngine:
    """
    Fuse video and audio detection scores
    Uses confidence-weighted averaging with temporal smoothing
    """
    
    def __init__(
        self,
        video_weight: float = 0.6,
        audio_weight: float = 0.4,
        smoothing_factor: float = 0.3
    ):
        self.video_weight = video_weight
        self.audio_weight = audio_weight
        self.smoothing_factor = smoothing_factor
        self.previous_score = None
    
    def fuse(
        self,
        video_score: float,
        video_confidence: float,
        audio_score: float,
        audio_confidence: float,
        is_image: bool = False
    ) -> Dict:
        """
        Fuse video and audio scores with confidence weighting
        
        Args:
            video_score: Deepfake probability from video model (0-1)
            video_confidence: Confidence in video prediction (0-1)
            audio_score: Deepfake probability from audio model (0-1)
            audio_confidence: Confidence in audio prediction (0-1)
            is_image: If True, ignore audio entirely and use video-only
            
        Returns:
            Dict with fused probability, verdict, and confidence
        """
        # For images, use video score directly (no audio available)
        if is_image or audio_confidence == 0:
            fused_score = video_score
            overall_confidence = video_confidence
        else:
            # Confidence-weighted fusion for videos with audio
            total_confidence = video_confidence + audio_confidence
            
            if total_confidence > 0:
                adjusted_video_weight = (self.video_weight * video_confidence) / total_confidence
                adjusted_audio_weight = (self.audio_weight * audio_confidence) / total_confidence
                
                # Normalize weights
                weight_sum = adjusted_video_weight + adjusted_audio_weight
                if weight_sum > 0:
                    adjusted_video_weight /= weight_sum
                    adjusted_audio_weight /= weight_sum
                
                fused_score = (
                    adjusted_video_weight * video_score +
                    adjusted_audio_weight * audio_score
                )
            else:
                # Fallback to video only
                fused_score = video_score
            
            # Temporal smoothing (EMA) - only for video streams, not single uploads
            if self.previous_score is not None and not is_image:
                fused_score = (
                    self.smoothing_factor * fused_score +
                    (1 - self.smoothing_factor) * self.previous_score
                )
            
            self.previous_score = fused_score
            
            # Calculate overall confidence (average both)
            overall_confidence = (video_confidence + audio_confidence) / 2
        
        # Determine verdict
        if fused_score > 0.7:
            verdict = "DEEPFAKE"
        elif fused_score > 0.5:
            verdict = "SUSPICIOUS"
        elif fused_score > 0.3:
            verdict = "UNCERTAIN"
        else:
            verdict = "AUTHENTIC"
        
        return {
            "probability": round(fused_score, 4),
            "verdict": verdict,
            "confidence": round(overall_confidence, 4)
        }
    
    def reset(self):
        """Reset temporal smoothing state"""
        self.previous_score = None
