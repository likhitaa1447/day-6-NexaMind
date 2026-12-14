from collections.abc import Iterator

from google import genai
from google.genai import types

from app.core.config import settings


class GeminiService:
    def __init__(self) -> None:
        self.client = genai.Client(api_key=settings.gemini_api_key) if settings.gemini_api_key else None

    def generate(self, prompt: str, stream: bool = False) -> str | Iterator[str]:
        if not self.client:
            raise RuntimeError("GEMINI_API_KEY is missing")
        if stream:
            response = self.client.models.generate_content(
                model=settings.gemini_model,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.2),
                stream=True,
            )
            return (chunk.text or "" for chunk in response if chunk.text)
        response = self.client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.2),
        )
        return response.text or ""


gemini_service = GeminiService()
