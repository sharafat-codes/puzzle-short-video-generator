"""
Advanced visual effects and animations for YouTube-engaging videos.
Includes transitions, animations, progress bars, and particle effects.
Compatible with MoviePy v2.
"""
from moviepy import CompositeVideoClip, ColorClip, TextClip, VideoClip
from moviepy.video.fx import CrossFadeIn, CrossFadeOut
import numpy as np


def zoom_pulse_effect(clip, scale_range=(1.0, 1.15), pulse_speed=2):
    """
    Create a pulsing zoom effect - great for countdown numbers.
    scale_range: (min_scale, max_scale) tuple
    pulse_speed: Number of full pulses per second
    """
    min_scale, max_scale = scale_range
    scale_diff = max_scale - min_scale

    def zoom_func(t):
        # Sine wave oscillation between min and max scale
        scale = min_scale + scale_diff * (0.5 + 0.5 * np.sin(2 * np.pi * pulse_speed * t))
        return scale

    return clip.resized(zoom_func)


def bounce_in(clip, duration=0.4):
    """
    Bounce-in animation effect - starts big, bounces to normal size.
    Perfect for answer reveals.
    """
    def bounce_scale(t):
        if t >= duration:
            return 1.0
        # Elastic bounce formula
        progress = t / duration
        # Overshoot then settle
        if progress < 0.4:
            return 1.5 - (0.5 * (progress / 0.4))
        elif progress < 0.7:
            return 1.0 + 0.15 * ((progress - 0.4) / 0.3)
        else:
            return 1.15 - 0.15 * ((progress - 0.7) / 0.3)

    return clip.resized(bounce_scale)


def slide_in_from_bottom(clip, duration=0.4, distance=200):
    """Slide clip in from bottom of screen."""
    def position_func(t):
        if t >= duration:
            return ('center', 'center')
        progress = t / duration
        # Ease out cubic
        eased = 1 - (1 - progress) ** 3
        offset_y = distance * (1 - eased)
        return ('center', int(960 + offset_y))  # 960 is center for 1920 height

    return clip.with_position(position_func)


def slide_in_from_top(clip, duration=0.4, distance=200):
    """Slide clip in from top of screen."""
    def position_func(t):
        if t >= duration:
            return ('center', 'center')
        progress = t / duration
        eased = 1 - (1 - progress) ** 3
        offset_y = -distance * (1 - eased)
        return ('center', int(960 + offset_y))

    return clip.with_position(position_func)


def create_progress_bar(duration, width=800, height=12,
                        bg_color=(50, 50, 50), fill_color=(255, 215, 0),
                        position=('center', 1700)):
    """
    Create an animated progress bar that fills over duration.
    Perfect for countdown scenes to build tension.
    """
    def make_frame(t):
        progress = t / duration
        frame = np.zeros((height, width, 3), dtype='uint8')
        # Background
        frame[:, :] = bg_color
        # Fill
        fill_width = int(width * progress)
        if fill_width > 0:
            frame[:, :fill_width] = fill_color
        # Add glow effect at edge
        if fill_width > 3 and fill_width < width:
            glow_color = tuple(min(255, int(c * 1.5)) for c in fill_color)
            frame[:, max(0, fill_width-3):fill_width] = glow_color
        return frame

    bar = VideoClip(make_frame, duration=duration)
    return bar.with_position(position)


def create_countdown_timer_circle(duration, radius=80, stroke_width=10,
                                   color=(255, 59, 48), bg_color=(100, 100, 100),
                                   position=('center', 300)):
    """
    Create a circular countdown timer animation.
    Great visual feedback during thinking time.
    """
    size = radius * 2 + stroke_width * 2
    center = size // 2

    def make_frame(t):
        progress = 1 - (t / duration)  # Countdown (decreasing)
        frame = np.zeros((size, size, 3), dtype='uint8')

        # Draw background circle
        for y in range(size):
            for x in range(size):
                dist = np.sqrt((x - center) ** 2 + (y - center) ** 2)
                if radius - stroke_width/2 <= dist <= radius + stroke_width/2:
                    frame[y, x] = bg_color

        # Draw progress arc
        for y in range(size):
            for x in range(size):
                dist = np.sqrt((x - center) ** 2 + (y - center) ** 2)
                if radius - stroke_width/2 <= dist <= radius + stroke_width/2:
                    angle = np.arctan2(y - center, x - center)
                    # Normalize angle to 0-1 range, starting from top
                    normalized_angle = ((angle + np.pi/2) % (2 * np.pi)) / (2 * np.pi)
                    if normalized_angle <= progress:
                        frame[y, x] = color

        return frame

    timer = VideoClip(make_frame, duration=duration)
    return timer.with_position(position)


