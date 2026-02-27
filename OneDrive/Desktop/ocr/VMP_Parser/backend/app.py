"""
app.py — Main Flask Server for VMP Parser
Serves the frontend and provides API endpoints for OCR, Parsing, Simplification, Translation, and TTS.
Uses modular backend components from modules/ folder.
"""

import os
import uuid
import base64
from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
from dotenv import load_dotenv

# ── Import Modular Components ──
from config import GEMINI_API_KEY, OUTPUT_DIR
from modules.ocr import extract_text
from modules.parser import parse_prescription
from modules.llm import simplify_prescription
from modules.translator import translate_text
from modules.tts import generate_audio
from modules.utils import clean_text, ensure_folder_exists

load_dotenv()

app = Flask(__name__)
CORS(app)

# ── Ensure folders exist ──
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
ensure_folder_exists(UPLOAD_FOLDER)
ensure_folder_exists(OUTPUT_DIR)

# ─────────────────────────────────────────────
# Health Check
# ─────────────────────────────────────────────
@app.route("/api/health")
def health():
    return jsonify({
        "status": "ok", 
        "message": "VMP Parser API running",
        "vision_enabled": bool(GEMINI_API_KEY)
    })


# ─────────────────────────────────────────────
# Serve Frontend Assets
# ─────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@app.route("/app")
def application():
    return send_from_directory(".", "app.html")

@app.route("/index.css")
def serve_css():
    return send_from_directory(".", "index.css")

@app.route("/app.js")
def serve_js():
    return send_from_directory(".", "app.js")


# ─────────────────────────────────────────────
# OCR & Parsing Endpoint
# ─────────────────────────────────────────────
@app.route("/api/ocr", methods=["POST"])
def ocr_endpoint():
    """
    Handles image upload, runs Gemini Vision OCR, and structured Parsing.
    """
    try:
        if "image" not in request.files:
            return jsonify({"error": "No image file provided"}), 400

        file = request.files["image"]
        if file.filename == "":
            return jsonify({"error": "Empty filename"}), 400

        # Save uploaded file
        filename = f"{uuid.uuid4().hex}_{file.filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        # 1. Extract Text using Gemini Vision (Modular)
        raw_text = extract_text(filepath)
        raw_text = clean_text(raw_text)

        # 2. Parse into structured data (Modular)
        structured_data = parse_prescription(raw_text)

        # Clean up upload
        try:
            os.remove(filepath)
        except Exception:
            pass

        return jsonify({
            "success": True, 
            "text": raw_text,
            "structured": structured_data
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ─────────────────────────────────────────────
# LLM Explain Endpoint
# ─────────────────────────────────────────────
@app.route("/api/explain", methods=["POST"])
def explain_endpoint():
    """
    Takes OCR text and language, returns simple explanation.
    """
    try:
        data = request.get_json()
        text = data.get("text", "").strip()
        language = data.get("language", "English")

        if not text:
            return jsonify({"error": "No text provided"}), 400

        # Simplify using Gemini LLM (Modular)
        explanation = simplify_prescription(text, language)

        return jsonify({
            "success": True, 
            "explanation": explanation
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ─────────────────────────────────────────────
# Translation Endpoint (Direct)
# ─────────────────────────────────────────────
@app.route("/api/translate", methods=["POST"])
def translate_endpoint():
    """
    Translates any text to target language.
    """
    try:
        data = request.get_json()
        text = data.get("text", "").strip()
        language = data.get("language", "English")

        if not text:
            return jsonify({"error": "No text provided"}), 400

        translated = translate_text(text, language)
        return jsonify({"success": True, "translated": translated})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ─────────────────────────────────────────────
# Text-to-Speech Endpoint
# ─────────────────────────────────────────────
@app.route("/api/tts", methods=["POST"])
def tts_endpoint():
    """
    Generates audio for text and returns the file.
    """
    try:
        data = request.get_json()
        text = data.get("text", "").strip()
        language = data.get("language", "English")

        if not text:
            return jsonify({"error": "No text provided"}), 400

        # Generate Audio (Modular)
        audio_path = generate_audio(text, language)

        return send_file(
            audio_path,
            mimetype="audio/mpeg",
            as_attachment=False,
            download_name="prescription_audio.mp3"
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("=" * 60)
    print("  VMP Parser — Modular Backend Running")
    print("  Frontend: http://localhost:5000")
    print("=" * 60)
    app.run(debug=True, port=5000)
