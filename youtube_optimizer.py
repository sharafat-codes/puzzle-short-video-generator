"""
📺 YouTube Shorts Optimizer
Generates thumbnails, metadata, and optimizes videos for YouTube Shorts upload.
"""

import os
import json
from PIL import Image, ImageDraw, ImageFont
from typing import Dict, List


def generate_thumbnail(
    puzzle_text: str,
    difficulty: str,
    category: str,
    output_path: str,
    hook_text: str = None
) -> str:
    """
    Generate an eye-catching thumbnail for YouTube Shorts.

    Args:
        puzzle_text: The puzzle question (truncated if too long)
        difficulty: easy/medium/hard
        category: Puzzle category
        output_path: Where to save thumbnail
        hook_text: Custom hook text to display

    Returns:
        Path to generated thumbnail
    """
    # Thumbnail dimensions - VERTICAL for Shorts (9:16 aspect ratio)
    # YouTube Shorts: 1080x1920 video → 1080x1920 thumbnail (portrait)
    width, height = 1080, 1920

    # Difficulty colors
    difficulty_colors = {
        "easy": "#00FF88",
        "medium": "#FFD700",
        "hard": "#FF4444"
    }

    # Create gradient background
    img = Image.new('RGB', (width, height), color='#1a1a2e')
    draw = ImageDraw.Draw(img)

    # Add gradient effect (simple version)
    for i in range(height):
        shade = int(26 + (i / height) * 20)  # 26 to 46
        draw.rectangle([(0, i), (width, i+1)], fill=f'#{shade:02x}{shade:02x}{shade+20:02x}')

    # Load fonts - BIGGER for vertical Shorts format
    try:
        title_font = ImageFont.truetype("C:/Windows/Fonts/impact.ttf", 110)  # Larger
        subtitle_font = ImageFont.truetype("C:/Windows/Fonts/impact.ttf", 65)  # Larger
        badge_font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 45)  # Larger
        emoji_font = ImageFont.truetype("C:/Windows/Fonts/seguiemj.ttf", 180)  # Emoji
    except:
        title_font = ImageFont.load_default()
        subtitle_font = ImageFont.load_default()
        badge_font = ImageFont.load_default()
        emoji_font = title_font

    # Main text (hook or "CAN YOU SOLVE THIS?")
    main_text = hook_text if hook_text else "CAN YOU\nSOLVE THIS?"

    # Split long text into multiple lines for narrow width
    if len(main_text) > 20 and '\n' not in main_text:
        words = main_text.split()
        lines = []
        current_line = []
        for word in words:
            current_line.append(word)
            if len(' '.join(current_line)) > 18:
                lines.append(' '.join(current_line[:-1]))
                current_line = [word]
        lines.append(' '.join(current_line))
        main_text = '\n'.join(lines)

    # Draw main hook text - positioned in upper third
    shadow_offset = 6
    y_position = 400  # Upper third of vertical space

    # Draw multiline text
    bbox = draw.multiline_textbbox((0, 0), main_text, font=title_font, align='center')
    text_width = bbox[2] - bbox[0]
    text_x = (width - text_width) // 2

    # Shadow
    draw.multiline_text((text_x + shadow_offset, y_position + shadow_offset), main_text,
                       fill='black', font=title_font, align='center')
    # Main text
    draw.multiline_text((text_x, y_position), main_text, fill='white',
                       font=title_font, align='center')

    # Puzzle preview (truncated and wrapped) - positioned in middle
    preview = puzzle_text[:35] + "..." if len(puzzle_text) > 35 else puzzle_text

    # Wrap puzzle text for narrow width
    if len(preview) > 20:
        words = preview.split()
        lines = []
        current_line = []
        for word in words:
            current_line.append(word)
            if len(' '.join(current_line)) > 18:
                lines.append(' '.join(current_line[:-1]))
                current_line = [word]
        if current_line:
            lines.append(' '.join(current_line))
        preview = '\n'.join(lines)

    bbox = draw.multiline_textbbox((0, 0), preview, font=subtitle_font, align='center')
    preview_width = bbox[2] - bbox[0]
    preview_x = (width - preview_width) // 2
    preview_y = 800  # Middle section

    # Shadow
    draw.multiline_text((preview_x + shadow_offset, preview_y + shadow_offset), preview,
                       fill='black', font=subtitle_font, align='center')
    # Main text
    draw.multiline_text((preview_x, preview_y), preview, fill='#FFD700',
                       font=subtitle_font, align='center')

    # Difficulty badge (top right)
    badge_color = difficulty_colors.get(difficulty, "#FFD700")
    badge_text = f"{difficulty.upper()}"
    badge_bbox = draw.textbbox((0, 0), badge_text, font=badge_font)
    badge_width = badge_bbox[2] - badge_bbox[0] + 60
    badge_height = badge_bbox[3] - badge_bbox[1] + 40
    badge_x = width - badge_width - 40
    badge_y = 60

    # Badge background
    draw.rounded_rectangle(
        [(badge_x, badge_y), (badge_x + badge_width, badge_y + badge_height)],
        radius=20,
        fill=badge_color
    )
    # Badge text
    draw.text((badge_x + 30, badge_y + 15), badge_text, fill='black', font=badge_font)

    # Category badge (top left)
    category_bbox = draw.textbbox((0, 0), category, font=badge_font)
    cat_width = category_bbox[2] - category_bbox[0] + 60
    cat_height = category_bbox[3] - category_bbox[1] + 40

    # Category background
    draw.rounded_rectangle(
        [(40, 60), (40 + cat_width, 60 + cat_height)],
        radius=20,
        fill='#00D4FF'
    )
    # Category text
    draw.text((70, 75), category, fill='black', font=badge_font)

    # Add large thinking emoji at bottom
    emoji_text = "🤔"
    emoji_bbox = draw.textbbox((0, 0), emoji_text, font=emoji_font)
    emoji_width = emoji_bbox[2] - emoji_bbox[0]
    emoji_x = (width - emoji_width) // 2
    draw.text((emoji_x, height - 350), emoji_text, font=emoji_font)

    # Add "?" symbol for emphasis
    try:
        question_font = ImageFont.truetype("C:/Windows/Fonts/impact.ttf", 200)
    except:
        question_font = title_font
    draw.text((width - 250, height - 500), "?", fill='#FFD700', font=question_font, stroke_width=6, stroke_fill='black')

    # Save thumbnail
    img.save(output_path, quality=95)
    return output_path


