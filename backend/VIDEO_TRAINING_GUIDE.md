# Video Model Training Guide

## Overview
The video deepfake detection pipeline has been successfully implemented! It uses the same EfficientNet-B0 architecture as the image model but processes videos by:
1. Extracting evenly-spaced frames from each video
2. Processing each frame through the model
3. Aggregating frame predictions to make a video-level decision

## Dataset Structure
Organize your video dataset as follows:
```
your_dataset_folder/
├── real/
│   ├── video1.mp4
│   ├── video2.avi
│   └── ...
└── fake/
    ├── video1.mp4
    ├── video2.mov
    └── ...
```

Supported formats: `.mp4`, `.avi`, `.mov`, `.mkv`, `.flv`, `.wmv`

## Installation
Make sure all dependencies are installed:
```bash
cd backend
pip install -r requirements.txt
```

## Training the Model

### Basic Usage
```bash
python train_video.py --data path/to/your/dataset --epochs 10
```

### Full Options
```bash
python train_video.py \
  --data path/to/your/dataset \
  --epochs 10 \
  --batch-size 8 \
  --lr 0.0001 \
  --num-frames 16 \
  --save-path models/weights/my_video_model.pth
```

### Parameters
- `--data` (required): Path to dataset folder containing `real/` and `fake/` subfolders
- `--epochs`: Number of training epochs (default: 10)
- `--batch-size`: Batch size - use smaller values for videos (default: 8)
- `--lr`: Learning rate (default: 0.0001)
- `--num-frames`: Number of frames to extract per video (default: 16)
- `--max-samples`: Limit dataset size for quick testing (optional)
- `--save-path`: Where to save the trained model (default: `models/weights/deepfake_video_detector.pth`)

### Quick Test Run
To verify everything works on a small subset:
```bash
python train_video.py --data path/to/dataset --epochs 1 --max-samples 20
```

## How It Works

### Frame Extraction
- Videos are loaded using OpenCV (`cv2.VideoCapture`)
- `num_frames` evenly-spaced frames are extracted from each video
- If a video has fewer frames than requested, frames are repeated
- Frames are converted from BGR to RGB

### Processing Pipeline
1. Each frame is resized to 224×224
2. Data augmentation applied during training (random flip, rotation, color jitter)
3. Frames normalized using ImageNet statistics
4. All frames from a video batch are processed together
5. Frame predictions are averaged to get video-level prediction

### Training Details
- **Model**: EfficientNet-B0 (pretrained on ImageNet)
- **Loss**: Binary Cross-Entropy with Logits
- **Optimizer**: Adam with learning rate scheduling
- **Train/Val Split**: 80/20
- **Best model saved** based on validation accuracy

## Expected Output
```
Using device: cuda
Loading video dataset from: path/to/dataset
Loaded 100 videos
  Real: 50, Fake: 50

Training samples: 80
Validation samples: 20
Frames per video: 16
Batch size: 8

Epoch 1/10
  Batch 0/10, Loss: 0.6234
  ...
  Train Loss: 0.5432, Train Acc: 0.7250
  Val Loss: 0.4123, Val Acc: 0.8000
  ✓ Saved best model (Val Acc: 0.8000)
...
```

## Memory Considerations
- Videos require significantly more memory than images
- Each video loads `num_frames` frames into memory
- Reduce `--batch-size` if you encounter out-of-memory errors
- Reduce `--num-frames` to use less memory per video
- GPU with 8GB+ VRAM recommended for batch size 8

## Tips for Best Results
1. **Balanced Dataset**: Ensure roughly equal numbers of real and fake videos
2. **Video Quality**: Higher resolution videos generally work better
3. **Frame Count**: 16 frames is a good balance; more frames = better accuracy but slower training
4. **Batch Size**: Start with 4-8; increase if you have more GPU memory
5. **Learning Rate**: 0.0001 is conservative; try 0.001 if training is too slow
6. **Epochs**: 10-20 epochs usually sufficient; monitor validation accuracy

## Troubleshooting

### "No videos found!"
- Check that your dataset path is correct
- Ensure videos are in `real/` and `fake/` subfolders
- Verify video file extensions are supported

### Out of Memory
- Reduce `--batch-size` (try 4 or 2)
- Reduce `--num-frames` (try 8)
- Close other GPU-intensive applications

### Low Accuracy
- Train for more epochs
- Increase dataset size
- Try different learning rates
- Ensure dataset is balanced

### Slow Training
- Verify GPU is being used (check "Using device: cuda")
- Reduce `--num-frames` for faster processing
- Increase `--batch-size` if memory allows

## Next Steps
After training, you can:
1. Load the model for inference on new videos
2. Integrate with the FastAPI backend
3. Fine-tune on domain-specific datasets
4. Experiment with different architectures or frame counts
