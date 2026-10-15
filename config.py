import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
AUDIO_CACHE_DIR = BASE_DIR / "audio_cache"
SCREENSHOTS_DIR = BASE_DIR / "screenshots"

# Create directories if not exist
AUDIO_CACHE_DIR.mkdir(exist_ok=True)
SCREENSHOTS_DIR.mkdir(exist_ok=True)

# Server Configuration
HOST = "127.0.0.1"
PORT = 8000

# Assistant Persona
ASSISTANT_NAME = "J.A.R.V.I.S."
USER_NAME = "Sir"
SYSTEM_VERSION = "Mark VII - Protocol 11"

# Voice Configuration (Edge-TTS)
# en-GB-RyanNeural or en-GB-ThomasNeural provide the authentic British Paul Bettany style
TTS_VOICE = os.getenv("JARVIS_VOICE", "en-GB-RyanNeural")
TTS_RATE = "+0%"
TTS_PITCH = "-2Hz"

# AI Brain API Keys (Optional)
# If provided, JARVIS connects to Google Gemini API for unlimited dynamic intelligence
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
