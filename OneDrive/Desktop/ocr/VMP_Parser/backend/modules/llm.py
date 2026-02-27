"""
modules/llm.py — Gemini LLM Simplification
Simplifies medical prescription text into plain language for non-medical users.
Supports English, Telugu, and Hindi output.
"""

import sys
import os
import google.generativeai as genai

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import GEMINI_API_KEY, LLM_MODEL

# ── Language instruction map ──
LANG_INSTRUCTIONS = {
    "English": "Respond entirely in simple English.",
    "Telugu":  "Respond entirely in Telugu (తెలుగు) language. Use simple everyday Telugu words.",
    "Hindi":   "Respond entirely in Hindi (हिंदी) language. Use simple everyday Hindi words.",
}


def simplify_prescription(text: str, language: str = "English") -> str:
    """
    Use Gemini LLM to explain a prescription in plain, simple language.

    Args:
        text:     Raw or OCR-extracted prescription text.
        language: Target language — 'English', 'Telugu', or 'Hindi'.

    Returns:
        Simplified plain-language explanation as a string.

    Raises:
        RuntimeError: If API key is not set.
    """
    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_google_gemini_api_key_here":
        raise RuntimeError(
            "Gemini API key not set. Add GEMINI_API_KEY to VMP_Parser/.env"
        )

    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(LLM_MODEL)

    lang_instr = LANG_INSTRUCTIONS.get(language, LANG_INSTRUCTIONS["English"])

    prompt = f"""You are a helpful medical assistant. 
Explain this prescription in exactly ONE simple, clear sentence in {language}.
Focus only on what the treatment is for and the most important instruction.

Prescription:
---
{text}
---

{lang_instr}"""

    response = model.generate_content(prompt)
    return response.text.strip()