def create_particle_burst(duration, num_particles=20,
                          colors=[(255, 215, 0), (255, 255, 255), (255, 100, 100)],
                          center=(540, 960), max_radius=400):
    """
    Create a burst of particles emanating from center.
    Perfect for answer reveals and celebrations.
    """
    # Pre-calculate particle trajectories
    np.random.seed(42)
    particles = []
    for _ in range(num_particles):
        angle = np.random.uniform(0, 2 * np.pi)
        speed = np.random.uniform(200, 600)
        size = np.random.randint(4, 12)
        color = colors[np.random.randint(0, len(colors))]
        lifetime = np.random.uniform(0.5, 1.0)
        particles.append({
            'angle': angle,
            'speed': speed,
            'size': size,
            'color': color,
            'lifetime': lifetime
        })

    def make_frame(t):
        frame = np.zeros((1920, 1080, 3), dtype='uint8')

        for p in particles:
            if t > p['lifetime'] * duration:
                continue

            progress = t / (p['lifetime'] * duration)
            # Position with gravity effect
            x = int(center[0] + np.cos(p['angle']) * p['speed'] * progress)
            y = int(center[1] + np.sin(p['angle']) * p['speed'] * progress + 100 * progress ** 2)

            # Fade out by reducing color intensity
            fade = 1 - progress ** 2
            faded_color = tuple(int(c * fade) for c in p['color'])

            # Draw particle (small square for performance)
            psize = int(p['size'] * (1 - progress * 0.5))
            if 0 <= x < 1080 and 0 <= y < 1920:
                x1, x2 = max(0, x - psize), min(1080, x + psize)
                y1, y2 = max(0, y - psize), min(1920, y + psize)
                frame[y1:y2, x1:x2] = faded_color

        return frame

    return VideoClip(make_frame, duration=duration)


def create_subscribe_animation(duration=1.0, position=('center', 'center')):
    """
    Create an animated subscribe button with bell icon effect.
    """
    def make_frame(t):
        progress = min(1.0, t / 0.3)  # First 0.3s is animation

        # Button dimensions
        btn_width, btn_height = 300, 80
        frame = np.zeros((btn_height + 40, btn_width + 40, 3), dtype='uint8')

        # Scale effect
        scale = 0.5 + 0.5 * progress if t < 0.3 else 1.0
        if t > 0.3:
            # Subtle pulse after appearing
            pulse = 1.0 + 0.02 * np.sin((t - 0.3) * 8)
            scale *= pulse

        # Red button background with fade-in effect
        intensity = 0.3 + 0.7 * progress
        btn_color = (int(255 * intensity), 0, 0)

        # Center and scale
        cx, cy = (btn_width + 40) // 2, (btn_height + 40) // 2
        hw = int(btn_width * scale / 2)
        hh = int(btn_height * scale / 2)

        y1, y2 = max(0, cy-hh), min(btn_height + 40, cy+hh)
        x1, x2 = max(0, cx-hw), min(btn_width + 40, cx+hw)
        frame[y1:y2, x1:x2] = btn_color

        return frame

    return VideoClip(make_frame, duration=duration).with_position(position)


def add_vignette(clip, intensity=0.4):
    """
    Add a cinematic vignette effect (darker edges).
    Uses ColorClip with opacity for MoviePy v2 compatibility.
    """
    w, h = clip.size

    # Create a simple dark overlay
    overlay = ColorClip(size=(w, h), color=(0, 0, 0))
    overlay = overlay.with_duration(clip.duration).with_opacity(intensity * 0.5)

    return CompositeVideoClip([clip, overlay])


def flash_effect(clip, flash_time=0.0, flash_duration=0.15, color=(255, 255, 255)):
    """
    Add a white flash effect at specified time.
    Great for answer reveals or transitions.
    Uses opacity animation for MoviePy v2 compatibility.
    """
    w, h = clip.size

    # Create white flash overlay
    flash = ColorClip(size=(w, h), color=color)
    flash = flash.with_duration(flash_duration)
    flash = flash.with_start(flash_time)

    # Apply fade out effect
    flash = flash.with_effects([CrossFadeOut(flash_duration)])
    flash = flash.with_opacity(0.7)

    return CompositeVideoClip([clip, flash], size=(w, h)).with_duration(clip.duration)


def create_emoji_rain(duration, emojis=['🎉', '⭐', '🔥'], count=15,
                      width=1080, height=1920):
    """
    Create falling emoji animation overlay.
    Perfect for celebration/answer scenes.
    Note: Requires emoji font support.
    """
    clips = []
    np.random.seed(123)

    for i in range(count):
        emoji = emojis[i % len(emojis)]
        start_x = np.random.randint(50, width - 50)
        start_time = np.random.uniform(0, duration * 0.5)
        fall_speed = np.random.uniform(300, 600)

        try:
            emoji_clip = TextClip(
                text=emoji,
                font="C:/Windows/Fonts/seguiemj.ttf",  # Windows emoji font
                font_size=60,
                color='white'
            )

            def position_func(t, start_x=start_x, start_time=start_time, speed=fall_speed):
                if t < start_time:
                    return (start_x, -100)
                elapsed = t - start_time
                y = -100 + speed * elapsed
                x = start_x + 30 * np.sin(elapsed * 3)  # Wobble
                return (int(x), int(y))

            emoji_clip = emoji_clip.with_duration(duration).with_position(position_func)
            clips.append(emoji_clip)
        except:
            pass  # Skip if emoji rendering fails

    if clips:
        return CompositeVideoClip(clips, size=(width, height))
    return None
