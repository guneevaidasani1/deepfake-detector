"""
Test script to debug yt-dlp download
"""
import os
import tempfile
import uuid
import glob
import yt_dlp

# Test URL - use a short public video
test_url = "https://www.youtube.com/watch?v=jNQXAC9IVRw"  # "Me at the zoo" - first YouTube video, 19 seconds

temp_dir = tempfile.gettempdir()
unique_id = str(uuid.uuid4())[:8]
output_base = os.path.join(temp_dir, f"test_download_{unique_id}")
output_template = f"{output_base}.%(ext)s"

print(f"Temp directory: {temp_dir}")
print(f"Output template: {output_template}")
print(f"Downloading from: {test_url}")
print("-" * 50)

ydl_opts = {
    'format': 'best[ext=mp4]/best',
    'outtmpl': output_template,
    'quiet': False,
    'no_warnings': False,
    'noplaylist': True,
}

try:
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(test_url, download=True)
        print(f"\nVideo title: {info.get('title')}")
        print(f"Duration: {info.get('duration')} seconds")
        print(f"Requested downloads: {info.get('requested_downloads', [])}")
        
        # Check for filepath in info
        if 'requested_downloads' in info and info['requested_downloads']:
            filepath = info['requested_downloads'][0].get('filepath')
            print(f"Filepath from info: {filepath}")
    
    # Look for downloaded files
    pattern = f"{output_base}.*"
    matching_files = glob.glob(pattern)
    print(f"\nFiles matching pattern '{pattern}':")
    for f in matching_files:
        size = os.path.getsize(f) if os.path.exists(f) else 0
        print(f"  - {f} ({size} bytes)")
    
    if not matching_files:
        print("  No files found!")
        # Check temp directory
        print(f"\nAll deepguard/test files in temp:")
        for f in glob.glob(os.path.join(temp_dir, "*download*")):
            print(f"  - {f}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
