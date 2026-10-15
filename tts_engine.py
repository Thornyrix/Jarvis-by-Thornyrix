import os
import re
import hashlib
import asyncio
import edge_tts
from config import AUDIO_CACHE_DIR, TTS_VOICE, TTS_RATE, TTS_PITCH

def sanitize_text_for_speech(text: str) -> str:
    """Clean markdown, code blocks, and special formatting for smooth speech delivery."""
    # Remove code blocks
    text = re.sub(r'```[\s\S]*?```', 'code block omitted.', text)
    # Remove inline code
    text = re.sub(r'`([^`]+)`', r'\1', text)
    # Remove markdown links [title](url) -> title
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    # Remove standalone URLs
    text = re.sub(r'http[s]?://\S+', '', text)
    # Remove asterisks, hashtags, bullets
    text = re.sub(r'[*#_~>|]', '', text)
    # Condense whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text

async def generate_speech(text: str, voice: str = TTS_VOICE) -> str:
    """
    Synthesize text into speech using edge-tts.
    Returns relative URL path to the generated audio file.
    """
    clean_text = sanitize_text_for_speech(text)
    if not clean_text:
        clean_text = "I have processed your request, sir."

    # Cache by hash of voice and text
    content_hash = hashlib.md5(f"{voice}_{clean_text}".encode("utf-8")).hexdigest()
    file_name = f"{content_hash}.mp3"
    file_path = AUDIO_CACHE_DIR / file_name

    # Return cached if already exists and is non-empty
    if file_path.exists() and file_path.stat().st_size > 0:
        return f"/audio_cache/{file_name}"

    try:
        communicate = edge_tts.Communicate(
            text=clean_text,
            voice=voice,
            rate=TTS_RATE,
            pitch=TTS_PITCH
        )
        await communicate.save(str(file_path))
        return f"/audio_cache/{file_name}"
    except Exception as e:
        print(f"[TTS Error] {e}")
        # If edge-tts fails (e.g. offline), return empty to fall back to browser Web Speech API
        return ""
