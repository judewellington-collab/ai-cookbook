import os

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from pydantic import BaseModel

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(
        timeout=15_000,
        retry_options=types.HttpRetryOptions(attempts=1),
    ),
)


class CalendarEvent(BaseModel):
    name: str
    date: str
    participants: list[str]


# Try primary model first, fall back if 503 high demand hits
MODELS = ["gemini-3.8-flash", "gemini-3.8-flash-lite", "gemini-2.5-flash-lite"]

for model_name in MODELS:
    try:
        print(f"Trying {model_name}...")
        response = client.models.generate_content(
            model=model_name,
            contents="Alice and Bob are going to a science fair on Friday.",
            config=types.GenerateContentConfig(
                system_instruction="Extract the event information.",
                response_mime_type="application/json",
                response_schema=CalendarEvent,
            ),
        )
        event: CalendarEvent = response.parsed
        print("Success!")
        print(event.name)
        print(event.date)
        print(event.participants)
        break
    except errors.ServerError as e:
        print(f"{model_name} overloaded ({e.code}), switching to fallback...")
