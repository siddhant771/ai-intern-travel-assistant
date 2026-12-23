
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from .env")

if not model:
    raise ValueError("GEMINI_MODEL is missing from .env")

client = genai.Client(api_key=api_key)

print("Sending request to Gemini...")

response = client.models.generate_content(
    model=model,
    contents="You are a travel assistant. Say hello in one sentence."
)

print("AI Response:")
print(response.text)
