"""
🎬 Enhanced Puzzle Video Generator v2.0
Entry point for generating YouTube-optimized puzzle videos with advanced
animations, effects, and engagement features.

Features:
- Zoom/pulse animations on countdown
- Slide-in and bounce text effects
- Progress bar with timer during countdown
- Cinematic vignette overlay
- Fade transitions between scenes
- Sound effects support (optional)
- Flash effect on answer reveal
"""

from generator import generate_all_videos, generate_preview
from assets import (
    _download_if_needed,
    DEFAULT_AUDIO_URL,
    DEFAULT_BG_URL,
    setup_sfx_instructions,
    add_background_suggestions
)
import os
import argparse


def ensure_base_assets():
    """
    Ensures that default assets exist before generation starts.
    """
    os.makedirs("assets/backgrounds", exist_ok=True)
    os.makedirs("assets/audio", exist_ok=True)
    os.makedirs("assets/audio/sfx", exist_ok=True)

    _download_if_needed(DEFAULT_BG_URL, "assets/backgrounds/default_bg.jpg")
    _download_if_needed(DEFAULT_AUDIO_URL, "assets/audio/bg_music.mp3")


def main():
    parser = argparse.ArgumentParser(
        description="🎬 Enhanced Puzzle Video Generator with YouTube-optimized effects"
    )
    parser.add_argument(
        "--no-progress-bar",
        action="store_true",
        help="Disable the animated progress bar during countdown"
    )
    parser.add_argument(
        "--with-intro",
        action="store_true",
        help="Add intro scene before hook (adds ~1.5s to video)"
    )
    parser.add_argument(
        "--no-narration",
        action="store_true",
        help="Disable voice narration (enabled by default)"
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Generate a single preview video to test effects"
    )
    parser.add_argument(
        "--setup-help",
        action="store_true",
        help="Show instructions for adding sound effects and backgrounds"
    )
    parser.add_argument(
        "--input",
        type=str,
        default="puzzles.json",
        help="Path to puzzles JSON file (default: puzzles.json)"
    )

    args = parser.parse_args()

    # Show setup help
    if args.setup_help:
        setup_sfx_instructions()
        add_background_suggestions()
        return

    print("╔══════════════════════════════════════════════════════════════╗")
    print("║     🧩 PUZZLE VIDEO GENERATOR v2.0 - ENHANCED EDITION       ║")
    print("╚══════════════════════════════════════════════════════════════╝")
    print("\n🔧 Initializing...")

    ensure_base_assets()

    # Preview mode - generate single test video
    if args.preview:
        print("\n🎬 Preview Mode - Generating test video...")
        generate_preview(
            puzzle_text="What has keys but no locks?",
            answer_text="A Piano",
            output_path="preview_video.mp4",
            use_narration=not args.no_narration,
            hook_text="Can you solve this riddle?"
        )
        return

    # Full generation
    generate_all_videos(
        args.input,
        use_progress_bar=not args.no_progress_bar,
        use_intro=args.with_intro,
        use_narration=not args.no_narration
    )


if __name__ == "__main__":
    main()
