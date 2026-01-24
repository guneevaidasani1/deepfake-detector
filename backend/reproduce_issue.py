import sys
import os

# Add backend directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from processors.video_processor import VideoProcessor

def reproduce():
    print("Initializing VideoProcessor...")
    processor = VideoProcessor()
    
    # Path to uploaded image from metadata
    img_path = r"C:/Users/jeetm/.gemini/antigravity/brain/8e32ab55-695f-49f7-a66d-bbfaf649d907/uploaded_media_1769287968784.png"
    
    if not os.path.exists(img_path):
        print(f"Error: Image not found at {img_path}")
        return

    with open(img_path, "rb") as f:
        img_bytes = f.read()
    
    print(f"Processing image: {img_path}")
    score, confidence = processor.process(img_bytes)
    
    print(f"Score: {score}")
    print(f"Confidence: {confidence}")
    
    if 0.45 < score < 0.55:
        print("ISSUE REPRODUCED: Score is near 0.5 (uncertain/random)")
    else:
        print("ISSUE NOT REPRODUCED: Score is distinct")

if __name__ == "__main__":
    reproduce()
