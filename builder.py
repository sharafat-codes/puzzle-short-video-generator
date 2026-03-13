from moviepy import (
    CompositeVideoClip, concatenate_videoclips, ColorClip, AudioFileClip
)
from moviepy.audio.AudioClip import CompositeAudioClip, concatenate_audioclips
from moviepy.video.fx.Resize import Resize
from scenes import (
    create_hook_scene,
    create_puzzle_scene,
    create_countdown_scenes,
    create_countdown_with_progress_bar,
    create_answer_scene,
    create_cta_scene,
    create_intro_scene
)
from assets import get_random_background, get_background_audio
from effects import add_vignette
from config import VIDEO_CONFIG
from narration import generate_narration_for_video
import os
import numpy as np


def create_sound_effects() -> dict:
    """
    Generate or load sound effects for key moments.
    Returns dict of audio clips for different events.
    """
    sfx = {}
    sfx_dir = "assets/audio/sfx"

    # Check if SFX files exist, otherwise we'll skip them
    sfx_files = {
        'tick': os.path.join(sfx_dir, 'tick.mp3'),
        'reveal': os.path.join(sfx_dir, 'reveal.mp3'),
        'whoosh': os.path.join(sfx_dir, 'whoosh.mp3'),
        'ding': os.path.join(sfx_dir, 'ding.mp3'),
    }

    for name, path in sfx_files.items():
        if os.path.exists(path):
            try:
                sfx[name] = AudioFileClip(path)
            except:
                pass

    return sfx


