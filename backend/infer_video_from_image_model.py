"""
Inference on videos using image-based deepfake detection model
Extracts frames from video and aggregates predictions

Usage:
    python infer_video_from_image_model.py \
        --model_path models/weights/deepfake_detector.pth \
        --video_path test_video.mp4 \
        --fps 1 \
        --threshold 0.5
"""

import os
import argparse
import torch
import torch.nn as nn
from torchvision import transforms
from PIL import Image
import timm
import cv2
import numpy as np
from pathlib import Path

from processors.face_extractor import FaceExtractor


def create_model():
    """Create EfficientNet-B0 model for binary classification"""
    model = timm.create_model('efficientnet_b0', pretrained=False, num_classes=1)
    return model


def extract_frames(video_path: str, fps: int = 1):
    """
    Extract frames from video at specified FPS and crop faces
    
    Args:
        video_path: Path to video file
        fps: Frames per second to extract (default: 1)
    
    Returns:
        List of PIL Images (cropped faces)
    """
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")
    
    video_fps = cap.get(cv2.CAP_PROP_FPS)
    frame_interval = max(1, int(video_fps / fps))
    
    frames = []
    frame_count = 0
    
    # Initialize face extractor
    face_extractor = FaceExtractor()
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        
        if frame_count % frame_interval == 0:
            # Convert BGR to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Extract face
            face_img = face_extractor.extract_face(frame_rgb)
            
            pil_img = Image.fromarray(face_img)
            frames.append(pil_img)
        
        frame_count += 1
    
    cap.release()
    return frames


def predict_video(
    model_path: str,
    video_path: str,
    fps: int = 1,
    threshold: float = 0.5,
    aggregation: str = 'average'
):
    """
    Predict whether a video is deepfake using image model
    
    Args:
        model_path: Path to saved model weights
        video_path: Path to video file
        fps: Frames per second to extract (default: 1)
        threshold: Classification threshold (default: 0.5)
        aggregation: How to aggregate frame predictions ('average', 'max', 'voting')
    
    Returns:
        Dictionary with prediction results
    """
    # Set device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    # Load model
    print(f"Loading model from {model_path}")
    model = create_model()
    model.load_state_dict(torch.load(model_path, map_location=device))
    model = model.to(device)
    model.eval()
    
    # Create transform
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    
    # Extract frames
    print(f"Extracting frames from {video_path} at {fps} FPS...")
    frames = extract_frames(video_path, fps=fps)
    print(f"Extracted {len(frames)} frames")
    
    if len(frames) == 0:
        raise ValueError("No frames extracted from video")
    
    # Predict on each frame
    predictions = []
    probabilities = []
    
    print("Running inference on frames...")
    with torch.no_grad():
        for i, frame in enumerate(frames):
            # Transform and add batch dimension
            img_tensor = transform(frame).unsqueeze(0).to(device)
            
            # Forward pass
            output = model(img_tensor)
            prob = torch.sigmoid(output).item()
            pred = 1 if prob > threshold else 0
            
            predictions.append(pred)
            probabilities.append(prob)
            
            if (i + 1) % 10 == 0:
                print(f"Processed {i + 1}/{len(frames)} frames")
    
    # Aggregate predictions
    if aggregation == 'average':
        final_prob = np.mean(probabilities)
        final_pred = 1 if final_prob > threshold else 0
    elif aggregation == 'max':
        final_prob = np.max(probabilities)
        final_pred = 1 if final_prob > threshold else 0
    elif aggregation == 'voting':
        final_pred = 1 if np.mean(predictions) > 0.5 else 0
        final_prob = np.mean(probabilities)
    else:
        raise ValueError(f"Unknown aggregation method: {aggregation}")
    
    # Print results
    print("\n" + "="*60)
    print("Video Prediction Results")
    print("="*60)
    print(f"Video: {video_path}")
    print(f"Frames analyzed: {len(frames)}")
    print(f"Aggregation method: {aggregation}")
    print(f"Threshold: {threshold}")
    print()
    print(f"Final probability: {final_prob:.4f} ({final_prob*100:.2f}%)")
    print(f"Prediction: {'FAKE/DEEPFAKE' if final_pred == 1 else 'REAL'}")
    print()
    print(f"Frame-level statistics:")
    print(f"  Min probability: {np.min(probabilities):.4f}")
    print(f"  Max probability: {np.max(probabilities):.4f}")
    print(f"  Mean probability: {np.mean(probabilities):.4f}")
    print(f"  Std deviation: {np.std(probabilities):.4f}")
    print(f"  Frames classified as fake: {sum(predictions)}/{len(predictions)}")
    print("="*60)
    
    return {
        'video_path': video_path,
        'prediction': final_pred,
        'probability': final_prob,
        'num_frames': len(frames),
        'frame_predictions': predictions,
        'frame_probabilities': probabilities,
        'aggregation': aggregation
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Predict deepfake on video using image model'
    )
    parser.add_argument(
        '--model_path',
        type=str,
        default='models/weights/deepfake_detector.pth',
        help='Path to saved model weights (default: models/weights/deepfake_detector.pth)'
    )
    parser.add_argument(
        '--video_path',
        type=str,
        required=True,
        help='Path to video file'
    )
    parser.add_argument(
        '--fps',
        type=int,
        default=1,
        help='Frames per second to extract (default: 1)'
    )
    parser.add_argument(
        '--threshold',
        type=float,
        default=0.5,
        help='Classification threshold (default: 0.5)'
    )
    parser.add_argument(
        '--aggregation',
        type=str,
        default='average',
        choices=['average', 'max', 'voting'],
        help='How to aggregate frame predictions (default: average)'
    )
    
    args = parser.parse_args()
    
    result = predict_video(
        model_path=args.model_path,
        video_path=args.video_path,
        fps=args.fps,
        threshold=args.threshold,
        aggregation=args.aggregation
    )
