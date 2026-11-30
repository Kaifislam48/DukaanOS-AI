from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class ConversationRequest(BaseModel):
    session_id: UUID
    transcript: str = Field(min_length=1, max_length=1000)


class PendingTransaction(BaseModel):
    customer_id: int
    customer_name: str
    kind: Literal["credit", "repayment"]
    amount: Decimal
    idempotency_key: str
    transcript: str


class ConversationResponse(BaseModel):
    session_id: UUID

    status: Literal[
        "awaiting_confirmation",
        "completed",
        "cancelled",
        "clarification_required",
        "error",
    ]

    message: str

    pending: PendingTransaction | None = None
    transaction_id: int | None = None
    balance: Decimal | None = None
