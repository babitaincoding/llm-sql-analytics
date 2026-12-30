import os
import re
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from backend.prompt_builder import build_system_prompt


# Load environment variables
load_dotenv()

# Configuration
# To switch model without editing code, add GEMINI_MODEL=model-name to your .env
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
MAX_TRIES = 4
RETRY_CODES = {429, 500, 503, 504}

# Initialise Gemini client with a 30-second timeout
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(timeout=30_000),
)

SYSTEM_PROMPT = build_system_prompt()


def clean_sql(text):
    """Remove SQL Markdown fences from the model response."""
    text = text.strip()

    text = re.sub(
        r"^```(?:sql)?\s*|\s*```$",
        "",
        text,
        flags=re.IGNORECASE,
    )

    return text.strip()


def is_daily_quota_error(e):
    """True if the 429 error is the per-day free-tier limit (retrying will not help)."""
    text = f"{e.message or ''} {e}".lower()
    return e.code == 429 and ("per day" in text or "perday" in text)


def generate_sql(question):
    """Generate SQL using Gemini with timeout and retry handling."""

    if not question or not question.strip():
        return {
            "status": "error",
            "message": "The question is empty.",
        }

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

            if not response.text:
                return {
                    "status": "error",
                    "message": "Gemini returned an empty response.",
                }

            sql = clean_sql(response.text)

            if sql.upper().startswith("CANNOT_ANSWER"):
                return {
                    "status": "cannot_answer",
                    "message": sql,
                }

            return {
                "status": "ok",
                "sql": sql,
            }

        except errors.APIError as e:
            # Daily quota used up: waiting a few seconds cannot fix this
            if is_daily_quota_error(e):
                return {
                    "status": "error",
                    "message": "The daily Gemini quota is used up. "
                               "Try again later, or switch model or API key.",
                }

            if e.code in RETRY_CODES and attempt < MAX_TRIES:
                print(
                    f"Gemini API error {e.code}. "
                    f"Retrying ({attempt}/{MAX_TRIES})..."
                )
                time.sleep(2 ** attempt)
                continue

            return {
                "status": "error",
                "message": f"Gemini API error ({e.code}): {e.message}",
            }

        except Exception as e:
            timed_out = (
                "timeout" in type(e).__name__.lower()
                or "timed out" in str(e).lower()
            )

            if timed_out and attempt < MAX_TRIES:
                print(
                    f"Gemini request timed out. "
                    f"Retrying ({attempt}/{MAX_TRIES})..."
                )
                time.sleep(2 ** attempt)
                continue

            return {
                "status": "error",
                "message": f"Unexpected error: {e}",
            }

    return {
        "status": "error",
        "message": "Failed to generate SQL after multiple attempts.",
    }