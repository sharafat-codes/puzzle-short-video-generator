"""
🎙️ Voice Narration System for Puzzle Videos
Generates text-to-speech audio to enhance viewer engagement.

Uses edge-tts for high-quality, natural-sounding voices.
Install: pip install edge-tts
"""

import os
import asyncio
from typing import Optional, Dict
from moviepy import AudioFileClip

# Check if edge-tts is available
try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False
    print("⚠️  edge-tts not installed. Install with: pip install edge-tts")
    print("   Voice narration will be disabled.")

# Fallback to gTTS if edge-tts not available
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False


# Voice configuration
NARRATION_CONFIG = {
    "enabled": True,
    "voice": "en-US-AriaNeural",  # Female, clear, engaging
    # Alternative voices:
    # "en-US-GuyNeural" - Male, professional
    # "en-GB-SoniaNeural" - British female
    # "en-AU-NatashaNeural" - Australian female
    # "en-IN-NeerjaNeural" - Indian female
    "rate": "+25%",  # Speed up for tighter timing in shorts
    "pitch": "+2Hz",  # Slightly higher pitch for energy
    "volume": 0.9,  # Relative to background music (increased for clarity)
}

# Narration scripts for different scenes
NARRATION_TEMPLATES = {
    "hook": [
        "Can you solve this puzzle?",
        "Think you're smart enough for this?",
        "Here's a tricky one for you!",
        "Let's test your brain!",
        "Ready for a challenge?",
    ],
    "puzzle_intro": [
        "Listen carefully.",
        "Here's the question.",
        "Pay attention.",
        "Ready? Here it is.",
    ],
    "countdown": [
        "Time to think!",
        "Think fast!",
        "You've got {seconds} seconds!",
        "Clock is ticking!",
    ],
    "answer_reveal": [
        "The answer is...",
        "Here's the answer.",
        "And the solution is...",
        "Did you get it? The answer is...",
    ],
    "cta": [
        "Like and subscribe for more!",
        "Hit that subscribe button!",
        "More puzzles coming soon!",
        "Drop your answer in the comments!",
    ]
}


