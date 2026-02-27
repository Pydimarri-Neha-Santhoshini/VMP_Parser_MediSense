"""
modules/utils.py — Helper Utility Functions
Shared utility functions used across all modules.
"""

import os
import re
import uuid
from pathlib import Path


def clean_text(text: str) -> str:
    """
    Clean raw text by removing excessive whitespace, null chars, 
    and normalizing line breaks.
    """
    if not text:
        return ""
    # Remove null bytes
    text = text.replace("\x00", "")
    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Collapse 3+ blank lines to 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Strip leading/trailing whitespace per line
    lines = [line.rstrip() for line in text.split("\n")]
    return "\n".join(lines).strip()


def ensure_folder_exists(folder_path: str | Path) -> Path:
    """
    Create a folder (and parent dirs) if it doesn't exist.
    Returns the Path object.
    """
    path = Path(folder_path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def generate_unique_filename(prefix: str = "file", extension: str = "txt") -> str:
    """
    Generate a unique filename using UUID.
    Example: audio_3f8a1b2c.mp3
    """
    uid = uuid.uuid4().hex[:8]
    ext = extension.lstrip(".")
    return f"{prefix}_{uid}.{ext}"


def is_image_file(filename: str) -> bool:
    """Check if a filename has a supported image extension."""
    supported = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff"}
    return Path(filename).suffix.lower() in supported


def truncate_text(text: str, max_chars: int = 2000) -> str:
    """Truncate text to max_chars, ending at the last sentence boundary."""
    if len(text) <= max_chars:
        return text
    truncated = text[:max_chars]
    # Try to end at a sentence boundary
    last_period = truncated.rfind(".")
    if last_period > max_chars * 0.7:
        return truncated[:last_period + 1]
    return truncated + "..."
