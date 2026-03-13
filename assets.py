import os
import random
import urllib.request
from moviepy import ImageClip, AudioFileClip, ColorClip
from config import VIDEO_CONFIG

# Ensure directories exist
os.makedirs("assets/backgrounds", exist_ok=True)
os.makedirs("assets/audio", exist_ok=True)
os.makedirs("assets/audio/sfx", exist_ok=True)

DEFAULT_BG_URL = "https://images.unsplash.com/photo-1557682250-33bd709cbe85?q=100&w=1080&h=1920&fit=crop"
DEFAULT_AUDIO_URL = "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"

# Free SFX URLs (creative commons / royalty free)
# Note: Replace these with your own or use freesound.org API
SFX_SOURCES = {
    # These are placeholder URLs - users should add their own SFX
    # You can find free SFX on: freesound.org, pixabay.com/sound-effects, mixkit.co
}

def _download_if_needed(url: str, filepath: str):
    if not os.path.exists(filepath):
        print(f"Downloading {filepath}...")
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req) as response, open(filepath, 'wb') as out_file:
                out_file.write(response.read())
        except Exception as e:
            print(f"Warning: Could not download {filepath}: {e}")

def get_random_background() -> ImageClip:
    """
    Returns an ImageClip from a random image in assets/backgrounds.
    If none exist, downloads a default blue-ish blurred background.
    Automatically resizes and crops to match video resolution (1080x1920).
    """
    from PIL import Image

    bg_dir = "assets/backgrounds"
    images = [f for f in os.listdir(bg_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]

    if not images:
        default_bg = os.path.join(bg_dir, "default_bg.jpg")
        _download_if_needed(DEFAULT_BG_URL, default_bg)
        images = ["default_bg.jpg"]

    chosen_image = random.choice(images)
    image_path = os.path.join(bg_dir, chosen_image)

    # Load image and check dimensions
    try:
        img = Image.open(image_path)
        target_width, target_height = 1080, 1920  # From VIDEO_CONFIG

        # Calculate aspect ratios
        img_aspect = img.width / img.height
        target_aspect = target_width / target_height

        # Resize to cover the target area (crop to fit)
        if img_aspect > target_aspect:
            # Image is wider - fit to height, crop width
            new_height = target_height
            new_width = int(img.width * (target_height / img.height))
        else:
            # Image is taller - fit to width, crop height
            new_width = target_width
            new_height = int(img.height * (target_width / img.width))

        # Resize image
        img_resized = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

        # Center crop to exact target size
        left = (new_width - target_width) // 2
        top = (new_height - target_height) // 2
        img_cropped = img_resized.crop((left, top, left + target_width, top + target_height))

        # Save processed image temporarily
        processed_path = os.path.join(bg_dir, f"processed_{chosen_image}")
        img_cropped.save(processed_path, quality=95)

        # Load as MoviePy ImageClip
        clip = ImageClip(processed_path)
        return clip

    except Exception as e:
        print(f"Error processing background image: {e}")
        print("Creating solid color fallback background...")
        # Fallback to solid color if image fails
        from moviepy import ColorClip
        return ColorClip(size=(1080, 1920), color=(30, 30, 50))

def get_background_audio() -> AudioFileClip:
    """
    Returns an AudioFileClip for the background music.
    """
    audio_dir = "assets/audio"
    audio_file = os.path.join(audio_dir, "bg_music.mp3")

    _download_if_needed(DEFAULT_AUDIO_URL, audio_file)

    audio = AudioFileClip(audio_file)
    # Apply volume scaling from config
    return audio.with_volume_scaled(VIDEO_CONFIG["bg_music_volume"])


def get_sfx(name: str) -> AudioFileClip:
    """
    Get a sound effect by name.

    Args:
        name: One of 'tick', 'reveal', 'whoosh', 'ding'

    Returns:
        AudioFileClip or None if not found
    """
    sfx_file = os.path.join("assets/audio/sfx", f"{name}.mp3")

    # Try to download if we have a source URL
    if not os.path.exists(sfx_file) and name in SFX_SOURCES:
        _download_if_needed(SFX_SOURCES[name], sfx_file)

    if os.path.exists(sfx_file):
        return AudioFileClip(sfx_file)
    return None


def setup_sfx_instructions():
    """
    Print instructions for adding sound effects.
    """
    print("""
╔══════════════════════════════════════════════════════════════╗
║               🔊 SOUND EFFECTS SETUP                        ║
╠══════════════════════════════════════════════════════════════╣
║ For the best experience, add these files to assets/audio/sfx: ║
║                                                               ║
║   tick.mp3    - Short click/tick for countdown               ║
║   reveal.mp3  - Dramatic reveal sound for answer             ║
║   whoosh.mp3  - Quick transition sound                       ║
║   ding.mp3    - Success/notification sound for CTA           ║
║                                                               ║
║ 🎵 Free SFX sources:                                         ║
║   • freesound.org                                             ║
║   • pixabay.com/sound-effects                                 ║
║   • mixkit.co/free-sound-effects                              ║
║   • zapsplat.com                                              ║
║                                                               ║
║ Videos will generate without SFX but will be more engaging   ║
║ with them!                                                    ║
╚══════════════════════════════════════════════════════════════╝
    """)


def list_available_backgrounds():
    """List all available background images."""
    bg_dir = "assets/backgrounds"
    images = [f for f in os.listdir(bg_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
    return images


def add_background_suggestions():
    """
    Print suggestions for better backgrounds.
    """
    print("""
╔══════════════════════════════════════════════════════════════╗
║               🎨 BACKGROUND SUGGESTIONS                      ║
╠══════════════════════════════════════════════════════════════╣
║ Add 1080x1920 (9:16) images to assets/backgrounds/          ║
║                                                               ║
║ 💡 Tips for YouTube Shorts backgrounds:                      ║
║   • Use dark/blurred backgrounds for text readability        ║
║   • Abstract gradients work great                            ║
║   • Avoid busy patterns that compete with text               ║
║   • Consider your puzzle category (math=blue, logic=purple)  ║
║                                                               ║
║ 🆓 Free background sources:                                  ║
║   • unsplash.com (search: abstract, gradient, blur)          ║
║   • pexels.com                                                ║
║   • pixabay.com                                               ║
║   • Use AI tools like Midjourney with "blurred gradient"     ║
╚══════════════════════════════════════════════════════════════╝
    """)


