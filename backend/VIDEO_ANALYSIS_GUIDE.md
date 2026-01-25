# Video Deepfake Detection - Usage Guide

## Quick Start

Your deepfake detection system is now fully integrated and ready to use!

## Available Methods

### 1. Analyze Single Video (Command Line)

```bash
# Basic usage
python backend/demo_video_detection.py --video path/to/video.mp4

# With custom settings
python backend/demo_video_detection.py --video path/to/video.mp4 --fps 2 --threshold 0.6

# Use different aggregation method
python backend/demo_video_detection.py --video path/to/video.mp4 --aggregation max
```

**Parameters:**
- `--video`: Path to video file (required)
- `--fps`: Frames per second to extract (default: 1)
- `--threshold`: Classification threshold (default: 0.5)
- `--aggregation`: How to combine frame predictions - `average`, `max`, or `voting` (default: average)

---

### 2. Use the Inference Script Directly

```bash
# Analyze a video
python backend/infer_video_from_image_model.py --video_path path/to/video.mp4

# With custom settings
python backend/infer_video_from_image_model.py \
    --video_path path/to/video.mp4 \
    --fps 2 \
    --threshold 0.5 \
    --aggregation average
```

---

### 3. Run the API Server

```bash
# Start the FastAPI server
python backend/main.py
```

The server will start on `http://localhost:8000`

**API Endpoints:**

#### Upload File Analysis
```bash
# Upload and analyze a video/image
curl -X POST "http://localhost:8000/api/analyze" \
  -F "file=@path/to/video.mp4"
```

#### URL Analysis
```bash
# Analyze a video from URL (YouTube, Instagram, TikTok, etc.)
curl -X POST "http://localhost:8000/api/analyze-url" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://youtube.com/watch?v=..."}'
```

#### Health Check
```bash
curl http://localhost:8000/health
```

---

### 4. Test the System

```bash
# Run system tests
python backend/test_video_analysis.py
```

This will verify:
- ✅ Model loads correctly
- ✅ VideoDeepfakeModel class works
- ✅ VideoProcessor class works
- ✅ All dependencies are installed

---

## How It Works

### Architecture

```
Video Input
    ↓
Extract Frames (at specified FPS)
    ↓
Detect & Crop Faces
    ↓
Preprocess Frames (224x224, normalized)
    ↓
Run EfficientNet-B0 Model (trained)
    ↓
Get Predictions for Each Frame
    ↓
Aggregate Results (average/max/voting)
    ↓
Final Prediction: REAL or FAKE
```

### Model Details

- **Architecture**: EfficientNet-B0
- **Training**: Fine-tuned on deepfake dataset
- **Input**: 224×224 RGB images
- **Output**: Probability score (0-1)
  - 0 = Real
  - 1 = Fake/Deepfake
- **Location**: `backend/models/weights/deepfake_detector.pth`

---

## Understanding Results

### Prediction Output

```json
{
  "probability": 0.85,
  "verdict": "FAKE",
  "confidence": 0.92,
  "details": {
    "video": {
      "score": 0.85,
      "confidence": 0.92
    },
    "audio": {
      "score": 0.78,
      "confidence": 0.85
    }
  }
}
```

**Fields:**
- `probability`: Deepfake probability (0-1)
- `verdict`: "REAL" or "FAKE"
- `confidence`: How confident the model is (0-1)
- `details`: Breakdown by modality (video/audio)

### Interpreting Scores

| Probability | Verdict | Meaning |
|------------|---------|---------|
| 0.0 - 0.3 | REAL | Likely authentic |
| 0.3 - 0.5 | REAL | Possibly authentic (low confidence) |
| 0.5 - 0.7 | FAKE | Possibly manipulated |
| 0.7 - 1.0 | FAKE | Likely deepfake |

---

## Tips for Best Results

### 1. Frame Rate Selection
- **Low FPS (1-2)**: Faster, good for long videos
- **High FPS (3-5)**: More accurate, better for short videos
- **Recommended**: 2 FPS for most cases

### 2. Aggregation Methods
- **Average**: Best for general use, balances all frames
- **Max**: More sensitive, catches subtle manipulations
- **Voting**: More robust to outliers

### 3. Threshold Tuning
- **0.5**: Balanced (default)
- **0.6-0.7**: More conservative (fewer false positives)
- **0.3-0.4**: More sensitive (catches more deepfakes)

---

## Troubleshooting

### Model Not Found
```
❌ Model file NOT found
```
**Solution**: Ensure `backend/models/weights/deepfake_detector.pth` exists

### Import Errors
```
ModuleNotFoundError: No module named 'timm'
```
**Solution**: Install dependencies
```bash
pip install -r backend/requirements.txt
```

### Video Processing Fails
```
Error: Could not open video
```
**Solution**: 
- Check video file path is correct
- Ensure video format is supported (mp4, avi, mov, etc.)
- Install ffmpeg if not already installed

---

## Next Steps

1. **Test with sample videos** to verify predictions
2. **Tune parameters** (fps, threshold, aggregation) for your use case
3. **Integrate with frontend** using the API endpoints
4. **Deploy to production** when ready

---

## Support

For issues or questions:
1. Run `python backend/test_video_analysis.py` to verify setup
2. Check the model file exists and is not corrupted
3. Ensure all dependencies are installed
