# 🎙️ Voice Narration Setup Guide

## Quick Installation

```bash
# Install narration dependencies
pip install edge-tts gTTS
```

That's it! Voice narration is now enabled by default.

## Testing Voice Narration

Generate a preview video to test:

```bash
python generate_puzzle_videos.py --preview
```

This creates `preview_video.mp4` with voice narration.

## Usage

### Enable Narration (Default)
```bash
python generate_puzzle_videos.py
```

### Disable Narration
```bash
python generate_puzzle_videos.py --no-narration
```

### Test Single Video with Narration
```bash
python narration.py
```

## Voice Customization

Edit `narration.py` to customize:

### 1. Change Voice
```python
NARRATION_CONFIG = {
    "voice": "en-US-AriaNeural",  # Change to your preference
}
```

**Available Voices:**
- `en-US-AriaNeural` - Female, clear, default
- `en-US-GuyNeural` - Male, professional
- `en-GB-SoniaNeural` - British female
- `en-AU-NatashaNeural` - Australian female
- `en-IN-NeerjaNeural` - Indian female
- `en-US-JennyNeural` - Female, friendly
- `en-US-ChristopherNeural` - Male, authoritative

Full voice gallery: https://speech.microsoft.com/portal/voicegallery

### 2. Adjust Speech Rate
```python
NARRATION_CONFIG = {
    "rate": "+20%",  # Faster (good for shorts)
    # or
    "rate": "+0%",   # Normal speed
    # or
    "rate": "-10%",  # Slower (better clarity)
}
```

### 3. Change Pitch
```python
NARRATION_CONFIG = {
    "pitch": "+5Hz",  # Higher (more energetic)
    # or
    "pitch": "+0Hz",  # Normal
}
```

### 4. Customize Narration Scripts

Edit the templates in `narration.py`:

```python
NARRATION_TEMPLATES = {
    "hook": [
        "Can you solve this puzzle?",
        "Think you're smart enough?",
        "YOUR CUSTOM HOOK HERE!",  # Add yours
    ],
    "puzzle_intro": [
        "Listen carefully.",
        "Here's the question.",
        "YOUR CUSTOM INTRO HERE!",  # Add yours
    ],
}
```

## Engagement Tips

### Voice Selection Strategy
- **Female voices** (like Aria): Generally more engaging for puzzle content
- **Male voices** (like Guy): More authoritative, good for educational content
- **Varied voices**: Use different voices for different puzzle series

### Speech Rate Optimization
- **+15% to +25%**: Best for YouTube Shorts (keeps attention)
- **+0% to +10%**: Better for longer videos or complex puzzles
- **Avoid -speed**: Too slow can lose viewer attention

### Script Optimization
The narration script follows this timing:

1. **Hook (0-2s)**: Short, punchy question
2. **Puzzle (2-6s)**: Clear statement of the puzzle
3. **Countdown (6-11s)**: Encourage thinking
4. **Answer (11-14s)**: Dramatic reveal
5. **CTA (14-16s)**: Subscribe reminder

## Advanced: Multiple Voice Styles

Create variations for A/B testing:

```python
# In narration.py, create different narrator instances
narrator_female = VoiceNarrator()
narrator_female.voice = "en-US-AriaNeural"

narrator_male = VoiceNarrator()
narrator_male.voice = "en-US-GuyNeural"

# Use different voices for different puzzle types
```

## Troubleshooting

### "edge-tts not installed"
```bash
pip install edge-tts
```

### "Narration generation failed"
- Check internet connection (edge-tts needs internet)
- Try fallback gTTS: `pip install gTTS`
- Disable narration: `--no-narration` flag

### Voice sounds robotic
- Switch to `edge-tts` (better quality than gTTS)
- Try different voices
- Adjust pitch: `"+2Hz"` adds energy

### Audio too loud/quiet
Edit `narration.py`:
```python
NARRATION_CONFIG = {
    "volume": 0.7,  # Lower (0.0-1.0)
}
```

### Narration out of sync
The timing is automatic. If issues persist:
1. Check video durations in `config.py`
2. Ensure TTS clips are loading properly
3. Test with `--preview` flag

## Performance Notes

- **First video**: Slower (generating narration files)
- **Subsequent videos**: Fast (cached narration reused)
- **Cache location**: `assets/audio/narration/`
- **Clear cache**: Delete folder to regenerate all voices

## Best Practices

1. **Listen before batch**: Always test with `--preview`
2. **Match voice to content**: Serious puzzles → calm voice, fun puzzles → energetic voice
3. **Keep hooks short**: First 0.5s is critical
4. **Vary scripts**: Edit templates to avoid repetition
5. **Volume balance**: Voice should be 2x louder than background music (auto-configured)

## Why Voice Narration Boosts Engagement

✅ **Accessibility**: Viewers can listen without watching
✅ **Retention**: Voice keeps attention during countdown
✅ **Algorithm**: YouTube favors videos with clear audio
✅ **Professional**: Sounds more polished than silent videos
✅ **Emotional**: Voice adds urgency and excitement

---

Need help? Check examples:
```bash
python narration.py  # Test narration system
python generate_puzzle_videos.py --preview  # Test full video
```
