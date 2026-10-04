

from google import genai
from google.genai import types
from google.genai.errors import ClientError, ServerError

from app.core.config import settings


client = genai.Client(
    api_key=settings.gemini_api_key,
    http_options=types.HttpOptions(timeout=10000),
)


def generate_response(prompt: str) -> str:
    try:
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
        )

        return response.text

    except ClientError as exc:
        if exc.code == 429:
            raise RuntimeError(
                "Gemini quota has been exceeded. Please try again later."
            ) from exc

        raise RuntimeError(
            "Gemini rejected the request."
        ) from exc

    except ServerError as exc:
        if exc.code == 503:
            raise RuntimeError(
                "Gemini is temporarily unavailable. Please try again later."
            ) from exc

        raise RuntimeError(
            "Gemini service is currently unavailable."
        ) from exc