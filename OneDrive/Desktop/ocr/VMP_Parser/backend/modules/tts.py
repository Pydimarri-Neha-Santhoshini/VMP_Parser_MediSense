"""
modules/tts.py — Text-to-Speech
Converts text to an MP3 audio file using gTTS and saves it to backend/output/.
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import OUTPUT_DIR
from modules.utils import generate_unique_filename, truncate_text

# Language code map (gTTS codes)
LANG_CODES = {
    "English": "en",
    "Telugu":  "te",
    "Hindi":   "hi",
}


def generate_audio(text: str, language: str = "English") -> str:
    """
    Convert text to speech and save as an MP3 file.

    Args:
        text:     The text to speak.
        language: Target language — 'English', 'Telugu', or 'Hindi'.

    Returns:
        Absolute path to the generated MP3 file.

    Raises:
        RuntimeError: If gTTS fails to generate audio.
    """
    from gtts import gTTS

    if not text or not text.strip():
        raise ValueError("Cannot generate audio for empty text.")

    lang_code = LANG_CODES.get(language, "en")

    # Truncate to avoid gTTS character limits
    tts_text = truncate_text(text, max_chars=2000)

    filename  = generate_unique_filename(prefix="prescription_audio", extension="mp3")
    audio_path = OUTPUT_DIR / filename

    tts_obj = gTTS(text=tts_text, lang=lang_code, slow=False)
    tts_obj.save(str(audio_path))

    return str(audio_path)
