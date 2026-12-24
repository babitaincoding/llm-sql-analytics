import os
from dotenv import load_dotenv 
from google import genai

load_dotenv()                                  # reads the .env file
api_key = os.getenv("GEMINI_API_KEY")          # gets the key from it

if not api_key:
    raise SystemExit("No API key found. Check that .env is in the project root.")

client = genai.Client(api_key=api_key)         # opens the connection

MODEL = "gemini-3.8-flash"                     # change this if the name is wrong

response = client.models.generate_content(
    model=MODEL,
    contents="Reply with one word: hello",
)
print(response.text)