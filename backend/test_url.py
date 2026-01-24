"""Test specific video URL"""
import yt_dlp

url = "https://www.youtube.com/watch?v=YyepU5ztLf4"

ydl_opts = {'quiet': True, 'noplaylist': True}

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    info = ydl.extract_info(url, download=False)
    print(f"Title: {info.get('title')}")
    print(f"Duration: {info.get('duration')} seconds")
    print(f"Duration in minutes: {info.get('duration', 0) / 60:.1f} min")
