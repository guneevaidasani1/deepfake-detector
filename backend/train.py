"""
Training Script for Deepfake Detection Model
Fine-tunes EfficientNet-B0 on the 140k Real and Fake Faces dataset

Dataset: https://www.kaggle.com/datasets/xhlulu/140k-real-and-fake-faces
Extract to: backend/data/real/ and backend/data/fake/

Usage:
    python train.py
"""


import os
import random
from pathlib import Path

import pandas as pd
import timm
import torch
import torch.nn as nn
import torch.optim as optim
from PIL import Image
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms


class AddGaussianNoise(object):
    """Add Gaussian noise to the image tensor"""
    def __init__(self, mean=0., std=1.):
        self.std = std
        self.mean = mean
        
    def __call__(self, tensor):
        # Add noise to tensor (C, H, W)
        return tensor + torch.randn(tensor.size()) * self.std + self.mean
    
    def __repr__(self):
        return self.__class__.__name__ + '(mean={0}, std={1})'.format(self.mean, self.std)


class FaceDataset(Dataset):
    """Dataset for real and fake face images"""
    
    def __init__(self, data_source, split='train', transform=None, max_samples: int = None, is_csv=False):
        self.transform = transform
        self.samples = []
        
        if is_csv:
            # Load from metadata CSV
            df = pd.read_csv(data_source)
            if split:
                df = df[df['split'] == split]
            
            for _, row in df.iterrows():
                self.samples.append((row['filepath'], row['label']))
        else:
            # Load from directory (legacy mode)
            data_dir = data_source
            real_dir = Path(data_dir) / "real"
            fake_dir = Path(data_dir) / "fake"
            
            # Load real faces (label = 0)
            if real_dir.exists():
                real_images = list(real_dir.glob("*.jpg")) + list(real_dir.glob("*.png"))
                for img_path in real_images:
                    self.samples.append((str(img_path), 0))
            
            # Load fake faces (label = 1)
            if fake_dir.exists():
                fake_images = list(fake_dir.glob("*.jpg")) + list(fake_dir.glob("*.png"))
                for img_path in fake_images:
                    self.samples.append((str(img_path), 1))
            
            # Shuffle samples
            random.shuffle(self.samples)
        
        # Limit samples if specified
        if max_samples:
            self.samples = self.samples[:max_samples]
        
        print(f"Loaded {len(self.samples)} images for {split if split else 'all'}")
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        img_path, label = self.samples[idx]
        
        try:
            image = Image.open(img_path).convert('RGB')
            if self.transform:
                image = self.transform(image)
            return image, torch.tensor(label, dtype=torch.float32)
        except Exception as e:
            print(f"Error loading {img_path}: {e}")
            # Return a random valid sample instead
            return self.__getitem__(random.randint(0, len(self.samples) - 1))


def create_model():
    """Create EfficientNet-B0 model for binary classification"""
    model = timm.create_model(
        'efficientnet_b0',
        pretrained=True,
        num_classes=1  # Binary classification
    )
    return model