class VoiceNarrator:
    """Handles voice narration generation and caching."""

    def __init__(self, cache_dir: str = "assets/audio/narration"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        self.voice = NARRATION_CONFIG["voice"]
        self.rate = NARRATION_CONFIG["rate"]
        self.pitch = NARRATION_CONFIG["pitch"]

    def _get_cache_path(self, text: str, scene_type: str) -> str:
        """Generate cache filename based on text and scene type."""
        # Create a simple hash of the text for filename
        import hashlib
        text_hash = hashlib.md5(text.encode()).hexdigest()[:12]
        return os.path.join(self.cache_dir, f"{scene_type}_{text_hash}.mp3")

    async def _generate_with_edge_tts(self, text: str, output_path: str):
        """Generate speech using edge-tts (async)."""
        communicate = edge_tts.Communicate(
            text=text,
            voice=self.voice,
            rate=self.rate,
            pitch=self.pitch
        )
        await communicate.save(output_path)

    def _generate_with_gtts(self, text: str, output_path: str):
        """Fallback: Generate speech using gTTS."""
        tts = gTTS(text=text, lang='en', slow=False)
        tts.save(output_path)

    def generate_narration(self, text: str, scene_type: str = "general") -> Optional[str]:
        """
        Generate narration audio file for given text.
        Returns path to audio file or None if generation fails.

        Args:
            text: Text to convert to speech
            scene_type: Type of scene (for caching)

        Returns:
            Path to generated audio file or None
        """
        if not NARRATION_CONFIG["enabled"]:
            return None

        cache_path = self._get_cache_path(text, scene_type)

        # Return cached version if exists
        if os.path.exists(cache_path):
            return cache_path

        try:
            # Try edge-tts first (better quality)
            if EDGE_TTS_AVAILABLE:
                asyncio.run(self._generate_with_edge_tts(text, cache_path))
                return cache_path

            # Fallback to gTTS
            elif GTTS_AVAILABLE:
                self._generate_with_gtts(text, cache_path)
                return cache_path

            else:
                print("⚠️  No TTS library available. Skipping narration.")
                return None

        except Exception as e:
            print(f"⚠️  Narration generation failed: {e}")
            return None

    def create_narration_script(
        self,
        puzzle_text: str,
        answer_text: str,
        difficulty: str = "medium",
        category: str = "RIDDLE",
        hook_text: str = None
    ) -> Dict[str, str]:
        """
        Create a complete narration script for a puzzle video.
        Scripts are timed to fit within scene durations:
        - Hook: 2s
        - Puzzle: 5s
        - Countdown: 5s
        - Answer: 3s
        - CTA: 1.5s

        Returns dict with scene names as keys and narration text as values.
        """
        import random

        script = {}

        # Hook (2 seconds) - Use custom hook from JSON if provided
        if hook_text:
            script["hook"] = hook_text
        elif difficulty == "hard":
            script["hook"] = "Can you solve this?"
        elif difficulty == "easy":
            script["hook"] = "Here's a fun one!"
        else:
            script["hook"] = random.choice([
                "Can you solve this puzzle?",
                "Think you can get it?",
                "Let's test your brain!"
            ])

        # Puzzle (4 seconds) - ONLY read the puzzle, no intro
        # Remove intro phrases to fit within 4 seconds
        puzzle_clean = puzzle_text.strip().replace("\n", " ")
        script["puzzle"] = puzzle_clean  # Direct, no intro!

        # Countdown (5 seconds) - Short prompt only
        script["countdown"] = random.choice([
            "Time to think!",
            "Think fast!",
            "You have five seconds!",
            "Clock is ticking!"
        ])

        # Answer (3 seconds) - Quick reveal
        answer_clean = answer_text.strip().replace("\n", " ")
        script["answer"] = f"The answer is, {answer_clean}"

        # CTA (1.5 seconds) - Very short
        script["cta"] = random.choice([
            "Like and subscribe!",
            "Subscribe for more!",
            "Hit that like button!"
        ])

        return script


def generate_narration_for_video(
    puzzle_text: str,
    answer_text: str,
    difficulty: str = "medium",
    category: str = "RIDDLE",
    hook_text: str = None
) -> Optional[Dict[str, AudioFileClip]]:
    """
    Generate all narration audio clips for a complete video.

    Args:
        puzzle_text: The puzzle question
        answer_text: The answer
        difficulty: Puzzle difficulty (easy/medium/hard)
        category: Puzzle category
        hook_text: Custom hook text from JSON (optional)

    Returns:
        Dict mapping scene names to AudioFileClip objects, or None if disabled
    """
    if not NARRATION_CONFIG["enabled"] or (not EDGE_TTS_AVAILABLE and not GTTS_AVAILABLE):
        return None

    narrator = VoiceNarrator()
    script = narrator.create_narration_script(puzzle_text, answer_text, difficulty, category, hook_text)

    audio_clips = {}

    print("\n🎙️  Generating voice narration...")

    for scene_name, text in script.items():
        print(f"   Generating: {scene_name} - '{text[:40]}...'")
        audio_path = narrator.generate_narration(text, scene_name)

        if audio_path:
            try:
                audio_clip = AudioFileClip(audio_path)
                audio_clip = audio_clip.with_volume_scaled(NARRATION_CONFIG["volume"])
                audio_clips[scene_name] = audio_clip
            except Exception as e:
                print(f"   ⚠️  Failed to load audio: {e}")

    print(f"   ✅ Generated {len(audio_clips)} narration clips\n")

    return audio_clips if audio_clips else None


def install_instructions():
    """Print installation instructions for TTS libraries."""
    print("\n" + "="*70)
    print("🎙️  VOICE NARRATION SETUP")
    print("="*70)
    print("\nTo enable voice narration, install one of these libraries:")
    print("\n1. edge-tts (RECOMMENDED - Best quality, Microsoft voices)")
    print("   pip install edge-tts")
    print("\n2. gTTS (Fallback - Google Text-to-Speech)")
    print("   pip install gTTS")
    print("\n" + "="*70)
    print("\nAvailable voices: https://speech.microsoft.com/portal/voicegallery")
    print("="*70 + "\n")


# Test function
if __name__ == "__main__":
    if not EDGE_TTS_AVAILABLE and not GTTS_AVAILABLE:
        install_instructions()
    else:
        print("Testing narration generation...")
        clips = generate_narration_for_video(
            puzzle_text="What has keys but no locks?",
            answer_text="A Piano",
            difficulty="easy",
            category="RIDDLE"
        )
        if clips:
            print(f"✅ Successfully generated {len(clips)} audio clips!")
            for scene, clip in clips.items():
                print(f"   {scene}: {clip.duration:.2f}s")
        else:
            print("❌ No clips generated")
