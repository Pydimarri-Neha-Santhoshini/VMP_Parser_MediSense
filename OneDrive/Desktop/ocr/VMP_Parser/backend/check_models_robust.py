import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load .env
load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')

if not api_key:
    print("ERROR: GEMINI_API_KEY not found in .env")
    exit(1)

genai.configure(api_key=api_key)

print("--- ALL AVAILABLE MODELS ---")
try:
    models = genai.list_models()
    for m in models:
        methods = ", ".join(m.supported_generation_methods)
        print(f"Name: {m.name}")
        print(f"  Methods: {methods}")
        print(f"  Display Name: {m.display_name}")
        print("-" * 20)
except Exception as e:
    print(f"FAILED TO LIST MODELS: {e}")
