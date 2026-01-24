import os
import shutil
from pathlib import Path

def organize_datasets():
    base_dir = Path("backend/audio_dataset")
    target_bonafide = base_dir / "bonafide"
    target_spoof = base_dir / "spoof"
    
    # Create target directories if they don't exist
    target_bonafide.mkdir(parents=True, exist_ok=True)
    target_spoof.mkdir(parents=True, exist_ok=True)
    
    print("--- Processing ASVspoof 2019 ---")
    asv_path = base_dir / "ASVspoof-2019-Dataset"
    
    # Find the protocol file (the map)
    # Recursively search for the train protocol .txt file
    protocol_files = list(asv_path.rglob("*cm.train.trn.txt"))
    
    if not protocol_files:
        print("WARNING: Could not find ASVspoof protocol file (*cm.train.trn.txt). Skipping ASVspoof sorting.")
    else:
        proto_file = protocol_files[0]
        print(f"Found protocol file: {proto_file.name}")
        
        # Build a map of filename -> label
        labels = {}
        with open(proto_file, 'r') as f:
            for line in f:
                parts = line.strip().split()
                # Format: SPEAKER_ID AUDIO_FILE_NAME ... ... LABEL
                # Usually: LA_0079 LA_T_1138215 - - bonafide
                if len(parts) >= 5:
                    filename = parts[1]
                    label = parts[-1] # 'bonafide' or 'spoof'
                    labels[filename] = label
        
        print(f"Loaded {len(labels)} labels from protocol.")
        
        # Move files
        # Find all flac files
        flac_files = list(asv_path.rglob("*.flac"))
        print(f"Found {len(flac_files)} flac files to sort.")
        
        count_moved = 0
        for file_path in flac_files:
            fname = file_path.stem # filename without extension
            if fname in labels:
                label = labels[fname]
                if label == "bonafide":
                    shutil.copy2(file_path, target_bonafide / file_path.name)
                    count_moved += 1
                elif label == "spoof":
                    shutil.copy2(file_path, target_spoof / file_path.name)
                    count_moved += 1
        
        print(f"Moved {count_moved} ASVspoof files.")

    print("\n--- Processing WaveFake (generated_audio) ---")
    wavefake_path = base_dir / "generated_audio"
    
    if wavefake_path.exists():
        # WaveFake usually has structure like: architecture_name/fake.wav
        # Some versions might have a 'real' folder too, or just be all fakes.
        # Assuming typical WaveFake: it's mostly generated (spoof) audio.
        # Check subfolders
        
        # If it has specific 'ljspeech_melgan', 'ljspeech_fullband_melgan', etc.
        # These are ALL fakes.
        
        # Check if there is a 'real' or 'reference' folder for bonafide?
        # Often WaveFake is just the fakes, and acts as a supplement to LJSpeech (real).
        # IF you strictly have the "generated_audio" folder from Kaggle:
        # It likely contains folders like 'ljspeech_melgan', 'ljspeech_parallel_wavegan', etc.
        # ALL of these are SPOOF.
        
        all_wavs = list(wavefake_path.rglob("*.wav"))
        print(f"Found {len(all_wavs)} files in generated_audio.")
        
        count_wf = 0
        for wav in all_wavs:
            # Avoid re-copying if already there
            if not (target_spoof / wav.name).exists():
                shutil.copy2(wav, target_spoof / f"wf_{wav.name}") # Prefix to avoid name collisions
                count_wf += 1
        
        print(f"Moved {count_wf} WaveFake files to 'spoof'.")
    else:
        print("generated_audio folder not found.")

    print("\n--- Stats ---")
    print(f"Total Bonafide: {len(list(target_bonafide.glob('*')))}")
    print(f"Total Spoof:    {len(list(target_spoof.glob('*')))}")
    print("Done! You can now run train_audio.py")

if __name__ == "__main__":
    organize_datasets()
