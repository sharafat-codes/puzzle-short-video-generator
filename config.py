"""
Centralized configuration for video dimensions, durations, and text styling.
Includes animation and effects settings for YouTube-optimized engagement.
"""

VIDEO_CONFIG = {
    # Core Video Settings
    "resolution": (1080, 1920),  # 9:16 portrait (YouTube Shorts)
    "fps": 30,

    # Scene Durations (seconds)
    "intro_duration": 1.5,
    "hook_duration": 2,
    "puzzle_duration": 5,  # Extended to 5s for voice narration
    "countdown_seconds": 5,
    "answer_duration": 3,
    "cta_duration": 1.5,  # Extended for more engagement

    # Audio
    "bg_music_volume": 0.25,  # Slightly lower for voice-over space
    "sfx_volume": 0.6,
}

STYLE_CONFIG = {
    # Typography
    "font_family": "C:/Windows/Fonts/impact.ttf",

    # Color Palette - Optimized for engagement
    "colors": {
        "hook": "#FFFFFF",      # Clean white
        "puzzle": "#FFD700",    # Gold - attention grabbing
        "countdown": "#FF4444", # Urgent red
        "answer": "#00FF88",    # Success green
        "cta": "#FFFFFF",
        "stroke": "#000000",
        "shadow": "#000000",
        "accent": "#FF6B35",    # Orange accent
        "highlight": "#00D4FF", # Cyan highlight
    },

    # Font Sizes (optimized for mobile)
    "font_sizes": {
        "hook": 90,
        "puzzle": 85,
        "countdown": 220,  # Bigger for impact
        "answer": 115,
        "cta": 75,
        "subtext": 50,
    },

    # Text Effects
    "stroke_width": 4,
    "shadow_offset": (4, 4),
    "shadow_opacity": 0.6
}

ANIMATION_CONFIG = {
    # Transition Settings
    "fade_duration": 0.25,
    "slide_duration": 0.4,
    "slide_distance": 150,

    # Pulse/Zoom Effects
    "pulse_speed_base": 2,          # Hz
    "pulse_scale_min": 0.95,
    "pulse_scale_max": 1.1,

    # Countdown Specific
    "countdown_shake_intensity": 5,  # Pixels
    "countdown_scale_increase": 0.02, # Per second

    # Answer Reveal
    "bounce_duration": 0.4,
    "flash_duration": 0.2,

    # Progress Bar
    "progress_bar_width": 900,
    "progress_bar_height": 15,
    "progress_bar_color": (255, 59, 48),   # iOS red
    "progress_bar_bg": (50, 50, 50),
    "progress_bar_position": ('center', 1650),
}

ENGAGEMENT_CONFIG = {
    # YouTube Algorithm Optimization
    "show_progress_bar": True,       # Visual timer builds tension
    "show_intro": False,             # Skip for Shorts
    "show_emoji_particles": False,   # CPU intensive, disable by default

    # Call-to-Action Prompts
    "cta_main_text": "LIKE & SUBSCRIBE",
    "cta_sub_text": "🔔 More puzzles coming!",
    "cta_comment_prompt": "💬 Comment your answer!",

    # Retention Hooks
    "hook_text": "Can you solve this puzzle? 🧠",
    "think_prompt": "⏱️ TIME TO THINK!",
}
