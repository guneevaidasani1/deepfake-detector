# Dataset Mixing & Bias Reduction Guide

## 🎯 Overview

This guide covers two critical improvements for your deepfake detection model:
1. **Dataset Mixing**: Combine multiple datasets for better generalization
2. **Bias Reduction**: Fix the issue where the model predicts everything as AI-generated

---

## 📊 Part 1: Mixing Datasets

### Why Mix Datasets?

Mixing multiple datasets helps your model:
- **Generalize better** across different AI generation methods
- **Handle diverse content** (faces, objects, scenes)
- **Reduce overfitting** to a single dataset's characteristics
- **Improve real-world performance**

### How to Mix Datasets

#### Step 1: Download Multiple Datasets

Download 2-3 datasets from different sources:
- **CIFAKE**: 120k images (CIFAR-based)
- **DeepDetect-2025**: 100k+ images (StyleGAN, DALL-E, Midjourney)
- **140k Real and Fake Faces**: Face-focused dataset
- **ImagiNet**: 200k high-resolution images

#### Step 2: Use the Mixing Script

```bash
cd backend

# Mix two datasets with balancing
python mix_datasets.py \
  --sources "C:\path\to\dataset1" "C:\path\to\dataset2"\
  --output "C:\mixed_dataset"\
  --balance

# Mix three datasets
python mix_datasets.py \
  --sources "C:\cifake" "C:\deepdetect" "C:\faces" \
  --output "C:\mixed_dataset" \
  --balance

# Mix only images (exclude videos)
python mix_datasets.py \
  --sources "C:\dataset1" "C:\dataset2" \
  --output "C:\mixed_images" \
  --balance \
  --image-only

# Mix only videos
python mix_datasets.py \
  --sources "C:\videos1" "C:\videos2" \
  --output "C:\mixed_videos" \
  --balance \
  --video-only
```

#### What the Script Does

1. **Scans** all source datasets
2. **Counts** real and fake samples in each
3. **Balances** by taking equal amounts from each dataset
4. **Copies** files to a new mixed dataset folder
5. **Reports** final statistics

#### Example Output

```
============================================================
Dataset Mixing Utility
============================================================
Output directory: C:\mixed_dataset
Balance datasets: True
File types: All

Dataset: cifake
  Real: 60000, Fake: 60000
Dataset: deepdetect
  Real: 50000, Fake: 50000

Balancing: Taking 50000 real and 50000 fake from each dataset

============================================================
Copying files...
============================================================

Processing: cifake
  Copied 50000 real files
  Copied 50000 fake files
Processing: deepdetect
  Copied 50000 real files
  Copied 50000 fake files

============================================================
Mixing Complete!
============================================================

Mixed dataset created at: C:\mixed_dataset
Total real files: 100000
Total fake files: 100000
Total files: 200000
Balance ratio: 1.00

You can now train with:
  python train.py --data "C:\mixed_dataset" --epochs 10
```

---

## 🎚️ Part 2: Reducing Model Bias

### The Problem

Your model is predicting **most/all images as AI-generated**. This happens when:
- Dataset is **imbalanced** (more fake than real, or vice versa)
- Model learns to **always predict the majority class**
- **No class weighting** to compensate for imbalance

### The Solution

I've updated both `train.py` and `train_video.py` with **automatic bias reduction**:

#### ✅ New Features Added

1. **Automatic Class Weighting**
   - Calculates class distribution
   - Weights loss inversely to class frequency
   - Penalizes wrong predictions on minority class more

2. **Adjustable Classification Threshold**
   - Default: 0.5 (50% probability)
   - Lower threshold (0.4): Predicts more as REAL
   - Higher threshold (0.6): Predicts more as FAKE

3. **Class Distribution Reporting**
   - Shows real vs fake percentages
   - Displays applied weights
   - Helps diagnose imbalance issues

### How to Use Bias Reduction

#### Default (Recommended)

```bash
# Class weighting is enabled by default
python train.py --data "C:\your_dataset" --epochs 10
```

You'll see output like:
```
Class distribution:
  Real: 45000 (45.0%)
  Fake: 55000 (55.0%)

Using class weights to reduce bias:
  Positive class weight: 1.222
```

#### Adjust Classification Threshold

If model still predicts too many as FAKE:
```bash
# Lower threshold = predict more as REAL
python train.py --data "C:\dataset" --epochs 10 --threshold 0.4
```

If model predicts too many as REAL:
```bash
# Higher threshold = predict more as FAKE
python train.py --data "C:\dataset" --epochs 10 --threshold 0.6
```

#### Disable Class Weighting (Not Recommended)

```bash
python train.py --data "C:\dataset" --epochs 10 --no-class-weights
```

### Understanding Class Weights

**Example**: Dataset has 30% real, 70% fake

```
Real count: 30,000 (30%)
Fake count: 70,000 (70%)

Weight calculation:
  weight_for_real = 100,000 / (2 * 30,000) = 1.67
  weight_for_fake = 100,000 / (2 * 70,000) = 0.71
  
  pos_weight = 0.71 / 1.67 = 0.43

This means:
- Mistakes on REAL images are penalized MORE
- Mistakes on FAKE images are penalized LESS
- Model learns to balance predictions
```

