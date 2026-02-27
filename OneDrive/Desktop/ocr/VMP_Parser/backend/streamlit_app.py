"""
streamlit_app.py — Streamlit Frontend for VMP Parser
Alternative UI for users who prefer the Streamlit interface.
Uses the same modular backend components.
"""

import streamlit as st
import os
import sys
from PIL import Image

# Add backend dir to path for module imports
sys.path.insert(0, os.path.dirname(__file__))

from modules.ocr import extract_text
from modules.parser import parse_prescription
from modules.llm import simplify_prescription
from modules.translator import translate_text
from modules.tts import generate_audio
from config import GEMINI_API_KEY

# ── Page Config ──
st.set_page_config(
    page_title="VMP Parser — AI Prescription Helper",
    page_icon="💊",
    layout="wide"
)

# ── Custom CSS ──
st.markdown("""
    <style>
    .main { background-color: #0D1B2A; color: #E0E1DD; }
    .stButton>button { background-color: #00C896; color: white; border-radius: 8px; border: none; }
    .stFileUpload { background-color: #1B263B; border-radius: 12px; border: 1px dashed #00C896; }
    h1, h2, h3 { color: #FFD166 !ve; }
    </style>
""", unsafe_allow_html=True)

# ── UI ──
st.title("💊 VMP Parser")
st.subheader("Vernacular Medical Prescription Parser (Gemini Vision AI)")

if not GEMINI_API_KEY or GEMINI_API_KEY == "your_google_gemini_api_key_here":
    st.warning("⚠️ Gemini API Key not found. Please add it to .env in the root folder.")

uploaded_file = st.file_uploader("Upload Prescription Image", type=["jpg", "png", "jpeg", "webp"])

if uploaded_file is not None:
    col1, col2 = st.columns([1, 1])

    with col1:
        st.image(uploaded_file, caption="Uploaded Prescription", use_container_width=True)
        # Save temp file for OCR
        temp_path = f"temp_{uploaded_file.name}"
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

    with col2:
        if st.button("🔍 Step 2: Extract & Parse Content"):
            with st.spinner("Gemini Vision is reading prescription..."):
                try:
                    raw_text = extract_text(temp_path)
                    st.session_state['raw_text'] = raw_text
                    st.session_state['structured'] = parse_prescription(raw_text)
                    st.success("Extraction Complete!")
                except Exception as e:
                    st.error(f"Error: {e}")
                finally:
                    if os.path.exists(temp_path):
                        os.remove(temp_path)

        if 'raw_text' in st.session_state:
            st.markdown("### 🔍 Raw Text")
            st.code(st.session_state['raw_text'])

            st.markdown("### 📊 Structured Data")
            st.table(st.session_state['structured'])

            # ── Step 3: Explanation ──
            st.markdown("---")
            lang = st.selectbox("Select Language for Explanation", ["English", "Telugu", "Hindi"])

            if st.button("🤖 Step 3: Explain with AI"):
                with st.spinner("Simplifying medical terms..."):
                    try:
                        explanation = simplify_prescription(st.session_state['raw_text'], lang)
                        st.session_state['explanation'] = explanation
                    except Exception as e:
                        st.error(f"Error: {e}")

            if 'explanation' in st.session_state:
                st.markdown(f"### 💡 AI Explanation ({lang})")
                st.write(st.session_state['explanation'])

                # ── Step 4: Voice ──
                if st.button("🔊 Step 4: Hear Instructions"):
                    with st.spinner("Generating voice output..."):
                        try:
                            audio_path = generate_audio(st.session_state['explanation'], lang)
                            st.audio(audio_path)
                        except Exception as e:
                            st.error(f"Error: {e}")

st.divider()
st.caption("Disclaimer: This tool is for informational purposes. Always consult a doctor.")
