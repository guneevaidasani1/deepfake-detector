"""
Test script to verify video analysis pipeline works with trained model
"""
import os
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_model_loading():
    """Test that the trained model loads correctly"""
    print("="*70)
    print("TEST 1: Model Loading")
    print("="*70)
    
    model_path = Path("backend/models/weights/deepfake_detector.pth")
    if not model_path.exists():
        # Try relative path
        model_path = Path("models/weights/deepfake_detector.pth")
    
    if model_path.exists():
        print(f"✅ Model file found: {model_path}")
        print(f"   Size: {model_path.stat().st_size / (1024*1024):.2f} MB")
    else:
        print(f"❌ Model file NOT found at: {model_path}")
        return False
    
    # Try loading with PyTorch
    try:
        import torch
        print(f"\n⏳ Loading model with PyTorch...")
        state_dict = torch.load(model_path, map_location='cpu')
        
        if isinstance(state_dict, dict):
            num_params = sum(p.numel() for p in state_dict.values())
            print(f"✅ Model loaded successfully!")
            print(f"   Parameters: {num_params:,}")
            print(f"   Layers: {len(state_dict)}")
        
        return True
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return False

def test_video_model_class():
    """Test the VideoDeepfakeModel class"""
    print("\n" + "="*70)
    print("TEST 2: VideoDeepfakeModel Class")
    print("="*70)
    
    try:
        from models.video_model import VideoDeepfakeModel
        print("⏳ Initializing VideoDeepfakeModel...")
        
        model = VideoDeepfakeModel()
        print("✅ Model initialized successfully!")
        
        # Test prediction with dummy data
        import numpy as np
        dummy_frame = np.random.randn(1, 3, 224, 224).astype(np.float32)
        
        print("\n⏳ Testing inference with dummy data...")
        scores = model.predict(dummy_frame)
        
        print(f"✅ Inference successful!")
        print(f"   Output shape: {scores.shape}")
        print(f"   Sample score: {scores[0]:.4f}")
        
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_video_processor():
    """Test the VideoProcessor class"""
    print("\n" + "="*70)
    print("TEST 3: VideoProcessor Class")
    print("="*70)
    
    try:
        from processors.video_processor import VideoProcessor
        print("⏳ Initializing VideoProcessor...")
        
        processor = VideoProcessor()
        print("✅ VideoProcessor initialized successfully!")
        
        # Test with dummy image
        import numpy as np
        import cv2
        
        print("\n⏳ Testing with dummy image...")
        dummy_img = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        _, buffer = cv2.imencode('.jpg', dummy_img)
        img_bytes = buffer.tobytes()
        
        score, confidence = processor.process_image(img_bytes)
        print(f"✅ Image processing successful!")
        print(f"   Score: {score:.4f}")
        print(f"   Confidence: {confidence:.4f}")
        
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("\n" + "🔍 DEEPFAKE DETECTION - SYSTEM TEST")
    print("="*70 + "\n")
    
    results = []
    
    # Run tests
    results.append(("Model Loading", test_model_loading()))
    results.append(("VideoDeepfakeModel", test_video_model_class()))
    results.append(("VideoProcessor", test_video_processor()))
    
    # Summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    all_passed = all(result[1] for result in results)
    
    print("\n" + "="*70)
    if all_passed:
        print("🎉 ALL TESTS PASSED! System is ready for video analysis.")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
    print("="*70)
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