def generate_metadata(
    puzzle_text: str,
    answer_text: str,
    difficulty: str,
    category: str,
    video_index: int,
    hook_text: str = None
) -> Dict[str, str]:
    """
    Generate optimized YouTube metadata (title, description, tags).

    Returns:
        Dict with 'title', 'description', 'tags'
    """
    # Title variations for engagement
    title_templates = [
        f"{hook_text or 'Can You Solve This?'} 🧠 #{video_index}",
        f"{difficulty.capitalize()} Riddle: {puzzle_text[:40]}... 🤔",
        f"Brain Teaser #{video_index}: {category} Puzzle 🧩",
    ]

    title = title_templates[0]  # Use first template

    # Truncate title to YouTube's 100 character limit
    if len(title) > 95:
        title = title[:92] + "..."

    # Description with SEO keywords
    description = f"""🧠 Can you solve this {difficulty} {category.lower()} puzzle?

🧩 PUZZLE: {puzzle_text}

💡 Think you know the answer? Drop it in the comments!

⏱️ You have 5 seconds to solve it!

✅ ANSWER: Watch till the end!

━━━━━━━━━━━━━━━━━━
🔔 Subscribe for daily brain teasers!
👍 Like if you got it right!
💬 Comment your answer below!
━━━━━━━━━━━━━━━━━━

📊 Difficulty: {difficulty.capitalize()}
🏷️ Category: {category}

#BrainTeaser #Riddle #Puzzle #Shorts #Quiz #Challenge #{category.replace(' ', '')} #Trivia #MindBender #BrainGame #ThinkingSkills #LogicPuzzle #SmartChallenge
"""

    # Tags for discoverability
    tags = [
        "brain teaser",
        "riddle",
        "puzzle",
        "quiz",
        "challenge",
        "shorts",
        category.lower(),
        f"{difficulty} puzzle",
        "trivia",
        "mind game",
        "logic puzzle",
        "iq test",
        "think",
        "guess the answer",
        "can you solve"
    ]

    return {
        "title": title,
        "description": description,
        "tags": tags
    }


