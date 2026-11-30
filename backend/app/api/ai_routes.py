from fastapi import APIRouter, HTTPException

from app.ai.schemas import IntentRequest, ExtractedIntent
from app.ai.intent_service import understand_transcript
from app.ai.ollama_client import AIServiceError


router = APIRouter(
    prefix="/api/v1/ai",
    tags=["AI Intelligence"],
)


@router.post(
    "/interpret",
    response_model=ExtractedIntent,
)
async def interpret_transcript(payload: IntentRequest):

    try:
        return await understand_transcript(
            payload.transcript
        )

    except AIServiceError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc
