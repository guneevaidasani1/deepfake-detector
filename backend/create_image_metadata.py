"""
Create metadata CSV for image dataset with train/val/test splits

Usage:
    python create_image_metadata.py \
        --real_dir dataset/real \
        --fake_dir dataset/fake \
        --output_csv dataset/image_metadata.csv \
        --train_ratio 0.8 \
        --val_ratio 0.1 \
        --test_ratio 0.1
"""

import os
import argparse
import pandas as pd
import random
from pathlib import Path
from typing import List, Tuple


def get_image_files(directory: str) -> List[str]:
    """Get all image files from a directory"""
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp'}
    image_files = []
    
    directory = Path(directory)
    if not directory.exists():
        print(f"Warning: Directory {directory} does not exist")
        return []
    
    for file_path in directory.rglob('*'):
        if file_path.is_file() and file_path.suffix.lower() in image_extensions:
            image_files.append(str(file_path))
    
    return image_files


def create_metadata(
    real_dir: str,
    fake_dir: str,
    output_csv: str,
    train_ratio: float = 0.8,
    val_ratio: float = 0.1,
    test_ratio: float = 0.1,
    seed: int = 42
):
    """
    Create metadata CSV with train/val/test splits
    
    Args:
        real_dir: Directory containing real images
        fake_dir: Directory containing fake/AI-generated images
        output_csv: Output CSV file path
        train_ratio: Ratio of training data (default: 0.8)
        val_ratio: Ratio of validation data (default: 0.1)
        test_ratio: Ratio of test data (default: 0.1)
        seed: Random seed for reproducibility
    """
    # Validate ratios
    assert abs(train_ratio + val_ratio + test_ratio - 1.0) < 1e-6, \
        "train_ratio + val_ratio + test_ratio must equal 1.0"
    
    # Set random seed
    random.seed(seed)
    
    # Get image files
    print(f"Scanning {real_dir} for real images...")
    real_files = get_image_files(real_dir)
    print(f"Found {len(real_files)} real images")
    
    print(f"Scanning {fake_dir} for fake images...")
    fake_files = get_image_files(fake_dir)
    print(f"Found {len(fake_files)} fake images")
    
    if len(real_files) == 0 or len(fake_files) == 0:
        raise ValueError("No images found in one or both directories")
    
    # Create data list with labels
    data = []
    
    # Add real images (label = 0)
    for filepath in real_files:
        data.append({
            'filepath': filepath,
            'label': 0,
            'class': 'real'
        })
    
    # Add fake images (label = 1)
    for filepath in fake_files:
        data.append({
            'filepath': filepath,
            'label': 1,
            'class': 'fake'
        })
    
    # Shuffle data
    random.shuffle(data)
    
    # Split into train/val/test
    total = len(data)
    train_end = int(total * train_ratio)
    val_end = train_end + int(total * val_ratio)
    
    for i, item in enumerate(data):
        if i < train_end:
            item['split'] = 'train'
        elif i < val_end:
            item['split'] = 'val'
        else:
            item['split'] = 'test'
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Print statistics
    print("\n" + "="*60)
    print("Dataset Statistics:")
    print("="*60)
    print(f"Total images: {len(df)}")
    print(f"  Real: {len(df[df['label'] == 0])} ({len(df[df['label'] == 0])/len(df)*100:.1f}%)")
    print(f"  Fake: {len(df[df['label'] == 1])} ({len(df[df['label'] == 1])/len(df)*100:.1f}%)")
    print()
    
    for split in ['train', 'val', 'test']:
        split_df = df[df['split'] == split]
        real_count = len(split_df[split_df['label'] == 0])
        fake_count = len(split_df[split_df['label'] == 1])
        print(f"{split.capitalize()} set: {len(split_df)} images")
        print(f"  Real: {real_count} ({real_count/len(split_df)*100:.1f}%)")
        print(f"  Fake: {fake_count} ({fake_count/len(split_df)*100:.1f}%)")
        print()
    
    # Save to CSV
    output_path = Path(output_csv)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_csv, index=False)
    print(f"Metadata saved to: {output_csv}")
    print("="*60)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Create metadata CSV for image dataset'
    )
    parser.add_argument(
        '--real_dir',
        type=str,
        required=True,
        help='Directory containing real images'
    )
    parser.add_argument(
        '--fake_dir',
        type=str,
        required=True,
        help='Directory containing fake/AI-generated images'
    )
    parser.add_argument(
        '--output_csv',
        type=str,
        required=True,
        help='Output CSV file path'
    )
    parser.add_argument(
        '--train_ratio',
        type=float,
        default=0.8,
        help='Ratio of training data (default: 0.8)'
    )
    parser.add_argument(
        '--val_ratio',
        type=float,
        default=0.1,
        help='Ratio of validation data (default: 0.1)'
    )
    parser.add_argument(
        '--test_ratio',
        type=float,
        default=0.1,
        help='Ratio of test data (default: 0.1)'
    )
    parser.add_argument(
        '--seed',
        type=int,
        default=42,
        help='Random seed for reproducibility (default: 42)'
    )
    
    args = parser.parse_args()
    
    create_metadata(
        real_dir=args.real_dir,
        fake_dir=args.fake_dir,
        output_csv=args.output_csv,
        train_ratio=args.train_ratio,
        val_ratio=args.val_ratio,
        test_ratio=args.test_ratio,
        seed=args.seed
    )
