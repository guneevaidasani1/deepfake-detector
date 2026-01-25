"""
Demo script for video deepfake detection
Simple command-line interface to analyze videos

Usage:
    python demo_video_detection.py --video path/to/video.mp4
    python demo_video_detection.py --video path/to/video.mp4 --fps 2 --threshold 0.6
"""
import argparse
import sys
import os
from pathlib import Path

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def analyze_video(video_path: str, fps: int = 1, threshold: float = 0.5, aggregation: str = 'average'):
    """Analyze a video for deepfake detection"""
    
    # Check if video exists
    if not os.path.exists(video_path):
        print(f"❌ Error: Video file not found: {video_path}")
        return None
    
    print("="*70)
    print("🎬 VIDEO DEEPFAKE DETECTION")
    print("="*70)
    print(f"\n📁 Video: {video_path}")
    print(f"⚙️  Settings:")
    print(f"   - FPS: {fps}")
    print(f"   - Threshold: {threshold}")
    print(f"   - Aggregation: {aggregation}")
    print()
    
    try:
        # Import the inference function
        from infer_video_from_image_model import predict_video
        
        # Run prediction
        result = predict_video(
            model_path="models/weights/deepfake_detector.pth",
            video_path=video_path,
            fps=fps,
            threshold=threshold,
            aggregation=aggregation
        )
        
        return result
        
    except Exception as e:
        print(f"\n❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    parser = argparse.ArgumentParser(
        description='Analyze videos for deepfake detection',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python demo_video_detection.py --video test.mp4
  python demo_video_detection.py --video test.mp4 --fps 2
  python demo_video_detection.py --video test.mp4 --threshold 0.6 --aggregation max
        """
    )
    
    parser.add_argument(
        '--video',
        type=str,
        required=True,
        help='Path to video file to analyze'
    )
    parser.add_argument(
        '--fps',
        type=int,
        default=1,
        help='Frames per second to extract (default: 1)'
    )
    parser.add_argument(
        '--threshold',
        type=float,
        default=0.5,
        help='Classification threshold (default: 0.5)'
    )
    parser.add_argument(
        '--aggregation',
        type=str,
        default='average',
        choices=['average', 'max', 'voting'],
        help='How to aggregate frame predictions (default: average)'
    )
    
    args = parser.parse_args()
    
    # Run analysis
    result = analyze_video(
        video_path=args.video,
        fps=args.fps,
        threshold=args.threshold,
        aggregation=args.aggregation
    )
    
    if result:
        print("\n✅ Analysis complete!")
        sys.exit(0)
    else:
        print("\n❌ Analysis failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