def build_puzzle_video(
    puzzle_text: str,
    answer_text: str,
    use_progress_bar: bool = True,
    use_intro: bool = False,
    category: str = "BRAIN TEASER",
    use_narration: bool = True,
    difficulty: str = "medium",
    hook_text: str = None
) -> CompositeVideoClip:
    """
    Assembles the complete video from individual scenes and assets
    with advanced animations and effects.

    Args:
        puzzle_text: The puzzle question to display
        answer_text: The answer to reveal
        use_progress_bar: If True, shows animated progress bar during countdown
        use_intro: If True, adds intro scene before hook
        category: Category label for intro scene
        use_narration: If True, adds voice narration
        difficulty: Puzzle difficulty (easy/medium/hard) for narration style
        hook_text: Custom hook text from JSON (optional)
    """
    # 1. Generate scenes with animations
    hook = create_hook_scene(hook_text)
    puzzle = create_puzzle_scene(puzzle_text)

    # Use either countdown with progress bar or simple countdown
    if use_progress_bar:
        countdown = create_countdown_with_progress_bar()
        countdown_clips = [countdown]  # Single clip
    else:
        countdown_clips = create_countdown_scenes()

    answer = create_answer_scene(answer_text)
    cta = create_cta_scene()

    # 2. Assemble Timeline
    if use_intro:
        intro = create_intro_scene(category)
        timeline_clips = [intro, hook, puzzle] + countdown_clips + [answer, cta]
    else:
        timeline_clips = [hook, puzzle] + countdown_clips + [answer, cta]

    text_sequence = concatenate_videoclips(
        timeline_clips,
        method="compose",
        padding=-0.1  # Slight overlap for smoother transitions
    ).with_position('center')

    # 3. Calculate timings for sound effects
    total_duration = text_sequence.duration

    # Calculate when each scene starts
    scene_starts = {}
    current_time = 0
    if use_intro:
        scene_starts['intro'] = current_time
        current_time += VIDEO_CONFIG.get('intro_duration', 1.5)
    scene_starts['hook'] = current_time
    current_time += VIDEO_CONFIG['hook_duration']
    scene_starts['puzzle'] = current_time
    current_time += VIDEO_CONFIG['puzzle_duration']
    scene_starts['countdown'] = current_time
    current_time += VIDEO_CONFIG['countdown_seconds']
    scene_starts['answer'] = current_time
    current_time += VIDEO_CONFIG['answer_duration']
    scene_starts['cta'] = current_time

    # 4. Background with enhanced vignette
    bg = get_random_background()
    bg = bg.with_duration(total_duration)

    # 5. Semi-transparent dark overlay for text readability and vignette effect
    # Simplified vignette - just a dark overlay for MoviePy v2 compatibility
    overlay = ColorClip(
        size=bg.size,
        color=(0, 0, 0)
    ).with_duration(total_duration).with_opacity(0.35)

    # 6. Composite: BG -> Dark Overlay -> Text
    final = CompositeVideoClip(
        [bg, overlay, text_sequence],
        size=bg.size
    )

    # 7. Audio - Background Music (lower volume if narration enabled)
    audio = get_background_audio()
    audio = audio.with_duration(total_duration)
    if use_narration:
        # Lower background music when voice is present
        audio = audio.with_volume_scaled(0.4)  # Reduce by 60% for voice clarity

    # 8. Generate Voice Narration (if enabled)
    narration_clips = None
    if use_narration:
        narration_clips = generate_narration_for_video(
            puzzle_text=puzzle_text,
            answer_text=answer_text,
            difficulty=difficulty,
            category=category,
            hook_text=hook_text
        )
        )

    # 9. Add Sound Effects Layer (if available)
    sfx = create_sound_effects()
    audio_clips = [audio]

    if 'whoosh' in sfx:
        # Whoosh on scene transitions
        for scene_name in ['puzzle', 'countdown', 'answer']:
            if scene_name in scene_starts:
                whoosh = sfx['whoosh'].with_start(scene_starts[scene_name])
                whoosh = whoosh.with_volume_scaled(0.4)
                audio_clips.append(whoosh)

    if 'reveal' in sfx:
        # Dramatic reveal sound for answer
        reveal = sfx['reveal'].with_start(scene_starts['answer'])
        reveal = reveal.with_volume_scaled(0.7)
        audio_clips.append(reveal)

    if 'tick' in sfx:
        # Tick sounds during countdown
        countdown_start = scene_starts['countdown']
        for i in range(VIDEO_CONFIG['countdown_seconds']):
            tick = sfx['tick'].with_start(countdown_start + i)
            tick = tick.with_volume_scaled(0.3 + i * 0.1)  # Gets louder
            audio_clips.append(tick)

    if 'ding' in sfx:
        # Ding on CTA
        ding = sfx['ding'].with_start(scene_starts['cta'])
        ding = ding.with_volume_scaled(0.5)
        audio_clips.append(ding)

    # 10. Add Narration Audio (synced with scenes)
    if narration_clips:
        print("   🎙️  Adding voice narration to video...")

        # Debug: Print scene timings and narration durations
        print(f"   Scene timings: Hook={scene_starts.get('hook', 0):.1f}s, "
              f"Puzzle={scene_starts.get('puzzle', 0):.1f}s, "
              f"Countdown={scene_starts.get('countdown', 0):.1f}s")

        for key, clip in narration_clips.items():
            print(f"   {key.capitalize()} narration: {clip.duration:.2f}s")

        # Sync narration with scene starts - NO DELAYS to prevent overflow
        if 'hook' in narration_clips:
            hook_narration = narration_clips['hook'].with_start(scene_starts['hook'])
            audio_clips.append(hook_narration)

        if 'puzzle' in narration_clips:
            # Start immediately when puzzle scene begins (no delay)
            puzzle_narration = narration_clips['puzzle'].with_start(scene_starts['puzzle'])
            # Ensure it doesn't overflow into countdown
            puzzle_duration = VIDEO_CONFIG['puzzle_duration']
            if narration_clips['puzzle'].duration > puzzle_duration:
                print(f"   ⚠️  Warning: Puzzle narration ({narration_clips['puzzle'].duration:.1f}s) "
                      f"longer than scene ({puzzle_duration}s)!")
                # Trim narration to fit scene
                puzzle_narration = puzzle_narration.subclipped(0, puzzle_duration)
            audio_clips.append(puzzle_narration)

        if 'countdown' in narration_clips:
            # Play exactly at countdown start
            countdown_narration = narration_clips['countdown'].with_start(scene_starts['countdown'])
            audio_clips.append(countdown_narration)

        if 'answer' in narration_clips:
            # Sync with answer reveal
            answer_narration = narration_clips['answer'].with_start(scene_starts['answer'])
            audio_clips.append(answer_narration)

        if 'cta' in narration_clips:
            # Final call to action
            cta_narration = narration_clips['cta'].with_start(scene_starts['cta'])
            audio_clips.append(cta_narration)

    # Combine all audio layers
    if len(audio_clips) > 1:
        final_audio = CompositeAudioClip(audio_clips)
        final = final.with_audio(final_audio)
    else:
        final = final.with_audio(audio)

    return final


def build_puzzle_video_simple(puzzle_text: str, answer_text: str) -> CompositeVideoClip:
    """
    Simplified version without progress bar and extra effects.
    Use this for faster rendering or if effects cause issues.
    """
    return build_puzzle_video(
        puzzle_text,
        answer_text,
        use_progress_bar=False,
        use_intro=False
    )
