"""
Training Script for Audio Deepfake Detection Model
Trains MelCNN on ASVspoof/WaveFake dataset

Dataset structure expected:
data_dir/
    bonafide/  (Real audio files)
    spoof/     (Deepfake audio files)
"""

import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader, WeightedRandomSampler
import numpy as np
from pathlib import Path
import random
import glob
from tqdm import tqdm

# Import our backend modules
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from processors.audio_processor import AudioProcessor
from models.audio_model import MelCNN

class AudioDataset(Dataset):
    """Dataset for real (bonafide) and fake (spoof) audio"""
    
    def __init__(self, data_dir: str, max_samples: int = None):
        self.processor = AudioProcessor()
        self.samples = []
        
        real_dir = Path(data_dir) / "bonafide"
        fake_dir = Path(data_dir) / "spoof"
        
        # Supported extensions
        exts = ["*.wav", "*.mp3", "*.flac", "*.ogg"]
        
        # Load real audio (label = 0)
        if real_dir.exists():
            files = []
            for ext in exts:
                files.extend(list(real_dir.glob(ext)))
            print(f"Found {len(files)} real audio files")
            for f in files:
                self.samples.append((str(f), 0.0))
        
        # Load fake audio (label = 1)
        if fake_dir.exists():
            files = []
            for ext in exts:
                files.extend(list(fake_dir.glob(ext)))
            print(f"Found {len(files)} fake audio files")
            for f in files:
                self.samples.append((str(f), 1.0))
        
        # Shuffle
        random.shuffle(self.samples)
        
        # Limit samples
        if max_samples:
            self.samples = self.samples[:max_samples]
            
        # Extract targets for sampler (must match samples order)
        self.targets = [s[1] for s in self.samples]
            
        print(f"Total training samples: {len(self.samples)}")
        real_count = sum(1 for t in self.targets if t == 0.0)
        fake_count = sum(1 for t in self.targets if t == 1.0)
        print(f"  - Real: {real_count}")
        print(f"  - Fake: {fake_count}")
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        file_path, label = self.samples[idx]
        
        try:
            # Load audio directly using librosa (avoids ffmpeg binary dependency if files are wav)
            import librosa
            audio, _ = librosa.load(file_path, sr=self.processor.sample_rate)
            
            # Check for silence/failure
            if np.max(np.abs(audio)) < 0.001:
                # raise ValueError("Silent audio")
                # Just return a zero tensor if silent to avoid crashing training
                audio = np.random.randn(self.processor.sample_rate).astype(np.float32) * 0.001
                
            # Random crop or pad to fixed length (e.g. 2 seconds)
            target_len = self.processor.sample_rate * 2  # 2 seconds
            if len(audio) > target_len:
                start = random.randint(0, len(audio) - target_len)
                audio = audio[start:start+target_len]
            else:
                audio = np.pad(audio, (0, target_len - len(audio)))
            
            # Mel-spectrogram
            mel_spec = self.processor.compute_mel_spectrogram(audio)
            
            # Preprocess (Resize to 128x128)
            features = self.processor.preprocess_spectrogram(mel_spec) 
            
            return torch.from_numpy(features), torch.tensor(label, dtype=torch.float32).unsqueeze(0)
            
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            # Return valid dummy data to keep training going if a single file is bad
            dummy_features = torch.zeros((1, 128, 128))
            return dummy_features, torch.tensor(label, dtype=torch.float32).unsqueeze(0)

def train_audio_model(
    data_dir: str,
    epochs: int = 10,
    batch_size: int = 32,
    learning_rate: float = 0.001,
    balance_method: str = "oversample", # Default to oversample
    save_path: str = "models/weights/audio_deepfake_cnn.pth"
):
    # Check for GPU (Apple MPS or NVIDIA CUDA)
    if torch.backends.mps.is_available():
        device = torch.device("mps")
        print(f"Using device: mps (Apple GPU)")
    elif torch.cuda.is_available():
        device = torch.device("cuda")
        print(f"Using device: cuda (NVIDIA GPU)")
    else:
        device = torch.device("cpu")
        print(f"Using device: cpu")
    
    # Create dataset
    dataset = AudioDataset(data_dir)
    
    if len(dataset) == 0:
        print("No data found! Please ensure 'bonafide' and 'spoof' directories exist in data_dir.")
        return
        
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True, num_workers=0)
    
    # Handle balancing
    if balance_method == "oversample":
        print("Applying WeightedRandomSampler for oversampling...")
        targets = dataset.targets
        class_counts = [0, 0]
        for t in targets:
            class_counts[int(t)] += 1
            
        # Calculate weights: higher weight for minority class
        weight = [0, 0]
        if class_counts[0] > 0: weight[0] = 1.0 / class_counts[0]
        if class_counts[1] > 0: weight[1] = 1.0 / class_counts[1]
        
        # Assign weight to each sample
        samples_weight = torch.tensor([weight[int(t)] for t in targets]).double()
        
        sampler = WeightedRandomSampler(samples_weight, len(samples_weight))
        
        # When using sampler, shuffle must be False
        dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=False, sampler=sampler, num_workers=0)
    
    # Initialize model
    model = MelCNN().to(device)
    
    criterion = nn.BCEWithLogitsLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    
    model.train()
    
    for epoch in range(epochs):
        total_loss = 0
        correct = 0
        total = 0
        
        progress_bar = tqdm(dataloader, desc=f"Epoch {epoch+1}/{epochs}")
        
        for inputs, labels in progress_bar:
            inputs, labels = inputs.to(device), labels.to(device)
            
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            
            predicted = (torch.sigmoid(outputs) > 0.5).float()
            correct += (predicted == labels).sum().item()
            total += labels.size(0)
            
            progress_bar.set_postfix({"loss": loss.item(), "acc": correct/total})
            
        print(f"Epoch {epoch+1} finished. Avg Loss: {total_loss/len(dataloader):.4f}, Accuracy: {correct/total:.4f}")
        
        # Save checkcpoint
        Path(save_path).parent.mkdir(parents=True, exist_ok=True)
        torch.save(model.state_dict(), save_path)
        print(f"Model saved to {save_path}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=str, required=True, help="Path to dataset containing 'bonafide' and 'spoof' folders")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--balance", type=str, default="oversample", choices=["none", "oversample"], help="Class balancing method")
    args = parser.parse_args()
    
    train_audio_model(args.data, epochs=args.epochs, balance_method=args.balance)
