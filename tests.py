import google.generativeai as genai

API_KEY = "AIzaSyCoy9iJg6JrzS2MZBpUWtUYignLtsqUk3A"
genai.configure(api_key=API_KEY)

print("Available Gemini models:")
for model in genai.list_models():
    if 'generateContent' in model.supported_generation_methods:
        print(f"  - {model.name}")