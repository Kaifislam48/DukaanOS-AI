from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select, func, case
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.ledger import Customer, Transaction
from app.schemas.ledger import TransactionCreate


def calculate_balance(
    db: Session,
    customer_id: int,
) -> Decimal:

    signed_amount = case(
        (
            Transaction.kind == "credit",
            Transaction.amount,
        ),
        else_=-Transaction.amount,
    )

    statement = select(
        func.coalesce(
            func.sum(signed_amount),
            0,
        )
    ).where(
        Transaction.customer_id == customer_id
    )

    return Decimal(db.scalar(statement))


def validate_replay(
    existing: Transaction,
    payload: TransactionCreate,
) -> Transaction:

    if (
        existing.customer_id != payload.customer_id
        or existing.kind != payload.kind
        or existing.amount != payload.amount
    ):
        raise HTTPException(
            status_code=409,
            detail="Idempotency key already used",
        )

    return existing


def create_transaction(
    db: Session,
    payload: TransactionCreate,
) -> Transaction:

    customer = db.scalar(
        select(Customer)
        .where(Customer.id == payload.customer_id)
        .with_for_update()
    )

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found",
        )

    existing = db.scalar(
        select(Transaction).where(
            Transaction.idempotency_key
            == payload.idempotency_key
        )
    )

    if existing:
        return validate_replay(existing, payload)

    balance = calculate_balance(
        db,
        payload.customer_id,
    )

    if (
        payload.kind == "repayment"
        and payload.amount > balance
    ):
        raise HTTPException(
            status_code=422,
            detail="Repayment exceeds outstanding balance",
        )

    transaction = Transaction(
        customer_id=payload.customer_id,
        kind=payload.kind,
        amount=payload.amount,
        idempotency_key=payload.idempotency_key,
        transcript=payload.transcript,
    )

    db.add(transaction)

    try:
        db.commit()
        db.refresh(transaction)

    except IntegrityError:
        db.rollback()

        existing = db.scalar(
            select(Transaction).where(
                Transaction.idempotency_key
                == payload.idempotency_key
            )
        )

        if existing:
            return validate_replay(existing, payload)

        raise HTTPException(
            status_code=409,
            detail="Transaction conflict",
        )

    return transaction