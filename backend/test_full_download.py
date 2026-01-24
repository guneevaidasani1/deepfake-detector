"""Test full download of specific video URL"""
import os
import tempfile
import uuid
import glob
import yt_dlp

url = "https://www.youtube.com/watch?v=YyepU5ztLf4"

temp_dir = tempfile.gettempdir()
unique_id = str(uuid.uuid4())[:8]
output_base = os.path.join(temp_dir, f"test_full_{unique_id}")
output_template = f"{output_base}.%(ext)s"

print(f"URL: {url}")
print(f"Temp directory: {temp_dir}")
print(f"Output template: {output_template}")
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
        download_info = ydl.extract_info(url, download=True)
        
        print(f"\nTitle: {download_info.get('title')}")
        print(f"Duration: {download_info.get('duration')} seconds")
        
        # Get filepath from the download info
        downloaded_file = None
        if 'requested_downloads' in download_info and download_info['requested_downloads']:
            downloaded_file = download_info['requested_downloads'][0].get('filepath')
            print(f"Filepath from info: {downloaded_file}")
    
    # Also check with glob
    pattern = f"{output_base}.*"
    matching_files = glob.glob(pattern)
    print(f"\nFiles matching pattern '{pattern}':")
    for f in matching_files:
        size = os.path.getsize(f) if os.path.exists(f) else 0
        print(f"  - {f} ({size} bytes)")
    
    # Read the file
    if downloaded_file and os.path.exists(downloaded_file):
        with open(downloaded_file, 'rb') as f:
            content = f.read()
        print(f"\nRead {len(content)} bytes from file")
    else:
        print(f"\nFile not found: {downloaded_file}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
