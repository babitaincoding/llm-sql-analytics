import os
import re
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from backend.prompt_builder import build_system_prompt

load_dotenv()

MODEL = "gemini-3.8-flash"        # use the model name that worked in your test
MAX_TRIES = 4                     # how many times to try before giving up
RETRY_CODES = {429, 500, 503, 504}

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
SYSTEM_PROMPT = build_system_prompt()


def clean_sql(text):
    """Removes ```sql fences if the model adds them anyway."""
    text = text.strip()
    text = re.sub(r"^```(?:sql)?\s*|\s*```$", "", text, flags=re.IGNORECASE)
    return text.strip()


def generate_sql(question):
    if not question or not question.strip():
        return {"status": "error", "message": "The question is empty."}

    response = None
    for attempt in range(1, MAX_TRIES + 1):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=question,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0,
                ),
            )
            break
        except errors.APIError as e:
            if e.code in RETRY_CODES and attempt < MAX_TRIES:
                time.sleep(2 ** attempt)          # waits 2, 4, 8 seconds
                continue
            return {"status": "error", "message": f"Gemini API error ({e.code}): {e.message}"}
        except Exception as e:
            return {"status": "error", "message": f"Unexpected error: {e}"}

    if response is None or not response.text:
        return {"status": "error", "message": "Gemini returned an empty response."}

    text = clean_sql(response.text)
    if text.upper().startswith("CANNOT_ANSWER"):
        return {"status": "cannot_answer", "message": text}
    return {"status": "ok", "sql": text}