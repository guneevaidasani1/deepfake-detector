"""
Video Dataset for Deepfake Detection
Loads videos from real/fake folders and extracts frames for training
"""

import os
import random
from pathlib import Path

import cv2
import numpy as np
import torch
from PIL import Image
from torch.utils.data import Dataset

from processors.face_extractor import FaceExtractor


class VideoDataset(Dataset):
    """Dataset for real and fake video files"""
    
    def __init__(self, data_dir: str, transform=None, num_frames: int = 16, max_samples: int = None):
        """
        Args:
            data_dir: Root directory containing 'real' and 'fake' subdirectories
            transform: Torchvision transforms to apply to each frame
            num_frames: Number of frames to extract per video
            max_samples: Maximum number of videos to load (for testing)
        """
        self.transform = transform
        self.num_frames = num_frames
        self.samples = []
        self.face_extractor = FaceExtractor()
        
        real_dir = Path(data_dir) / "real"
        fake_dir = Path(data_dir) / "fake"
        
        # Video extensions to look for
        video_extensions = ['*.mp4', '*.avi', '*.mov', '*.mkv', '*.flv', '*.wmv']
        
        # Load real videos (label = 0)
        if real_dir.exists():
            real_videos = []
            for ext in video_extensions:
                real_videos.extend(list(real_dir.glob(ext)))
            for video_path in real_videos:
                self.samples.append((str(video_path), 0))
        
        # Load fake videos (label = 1)
        if fake_dir.exists():
            fake_videos = []
            for ext in video_extensions:
                fake_videos.extend(list(fake_dir.glob(ext)))
            for video_path in fake_videos:
                self.samples.append((str(video_path), 1))
        
        # Shuffle samples
        random.shuffle(self.samples)
        
        # Limit samples if specified
        if max_samples:
            self.samples = self.samples[:max_samples]
        
        print(f"Loaded {len(self.samples)} videos")
        real_count = sum(1 for _, label in self.samples if label == 0)
        fake_count = sum(1 for _, label in self.samples if label == 1)
        print(f"  Real: {real_count}, Fake: {fake_count}")
    
    def __len__(self):
        return len(self.samples)
    
    def extract_frames(self, video_path: str) -> list:
        """
        Extract evenly spaced frames from a video
        
        Args:
            video_path: Path to video file
            
        Returns:
            List of frames as numpy arrays (H, W, C)
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        # Get total frame count
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        if total_frames == 0:
            raise ValueError(f"Video has no frames: {video_path}")
        
        # Calculate frame indices to extract (evenly spaced)
        if total_frames < self.num_frames:
            # If video has fewer frames than requested, repeat frames
            frame_indices = np.linspace(0, total_frames - 1, self.num_frames, dtype=int)
        else:
            frame_indices = np.linspace(0, total_frames - 1, self.num_frames, dtype=int)
        
        frames = []
        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            
            if ret:
                # Convert BGR to RGB
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frames.append(frame)
            else:
                # If frame read fails, use last successful frame or black frame
                if frames:
                    frames.append(frames[-1])
                else:
                    # Create black frame with default size
                    frames.append(np.zeros((224, 224, 3), dtype=np.uint8))
        
        cap.release()
        return frames
    
    def __getitem__(self, idx):
        video_path, label = self.samples[idx]
        
        try:
            # Extract frames
            frames = self.extract_frames(video_path)
            
            # Apply transforms to each frame
            # Apply transforms to each frame
            if self.transform:
                transformed_frames = []
                for frame in frames:
                    # Extract face (or center crop fallback)
                    face_img = self.face_extractor.extract_face(frame)
                    
                    # Convert numpy array to PIL Image for transforms
                    frame_pil = Image.fromarray(face_img)
                    frame_tensor = self.transform(frame_pil)
                    transformed_frames.append(frame_tensor)
                
                # Stack frames into a single tensor (num_frames, C, H, W)
                frames_tensor = torch.stack(transformed_frames)
            else:
                # Convert to tensor without transforms, but still extract face
                processed_frames = []
                for frame in frames:
                    face_img = self.face_extractor.extract_face(frame)
                    processed_frames.append(face_img)
                
                frames_tensor = torch.from_numpy(np.array(processed_frames)).permute(0, 3, 1, 2).float() / 255.0
            
            return frames_tensor, torch.tensor(label, dtype=torch.float32)
            
        except Exception as e:
            print(f"Error loading video {video_path}: {e}")
            # Return a random valid sample instead
            return self.__getitem__(random.randint(0, len(self.samples) - 1))
