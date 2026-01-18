"""
Audio Processor for Deepfake Detection
Extracts audio and generates Mel-spectrograms using Librosa
"""

import numpy as np
import tempfile
import os
import subprocess
from typing import Tuple

# Lazy load the model
_audio_model = None


def get_audio_model():
    global _audio_model
    if _audio_model is None:
        from models.audio_model import AudioDeepfakeModel
        _audio_model = AudioDeepfakeModel()
    return _audio_model


class AudioProcessor:
    """
    Process audio from media blobs for deepfake detection
    - Extract audio from video using FFmpeg
    - Generate Mel-spectrograms
    - Preprocess for model inference
    """
    
    def __init__(
        self,
        sample_rate: int = 16000,
        n_mels: int = 128,
        n_fft: int = 2048,
        hop_length: int = 512
    ):
        self.sample_rate = sample_rate
        self.n_mels = n_mels
        self.n_fft = n_fft
        self.hop_length = hop_length
    
    def extract_audio(self, media_bytes: bytes) -> np.ndarray:
        """Extract audio from media blob using FFmpeg"""
        # Write input to temp file
        with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as f:
            f.write(media_bytes)
            input_path = f.name
        
        output_path = input_path.replace('.webm', '.wav')
        
        try:
            # Use FFmpeg to extract audio
            cmd = [
                'ffmpeg', '-y', '-i', input_path,
                '-vn', '-acodec', 'pcm_s16le',
                '-ar', str(self.sample_rate),
                '-ac', '1',
                output_path
            ]
            subprocess.run(cmd, capture_output=True, check=True)
            
            # Load audio with librosa
            import librosa
            audio, _ = librosa.load(output_path, sr=self.sample_rate)
            return audio
            
        except subprocess.CalledProcessError:
            # Return silence if extraction fails
            return np.zeros(self.sample_rate, dtype=np.float32)
        finally:
            # Cleanup temp files
            if os.path.exists(input_path):
                os.unlink(input_path)
            if os.path.exists(output_path):
                os.unlink(output_path)
    
    def compute_mel_spectrogram(self, audio: np.ndarray) -> np.ndarray:
        """Generate Mel-spectrogram from audio"""
        import librosa
        
        # Ensure minimum length
        if len(audio) < self.n_fft:
            audio = np.pad(audio, (0, self.n_fft - len(audio)))
        
        # Compute Mel-spectrogram
        mel_spec = librosa.feature.melspectrogram(
            y=audio,
            sr=self.sample_rate,
            n_mels=self.n_mels,
            n_fft=self.n_fft,
            hop_length=self.hop_length
        )
        
        # Convert to log scale (dB)
        mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
        
        # Normalize to [0, 1]
        mel_spec_norm = (mel_spec_db - mel_spec_db.min()) / (mel_spec_db.max() - mel_spec_db.min() + 1e-8)
        
        return mel_spec_norm
    
    def preprocess_spectrogram(self, mel_spec: np.ndarray, target_width: int = 128) -> np.ndarray:
        """Preprocess spectrogram for model input"""
        import cv2
        
        # Resize to fixed width while keeping n_mels height
        current_width = mel_spec.shape[1]
        
        if current_width != target_width:
            mel_spec = cv2.resize(
                mel_spec.astype(np.float32),
                (target_width, self.n_mels),
                interpolation=cv2.INTER_LINEAR
            )
        
        # Add channel dimension: (1, n_mels, width)
        mel_spec = np.expand_dims(mel_spec, axis=0)
        
        return mel_spec.astype(np.float32)
    
    def process(self, media_bytes: bytes) -> Tuple[float, float]:
        """
        Main processing pipeline
        Returns: (deepfake_probability, confidence)
        """
        try:
            # Extract audio
            audio = self.extract_audio(media_bytes)
            
            # Check if we got valid audio
            if np.max(np.abs(audio)) < 0.001:
                return 0.5, 0.0  # No audio detected
            
            # Generate Mel-spectrogram
            mel_spec = self.compute_mel_spectrogram(audio)
            
            # Preprocess
            features = self.preprocess_spectrogram(mel_spec)
            
            # Add batch dimension
            batch = np.expand_dims(features, axis=0)
            
            # Run inference
            model = get_audio_model()
            score = model.predict(batch)
            
            # Confidence based on audio energy
            energy = np.sqrt(np.mean(audio ** 2))
            confidence = min(1.0, energy * 10)
            
            return float(score), float(confidence)
            
        except Exception as e:
            print(f"Audio processing error: {e}")
            return 0.5, 0.0