def train_model(
    data_dir: str = None,
    metadata_csv: str = None,
    epochs: int = 10,
    batch_size: int = 32,
    learning_rate: float = 0.001,
    max_samples: int = None,
    save_path: str = "models/weights/deepfake_detector.pth",
    use_class_weights: bool = True,
    threshold: float = 0.5
):
    """Train the deepfake detection model"""
    
    # Check for GPU
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    # Data transforms
    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(10),
        transforms.ColorJitter(brightness=0.2, contrast=0.2),
        transforms.ToTensor(),
        AddGaussianNoise(0., 0.05),  # Add slight noise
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
    
    # Create datasets
    if metadata_csv:
        print(f"Loading data from metadata CSV: {metadata_csv}")
        train_dataset = FaceDataset(metadata_csv, split='train', transform=train_transform, max_samples=max_samples, is_csv=True)
        val_dataset = FaceDataset(metadata_csv, split='val', transform=val_transform, max_samples=max_samples, is_csv=True)
        
        # Calculate full dataset for stats
        full_samples = train_dataset.samples + val_dataset.samples
    
    elif data_dir:
        print(f"Loading data from directory: {data_dir}")
        full_dataset = FaceDataset(data_dir, split=None, transform=train_transform, max_samples=max_samples, is_csv=False)
        
        if len(full_dataset) == 0:
            print("ERROR: No images found!")
            print(f"Make sure to extract the dataset to: {data_dir}/real/ and {data_dir}/fake/")
            return
        
        # Split into train/val (80/20)
        train_size = int(0.8 * len(full_dataset))
        val_size = len(full_dataset) - train_size
        train_dataset, val_dataset = torch.utils.data.random_split(
            full_dataset, [train_size, val_size]
        )
        
        # Use validation transform for val set
        val_dataset.dataset.transform = val_transform
        
        full_samples = full_dataset.samples
    else:
        print("Error: Must provide either --data or --metadata")
        return
    
    # Data loaders
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=0)
    
    print(f"Training samples: {len(train_dataset)}")
    print(f"Validation samples: {len(val_dataset)}")
    
    # Calculate class distribution for balancing
    real_count = sum(1 for _, label in full_samples if label == 0)
    fake_count = sum(1 for _, label in full_samples if label == 1)
    total_count = len(full_samples)
    
    print(f"\nClass distribution:")
    print(f"  Real: {real_count} ({real_count/total_count*100:.1f}%)")
    print(f"  Fake: {fake_count} ({fake_count/total_count*100:.1f}%)")
    
    # Calculate class weights to handle imbalance
    if use_class_weights and real_count > 0 and fake_count > 0:
        # Weight inversely proportional to class frequency
        weight_for_0 = total_count / (2.0 * real_count)  # Weight for real (class 0)
        weight_for_1 = total_count / (2.0 * fake_count)  # Weight for fake (class 1)
        pos_weight = torch.tensor([weight_for_1 / weight_for_0]).to(device)
        print(f"\nUsing class weights to reduce bias:")
        print(f"  Positive class weight: {pos_weight.item():.3f}")
    else:
        pos_weight = None
        print(f"\nNot using class weights")
    
    # Create model
    model = create_model()
    model = model.to(device)
    
    # Loss and optimizer with optional class weighting
    if pos_weight is not None:
        criterion = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    else:
        criterion = nn.BCEWithLogitsLoss()
    
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=2)
    
    # Training loop
    best_val_acc = 0.0
    
    for epoch in range(epochs):
        # Training phase
        model.train()
        train_loss = 0.0
        train_correct = 0
        train_total = 0
        
        for batch_idx, (images, labels) in enumerate(train_loader):
            images = images.to(device)
            labels = labels.to(device).unsqueeze(1)
            
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item()
            predictions = (torch.sigmoid(outputs) > threshold).float()
            train_correct += (predictions == labels).sum().item()
            train_total += labels.size(0)
            
            if batch_idx % 50 == 0:
                print(f"  Batch {batch_idx}/{len(train_loader)}, Loss: {loss.item():.4f}")
        
        train_acc = train_correct / train_total
        
        # Validation phase
        model.eval()
        val_loss = 0.0
        val_correct = 0
        val_total = 0
        
        with torch.no_grad():
            for images, labels in val_loader:
                images = images.to(device)
                labels = labels.to(device).unsqueeze(1)
                
                outputs = model(images)
                loss = criterion(outputs, labels)
                
                val_loss += loss.item()
                predictions = (torch.sigmoid(outputs) > threshold).float()
                val_correct += (predictions == labels).sum().item()
                val_total += labels.size(0)
        
        val_acc = val_correct / val_total
        avg_val_loss = val_loss / len(val_loader)
        
        print(f"\nEpoch {epoch + 1}/{epochs}")
        print(f"  Train Loss: {train_loss / len(train_loader):.4f}, Train Acc: {train_acc:.4f}")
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
            print(f"  Saved best model (Val Acc: {val_acc:.4f})")
    
    print(f"\nTraining complete! Best validation accuracy: {best_val_acc:.4f}")
    print(f"Model saved to: {save_path}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Train deepfake detection model')
    parser.add_argument('--data', type=str, default=None, help='Path to dataset directory')
    parser.add_argument('--metadata', type=str, default=None, help='Path to metadata CSV file')
    parser.add_argument('--epochs', type=int, default=10, help='Number of epochs')
    parser.add_argument('--batch-size', type=int, default=32, help='Batch size')
    parser.add_argument('--lr', type=float, default=0.001, help='Learning rate')
    parser.add_argument('--max-samples', type=int, default=None, help='Max samples to use (for quick testing)')
    parser.add_argument('--no-class-weights', action='store_true', help='Disable class weighting')
    parser.add_argument('--threshold', type=float, default=0.5, help='Classification threshold')
    
    args = parser.parse_args()
    
    train_model(
        data_dir=args.data,
        metadata_csv=args.metadata,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr,
        max_samples=args.max_samples,
        use_class_weights=not args.no_class_weights,
        threshold=args.threshold
    )
