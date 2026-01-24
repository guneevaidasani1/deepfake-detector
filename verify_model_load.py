import torch
from backend.train import create_model
import os

model_path = r"models/weights/deepfake_detector.pth"

def verify():
    if not os.path.exists(model_path):
        print(f"❌ Model file not found at {model_path}")
        return

    try:
        print(f"Loading model from {model_path}...")
        model = create_model()
        # Load state dict
        state_dict = torch.load(model_path, map_location=torch.device('cpu'))
        model.load_state_dict(state_dict)
        model.eval()
        print("✅ Model loaded successfully!")
        
        # Create a dummy input
        dummy_input = torch.randn(1, 3, 224, 224)
        output = model(dummy_input)
        probs = torch.sigmoid(output)
        print(f"✅ Inference successful! Dummy output probability: {probs.item():.4f}")
        
    except Exception as e:
        print(f"❌ Verification failed: {e}")

if __name__ == "__main__":
    verify()
