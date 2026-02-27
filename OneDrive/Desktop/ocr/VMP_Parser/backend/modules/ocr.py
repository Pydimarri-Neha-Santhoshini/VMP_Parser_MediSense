"""
modules/ocr.py — Gemini Vision OCR
Extracts raw prescription text directly from the uploaded image using Gemini Vision API.
No Tesseract. No OpenCV.
"""

from PIL import Image
import google.generativeai as genai
import sys
import os

# Add backend dir to path so config is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import GEMINI_API_KEY, VISION_MODEL

# ── Gemini OCR Prompt ──
OCR_PROMPT = """You are an expert medical prescription reader.

Carefully read the prescription image.
Extract ALL visible text exactly as written.

Rules:
- Preserve medicine names exactly as written
- Preserve dosage values (e.g., 500mg, 5ml, 250mcg)
- Preserve frequency patterns (1-0-1, BD, OD, TDS, QID)
- Preserve duration (x5d, 7 days, 1 week, 10 days)
- Preserve doctor name, patient name, date if visible
- Do NOT summarize
- Do NOT explain
- Do NOT add any extra commentary
- Return ONLY the extracted text, nothing else
"""


def extract_text(image_path: str) -> str:
    """
    Extract all text from a prescription image using Gemini Vision.

    Args:
        image_path: Absolute or relative path to the prescription image.

    Returns:
        Raw extracted text as a plain string.

    Raises:
        RuntimeError: If API key is missing or Gemini call fails.
    """
    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_google_gemini_api_key_here":
        raise RuntimeError(
            "Gemini API key not set. Please add GEMINI_API_KEY to your .env file.\n"
            "Get a free key at: https://aistudio.google.com/app/apikey"
        )

    # ── Load image ──
    img = Image.open(image_path).convert("RGB")

    # ── Configure Gemini ──
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(VISION_MODEL)

    # ── Send to Gemini Vision ──
    response = model.generate_content([OCR_PROMPT, img])

    return response.text.strip()
