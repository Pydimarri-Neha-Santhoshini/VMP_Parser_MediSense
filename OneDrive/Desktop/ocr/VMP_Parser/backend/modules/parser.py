"""
modules/parser.py — Prescription Parser
Loads abbreviation_map.json and uses regex + Gemini to parse raw OCR text
into a structured dictionary of medicine entries.
"""

import re
import json
import sys
import os
from typing import List, Dict, Any

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from config import ABBREV_FILE, GEMINI_API_KEY, LLM_MODEL
from modules.utils import clean_text

# ── Load abbreviation maps ──
def _load_abbrev_map() -> Dict[str, Any]:
    try:
        with open(ABBREV_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"medicine_abbreviations": {}, "frequency_patterns": {}, "dosage_forms": {}}

ABBREV_MAP = _load_abbrev_map()
MED_ABBREVS  = ABBREV_MAP.get("medicine_abbreviations", {})
FREQ_PATTERNS = ABBREV_MAP.get("frequency_patterns", {})
DOSAGE_FORMS  = ABBREV_MAP.get("dosage_forms", {})

# ── Regex patterns ──
DOSAGE_RE   = re.compile(r"\b(\d+\.?\d*)\s*(mg|mcg|ml|g|iu|units?|%)\b", re.IGNORECASE)
DURATION_RE = re.compile(r"\b(x?\s*\d+\s*d(?:ays?)?|(?:\d+\s*(?:day|week|month)s?))\b", re.IGNORECASE)
FREQ_RE     = re.compile(r"\b(\d-\d-\d|\d-\d|\bOD\b|\bBD\b|\bTDS\b|\bQID\b|\bHS\b|\bSOS\b|\bPRN\b|\bSTAT\b)", re.IGNORECASE)


def expand_abbreviation(word: str) -> str:
    """Expand a medicine abbreviation to its full name if found in the map."""
    return MED_ABBREVS.get(word, MED_ABBREVS.get(word.capitalize(), word))


def expand_frequency(freq: str) -> str:
    """Expand a frequency code to a human-readable instruction."""
    return FREQ_PATTERNS.get(freq.upper(), freq)


def parse_with_regex(text: str) -> List[Dict[str, str]]:
    """
    Parse prescription text using regex patterns.
    Returns a list of medicine entry dicts (best-effort).
    """
    entries = []
    lines = [l.strip() for l in text.split("\n") if l.strip()]

    for line in lines:
        # Try to detect a medicine line heuristically
        dosage_match = DOSAGE_RE.search(line)
        freq_match   = FREQ_RE.search(line)
        dur_match    = DURATION_RE.search(line)

        if dosage_match or freq_match:
            # Extract first word-group as medicine name candidate
            words   = line.split()
            med_raw = words[0] if words else ""
            med_name = expand_abbreviation(med_raw)

            dosage   = dosage_match.group(0) if dosage_match else "—"
            freq_raw = freq_match.group(0)   if freq_match   else "—"
            frequency = expand_frequency(freq_raw) if freq_match else "—"
            duration  = dur_match.group(0) if dur_match else "—"

            # Infer type from dosage unit
            unit = dosage_match.group(2).lower() if dosage_match else ""
            med_type = (
                "Liquid / Syrup" if unit == "ml" else
                "Injection"      if unit in ("iu", "units") else
                "Tablet / Capsule"
            )

            entries.append({
                "medicine": med_name,
                "type":     med_type,
                "dosage":   dosage,
                "frequency": frequency,
                "duration":  duration,
                "raw_line":  line,
            })

    return entries


def parse_with_gemini(text: str) -> List[Dict[str, str]]:
    """
    Use Gemini LLM to parse prescription text into structured JSON.
    Fallback to regex if Gemini is unavailable.
    """
    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_google_gemini_api_key_here":
        return parse_with_regex(text)

    import google.generativeai as genai
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(LLM_MODEL)

    prompt = f"""You are a medical data extraction expert.

Given this raw prescription text:
---
{text}
---

Extract each medicine and return a JSON array (no markdown, pure JSON) like:
[
  {{
    "medicine": "Full medicine name",
    "type": "Tablet / Capsule / Syrup / Injection / etc.",
    "dosage": "e.g., 500mg",
    "frequency": "e.g., Twice daily",
    "duration": "e.g., 5 days"
  }}
]

If a field is unknown, use "Not specified".
Return ONLY the JSON array. No explanation."""

    try:
        response = model.generate_content(prompt)
        raw = response.text.strip()
        # Strip markdown code fences if present
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
        return json.loads(raw)
    except Exception:
        return parse_with_regex(text)


def parse_prescription(text: str) -> List[Dict[str, str]]:
    """
    Main entry point: parse prescription text into structured medicine list.
    Tries Gemini first, falls back to regex.
    """
    text = clean_text(text)
    if not text:
        return []
    return parse_with_gemini(text)
