import httpx

from app.core.config import settings
from app.ai.prompts import SYSTEM_PROMPT
from app.ai.schemas import ExtractedIntent


class AIServiceError(Exception):
    pass


async def extract_with_ollama(
    transcript: str,
) -> ExtractedIntent:

    payload = {
        "model": settings.ollama_model,
        "stream": False,
        "format": ExtractedIntent.model_json_schema(),
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": transcript,
            },
        ],
        "options": {
            "temperature": 0,
            "num_ctx": 2048,
            "num_predict": 128,
        },
        "keep_alive": "5m",
    }

    url = (
        f"{settings.ollama_base_url.rstrip('/')}"
        "/api/chat"
    )

    try:
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(120.0, connect=5.0)
        ) as client:

            response = await client.post(
                url,
                json=payload,
            )

            response.raise_for_status()

            content = response.json()["message"]["content"]

            return ExtractedIntent.model_validate_json(
                content
            )

    except httpx.TimeoutException as exc:
        raise AIServiceError(
            "AI inference timed out"
        ) from exc

    except httpx.HTTPError as exc:
        raise AIServiceError(
            "Local AI service unavailable"
        ) from exc

    except (ValueError, KeyError, TypeError) as exc:
        raise AIServiceError(
            "Invalid structured AI response"
        ) from exc
