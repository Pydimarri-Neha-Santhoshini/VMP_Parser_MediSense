import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')
if not api_key:
    print("NO_KEY")
    exit()

genai.configure(api_key=api_key)

try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            # Print only the short name after 'models/' if present
            name = m.name.replace('models/', '')
            print(name)
except Exception as e:
    print(f"ERR: {str(e)[:50]}")
