"""
modules/translator.py — Text Translation
Translates text to English, Telugu, or Hindi using googletrans.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Language code map
LANG_CODES = {
    "English": "en",
    "Telugu":  "te",
    "Hindi":   "hi",
}


def translate_text(text: str, target_language: str = "English") -> str:
    """
    Translate text to the target language using Google Translate.

    Args:
        text:            The source text to translate.
        target_language: One of 'English', 'Telugu', 'Hindi'.

    Returns:
        Translated text string. Falls back to original text on error.
    """
    if not text or not text.strip():
        return text

    lang_code = LANG_CODES.get(target_language, "en")

    # If target is English and source appears to be English, skip translation
    if lang_code == "en":
        return text

    try:
        from googletrans import Translator
        translator = Translator()
        result = translator.translate(text, dest=lang_code)
        return result.text
    except Exception as e:
        # Return original if translation fails (network issues, etc.)
        return f"[Translation to {target_language} failed: {str(e)}]\n\n{text}"
