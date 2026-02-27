"""
config.py — Configuration and Environment Setup
Loads API keys from .env and sets up folder paths.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# ── Load .env from VMP_Parser root ──
BASE_DIR = Path(__file__).resolve().parent.parent  # VMP_Parser/
load_dotenv(dotenv_path=BASE_DIR / ".env")

# ── API Keys ──
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

# ── Folder Paths ──
BACKEND_DIR  = Path(__file__).resolve().parent          # backend/
DATA_DIR     = BACKEND_DIR / "data"
OUTPUT_DIR   = BACKEND_DIR / "output"
ABBREV_FILE  = DATA_DIR / "abbreviation_map.json"

# ── Auto-create output folder if it doesn't exist ──
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ── Gemini Model Names ──
VISION_MODEL = "gemini-2.5-flash"   # For OCR + image understanding
LLM_MODEL    = "gemini-2.5-flash"   # For text simplification

# ── Validation ──
def is_api_key_set() -> bool:
    """Check whether a real Gemini API key is configured."""
    return bool(GEMINI_API_KEY) and GEMINI_API_KEY != "your_google_gemini_api_key_here"
