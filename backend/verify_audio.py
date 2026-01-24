import sys
import os
import numpy as np

# Ensure backend directory is in path for absolute imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.audio_model import AudioDeepfakeModel
from processors.audio_processor import AudioProcessor

def verify():
    print("Initializing AudioDeepfakeModel...")
    try:
        model = AudioDeepfakeModel()
    except Exception as e:
        print(f"Failed to initialize model: {e}")
        return

    print("Model initialized successfully.")

    # Create dummy spectrogram (batch=1, channel=1, freq=128, time=128)
    dummy_input = np.random.rand(1, 1, 128, 128).astype(np.float32)
    
    print("\nRunning inference on random input...")
    try:
        score = model.predict(dummy_input)
        print(f"Score for random noise: {score:.4f} (Should be close to 0 or 1 depending on what noise looks like)")
    except Exception as e:
        print(f"Inference failed: {e}")
        
    print("\n--- Real World Verification ---")
    print("Testing against one Real and one Fake file from your dataset...")
    
    import random
    from pathlib import Path
    
    base_dir = Path("backend/audio_dataset")
    real_files = list((base_dir / "bonafide").glob("*.flac")) + list((base_dir / "bonafide").glob("*.wav"))
    fake_files = list((base_dir / "spoof").glob("*.flac")) + list((base_dir / "spoof").glob("*.wav"))
    
    processor = AudioProcessor()
    
    if real_files:
        real_file = random.choice(real_files)
        print(f"\nTesting REAL file: {real_file.name}")
        with open(real_file, 'rb') as f:
            data = f.read()
        try:
            score, conf = processor.process(data)
            print(f"Result: Score={score:.4f} (Expected close to 0.0), Confidence={conf:.2f}")
            if score < 0.5:
                print("✅ CORRECT (Classified as Real)")
            else:
                print("❌ INCORRECT (Classified as Fake)")
        except Exception as e:
            print(f"Error: {e}")
    else:
        print("No real files found to test.")

    if fake_files:
        fake_file = random.choice(fake_files)
        print(f"\nTesting FAKE file: {fake_file.name}")
        with open(fake_file, 'rb') as f:
            data = f.read()
        try:
            score, conf = processor.process(data)
            print(f"Result: Score={score:.4f} (Expected close to 1.0), Confidence={conf:.2f}")
            if score > 0.5:
                print("✅ CORRECT (Classified as Fake)")
            else:
                print("❌ INCORRECT (Classified as Real)")
        except Exception as e:
            print(f"Error: {e}")
    else:
        print("No fake files found to test.")

if __name__ == "__main__":
    verify()
