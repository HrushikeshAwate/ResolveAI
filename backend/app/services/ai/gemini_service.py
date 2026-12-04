

from app.core.config import settings

def generate_response(prompt: str) -> str:
    if not settings.gemini_api_key:
        raise RuntimeError("Gemini is not configured. Set GEMINI_API_KEY to enable AI answers.")

    try:
        from google import genai
        from google.genai import types
        from google.genai.errors import ClientError, ServerError
    except Exception as exc:
        raise RuntimeError("Gemini client library is unavailable.") from exc

    try:
        client = genai.Client(
            api_key=settings.gemini_api_key,
            http_options=types.HttpOptions(timeout=settings.gemini_timeout_ms),
        )
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")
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

        if exc.code == 504:
            raise RuntimeError(
                "Gemini exceeded the request deadline. Please retry the prompt."
            ) from exc

        raise RuntimeError(
            "Gemini service is currently unavailable."
        ) from exc

    except Exception as exc:
        raise RuntimeError("Gemini request failed.") from exc
