import logging
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()
log = logging.getLogger(__name__)
MODELS = [os.getenv("GEMINI_MODEL", "gemini-flash-latest"), "gemini-3.5-flash-lite"]


def ask_gemini(prompt, schema):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("GEMINI_API_KEY is missing from the .env file.")
    client = genai.Client(api_key=key, http_options={"api_version": "v1beta"})

    for model in MODELS:
        for wait in (5, 15):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config={"response_mime_type": "application/json",
                            "response_schema": schema, "temperature": 0},
                )
                return schema.model_validate_json(response.text)
            except errors.APIError as error:
                if error.code not in (429, 500, 503):
                    raise
                log.warning("%s failed with %s, retrying", model, error.code)
                time.sleep(wait)
    raise RuntimeError("Gemini is busy or your limit is reached. Try again later.")