---

## 🔧 Complete Workflow

### Recommended Training Process

#### 1. Mix Your Datasets

```bash
python mix_datasets.py \
  --sources "C:\cifake" "C:\deepdetect" \
  --output "C:\mixed_dataset" \
  --balance
```

#### 2. Train with Bias Reduction

```bash
# For images
python train.py \
  --data "C:\mixed_dataset" \
  --epochs 10 \
  --batch-size 32 \
  --lr 0.001

# For videos
python train_video.py \
  --data "C:\mixed_videos" \
  --epochs 10 \
  --batch-size 8 \
  --num-frames 16
```

#### 3. Monitor Training Output

Look for:
```
Class distribution:
  Real: 50000 (50.0%)
  Fake: 50000 (50.0%)

Using class weights to reduce bias:
  Positive class weight: 1.000

Epoch 1/10
  Train Loss: 0.6234, Train Acc: 0.6500
  Val Loss: 0.5123, Val Acc: 0.7200
```

#### 4. Adjust if Needed

If validation accuracy is good but predictions are still biased:

```bash
# Try different thresholds
python train.py --data "C:\dataset" --epochs 10 --threshold 0.45
```

---

## 📈 Expected Results

### Before Improvements
```
Predictions on test set:
  Real images: 5% predicted as real ❌
  Fake images: 95% predicted as fake ✅
  Overall accuracy: 50% (biased!)
```

### After Improvements
```
Predictions on test set:
  Real images: 85% predicted as real ✅
  Fake images: 90% predicted as fake ✅
  Overall accuracy: 87.5% (balanced!)
```

---

## 🎓 Advanced Tips

### 1. Optimal Dataset Mixing Strategy

```bash
# Mix diverse datasets for best generalization
python mix_datasets.py \
  --sources \
    "C:\cifake" \           # General objects
    "C:\faces_dataset" \    # Face-focused
    "C:\art_dataset" \      # Art/paintings
  --output "C:\super_mixed" \
  --balance
```

### 2. Threshold Tuning

| Threshold | Effect | Use When |
|-----------|--------|----------|
| 0.3-0.4 | Predicts more REAL | Model too aggressive on fake |
| 0.5 | Balanced (default) | Dataset is balanced |
| 0.6-0.7 | Predicts more FAKE | Model too lenient on fake |

### 3. Check Class Balance

Before training, verify your dataset:
```powershell
cd "C:\your_dataset"
(Get-ChildItem real).Count   # Count real images
(Get-ChildItem fake).Count   # Count fake images
```

Ideal ratio: **1:1** (50% real, 50% fake)

### 4. Incremental Mixing

Start small, then scale up:
```bash
# Test with small mix
python mix_datasets.py \
  --sources "C:\dataset1" "C:\dataset2" \
  --output "C:\test_mix" \
  --balance

# Train quick test
python train.py --data "C:\test_mix" --epochs 2 --max-samples 1000

# If good, scale up
python mix_datasets.py \
  --sources "C:\dataset1" "C:\dataset2" "C:\dataset3" \
  --output "C:\full_mix" \
  --balance
```

---

## 🐛 Troubleshooting

### Issue: "Still predicting everything as fake"

**Solutions**:
1. Check dataset balance: `dir real` vs `dir fake`
2. Lower threshold: `--threshold 0.4`
3. Verify class weights are enabled (default)
4. Train longer: `--epochs 20`

### Issue: "Class weight is NaN or infinity"

**Cause**: One class has 0 samples

**Solution**: Ensure both `real/` and `fake/` folders have files

### Issue: "Mixed dataset is too large"

**Solution**: Limit samples per dataset
```python
# Edit mix_datasets.py, line ~80
max_files = 10000  # Limit to 10k per class per dataset
```

### Issue: "Training is very slow"

**Solutions**:
1. Reduce dataset size: `--max-samples 50000`
2. Smaller batch size: `--batch-size 16`
3. Fewer frames (videos): `--num-frames 8`

---

## 📝 Summary

### Quick Commands

```bash
# 1. Mix datasets
python mix_datasets.py --sources "C:\ds1" "C:\ds2" --output "C:\mixed" --balance

# 2. Train with bias reduction (images)
python train.py --data "C:\mixed" --epochs 10

# 3. Train with bias reduction (videos)
python train_video.py --data "C:\mixed_videos" --epochs 10

# 4. Adjust threshold if needed
python train.py --data "C:\mixed" --epochs 10 --threshold 0.45
```

### Key Takeaways

✅ **Always balance your datasets** (use `--balance` flag)  
✅ **Class weighting is enabled by default** (reduces bias automatically)  
✅ **Mix diverse datasets** for better generalization  
✅ **Adjust threshold** if predictions are still biased  
✅ **Monitor class distribution** in training output  

---

## 🎯 Next Steps

1. **Stop your current training** (Ctrl+C if running)
2. **Mix your datasets** using the new script
3. **Retrain with bias reduction** features
4. **Monitor the class distribution** output
5. **Adjust threshold** if needed based on results

Good luck! Your model should now be much more balanced and accurate! 🚀
