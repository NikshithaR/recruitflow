import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("No API Key")
    sys.exit()
genai.configure(api_key=api_key)

print("Available models:")
for model in genai.list_models():
    if "generateContent" in model.supported_generation_methods:
        print(model.name)
