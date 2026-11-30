from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.ai.intent_service import understand_transcript
from app.conversation.schemas import (
    ConversationRequest,
    ConversationResponse,
    PendingTransaction,
)
from app.conversation.store import conversation_store
from app.models.ledger import Customer
from app.schemas.ledger import TransactionCreate
from app.services.ledger import (
    calculate_balance,
    create_transaction,
)


def resolve_customer(db: Session, name: str):

    normalized = " ".join(name.split())

    customers = db.scalars(
        select(Customer).where(
            func.lower(Customer.name) == normalized.lower()
        ).limit(2)
    ).all()

    if len(customers) != 1:
        return None

    return customers[0]


def confirmation_message(pending: PendingTransaction):

    action = (
        "udhaar"
        if pending.kind == "credit"
        else "repayment"
    )

    return (
        f"{pending.customer_name} ke naam "
        f"{pending.amount:.2f} rupaye ka "
        f"{action} record kar doon?"
    )


async def process_conversation(
    db: Session,
    request: ConversationRequest,
) -> ConversationResponse:

    session_id = request.session_id

    def reply(status, message, **kwargs):
        return ConversationResponse(
            session_id=session_id,
            status=status,
            message=message,
            **kwargs,
        )

    command = " ".join(
        request.transcript.casefold().split()
    ).strip(" .!?,\u0964")

    confirmations = {
        "yes",
        "confirm",
        "haan",
        "haan kar do",
        "ha kar do",
        "yes confirm",
        "\u0939\u093e\u0901",
        "\u0939\u093e\u0902",
        "\u0939\u093e\u0901 \u0915\u0930 \u0926\u094b",
        "\u0939\u093e\u0902 \u0915\u0930 \u0926\u094b",
        "\u0939\u093e\u0901 \u0915\u0930 \u0926\u094b\u0964",
    }

    cancellations = {
        "cancel",
        "cancel karo",
        "radd karo",
        "mat karo",
        "\u0915\u0948\u0902\u0938\u0932 \u0915\u0930\u094b",
        "\u0930\u0926\u094d\u0926 \u0915\u0930\u094b",
        "\u092e\u0924 \u0915\u0930\u094b",
    }

    pending = conversation_store.get(session_id)

    # Only explicit, deterministic commands authorize writes.
    if command in confirmations:

        if pending is None:
            return reply(
                "clarification_required",
                "Koi pending transaction nahi hai.",
            )

        transaction = create_transaction(
            db,
            TransactionCreate(
                customer_id=pending.customer_id,
                kind=pending.kind,
                amount=pending.amount,
                idempotency_key=pending.idempotency_key,
                transcript=pending.transcript,
                confirmed=True,
            ),
        )

        conversation_store.clear(session_id)

        balance = calculate_balance(
            db,
            pending.customer_id,
        )

        return reply(
            "completed",
            (
                f"{pending.customer_name} ka "
                f"{pending.amount:.2f} rupaye ka "
                f"transaction record ho gaya. "
                f"Baaki udhaar {balance:.2f} rupaye hai."
            ),
            transaction_id=transaction.id,
            balance=balance,
        )

    if command in cancellations:

        conversation_store.clear(session_id)

        return reply(
            "cancelled",
            "Transaction cancel kar diya gaya hai.",
        )

    extracted = await understand_transcript(
        request.transcript
    )

    if extracted.intent == "correct":

        if pending is None:
            return reply(
                "clarification_required",
                "Correct karne ke liye koi pending transaction nahi hai.",
            )

        updates = {}

        if extracted.amount is not None:
            updates["amount"] = extracted.amount

        if extracted.customer_name:
            customer = resolve_customer(
                db,
                extracted.customer_name,
            )

            if customer is None:
                return reply(
                    "clarification_required",
                    "Customer nahi mila ya naam ambiguous hai.",
                    pending=pending,
                )

            updates["customer_id"] = customer.id
            updates["customer_name"] = customer.name

        if not updates:
            return reply(
                "clarification_required",
                "Naya amount ya customer name batayein.",
                pending=pending,
            )

        updates["idempotency_key"] = str(uuid4())
        updates["transcript"] = request.transcript

        corrected = pending.model_copy(update=updates)

        conversation_store.set(
            session_id,
            corrected,
        )

        return reply(
            "awaiting_confirmation",
            confirmation_message(corrected),
            pending=corrected,
        )

    if extracted.intent == "check_balance":

        if not extracted.customer_name:
            return reply(
                "clarification_required",
                "Customer ka naam batayein.",
                pending=pending,
            )

        customer = resolve_customer(
            db,
            extracted.customer_name,
        )

        if customer is None:
            return reply(
                "clarification_required",
                "Customer nahi mila ya naam ambiguous hai.",
                pending=pending,
            )

        balance = calculate_balance(db, customer.id)

        return reply(
            "completed",
            (
                f"{customer.name} ka baaki udhaar "
                f"{balance:.2f} rupaye hai."
            ),
            balance=balance,
            pending=pending,
        )

    if extracted.intent in {
        "record_credit",
        "record_repayment",
    }:

        if pending is not None:
            return reply(
                "awaiting_confirmation",
                "Pehle pending transaction confirm ya cancel karein.",
                pending=pending,
            )

        if not extracted.customer_name or extracted.amount is None:
            return reply(
                "clarification_required",
                "Customer ka naam aur amount dono batayein.",
            )

        customer = resolve_customer(
            db,
            extracted.customer_name,
        )

        if customer is None:
            return reply(
                "clarification_required",
                "Customer nahi mila. Pehle customer add karein.",
            )

        kind = (
            "credit"
            if extracted.intent == "record_credit"
            else "repayment"
        )

        pending = PendingTransaction(
            customer_id=customer.id,
            customer_name=customer.name,
            kind=kind,
            amount=extracted.amount,
            idempotency_key=str(uuid4()),
            transcript=request.transcript,
        )

        conversation_store.set(session_id, pending)

        return reply(
            "awaiting_confirmation",
            confirmation_message(pending),
            pending=pending,
        )

    return reply(
        "clarification_required",
        "Udhaar, repayment ya balance ke baare mein batayein.",
        pending=pending,
    )

