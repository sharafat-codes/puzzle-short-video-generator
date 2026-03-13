# Voice Narration Setup Script
# Run this after installing dependencies

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "  🎙️  Voice Narration Setup Wizard  🎙️  " -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is available
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found! Please install Python 3.8+" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Installing voice narration dependencies..." -ForegroundColor Yellow
Write-Host ""

# Install edge-tts (recommended)
Write-Host "📦 Installing edge-tts (High quality Microsoft voices)..." -ForegroundColor Cyan
pip install edge-tts --quiet

# Install gTTS (fallback)
Write-Host "📦 Installing gTTS (Google Text-to-Speech fallback)..." -ForegroundColor Cyan
pip install gTTS --quiet

Write-Host ""
Write-Host "✅ Dependencies installed!" -ForegroundColor Green
Write-Host ""

# Test narration
Write-Host "🧪 Testing voice narration system..." -ForegroundColor Yellow
Write-Host ""

python narration.py

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "  ✅ Voice Narration Setup Complete!  ✅  " -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "1. Generate preview: " -NoNewline
Write-Host "python generate_puzzle_videos.py --preview" -ForegroundColor Green
Write-Host "2. Generate all videos: " -NoNewline
Write-Host "python generate_puzzle_videos.py" -ForegroundColor Green
Write-Host "3. Disable narration: " -NoNewline
Write-Host "python generate_puzzle_videos.py --no-narration" -ForegroundColor Green
Write-Host ""
Write-Host "📖 For voice customization, see: VOICE_NARRATION_GUIDE.md" -ForegroundColor Cyan
Write-Host ""
