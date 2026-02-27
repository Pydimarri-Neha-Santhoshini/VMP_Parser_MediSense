import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')
genai.configure(api_key=api_key)

print("--- Testing all models ---")
working_model = None
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            name = m.name
            print(f"Prop: {name}")
            try:
                model = genai.GenerativeModel(name)
                # Use a very small prompt
                response = model.generate_content("hi")
                print(f"  OK: {name}")
                working_model = name
                break
            except Exception as e:
                # Keep error message short
                msg = str(e).split('\n')[0][:50]
                print(f"  NO: {name} ({msg})")
except Exception as e:
    print(f"CRITICAL ERR: {e}")

if working_model:
    print(f"FINAL_WORKING_MODEL:{working_model}")
else:
    print("NO_WORKING_MODEL_FOUND")
