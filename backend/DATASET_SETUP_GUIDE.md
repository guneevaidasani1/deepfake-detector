# Dataset Setup Guide

## Quick Start: Download and Setup a Dataset

### Step 1: Download a Dataset

#### Option A: CIFAKE (Recommended for beginners - 120k images)
1. Go to Kaggle: https://www.kaggle.com/datasets/birdy654/cifake-real-and-ai-generated-synthetic-images
2. Click "Download" (you may need to create a free Kaggle account)
3. Extract the ZIP file to a folder, e.g., `C:\Users\LENOVO\Downloads\cifake`

#### Option B: 140k Real and Fake Faces (What the code was designed for)
1. Go to Kaggle: https://www.kaggle.com/datasets/xhlulu/140k-real-and-fake-faces
2. Click "Download"
3. Extract to `C:\Users\LENOVO\Downloads\real-vs-fake`

#### Option C: DeepDetect-2025 (Latest, 100k+ images)
1. Search Kaggle for "DeepDetect-2025"
2. Download and extract

### Step 2: Organize Your Dataset

Your dataset folder should look like this:
```
your_dataset_folder/
├── real/
│   ├── image1.jpg
│   ├── image2.jpg
│   ├── image3.png
│   └── ...
└── fake/
    ├── image1.jpg
    ├── image2.jpg
    ├── image3.png
    └── ...
```

**Important**: The folder must have exactly two subfolders named `real` and `fake`.

### Step 3: Run Training with the Correct Path

Replace `path/to/dataset` with your actual path:

```bash
# Example 1: If you downloaded to Downloads folder
python train.py --data "C:\Users\LENOVO\Downloads\cifake" --epochs 10

# Example 2: If you extracted to a specific location
python train.py --data "C:\Users\LENOVO\Downloads\real-vs-fake\train" --epochs 10

# Example 3: Quick test with limited samples
python train.py --data "C:\Users\LENOVO\Downloads\cifake" --epochs 2 --max-samples 1000
```

### Step 4: Verify Your Dataset Structure

Before training, check that your folders are set up correctly:

```powershell
# Navigate to your dataset folder
cd "C:\Users\LENOVO\Downloads\cifake"

# List the contents - you should see 'real' and 'fake' folders
dir

# Check how many images in each folder
dir real
dir fake
```

## Common Issues

### Issue 1: "No images found"
**Cause**: Wrong path or missing real/fake folders
**Solution**: 
- Double-check the path is correct
- Make sure you have `real/` and `fake/` subfolders
- Check that images are directly in these folders (not in nested subfolders)

### Issue 2: Dataset not organized correctly
Some datasets come pre-organized, others don't. You may need to:

1. Create `real` and `fake` folders manually
2. Move images into the correct folders based on their labels
3. Use the provided `sort_dataset.py` script if available

### Issue 3: Path has spaces
**Solution**: Use quotes around the path:
```bash
python train.py --data "C:\Users\LENOVO\My Folder\dataset" --epochs 10
```

## Example: Setting Up CIFAKE Dataset

```powershell
# 1. After downloading CIFAKE from Kaggle, extract it
# 2. The structure should already have 'real' and 'fake' folders
# 3. Navigate to backend
cd C:\Users\LENOVO\Documents\GitHub\deepfake-detector\backend

# 4. Run training (adjust path to where you extracted)
python train.py --data "C:\Users\LENOVO\Downloads\cifake" --epochs 10 --batch-size 32
```

## Quick Test Without Downloading

If you want to test the code works before downloading a large dataset:

1. Create a test dataset manually:
```powershell
# Create test folders
mkdir C:\Users\LENOVO\test_dataset\real
mkdir C:\Users\LENOVO\test_dataset\fake

# Copy some random images from your computer into these folders
# (any JPG or PNG images will work for testing)
```

2. Run training:
```bash
python train.py --data "C:\Users\LENOVO\test_dataset" --epochs 1 --max-samples 10
```

## Recommended Datasets for Your Project

1. **CIFAKE** - 120k images, easy to use
   - Link: https://www.kaggle.com/datasets/birdy654/cifake-real-and-ai-generated-synthetic-images

2. **140k Real and Fake Faces** - What the original code used
   - Link: https://www.kaggle.com/datasets/xhlulu/140k-real-and-fake-faces

3. **DeepDetect-2025** - Latest models (2025)
   - Search on Kaggle

## Next Steps

After setting up your dataset:
1. Start with a small test: `--epochs 1 --max-samples 1000`
2. If it works, run full training: `--epochs 10`
3. Monitor the output for accuracy improvements
4. The best model will be saved to `models/weights/deepfake_detector.pth`
