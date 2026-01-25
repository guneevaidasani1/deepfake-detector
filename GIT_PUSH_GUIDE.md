# Git Push Commands - WITH Model Weights

## ✅ Ready to Push (Including Model Weights)

Your model is **15.57 MB** - safe for GitHub (under 100MB limit)

## Commands to Push Everything

```bash
# 1. Add all changes (including model weights)
git add .

# 2. Add the model weights specifically
git add backend/models/weights/deepfake_detector.pth

# 3. Check what will be committed
git status

# 4. Commit everything
git commit -m "Integrate trained model with video analysis pipeline

- Added trained model weights (deepfake_detector.pth - 15.57 MB)
- Added test_video_analysis.py for system testing
- Added demo_video_detection.py for easy CLI usage
- Fixed model path in infer_video_from_image_model.py
- Updated .gitignore to allow model weights
- Cleaned up temporary test files
- Added VIDEO_ANALYSIS_GUIDE.md documentation
- Added face_extractor.py processor"

# 5. Push to your branch
git push origin <your-branch-name>

# Or if you're on the current branch:
git push
```

## What Will Be Pushed

### New Files (Code)
- ✅ `backend/test_video_analysis.py`
- ✅ `backend/demo_video_detection.py`
- ✅ `backend/VIDEO_ANALYSIS_GUIDE.md`
- ✅ `backend/processors/face_extractor.py`
- ✅ `GIT_PUSH_GUIDE.md`

### New Files (Model)
- ✅ `backend/models/weights/deepfake_detector.pth` (15.57 MB)

### Modified Files
- ✅ `.gitignore`
- ✅ `backend/infer_video_from_image_model.py`
- ✅ `backend/train.py`
- ✅ `backend/video_dataset.py`

### Deleted Files
- ✅ `backend/test_download.py`
- ✅ `backend/test_full_download.py`
- ✅ `backend/test_url.py`
- ✅ `backend/train_video.py`

## Still Protected (Won't Be Pushed)

- ❌ `backend/dataset/` - Training datasets
- ❌ `backend/data/` - Data files
- ❌ `backend/audio_dataset/` - Audio data
- ❌ `backend/models/weights/*.xml` - OpenVINO files
- ❌ `backend/models/weights/*.bin` - OpenVINO binaries

## Verification Before Push

```bash
# Check file sizes
git ls-files --stage | Select-String "deepfake_detector.pth"

# Verify model is included
git status | Select-String "deepfake_detector.pth"
```

## If Push is Slow

The model file is 15.57 MB, so the push might take a minute or two depending on your internet speed. This is normal!

## After Successful Push

Your teammates will be able to:
1. Clone the repo and get the trained model automatically
2. Run the system immediately without training
3. Use the model for video analysis right away

---

**Ready to go!** Just copy the commands above and run them. 🚀
