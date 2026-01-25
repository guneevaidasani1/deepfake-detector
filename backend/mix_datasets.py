"""
Dataset Mixing Utility
Combines multiple datasets into a single balanced dataset for training

Usage:
    python mix_datasets.py --output mixed_dataset --balance
"""

import os
import shutil
from pathlib import Path
import argparse
import random
from typing import List, Tuple


def count_files(directory: Path, extensions: List[str]) -> int:
    """Count files with given extensions in directory"""
    count = 0
    for ext in extensions:
        count += len(list(directory.glob(f"*{ext}")))
    return count


def copy_files(src_dir: Path, dst_dir: Path, max_files: int = None, extensions: List[str] = None):
    """
    Copy files from source to destination
    
    Args:
        src_dir: Source directory
        dst_dir: Destination directory
        max_files: Maximum number of files to copy (None = all)
        extensions: List of file extensions to copy
    """
    if extensions is None:
        extensions = ['.jpg', '.jpeg', '.png', '.mp4', '.avi', '.mov', '.mkv']
    
    # Get all files
    all_files = []
    for ext in extensions:
        all_files.extend(list(src_dir.glob(f"*{ext}")))
        all_files.extend(list(src_dir.glob(f"*{ext.upper()}")))
    
    # Shuffle for random sampling
    random.shuffle(all_files)
    
    # Limit if specified
    if max_files:
        all_files = all_files[:max_files]
    
    # Copy files
    dst_dir.mkdir(parents=True, exist_ok=True)
    copied = 0
    
    for file_path in all_files:
        # Create unique filename to avoid conflicts
        dst_file = dst_dir / f"{src_dir.parent.name}_{src_dir.name}_{file_path.name}"
        try:
            shutil.copy2(file_path, dst_file)
            copied += 1
        except Exception as e:
            print(f"  Warning: Could not copy {file_path.name}: {e}")
    
    return copied


def mix_datasets(
    source_dirs: List[str],
    output_dir: str,
    balance: bool = True,
    image_only: bool = False,
    video_only: bool = False
):
    """
    Mix multiple datasets into one balanced dataset
    
    Args:
        source_dirs: List of dataset directories (each should have real/ and fake/ subdirs)
        output_dir: Output directory for mixed dataset
        balance: If True, balance the number of samples across datasets
        image_only: Only copy image files
        video_only: Only copy video files
    """
    output_path = Path(output_dir)
    output_real = output_path / "real"
    output_fake = output_path / "fake"
    
    # Determine file extensions
    if image_only:
        extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif']
    elif video_only:
        extensions = ['.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv']
    else:
        extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', 
                     '.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv']
    
    print(f"\n{'='*60}")
    print(f"Dataset Mixing Utility")
    print(f"{'='*60}\n")
    print(f"Output directory: {output_dir}")
    print(f"Balance datasets: {balance}")
    print(f"File types: {'Images only' if image_only else 'Videos only' if video_only else 'All'}\n")
    
    # First pass: count files in each dataset
    dataset_stats = []
    for src_dir in source_dirs:
        src_path = Path(src_dir)
        if not src_path.exists():
            print(f"Warning: {src_dir} does not exist, skipping...")
            continue
        
        real_dir = src_path / "real"
        fake_dir = src_path / "fake"
        
        if not real_dir.exists() or not fake_dir.exists():
            print(f"Warning: {src_dir} missing real/ or fake/ folders, skipping...")
            continue
        
        real_count = count_files(real_dir, extensions)
        fake_count = count_files(fake_dir, extensions)
        
        dataset_stats.append({
            'path': src_path,
            'real_count': real_count,
            'fake_count': fake_count
        })
        
        print(f"Dataset: {src_path.name}")
        print(f"  Real: {real_count}, Fake: {fake_count}")
    
    if not dataset_stats:
        print("\nError: No valid datasets found!")
        return
    
    # Calculate how many files to take from each dataset
    if balance:
        # Find minimum counts across all datasets
        min_real = min(ds['real_count'] for ds in dataset_stats)
        min_fake = min(ds['fake_count'] for ds in dataset_stats)
        
        # Also balance real vs fake
        min_per_class = min(min_real, min_fake)
        
        print(f"\nBalancing: Taking {min_per_class} real and {min_per_class} fake from each dataset")
        
        for ds in dataset_stats:
            ds['take_real'] = min_per_class
            ds['take_fake'] = min_per_class
    else:
        # Take all files
        for ds in dataset_stats:
            ds['take_real'] = ds['real_count']
            ds['take_fake'] = ds['fake_count']
    
    # Second pass: copy files
    print(f"\n{'='*60}")
    print("Copying files...")
    print(f"{'='*60}\n")
    
    total_real = 0
    total_fake = 0
    
    for ds in dataset_stats:
        print(f"Processing: {ds['path'].name}")
        
        # Copy real files
        real_copied = copy_files(
            ds['path'] / "real",
            output_real,
            max_files=ds['take_real'],
            extensions=extensions
        )
        total_real += real_copied
        print(f"  Copied {real_copied} real files")
        
        # Copy fake files
        fake_copied = copy_files(
            ds['path'] / "fake",
            output_fake,
            max_files=ds['take_fake'],
            extensions=extensions
        )
        total_fake += fake_copied
        print(f"  Copied {fake_copied} fake files")
    
    print(f"\n{'='*60}")
    print("Mixing Complete!")
    print(f"{'='*60}")
    print(f"\nMixed dataset created at: {output_dir}")
    print(f"Total real files: {total_real}")
    print(f"Total fake files: {total_fake}")
    print(f"Total files: {total_real + total_fake}")
    print(f"Balance ratio: {total_real / total_fake if total_fake > 0 else 0:.2f}")
    print(f"\nYou can now train with:")
    print(f'  python train.py --data "{output_dir}" --epochs 10')
    print(f'  python train_video.py --data "{output_dir}" --epochs 10\n')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Mix multiple datasets into one balanced dataset')
    parser.add_argument('--sources', nargs='+', required=True, 
                       help='List of source dataset directories')
    parser.add_argument('--output', type=str, required=True,
                       help='Output directory for mixed dataset')
    parser.add_argument('--balance', action='store_true',
                       help='Balance the number of samples across datasets and classes')
    parser.add_argument('--image-only', action='store_true',
                       help='Only copy image files')
    parser.add_argument('--video-only', action='store_true',
                       help='Only copy video files')
    
    args = parser.parse_args()
    
    mix_datasets(
        source_dirs=args.sources,
        output_dir=args.output,
        balance=args.balance,
        image_only=args.image_only,
        video_only=args.video_only
    )
