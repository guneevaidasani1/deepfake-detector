"""
Evaluate trained image model on test set

Usage:
    python evaluate.py \
        --model_path models/weights/deepfake_detector.pth \
        --metadata dataset/image_metadata.csv \
        --split test
"""

import argparse
import os
from pathlib import Path

import numpy as np
import pandas as pd
import timm
import torch
import torch.nn as nn
from PIL import Image
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score)
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms


class ImageDataset(Dataset):
    """Dataset for image classification"""
    
    def __init__(self, metadata_csv: str, split: str = 'test', transform=None):
        """
        Args:
            metadata_csv: Path to metadata CSV file
            split: Which split to use ('train', 'val', or 'test')
            transform: Optional transform to apply to images
        """
        self.transform = transform
        
        # Load metadata
        df = pd.read_csv(metadata_csv)
        df = df[df['split'] == split]
        
        self.filepaths = df['filepath'].tolist()
        self.labels = df['label'].tolist()
        
        print(f"Loaded {len(self.filepaths)} images from {split} split")
    
    def __len__(self):
        return len(self.filepaths)
    
    def __getitem__(self, idx):
        img_path = self.filepaths[idx]
        label = self.labels[idx]
        
        # Load image
        try:
            image = Image.open(img_path).convert('RGB')
        except Exception as e:
            print(f"Error loading {img_path}: {e}")
            # Return a blank image if loading fails
            image = Image.new('RGB', (224, 224), color='black')
        
        if self.transform:
            image = self.transform(image)
        
        return image, label


def create_model():
    """Create EfficientNet-B0 model for binary classification"""
    model = timm.create_model('efficientnet_b0', pretrained=False, num_classes=1)
    return model


def evaluate_model(
    model_path: str,
    metadata_csv: str,
    split: str = 'test',
    batch_size: int = 32,
    threshold: float = 0.5
):
    """
    Evaluate the trained model on a specific split
    
    Args:
        model_path: Path to saved model weights
        metadata_csv: Path to metadata CSV file
        split: Which split to evaluate ('train', 'val', or 'test')
        batch_size: Batch size for evaluation
        threshold: Classification threshold (default: 0.5)
    """
    # Set device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    # Create transforms (same as training)
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
    ])
    
    # Create dataset and dataloader
    dataset = ImageDataset(metadata_csv, split=split, transform=transform)
    dataloader = DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=0,
        pin_memory=True if device.type == 'cuda' else False
    )
    
    # Load model
    print(f"Loading model from {model_path}")
    model = create_model()
    model.load_state_dict(torch.load(model_path, map_location=device))
    model = model.to(device)
    model.eval()
    
    # Evaluate
    all_preds = []
    all_probs = []
    all_labels = []
    
    print(f"Evaluating on {split} split...")
    with torch.no_grad():
        for images, labels in dataloader:
            images = images.to(device)
            labels = labels.to(device)
            
            # Forward pass
            outputs = model(images)
            probs = torch.sigmoid(outputs).squeeze()
            preds = (probs > threshold).long()
            
            all_preds.extend(preds.cpu().numpy())
            all_probs.extend(probs.cpu().numpy())
            all_labels.extend(labels.cpu().numpy())
    
    # Convert to numpy arrays
    all_preds = np.array(all_preds)
    all_probs = np.array(all_probs)
    all_labels = np.array(all_labels)
    
    # Calculate metrics
    accuracy = accuracy_score(all_labels, all_preds)
    precision = precision_score(all_labels, all_preds, zero_division=0)
    recall = recall_score(all_labels, all_preds, zero_division=0)
    f1 = f1_score(all_labels, all_preds, zero_division=0)
    auc = roc_auc_score(all_labels, all_probs)
    cm = confusion_matrix(all_labels, all_preds)
    
    # Print results
    print("\n" + "="*60)
    print(f"Evaluation Results ({split} split)")
    print("="*60)
    print(f"Total samples: {len(all_labels)}")
    print(f"Threshold: {threshold}")
    print()
    print(f"Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"Precision: {precision:.4f}")
    print(f"Recall:    {recall:.4f}")
    print(f"F1 Score:  {f1:.4f}")
    print(f"AUC-ROC:   {auc:.4f}")
    print()
    print("Confusion Matrix:")
    print(f"                Predicted")
    print(f"              Real  Fake")
    print(f"Actual Real   {cm[0][0]:4d}  {cm[0][1]:4d}")
    print(f"       Fake   {cm[1][0]:4d}  {cm[1][1]:4d}")
    print()
    
    # Calculate per-class accuracy
    tn, fp, fn, tp = cm.ravel()
    real_accuracy = tn / (tn + fp) if (tn + fp) > 0 else 0
    fake_accuracy = tp / (tp + fn) if (tp + fn) > 0 else 0
    
    print(f"Real image accuracy: {real_accuracy:.4f} ({real_accuracy*100:.2f}%)")
    print(f"Fake image accuracy: {fake_accuracy:.4f} ({fake_accuracy*100:.2f}%)")
    print("="*60)
    
    return {
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1': f1,
        'auc': auc,
        'confusion_matrix': cm
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Evaluate trained deepfake detection model'
    )
    parser.add_argument(
        '--model_path',
        type=str,
        required=True,
        help='Path to saved model weights'
    )
    parser.add_argument(
        '--metadata',
        type=str,
        required=True,
        help='Path to metadata CSV file'
    )
    parser.add_argument(
        '--split',
        type=str,
        default='test',
        choices=['train', 'val', 'test'],
        help='Which split to evaluate (default: test)'
    )
    parser.add_argument(
        '--batch_size',
        type=int,
        default=32,
        help='Batch size for evaluation (default: 32)'
    )
    parser.add_argument(
        '--threshold',
        type=float,
        default=0.5,
        help='Classification threshold (default: 0.5)'
    )
    
    args = parser.parse_args()
    
    evaluate_model(
        model_path=args.model_path,
        metadata_csv=args.metadata,
        split=args.split,
        batch_size=args.batch_size,
        threshold=args.threshold
    )
