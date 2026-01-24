"""
Video Deepfake Detection Model
EfficientNet-B0 based classifier with Intel OpenVINO acceleration
"""

import numpy as np
import os
from pathlib import Path

# Check for OpenVINO availability
try:
    from openvino import Core
    OPENVINO_AVAILABLE = True
except ImportError:
    OPENVINO_AVAILABLE = False
    print("OpenVINO not available, falling back to PyTorch")


class VideoDeepfakeModel:
    """
    EfficientNet-B0 based deepfake detector
    Optimized for Intel OpenVINO inference on iGPU/NPU
    """
    
    def __init__(self, model_path: str = None):
        self.model_path = model_path
        self.model = None
        self.compiled_model = None
        self.input_layer = None
        self.output_layer = None
        self._initialized = False
        
        # Model directory
        self.models_dir = Path(__file__).parent / "weights"
        self.models_dir.mkdir(exist_ok=True)
        
        self._initialize()
    
    def _initialize(self):
        """Initialize the model with OpenVINO or PyTorch fallback"""
        if OPENVINO_AVAILABLE:
            self._init_openvino()
        else:
            self._init_pytorch_fallback()
        self._initialized = True
    
    def _init_openvino(self):
        """Initialize with OpenVINO for Intel hardware acceleration"""
        self.ie = Core()
        
        # Check for existing IR model
        ir_path = self.models_dir / "efficientnet_b0_deepfake.xml"
        
        if ir_path.exists():
            # Load pre-converted model
            self.model = self.ie.read_model(str(ir_path))
        else:
            # Convert from PyTorch and save
            self._convert_and_save_model(ir_path)
        
        # Compile for available device (prefer GPU/NPU)
        available_devices = self.ie.available_devices
        device = "GPU" if "GPU" in available_devices else "CPU"
        
        # Try NPU if available (Intel AI Boost)
        if "NPU" in available_devices:
            device = "NPU"
        
        print(f"Using OpenVINO device: {device}")
        
        try:
            self.compiled_model = self.ie.compile_model(self.model, device)
        except Exception as e:
            print(f"Failed to compile for {device}: {e}")
            if device != "CPU":
                print("Falling back to CPU")
                self.compiled_model = self.ie.compile_model(self.model, "CPU")
            else:
                raise e
            
        self.input_layer = self.compiled_model.input(0)
        self.output_layer = self.compiled_model.output(0)
    
    def _convert_and_save_model(self, output_path: Path):
        """Convert PyTorch EfficientNet-B0 to OpenVINO IR format"""
        import torch
        import timm
        from openvino import convert_model, save_model
        
        # Load pretrained EfficientNet-B0
        pytorch_model = timm.create_model(
            'efficientnet_b0',
            pretrained=True,
            num_classes=1  # Binary classification
        )
        
        # Load trained weights if they exist
        trained_weights = self.models_dir / "deepfake_detector.pth"
        if trained_weights.exists():
            print(f"Loading trained weights from {trained_weights} for conversion")
            try:
                # Load weights map
                state_dict = torch.load(trained_weights, map_location="cpu")
                pytorch_model.load_state_dict(state_dict)
            except Exception as e:
                print(f"WARNING: Failed to load trained weights: {e}")
                print("Using ImageNet weights instead")
        else:
            print("No trained weights found, using ImageNet weights")
            
        pytorch_model.eval()
        
        # Create dummy input
        dummy_input = torch.randn(1, 3, 224, 224)
        
        # Convert to OpenVINO
        ov_model = convert_model(pytorch_model, example_input=dummy_input)
        
        # Save IR model
        save_model(ov_model, str(output_path))
        
        self.model = ov_model
        print(f"Model converted and saved to {output_path}")
    
    def _init_pytorch_fallback(self):
        """Fallback to PyTorch if OpenVINO not available"""
        import torch
        import timm
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.pytorch_model = timm.create_model(
            'efficientnet_b0',
            pretrained=True,
            num_classes=1
        )
        
        # Check for trained weights
        trained_weights = self.models_dir / "deepfake_detector.pth"
        if trained_weights.exists():
            print(f"Loading trained weights from {trained_weights}")
            self.pytorch_model.load_state_dict(torch.load(trained_weights, map_location=self.device))
        else:
            print("WARNING: No trained weights found, using pretrained ImageNet weights")
            print(f"Run 'python train.py' to train the model on deepfake data")
        
        self.pytorch_model.to(self.device)
        self.pytorch_model.eval()
        print(f"Using PyTorch on {self.device}")
    
    def predict(self, frames: np.ndarray) -> np.ndarray:
        """
        Run inference on batch of frames
        
        Args:
            frames: (batch, 3, 224, 224) preprocessed frames
            
        Returns:
            scores: (batch,) deepfake probability per frame
        """
        if OPENVINO_AVAILABLE and self.compiled_model is not None:
            return self._predict_openvino(frames)
        else:
            return self._predict_pytorch(frames)
    
    def _predict_openvino(self, frames: np.ndarray) -> np.ndarray:
        """OpenVINO inference"""
        # Ensure correct dtype
        frames = frames.astype(np.float32)
        
        # Run inference
        results = self.compiled_model([frames])[self.output_layer]
        
        # Apply sigmoid for probability
        scores = 1 / (1 + np.exp(-results.flatten()))
        
        return scores
    
    def _predict_pytorch(self, frames: np.ndarray) -> np.ndarray:
        """PyTorch fallback inference"""
        import torch
        
        with torch.no_grad():
            tensor = torch.from_numpy(frames).to(self.device)
            output = self.pytorch_model(tensor)
            scores = torch.sigmoid(output).cpu().numpy().flatten()
        
        return scores
