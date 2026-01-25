"""
Training Script for Video Deepfake Detection Model
Fine-tunes EfficientNet-B0 on video datasets by extracting and aggregating frames

Usage:
    python train_video.py --data path/to/video/dataset --epochs 10 --batch-size 8
"""

import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import transforms
import timm
from pathlib import Path
import argparse

from video_dataset import VideoDataset


def create_model():
    """Create EfficientNet-B0 model for binary classification"""
    model = timm.create_model(
        'efficientnet_b0',
        pretrained=True,
        num_classes=1  # Binary classification
    )
    return model


def train_model(
    data_dir: str,
    epochs: int = 10,
    batch_size: int = 8,
    learning_rate: float = 0.0001,
    num_frames: int = 16,
    max_samples: int = None,
    save_path: str = "models/weights/deepfake_video_detector.pth",
    use_class_weights: bool = True,
    threshold: float = 0.5
):
    """Train the video deepfake detection model"""
    
    # Check for GPU
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    # Data transforms (same as image model)
    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])
    
    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])
    
    # Create dataset
    print(f"\nLoading video dataset from: {data_dir}")
    full_dataset = VideoDataset(
        data_dir, 
        transform=train_transform, 
        num_frames=num_frames,
        max_samples=max_samples
    )
    
    if len(full_dataset) == 0:
        print("ERROR: No videos found!")
        print(f"Make sure to place videos in: {data_dir}/real/ and {data_dir}/fake/")
        return
    
    # Split into train/val (80/20)
    train_size = int(0.8 * len(full_dataset))
    val_size = len(full_dataset) - train_size
    train_dataset, val_dataset = torch.utils.data.random_split(
        full_dataset, [train_size, val_size]
    )
    
    # Use validation transform for val set
    val_dataset.dataset.transform = val_transform
    
    # Data loaders (smaller batch size for videos due to memory)
    train_loader = DataLoader(
        train_dataset, 
        batch_size=batch_size, 
        shuffle=True, 
        num_workers=0,
        pin_memory=True if torch.cuda.is_available() else False
    )
    val_loader = DataLoader(
        val_dataset, 
        batch_size=batch_size, 
        shuffle=False, 
        num_workers=0,
        pin_memory=True if torch.cuda.is_available() else False
    )
    
    print(f"\nTraining samples: {len(train_dataset)}")
    print(f"Validation samples: {len(val_dataset)}")
    print(f"Frames per video: {num_frames}")
    print(f"Batch size: {batch_size}")
    
    # Calculate class distribution
    real_count = sum(1 for _, label in full_dataset.samples if label == 0)
    fake_count = sum(1 for _, label in full_dataset.samples if label == 1)
    total_count = len(full_dataset)
    
    print(f"\nClass distribution:")
    print(f"  Real: {real_count} ({real_count/total_count*100:.1f}%)")
    print(f"  Fake: {fake_count} ({fake_count/total_count*100:.1f}%)")
    
    # Calculate class weights
    if use_class_weights and real_count > 0 and fake_count > 0:
        weight_for_0 = total_count / (2.0 * real_count)
        weight_for_1 = total_count / (2.0 * fake_count)
        pos_weight = torch.tensor([weight_for_1 / weight_for_0]).to(device)
        print(f"\nUsing class weights to reduce bias:")
        print(f"  Positive class weight: {pos_weight.item():.3f}")
    else:
        pos_weight = None
        print(f"\nNot using class weights")
    print()
    
    # Create model
    model = create_model()
    model = model.to(device)
    
    # Loss and optimizer with optional class weighting
    if pos_weight is not None:
        criterion = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    else:
        criterion = nn.BCEWithLogitsLoss()
    
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, mode='min', patience=2, factor=0.5)
    
    # Training loop
    best_val_acc = 0.0
    
    for epoch in range(epochs):
        # Training phase
        model.train()
        train_loss = 0.0
        train_correct = 0
        train_total = 0
        
        for batch_idx, (videos, labels) in enumerate(train_loader):
            # videos shape: (batch_size, num_frames, C, H, W)
            # labels shape: (batch_size,)
            
            batch_size_actual = videos.size(0)
            num_frames_actual = videos.size(1)
            
            # Reshape to process all frames at once
            # (batch_size * num_frames, C, H, W)
            frames = videos.view(-1, videos.size(2), videos.size(3), videos.size(4))
            frames = frames.to(device)
            labels = labels.to(device).unsqueeze(1)
            
            optimizer.zero_grad()
            
            # Forward pass through all frames
            frame_outputs = model(frames)  # (batch_size * num_frames, 1)
            
            # Reshape back to (batch_size, num_frames, 1)
            frame_outputs = frame_outputs.view(batch_size_actual, num_frames_actual, 1)
            
            # Aggregate frame predictions (average)
            video_outputs = frame_outputs.mean(dim=1)  # (batch_size, 1)
            
            # Compute loss on video-level predictions
            loss = criterion(video_outputs, labels)
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item()
            predictions = (torch.sigmoid(video_outputs) > threshold).float()
            train_correct += (predictions == labels).sum().item()
            train_total += labels.size(0)
            
            if batch_idx % 10 == 0:
                print(f"  Batch {batch_idx}/{len(train_loader)}, Loss: {loss.item():.4f}")
        
        train_acc = train_correct / train_total
        
        # Validation phase
        model.eval()
        val_loss = 0.0
        val_correct = 0
        val_total = 0
        
        with torch.no_grad():
            for videos, labels in val_loader:
                batch_size_actual = videos.size(0)
                num_frames_actual = videos.size(1)
                
                # Reshape frames
                frames = videos.view(-1, videos.size(2), videos.size(3), videos.size(4))
                frames = frames.to(device)
                labels = labels.to(device).unsqueeze(1)
                
                # Forward pass
                frame_outputs = model(frames)
                frame_outputs = frame_outputs.view(batch_size_actual, num_frames_actual, 1)
                
                # Aggregate
                video_outputs = frame_outputs.mean(dim=1)
                
                loss = criterion(video_outputs, labels)
                
                val_loss += loss.item()
                predictions = (torch.sigmoid(video_outputs) > threshold).float()
                val_correct += (predictions == labels).sum().item()
                val_total += labels.size(0)
        
        val_acc = val_correct / val_total
        avg_val_loss = val_loss / len(val_loader)
        avg_train_loss = train_loss / len(train_loader)
        
        print(f"\nEpoch {epoch + 1}/{epochs}")
        print(f"  Train Loss: {avg_train_loss:.4f}, Train Acc: {train_acc:.4f}")
        print(f"  Val Loss: {avg_val_loss:.4f}, Val Acc: {val_acc:.4f}")
        
        scheduler.step(avg_val_loss)
        
        # Save best model
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            
            # Create directory if needed
            save_dir = Path(save_path).parent
            save_dir.mkdir(parents=True, exist_ok=True)
            
            # Save model weights
            torch.save(model.state_dict(), save_path)
            print(f"  ✓ Saved best model (Val Acc: {val_acc:.4f})")
    
    print(f"\n{'='*60}")
    print(f"Training complete!")
    print(f"Best validation accuracy: {best_val_acc:.4f}")
    print(f"Model saved to: {save_path}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Train video deepfake detection model')
    parser.add_argument('--data', type=str, required=True, help='Path to video dataset directory (containing real/ and fake/ folders)')
    parser.add_argument('--epochs', type=int, default=10, help='Number of epochs')
    parser.add_argument('--batch-size', type=int, default=8, help='Batch size (use smaller values for videos)')
    parser.add_argument('--lr', type=float, default=0.0001, help='Learning rate')
    parser.add_argument('--num-frames', type=int, default=16, help='Number of frames to extract per video')
    parser.add_argument('--max-samples', type=int, default=None, help='Max samples to use (for quick testing)')
    parser.add_argument('--save-path', type=str, default='models/weights/deepfake_video_detector.pth', help='Path to save model weights')
    parser.add_argument('--no-class-weights', action='store_true', help='Disable class weighting')
    parser.add_argument('--threshold', type=float, default=0.5, help='Classification threshold (0.4-0.6 to adjust bias)')
    
    args = parser.parse_args()
    
    train_model(
        data_dir=args.data,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr,
        num_frames=args.num_frames,
        max_samples=args.max_samples,
        save_path=args.save_path,
        use_class_weights=not args.no_class_weights,
        threshold=args.threshold
    )
