# VMP Parser — Vernacular Medical Prescription Parser

A premium web application for parsing medical prescriptions using AI. 

## 🚀 Features
- **Zero-Dependency OCR**: Uses Gemini Vision API (no Tesseract/OpenCV needed).
- **Structured Parsing**: Extracts medicine names, dosages, and frequencies into a clean format.
- **AI Simplification**: Explains complex medical terms for easy understanding.
- **Multilingual Support**: Supports English, Telugu, and Hindi.
- **Voice Output**: Generates audio (TTS) in the selected language.
- **Premium UI**: Lavish dark theme with emerald and gold accents.

## 📂 Project Structure
```
VMP_Parser/
├── backend/
│   ├── app.py             # Flask Server & API Routes
│   ├── config.py          # Environment & Path Configuration
│   ├── modules/           # Functional Logic
│   │   ├── ocr.py         # Gemini Vision Extraction
│   │   ├── parser.py      # Structured Data Parsing
│   │   ├── llm.py         # AI Explanation Logic
│   │   ├── translator.py  # Language Translation
│   │   ├── tts.py         # Text-to-Speech
│   │   └── utils.py       # Utility Helpers
│   ├── data/              # Static Datasets
│   │   └── abbreviation_map.json
│   ├── output/            # Generated Audio Files
│   ├── requirements.txt   # Python Dependencies
│   ├── index.html         # Landing Page
│   ├── app.html           # Main Application UI
│   ├── app.js             # Frontend Logic
│   └── index.css          # Design System
├── .env                  # GEMINI_API_KEY Config
└── README.md
```

## 🛠️ Installation & Setup

1. **Install Dependencies**:
   ```powershell
   cd VMP_Parser/backend
   pip install -r requirements.txt
   ```

2. **Configure API Key**:
   - Create a `.env` file in the `VMP_Parser/` root (or edit the existing one).
   - Add your Gemini API Key:
     ```env
     GEMINI_API_KEY=your_actual_key_here
     ```
   - Get a free key at: [Google AI Studio](https://aistudio.google.com/app/apikey)

3. **Run the Application**:
   ```powershell
   python app.py
   ```
   *Note: Although Streamlit was mentioned in requirements, the provided frontend logic uses a Flask-based SPA for maximum aesthetic control.*

4. **Access the App**:
   Open [http://localhost:5000](http://localhost:5000) in your browser.

5. **AI Tools Used**:
   ChatGPT
   Gemini AI
   Anti Gravity
6. **Tools**:
   VS code
   Github
   
## ⚠️ Disclaimer
This tool is for informational purposes only. Do not make medical decisions based on AI output. Always consult a qualified physician.
