import asyncio

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.ai.ollama_client import AIServiceError
from app.conversation.schemas import (
    ConversationRequest,
    ConversationResponse,
)
from app.conversation.service import process_conversation


router = APIRouter(
    prefix="/api/v1/conversation",
    tags=["Conversation Engine"],
)

# Bounded lock pool prevents concurrent state changes
# for the same session in this single-worker prototype.
_session_locks = [asyncio.Lock() for _ in range(64)]


@router.post(
    "/message",
    response_model=ConversationResponse,
)
async def conversation_message(
    payload: ConversationRequest,
    db: Session = Depends(get_db),
):

    lock = _session_locks[payload.session_id.int % 64]

    async with lock:
        try:
            return await process_conversation(
                db,
                payload,
            )

        except AIServiceError as exc:
            raise HTTPException(
                status_code=503,
                detail=str(exc),
            ) from exc

        except RuntimeError as exc:
            raise HTTPException(
                status_code=503,
                detail="Conversation service unavailable",
            ) from exc