def create_upload_batch(json_filepath: str = "puzzles.json", output_dir: str = "output_videos"):
    """
    Generate thumbnails and metadata for all videos.
    Creates a metadata.json file for batch uploading.
    """
    if not os.path.exists(json_filepath):
        print(f"❌ {json_filepath} not found!")
        return

    with open(json_filepath, 'r', encoding='utf-8') as f:
        puzzles = json.load(f)

    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(f"{output_dir}/thumbnails", exist_ok=True)

    metadata_list = []

    print(f"\n🎨 Generating thumbnails and metadata for {len(puzzles)} videos...\n")

    for i, puzzle in enumerate(puzzles, 1):
        puzzle_text = puzzle.get("puzzle")
        answer = puzzle.get("answer")
        difficulty = puzzle.get("difficulty", "medium")
        category = puzzle.get("category", "RIDDLE")
        hook = puzzle.get("hook")

        # Generate thumbnail
        thumbnail_path = f"{output_dir}/thumbnails/thumbnail_{i:03d}.jpg"
        generate_thumbnail(puzzle_text, difficulty, category, thumbnail_path, hook)
        print(f"✅ Thumbnail {i}: {thumbnail_path}")

        # Generate metadata
        metadata = generate_metadata(puzzle_text, answer, difficulty, category, i, hook)
        metadata['video_file'] = f"video_{i:03d}.mp4"
        metadata['thumbnail_file'] = thumbnail_path
        metadata_list.append(metadata)
        print(f"✅ Metadata {i}: {metadata['title']}\n")

    # Save metadata to JSON
    metadata_file = f"{output_dir}/youtube_metadata.json"
    with open(metadata_file, 'w', encoding='utf-8') as f:
        json.dump(metadata_list, f, indent=2, ensure_ascii=False)

    print(f"\n📄 Metadata saved to: {metadata_file}")
    print(f"🎨 Thumbnails saved to: {output_dir}/thumbnails/")
    print(f"\n✅ Ready for YouTube upload!\n")

    return metadata_file


# YouTube upload checklist
YOUTUBE_UPLOAD_CHECKLIST = """
╔══════════════════════════════════════════════════════════════╗
║           📺 YOUTUBE SHORTS UPLOAD CHECKLIST                 ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║ ✅ VIDEO REQUIREMENTS:                                       ║
║   • Format: MP4 ✓                                           ║
║   • Resolution: 1080x1920 (9:16) ✓                          ║
║   • Duration: 15-60 seconds ✓                               ║
║   • Frame Rate: 30 fps ✓                                    ║
║   • Codec: H.264 ✓                                          ║
║   • Audio: AAC ✓                                            ║
║                                                              ║
║ 📝 METADATA:                                                 ║
║   • Title: Under 100 characters                             ║
║   • Description: Include keywords & hashtags                ║
║   • Tags: Relevant search terms                             ║
║   • Thumbnail: Custom (1280x720)                            ║
║                                                              ║
║ 🎵 COPYRIGHT:                                                ║
║   ⚠️  Check background music license                         ║
║   ⚠️  Ensure images are royalty-free                         ║
║                                                              ║
║ 🚀 OPTIMIZATION:                                             ║
║   • Add #Shorts in title or description                     ║
║   • Upload during peak hours                                ║
║   • Add end screen & cards                                  ║
║   • Pin top comment asking for engagement                   ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
"""


if __name__ == "__main__":
    print(YOUTUBE_UPLOAD_CHECKLIST)
    print("\n🎬 Generating YouTube assets...\n")
    create_upload_batch()
