import wave
import math
import struct
import os

def create_wav(filename, freq=440.0, duration=1.0):
    sample_rate = 16000
    num_samples = int(sample_rate * duration)
    
    with wave.open(filename, 'w') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        
        data = []
        for i in range(num_samples):
            value = int(32767.0 * math.sin(2.0 * math.pi * freq * i / sample_rate))
            data.append(struct.pack('<h', value))
            
        wav_file.writeframes(b''.join(data))
    print(f"Created {filename}")

os.makedirs("backend/dummy_data/bonafide", exist_ok=True)
os.makedirs("backend/dummy_data/spoof", exist_ok=True)

create_wav("backend/dummy_data/bonafide/real.wav", freq=440)
create_wav("backend/dummy_data/spoof/fake.wav", freq=880)
