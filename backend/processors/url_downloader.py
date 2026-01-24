"""
URL Video Downloader
Downloads videos from social media platforms using yt-dlp
Supports: YouTube, Instagram, TikTok, Twitter/X, Facebook, and more
"""

import os
import tempfile
import uuid
from typing import Tuple, Optional
import yt_dlp


class URLDownloader:
    """Downloads videos from various social media platforms"""
    
    # Supported platforms for display
    SUPPORTED_PLATFORMS = [
        "YouTube",
        "Instagram", 
        "TikTok",
        "Twitter/X",
        "Facebook",
        "Vimeo",
        "Reddit",
        "Dailymotion"
    ]
    
    def __init__(self, max_duration: int = 300, max_filesize: int = 100 * 1024 * 1024):
        """
        Initialize the downloader
        
        Args:
            max_duration: Maximum video duration in seconds (default: 5 minutes)
            max_filesize: Maximum file size in bytes (default: 100MB)
        """
        self.max_duration = max_duration
        self.max_filesize = max_filesize
        self.temp_dir = tempfile.gettempdir()
    
    def _get_ydl_opts(self, output_path: str) -> dict:
        """Get yt-dlp options for downloading"""
        return {
            'format': 'best[ext=mp4]/best',  # Prefer mp4, fallback to best
            'outtmpl': output_path,
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
            'match_filter': self._duration_filter,
            'max_filesize': self.max_filesize,
            # Don't download playlists, only single videos
            'noplaylist': True,
            # Extract audio for audio analysis
            'postprocessors': [],
        }
    
    def _duration_filter(self, info_dict: dict) -> Optional[str]:
        """Filter videos by duration"""
        duration = info_dict.get('duration')
        if duration and duration > self.max_duration:
            return f"Video duration ({duration}s) exceeds maximum ({self.max_duration}s)"
        return None
    
    def get_video_info(self, url: str) -> dict:
        """
        Get video information without downloading
        
        Args:
            url: The video URL
            
        Returns:
            Dictionary with video metadata
        """
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
            'noplaylist': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            try:
                info = ydl.extract_info(url, download=False)
                return {
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'platform': info.get('extractor', 'Unknown'),
                    'thumbnail': info.get('thumbnail'),
                    'uploader': info.get('uploader', 'Unknown'),
                }
            except Exception as e:
                raise ValueError(f"Could not fetch video info: {str(e)}")
    
    def download(self, url: str) -> Tuple[bytes, dict]:
        """
        Download video from URL and return as bytes
        
        Args:
            url: The video URL to download
            
        Returns:
            Tuple of (video_bytes, metadata_dict)
            
        Raises:
            ValueError: If URL is invalid or video cannot be downloaded
        """
        import glob
        from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
        
        # Clean URL - remove playlist parameters that can cause issues
        url = self._clean_url(url)
        print(f"[DEBUG] Cleaned URL: {url}")
        
        # Generate unique filename base (without extension - yt-dlp will add it)
        unique_id = str(uuid.uuid4())[:8]
        output_base = os.path.join(self.temp_dir, f"deepguard_download_{unique_id}")
        # Use %(ext)s to let yt-dlp determine the correct extension
        output_template = f"{output_base}.%(ext)s"
        
        downloaded_file = None
        
        try:
            # First, get video info to validate duration
            info = self.get_video_info(url)
            
            # Check duration
            if info['duration'] and info['duration'] > self.max_duration:
                raise ValueError(
                    f"Video is too long ({info['duration']}s). "
                    f"Maximum duration is {self.max_duration}s."
                )
            
            # Download the video using extract_info which gives us the filepath
            ydl_opts = {
                'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best[ext=mp4]/best',
                'outtmpl': output_template,
                'quiet': False,
                'no_warnings': False,
                'noplaylist': True,
                'retries': 5,
                'fragment_retries': 5,
                'file_access_retries': 3,
                'extractor_retries': 3,
                'ignoreerrors': False,
                'no_check_certificate': True,
                # Use cookies from Chrome browser for authentication
                'cookiesfrombrowser': ('chrome',),
                'http_headers': {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    'Accept-Language': 'en-us,en;q=0.5',
                    'Sec-Fetch-Mode': 'navigate',
                },
                'extractor_args': {
                    'youtube': {
                        'player_client': ['android_creator', 'android', 'web'],
                        'skip': ['hls', 'dash'],
                    }
                },
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Use extract_info with download=True to get filepath
                download_info = ydl.extract_info(url, download=True)
                
                # Get filepath from the download info
                if 'requested_downloads' in download_info and download_info['requested_downloads']:
                    downloaded_file = download_info['requested_downloads'][0].get('filepath')
                    print(f"[DEBUG] Filepath from yt-dlp: {downloaded_file}")
            
            # If filepath not in info, fall back to glob search
            if not downloaded_file or not os.path.exists(downloaded_file):
                pattern = f"{output_base}.*"
                matching_files = glob.glob(pattern)
                print(f"[DEBUG] Glob pattern: {pattern}")
                print(f"[DEBUG] Matching files: {matching_files}")
                
                # Filter out .part files and find the actual video
                video_extensions = ['.mp4', '.webm', '.mkv', '.avi', '.mov', '.flv']
                for f in matching_files:
                    ext = os.path.splitext(f)[1].lower()
                    if ext in video_extensions:
                        downloaded_file = f
                        break
                
                # If no video file found, try any file that's not .part
                if not downloaded_file:
                    for f in matching_files:
                        if not f.endswith('.part'):
                            downloaded_file = f
                            break
            
            if not downloaded_file or not os.path.exists(downloaded_file):
                raise ValueError(f"Download completed but file not found")
            
            print(f"[DEBUG] Final downloaded file: {downloaded_file}")
            print(f"[DEBUG] File exists: {os.path.exists(downloaded_file)}")
            print(f"[DEBUG] File size on disk: {os.path.getsize(downloaded_file)} bytes")
            
            # Read file content
            with open(downloaded_file, 'rb') as f:
                video_bytes = f.read()
            
            print(f"[DEBUG] Read {len(video_bytes)} bytes from file")
            
            # Validate file size
            if len(video_bytes) == 0:
                raise ValueError("Downloaded file is empty")
            
            if len(video_bytes) > self.max_filesize:
                raise ValueError(
                    f"Downloaded file is too large ({len(video_bytes) / 1024 / 1024:.1f}MB). "
                    f"Maximum size is {self.max_filesize / 1024 / 1024:.0f}MB."
                )
            
            return video_bytes, info
            
        except yt_dlp.utils.DownloadError as e:
            raise ValueError(f"Failed to download video: {str(e)}")
        except Exception as e:
            if "Could not fetch video info" in str(e) or "Video is too long" in str(e):
                raise
            raise ValueError(f"Error downloading video: {str(e)}")
        finally:
            # Clean up temporary files
            if downloaded_file:
                self._cleanup_file(downloaded_file)
            # Also cleanup any partial files
            self._cleanup_pattern(output_base)
    
    def _clean_url(self, url: str) -> str:
        """
        Clean URL by removing playlist and radio parameters that can cause issues
        """
        from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
        
        try:
            parsed = urlparse(url)
            
            # For YouTube URLs, keep only essential parameters
            if 'youtube.com' in parsed.netloc or 'youtu.be' in parsed.netloc:
                query_params = parse_qs(parsed.query)
                
                # Keep only the video ID parameter
                clean_params = {}
                if 'v' in query_params:
                    clean_params['v'] = query_params['v'][0]
                
                # Rebuild URL without playlist/radio params
                clean_query = urlencode(clean_params) if clean_params else ''
                cleaned = urlunparse((
                    parsed.scheme,
                    parsed.netloc,
                    parsed.path,
                    parsed.params,
                    clean_query,
                    ''  # No fragment
                ))
                return cleaned
            
            return url
        except Exception:
            return url  # Return original if parsing fails
    
    def _cleanup_file(self, file_path: str):
        """Remove a specific file"""
        try:
            if file_path and os.path.exists(file_path):
                os.remove(file_path)
        except Exception:
            pass  # Ignore cleanup errors
    
    def _cleanup_pattern(self, base_path: str):
        """Remove all files matching the base path pattern"""
        import glob
        try:
            pattern = f"{base_path}.*"
            for f in glob.glob(pattern):
                try:
                    os.remove(f)
                except Exception:
                    pass
        except Exception:
            pass  # Ignore cleanup errors
    
    @staticmethod
    def is_valid_url(url: str) -> bool:
        """
        Check if a URL is potentially a valid video URL
        
        Args:
            url: The URL to validate
            
        Returns:
            True if URL appears valid, False otherwise
        """
        if not url or not isinstance(url, str):
            return False
        
        url = url.strip().lower()
        
        # Basic URL validation
        if not (url.startswith('http://') or url.startswith('https://')):
            return False
        
        # Check for known platforms (non-exhaustive, yt-dlp supports many more)
        known_domains = [
            'youtube.com', 'youtu.be',
            'instagram.com',
            'tiktok.com',
            'twitter.com', 'x.com',
            'facebook.com', 'fb.watch',
            'vimeo.com',
            'reddit.com',
            'dailymotion.com',
        ]
        
        return any(domain in url for domain in known_domains)


# Singleton instance
url_downloader = URLDownloader()
