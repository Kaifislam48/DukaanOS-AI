from app.ai.ollama_client import extract_with_ollama
from app.ai.schemas import ExtractedIntent


async def understand_transcript(
    transcript: str,
) -> ExtractedIntent:

    normalized = " ".join(transcript.split())

    if not normalized:
        return ExtractedIntent(intent="unknown")

    command = normalized.casefold().strip(" .!?")

    confirmations = {
        "yes",
        "confirm",
        "haan",
        "haan kar do",
        "ha kar do",
        "yes confirm",
    }

    cancellations = {
        "cancel",
        "cancel karo",
        "radd karo",
        "mat karo",
    }

    if command in confirmations:
        return ExtractedIntent(intent="confirm")

    if command in cancellations:
        return ExtractedIntent(intent="cancel")

    return await extract_with_ollama(normalized)
