# 🎙️ Voice Narration - Quick Start

## Installation (30 seconds)

```powershell
# Windows PowerShell
.\setup_narration.ps1
```

Or manually:
```bash
pip install edge-tts gTTS
```

## Test It Now

```bash
# Test narration system
python narration.py

# Generate preview video with voice
python generate_puzzle_videos.py --preview
```

## Usage

```bash
# Generate all videos with voice (DEFAULT)
python generate_puzzle_videos.py

# Generate without voice
python generate_puzzle_videos.py --no-narration
```

## Customize Voice

Edit `narration.py` line 33:
```python
"voice": "en-US-AriaNeural",  # Change voice here
```

**Popular voices:**
- `en-US-AriaNeural` - Female, clear (default)
- `en-US-GuyNeural` - Male, professional
- `en-GB-SoniaNeural` - British female
- `en-US-JennyNeural` - Female, friendly

[See full guide: VOICE_NARRATION_GUIDE.md](VOICE_NARRATION_GUIDE.md)

## Why Use Voice?

✅ **3x Better Retention** - Viewers stay longer
✅ **YouTube Algorithm** - Favors videos with clear audio
✅ **Professional Sound** - No silent videos
✅ **Engagement** - Voice adds emotion and urgency

## Performance

- **First run**: ~2-5 seconds per video (generating voice files)
- **Subsequent runs**: Instant (cached voices reused)
- **Cache**: `assets/audio/narration/`

---

**Problems?** See troubleshooting in [VOICE_NARRATION_GUIDE.md](VOICE_NARRATION_GUIDE.md)
