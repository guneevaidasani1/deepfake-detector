"""
Audio Deepfake Detection Model
Mel-spectrogram CNN classifier with Intel OpenVINO acceleration
"""

import numpy as np
from pathlib import Path

# Check for OpenVINO availability
try:
    from openvino import Core
    OPENVINO_AVAILABLE = True
except ImportError:
    OPENVINO_AVAILABLE = False


class AudioDeepfakeModel:
    """
    Lightweight CNN for audio deepfake detection
    Processes Mel-spectrograms with OpenVINO acceleration
    """
    
    def __init__(self, model_path: str = None):
        self.model_path = model_path
        self.model = None
        self.compiled_model = None
        self._initialized = False
        
        self.models_dir = Path(__file__).parent / "weights"
        self.models_dir.mkdir(exist_ok=True)
        
        self._initialize()
    
    def _initialize(self):
        """Initialize the audio model"""
        if OPENVINO_AVAILABLE:
            self._init_openvino()
        else:
            self._init_pytorch_fallback()
        self._initialized = True
    
    def _init_openvino(self):
        """Initialize with OpenVINO"""
        self.ie = Core()
        
        ir_path = self.models_dir / "audio_deepfake_cnn.xml"
        
        if ir_path.exists():
            self.model = self.ie.read_model(str(ir_path))
        else:
            self._create_and_convert_model(ir_path)
        
        # Select device
        available_devices = self.ie.available_devices
        device = "GPU" if "GPU" in available_devices else "CPU"
        if "NPU" in available_devices:
            device = "NPU"
        
        print(f"Audio model using OpenVINO device: {device}")
        
        self.compiled_model = self.ie.compile_model(self.model, device)
        self.input_layer = self.compiled_model.input(0)
        self.output_layer = self.compiled_model.output(0)
    
    def _create_and_convert_model(self, output_path: Path):
        """Create lightweight CNN and convert to OpenVINO"""
        import torch
        import torch.nn as nn
        from openvino import convert_model, save_model
        
        # Define lightweight CNN for Mel-spectrogram classification
        class MelCNN(nn.Module):
            def __init__(self):
                super().__init__()
                self.features = nn.Sequential(
                    # Input: (1, 128, 128) - 1 channel Mel-spectrogram
                    nn.Conv2d(1, 32, kernel_size=3, padding=1),
                    nn.BatchNorm2d(32),
                    nn.ReLU(inplace=True),
                    nn.MaxPool2d(2),  # 64x64
                    
                    nn.Conv2d(32, 64, kernel_size=3, padding=1),
                    nn.BatchNorm2d(64),
                    nn.ReLU(inplace=True),
                    nn.MaxPool2d(2),  # 32x32
                    
                    nn.Conv2d(64, 128, kernel_size=3, padding=1),
                    nn.BatchNorm2d(128),
                    nn.ReLU(inplace=True),
                    nn.MaxPool2d(2),  # 16x16
                    
                    nn.Conv2d(128, 256, kernel_size=3, padding=1),
                    nn.BatchNorm2d(256),
                    nn.ReLU(inplace=True),
                    nn.AdaptiveAvgPool2d((4, 4))  # 4x4
                )
                
                self.classifier = nn.Sequential(
                    nn.Flatten(),
                    nn.Linear(256 * 4 * 4, 256),
                    nn.ReLU(inplace=True),
                    nn.Dropout(0.5),
                    nn.Linear(256, 1)  # Binary output
                )
            
            def forward(self, x):
                x = self.features(x)
                x = self.classifier(x)
                return x
        
        model = MelCNN()
        model.eval()
        
        # Dummy input: (batch, 1, 128, 128)
        dummy_input = torch.randn(1, 1, 128, 128)
        
        # Convert to OpenVINO
        ov_model = convert_model(model, example_input=dummy_input)
        save_model(ov_model, str(output_path))
        
        self.model = ov_model
        print(f"Audio model converted and saved to {output_path}")
    
    def _init_pytorch_fallback(self):
        """Fallback to PyTorch"""
        import torch
        import torch.nn as nn
        
        class MelCNN(nn.Module):
            def __init__(self):
                super().__init__()
                self.features = nn.Sequential(
                    nn.Conv2d(1, 32, kernel_size=3, padding=1),
                    nn.BatchNorm2d(32),
                    nn.ReLU(inplace=True),
                    nn.MaxPool2d(2),
                    nn.Conv2d(32, 64, kernel_size=3, padding=1),
                    nn.BatchNorm2d(64),
                    nn.ReLU(inplace=True),
                    nn.MaxPool2d(2),
                    nn.Conv2d(64, 128, kernel_size=3, padding=1),
                    nn.BatchNorm2d(128),
                    nn.ReLU(inplace=True),
                    nn.MaxPool2d(2),
                    nn.Conv2d(128, 256, kernel_size=3, padding=1),
                    nn.BatchNorm2d(256),
                    nn.ReLU(inplace=True),
                    nn.AdaptiveAvgPool2d((4, 4))
                )
                self.classifier = nn.Sequential(
                    nn.Flatten(),
                    nn.Linear(256 * 4 * 4, 256),
                    nn.ReLU(inplace=True),
                    nn.Dropout(0.5),
                    nn.Linear(256, 1)
                )
            
            def forward(self, x):
                return self.classifier(self.features(x))
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.pytorch_model = MelCNN()
        self.pytorch_model.to(self.device)
        self.pytorch_model.eval()
        print(f"Audio model using PyTorch on {self.device}")
    
    def predict(self, spectrogram: np.ndarray) -> float:
        """
        Run inference on Mel-spectrogram
        
        Args:
            spectrogram: (batch, 1, 128, 128) preprocessed spectrogram
            
        Returns:
            score: deepfake probability
        """
        if OPENVINO_AVAILABLE and self.compiled_model is not None:
            return self._predict_openvino(spectrogram)
        else:
            return self._predict_pytorch(spectrogram)
    
    def _predict_openvino(self, spectrogram: np.ndarray) -> float:
        """OpenVINO inference"""
        spectrogram = spectrogram.astype(np.float32)
        results = self.compiled_model([spectrogram])[self.output_layer]
        score = 1 / (1 + np.exp(-results.flatten()[0]))
        return float(score)
    
    def _predict_pytorch(self, spectrogram: np.ndarray) -> float:
        """PyTorch fallback"""
        import torch
        
        with torch.no_grad():
            tensor = torch.from_numpy(spectrogram).to(self.device)
            output = self.pytorch_model(tensor)
            score = torch.sigmoid(output).cpu().numpy().flatten()[0]
        
        return float(score)
