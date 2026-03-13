from moviepy import CompositeVideoClip, ColorClip, TextClip
from moviepy.video.fx.Resize import Resize
from moviepy.video.fx import CrossFadeIn, CrossFadeOut
from config import VIDEO_CONFIG, STYLE_CONFIG
from text import create_styled_text
from utils import wrap_text
from effects import (
    zoom_pulse_effect,
    bounce_in,
    slide_in_from_bottom,
    slide_in_from_top,
    create_progress_bar,
    flash_effect,
)
import numpy as np


def add_fade(clip, fade_in=0.2, fade_out=0.2):
    """Helper function to add fade in/out effects using MoviePy v2 syntax."""
    effects = []
    if fade_in > 0:
        effects.append(CrossFadeIn(fade_in))
    if fade_out > 0:
        effects.append(CrossFadeOut(fade_out))
    if effects:
        return clip.with_effects(effects)
    return clip

WIDTH, HEIGHT = VIDEO_CONFIG["resolution"]
CONTENT_RWIDTH = WIDTH - 100


def create_hook_scene(hook_text: str = None) -> CompositeVideoClip:
    """Hook scene with attention-grabbing animation.

    Args:
        hook_text: Custom hook text from JSON, or uses default if None
    """
    duration = VIDEO_CONFIG["hook_duration"]

    # Use custom hook text if provided, otherwise use default
    if hook_text:
        text = hook_text
    else:
        text = "Can you solve this puzzle? 🧠"

    clip = create_styled_text(text, role="hook", size=(CONTENT_RWIDTH, HEIGHT))
    clip = clip.with_duration(duration)

    # Add zoom pulse effect to grab attention
    clip = zoom_pulse_effect(clip, scale_range=(0.95, 1.05), pulse_speed=3)

    # Add fade in/out
    clip = add_fade(clip, fade_in=0.2, fade_out=0.2)

    return clip


def create_puzzle_scene(puzzle_text: str) -> CompositeVideoClip:
    """Puzzle scene with slide-in animation."""
    duration = VIDEO_CONFIG["puzzle_duration"]
    wrapped_text = wrap_text(puzzle_text, CONTENT_RWIDTH, max_chars_per_line=20)

    clip = create_styled_text(wrapped_text, role="puzzle", size=(CONTENT_RWIDTH, HEIGHT))
    clip = clip.with_duration(duration)

    # Slide in from bottom with fade
    clip = slide_in_from_bottom(clip, duration=0.4, distance=150)
    clip = add_fade(clip, fade_in=0.25, fade_out=0.15)

    return clip


def create_countdown_scenes() -> list:
    """Countdown scenes with dynamic zoom pulse and progress bar."""
    total_seconds = VIDEO_CONFIG["countdown_seconds"]
    clips = []

    for i in range(total_seconds, 0, -1):
        # Create base countdown number
        clip = create_styled_text(str(i), role="countdown", size=(WIDTH, HEIGHT))
        clip = clip.with_duration(1)

        # Add pulsing zoom effect - faster pulse as countdown decreases
        pulse_speed = 1 + (total_seconds - i) * 0.5  # 1, 1.5, 2, 2.5, 3 Hz
        scale_max = 1.1 + (total_seconds - i) * 0.02  # Slightly bigger pulse near end
        clip = zoom_pulse_effect(clip, scale_range=(0.95, scale_max), pulse_speed=pulse_speed)

        # Color shift for urgency (handled in text, but we can add red tint near end)
        if i <= 2:
            # Add screen shake for final seconds
            def shake_position(t, intensity=5):
                shake_x = intensity * np.sin(t * 30) * np.exp(-t * 3)
                shake_y = intensity * np.cos(t * 35) * np.exp(-t * 3)
                return (540 + int(shake_x), 960 + int(shake_y))
            clip = clip.with_position(shake_position)

        # Quick fade transitions
        clip = add_fade(clip, fade_in=0.1, fade_out=0.08)
        clips.append(clip)

    return clips


def create_countdown_with_progress_bar() -> CompositeVideoClip:
    """
    Create countdown as single clip with animated progress bar.
    Alternative to create_countdown_scenes() - more visually engaging.
    """
    total_seconds = VIDEO_CONFIG["countdown_seconds"]
    countdown_clips = create_countdown_scenes()

    from moviepy import concatenate_videoclips
    countdown_sequence = concatenate_videoclips(countdown_clips, method="compose")

    # Add progress bar at bottom
    progress_bar = create_progress_bar(
        duration=total_seconds,
        width=900,
        height=15,
        bg_color=(50, 50, 50),
        fill_color=(255, 59, 48),  # iOS red - urgent feeling
        position=('center', 1650)
    )

    # Add "TIME TO THINK!" text above progress bar - higher position for more room
    think_text = TextClip(
        text="⏱️ TIME TO THINK!",
        font=STYLE_CONFIG.get("font_family", "Impact"),
        font_size=45,
        color='white',
        stroke_color='black',
        stroke_width=2,
        size=(WIDTH, 100), # Explicit size for height
        method='caption',
        text_align='center'
    ).with_duration(total_seconds).with_position(('center', 1560))

    # Add "COMMENT YOUR ANSWER!" prompt at top - CRITICAL for engagement
    comment_prompt = TextClip(
        text="💬 COMMENT YOUR ANSWER!",
        font=STYLE_CONFIG.get("font_family", "Impact"),
        font_size=55,
        color='#FFD700',  # Gold color for visibility
        stroke_color='black',
        stroke_width=3,
        size=(WIDTH, 120),
        method='caption',
        text_align='center'
    ).with_duration(total_seconds).with_position(('center', 280))

    # Add pulsing effect to comment prompt for attention
    comment_prompt = zoom_pulse_effect(comment_prompt, scale_range=(0.97, 1.03), pulse_speed=2)

    final = CompositeVideoClip(
        [countdown_sequence, progress_bar, think_text, comment_prompt],
        size=(WIDTH, HEIGHT)
    ).with_duration(total_seconds)

    return final


