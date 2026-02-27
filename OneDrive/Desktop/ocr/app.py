import os
import uuid
import base64
from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
AUDIO_FOLDER = os.path.join(os.path.dirname(__file__), "audio")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(AUDIO_FOLDER, exist_ok=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# ─────────────────────────────────────────────
# Health Check
# ─────────────────────────────────────────────
@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "message": "VMP Parser API running"})


# ─────────────────────────────────────────────
# Serve Frontend Pages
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
# OCR Endpoint
# ─────────────────────────────────────────────
@app.route("/api/ocr", methods=["POST"])
def ocr():
    try:
        import pytesseract
        from PIL import Image

        if "image" not in request.files:
            return jsonify({"error": "No image file provided"}), 400

        file = request.files["image"]
        if file.filename == "":
            return jsonify({"error": "Empty filename"}), 400

        filename = f"{uuid.uuid4().hex}_{file.filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        img = Image.open(filepath)
        img = img.convert("RGB")

        # ── Detect Tesseract binary (Windows) ──
        tesseract_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            r"C:\Users\prave\AppData\Local\Programs\Tesseract-OCR\tesseract.exe",
            r"C:\Users\prave\AppData\Local\Tesseract-OCR\tesseract.exe",
        ]
        found = False
        for path in tesseract_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                found = True
                break

        # Also check if tesseract is on PATH
        if not found:
            import shutil
            if shutil.which("tesseract"):
                found = True  # Use the one on PATH

        if not found:
            try:
                os.remove(filepath)
            except Exception:
                pass
            return jsonify({
                "error": "Tesseract-OCR binary not found on your system. "
                         "Please download and install it from: "
                         "https://github.com/UB-Mannheim/tesseract/wiki "
                         "Then restart the server."
            }), 500

        text = pytesseract.image_to_string(img, config="--psm 6")
        text = text.strip()

        if not text:
            text = "No text could be extracted. Please upload a clearer image."

        try:
            os.remove(filepath)
        except Exception:
            pass

        return jsonify({"success": True, "text": text})

    except Exception as e:
        # Show the REAL error — not a generic message
        import traceback
        return jsonify({"error": str(e), "detail": traceback.format_exc()}), 500


# ─────────────────────────────────────────────
# LLM Explain Endpoint (Google Gemini)
# ─────────────────────────────────────────────
@app.route("/api/explain", methods=["POST"])
def explain():
    try:
        data = request.get_json()
        text = data.get("text", "").strip()
        language = data.get("language", "English")

        if not text:
            return jsonify({"error": "No text provided"}), 400

        if not GEMINI_API_KEY or GEMINI_API_KEY == "your_google_gemini_api_key_here":
            # Fallback mock response for demo without API key
            mock = {
                "English": f"[Demo Mode - Add Gemini API key in .env]\n\nPrescription Analysis:\n{text}\n\nThis prescription appears to contain medication instructions. Please consult your doctor for proper explanation.",
                "Telugu": f"[డెమో మోడ్ - .env లో Gemini API కీ జోడించండి]\n\nప్రిస్క్రిప్షన్ పరిశీలన:\n{text}\n\nఈ ప్రిస్క్రిప్షన్ మందుల నిర్దేశాలను కలిగి ఉంది. సరైన వివరణ కోసం మీ వైద్యుడిని సంప్రదించండి.",
                "Hindi": f"[डेमो मोड - .env में Gemini API key जोड़ें]\n\nप्रिस्क्रिप्शन विश्लेषण:\n{text}\n\nइस प्रिस्क्रिप्शन में दवा संबंधी निर्देश हैं। उचित स्पष्टीकरण के लिए अपने डॉक्टर से परामर्श करें।",
            }
            return jsonify({"success": True, "explanation": mock.get(language, mock["English"]), "demo": True})

        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel("gemini-1.5-flash")

        lang_instruction = {
            "English": "Respond in English.",
            "Telugu": "Respond in Telugu (తెలుగు) language.",
            "Hindi": "Respond in Hindi (हिंदी) language.",
        }.get(language, "Respond in English.")

        prompt = f"""You are a helpful medical assistant for rural patients. 
A prescription has been scanned and the text extracted is:

---
{text}
---

Please:
1. List each medicine with its simple name
2. Explain what each medicine is for in simple words
3. Explain the dosage instructions clearly (e.g., "Take 1 tablet in the morning after food")
4. Add any important warnings or side effects in simple language
5. {lang_instruction}

Keep the language very simple and easy to understand for a non-medical person."""

        response = model.generate_content(prompt)
        explanation = response.text

        return jsonify({"success": True, "explanation": explanation, "demo": False})

    except ImportError:
        return jsonify({"error": "google-generativeai not installed. Run: pip install google-generativeai"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ─────────────────────────────────────────────
# Text-to-Speech Endpoint (gTTS)
# ─────────────────────────────────────────────
@app.route("/api/tts", methods=["POST"])
def tts():
    try:
        from gtts import gTTS

        data = request.get_json()
        text = data.get("text", "").strip()
        language = data.get("language", "English")

        if not text:
            return jsonify({"error": "No text provided"}), 400

        lang_map = {
            "English": "en",
            "Telugu": "te",
            "Hindi": "hi",
        }
        lang_code = lang_map.get(language, "en")

        # Truncate text for TTS (gTTS has limits)
        tts_text = text[:2000]

        audio_filename = f"{uuid.uuid4().hex}.mp3"
        audio_path = os.path.join(AUDIO_FOLDER, audio_filename)

        tts_obj = gTTS(text=tts_text, lang=lang_code, slow=False)
        tts_obj.save(audio_path)

        return send_file(
            audio_path,
            mimetype="audio/mpeg",
            as_attachment=False,
            download_name="prescription_audio.mp3"
        )

    except ImportError:
        return jsonify({"error": "gTTS not installed. Run: pip install gTTS"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("=" * 50)
    print("  VMP Parser - Vernacular Medical Prescription Parser")
    print("  Server: http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, port=5000)
