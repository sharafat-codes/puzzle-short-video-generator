import os
path = r"output_videos\video_001.mp4"
if os.path.exists(path):
    try:
        os.remove(path)
        print("Successfully deleted existing video.")
    except Exception as e:
        print(f"Failed to delete video: {e}")
else:
    print("Video file not found. Ready to generate.")