def create_answer_scene(answer_text: str) -> CompositeVideoClip:
    """Answer scene with dramatic reveal animation."""
    duration = VIDEO_CONFIG["answer_duration"]
    wrapped_answer = wrap_text(f"ANSWER:\n{answer_text.upper()}", WIDTH - 60, max_chars_per_line=15)

    # Background box - FULL WIDTH with gold/yellow gradient feel
    box_w, box_h = WIDTH, 500  # Full width, taller box
    box = ColorClip(size=(box_w, box_h), color=(255, 215, 0))  # Bright Gold
    box = box.with_duration(duration).with_opacity(0.95)

    # Animate box scale
    box = bounce_in(box, duration=0.4)

    # Main answer text - bigger and bolder
    font_family = STYLE_CONFIG.get("font_family", "Impact")
    main_text = TextClip(
        text=wrapped_answer,
        font=font_family,
        font_size=120,  # Bigger text
        color='black',
        stroke_color='#222222',
        stroke_width=3,
        size=(WIDTH - 80, box_h),
        method='caption',
        text_align='center'
    )
    main_text = main_text.with_duration(duration)

    # Apply bounce to text (slightly delayed)
    main_text = bounce_in(main_text, duration=0.35)

    # Combine box and text
    final_answer = CompositeVideoClip(
        [box, main_text.with_position('center')],
        size=(box_w, box_h)
    )
    final_answer = final_answer.with_duration(duration).with_position('center')

    # Flash effect at start
    final_answer = flash_effect(final_answer, flash_time=0.0, flash_duration=0.2)

    # Add "REVEALED!" banner - slightly lower or higher depending on fit
    revealed_text = TextClip(
        text="🎯 REVEALED! 🎯",
        font=font_family,
        font_size=85,
        color='white',
        stroke_color='#FFD700',
        stroke_width=5,
        size=(WIDTH, 120), # Explicit size with height buffer
        method='caption',
        text_align='center'
    ).with_duration(duration - 0.3).with_start(0.2).with_position(('center', 430))
    revealed_text = add_fade(revealed_text, fade_in=0.25, fade_out=0)
    revealed_text = zoom_pulse_effect(revealed_text, scale_range=(0.98, 1.03), pulse_speed=3)

    return CompositeVideoClip(
        [final_answer, revealed_text],
        size=(WIDTH, HEIGHT)
    ).with_duration(duration)


def create_cta_scene() -> CompositeVideoClip:
    """Call-to-action scene with animated elements."""
    duration = VIDEO_CONFIG["cta_duration"]
    font_family = STYLE_CONFIG.get("font_family", "Impact")

    # Main CTA text - positioned with extra height buffer
    main_cta = TextClip(
        text="LIKE & SUBSCRIBE",
        font=font_family,
        font_size=110, # slightly bigger
        color='white',
        stroke_color='#FF0000',
        stroke_width=6,
        size=(WIDTH, 200), # Much more height room
        method='caption',
        text_align='center'
    ).with_duration(duration).with_position(('center', 500))

    # Animated pulsing effect
    main_cta = zoom_pulse_effect(main_cta, scale_range=(0.98, 1.03), pulse_speed=4)

    # "More puzzles coming!" subtext - more room
    sub_text = TextClip(
        text="🔔 More puzzles coming!",
        font=font_family,
        font_size=70,
        color='#FFD700',
        stroke_color='black',
        stroke_width=4,
        size=(WIDTH, 140), # More height room
        method='caption',
        text_align='center'
    ).with_duration(duration).with_position(('center', 850))

    # Comment prompt - more room
    comment_text = TextClip(
        text="💬 Comment your answer!",
        font=font_family,
        font_size=65,
        color='#00D4FF',
        stroke_color='black',
        stroke_width=4,
        size=(WIDTH, 140), # More height room
        method='caption',
        text_align='center'
    ).with_duration(duration).with_position(('center', 1080))

    # Combine all elements
    final_cta = CompositeVideoClip(
        [main_cta, sub_text, comment_text],
        size=(WIDTH, HEIGHT)
    ).with_duration(duration)

    # Add fade in
    final_cta = add_fade(final_cta, fade_in=0.2, fade_out=0)

    return final_cta


def create_intro_scene(category: str = "BRAIN TEASER") -> CompositeVideoClip:
    """
    Optional intro scene to brand videos.
    Call this before hook scene for longer videos.
    """
    duration = 1.5
    font_family = STYLE_CONFIG.get("font_family", "Impact")

    # Category label
    category_text = TextClip(
        text=f"🧩 {category.upper()}",
        font=font_family,
        font_size=70,
        color='#FF6B35',
        stroke_color='black',
        stroke_width=3
    ).with_duration(duration).with_position(('center', 850))

    # Number badge (can be customized per puzzle)
    badge_text = TextClip(
        text="#PUZZLE",
        font=font_family,
        font_size=50,
        color='white',
        stroke_color='black',
        stroke_width=2
    ).with_duration(duration).with_position(('center', 1050))

    intro = CompositeVideoClip(
        [category_text, badge_text],
        size=(WIDTH, HEIGHT)
    ).with_duration(duration)

    intro = zoom_pulse_effect(intro, scale_range=(0.9, 1.0), pulse_speed=2)
    intro = add_fade(intro, fade_in=0.3, fade_out=0.2)

    return intro
