import os
import json
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm
from builder import build_puzzle_video
from config import VIDEO_CONFIG, ENGAGEMENT_CONFIG

# Setup basic logging
logging.basicConfig(
    filename='video_generation.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

OUTPUT_DIR = "output_videos"

def generate_single_video(
    puzzle_data: dict,
    index: int,
    use_progress_bar: bool = True,
    use_intro: bool = False,
    use_narration: bool = True
) -> bool:
    """
    Generates a single video with advanced effects.
    Returns True if successful or skipped, False if failed.
    """
    try:
        puzzle = puzzle_data.get("puzzle")
        answer = puzzle_data.get("answer")
        category = puzzle_data.get("category", "BRAIN TEASER")
        difficulty = puzzle_data.get("difficulty", "medium")
        hook = puzzle_data.get("hook", None)  # Get custom hook text if available

        if not puzzle or not answer:
            logging.error(f"Video {index}: Invalid data format. Missing puzzle or answer.")
            return False

        base_filename = f"video_{index:03d}"
        output_filepath = os.path.join(OUTPUT_DIR, f"{base_filename}.mp4")

        # Instead of skipping, find a unique name
        if os.path.exists(output_filepath):
            counter = 1
            while os.path.exists(os.path.join(OUTPUT_DIR, f"{base_filename}_{counter}.mp4")):
                counter += 1
            output_filepath = os.path.join(OUTPUT_DIR, f"{base_filename}_{counter}.mp4")
            print(f"Video {index}: Already exists. Using unique name: {os.path.basename(output_filepath)}")
            logging.info(f"Video {index}: Already exists. Using unique name: {output_filepath}")

        # Build composite video with animations
        final_clip = build_puzzle_video(
            puzzle,
            answer,
            use_progress_bar=use_progress_bar,
            use_intro=use_intro,
            category=category,
            use_narration=use_narration,
            difficulty=difficulty,
            hook_text=hook
        )

        # Write to file with optimized settings
        print(f"\nEncoding Video {index}...")
        final_clip.write_videofile(
            output_filepath,
            fps=VIDEO_CONFIG.get("fps", 30),
            codec="libx264",
            audio_codec="aac",
            preset="medium",  # Balance between speed and quality
            bitrate="8000k",  # Good quality for YouTube
            logger='bar'
        )

        logging.info(f"Video {index}: Generated successfully.")

        # Free up memory
        final_clip.close()

        return True

    except Exception as e:
        logging.error(f"Video {index}: Failed with error: {str(e)}")
        import traceback
        logging.error(traceback.format_exc())
        return False


def generate_all_videos(
    json_filepath: str,
    max_workers: int = 1,  # Sequential to avoid ffmpeg issues
    use_progress_bar: bool = True,
    use_intro: bool = False,
    use_narration: bool = True
):
    """
    Main orchestration function to generate all videos with advanced effects.

    Args:
        json_filepath: Path to puzzles.json
        max_workers: Number of parallel workers (keep at 1 for stability)
        use_progress_bar: Show animated progress bar during countdown
        use_intro: Add intro scene before hook
        use_narration: Enable voice narration for engagement
    """
    if not os.path.exists(json_filepath):
        logging.error(f"Data file {json_filepath} not found.")
        print(f"Error: {json_filepath} not found.")
        return

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Load puzzles
    with open(json_filepath, "r", encoding="utf-8") as f:
        try:
            puzzles = json.load(f)
        except json.JSONDecodeError:
            logging.error("Failed to parse puzzles.json")
            print("Error: Invalid JSON format in puzzles.json")
            return

    total_videos = len(puzzles)

    # Print effects info
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║         🎬 PUZZLE VIDEO GENERATOR v2.0 - ENHANCED           ║")
    print("╠══════════════════════════════════════════════════════════════╣")
    print(f"║  📊 Videos to generate: {total_videos:<36}║")
    print(f"║  ✨ Progress Bar: {'Enabled' if use_progress_bar else 'Disabled':<41}║")
    print(f"║  🎬 Intro Scene: {'Enabled' if use_intro else 'Disabled':<42}║")
    print(f"║  🎙️  Voice Narration: {'Enabled' if use_narration else 'Disabled':<38}║")
    print("║                                                              ║")
    print("║  🔥 NEW EFFECTS:                                            ║")
    print("║    • Zoom pulse animations on countdown                     ║")
    print("║    • Slide-in text animations                               ║")
    print("║    • Bounce effect on answer reveal                         ║")
    print("║    • Progress bar with timer                                ║")
    print("║    • Cinematic vignette overlay                             ║")
    print("║    • Fade transitions between scenes                        ║")
    if use_narration:
        print("║    • 🆕 AI Voice Narration (Engaging!)                        ║")
    print("╚══════════════════════════════════════════════════════════════╝")

    logging.info(f"Starting batch generation of {total_videos} videos with effects.")

    successful = 0
    failed = 0

    # Process sequentially to avoid MoviePy ffmpeg deadlocks on Windows
    for i, puzzle in enumerate(tqdm(puzzles, desc="Generating Videos")):
        try:
            success = generate_single_video(
                puzzle,
                i+1,
                use_progress_bar=use_progress_bar,
                use_intro=use_intro,
                use_narration=use_narration
            )
            if success:
                successful += 1
            else:
                failed += 1
        except Exception as e:
            logging.error(f"Video {i+1}: Unhandled Exception {str(e)}")
            failed += 1

    print(f"\n✅ Generation Complete! {successful} Succeeded, {failed} Failed.")
    print("📄 Check video_generation.log for details.")
    logging.info(f"Batch generation finished. Success: {successful}, Failed: {failed}")


def generate_preview(puzzle_text: str, answer_text: str, output_path: str = "preview.mp4", use_narration: bool = True, hook_text: str = None):
    """
    Generate a single preview video for testing effects.
    Useful for testing before batch generation.
    """
    from builder import build_puzzle_video

    print("🎬 Generating preview video with all effects...")
    if use_narration:
        print("🎙️  Voice narration: Enabled")

    clip = build_puzzle_video(
        puzzle_text,
        answer_text,
        use_progress_bar=True,
        use_intro=False,
        use_narration=use_narration,
        difficulty="easy",
        hook_text=hook_text
    )

    clip.write_videofile(
        output_path,
        fps=VIDEO_CONFIG.get("fps", 30),
        codec="libx264",
        audio_codec="aac",
        preset="fast",  # Faster for preview
        logger='bar'
    )

    clip.close()
    print(f"✅ Preview saved to: {output_path}")
    return output_path
