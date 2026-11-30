from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.ledger import Customer, Transaction
from app.schemas.ledger import (
    CustomerCreate,
    CustomerResponse,
    TransactionCreate,
    TransactionResponse,
    BalanceResponse,
)
from app.services.ledger import (
    calculate_balance,
    create_transaction,
)


router = APIRouter(prefix="/api/v1")


@router.post(
    "/customers",
    response_model=CustomerResponse,
    status_code=201,
)
def add_customer(
    payload: CustomerCreate,
    db: Session = Depends(get_db),
):
    name = " ".join(payload.name.split())

    if not name:
        raise HTTPException(
            status_code=422,
            detail="Customer name cannot be empty",
        )

    customer = Customer(name=name)

    db.add(customer)

    try:
        db.commit()
        db.refresh(customer)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Customer already exists",
        )

    return customer


@router.get(
    "/customers",
    response_model=list[CustomerResponse],
)
def list_customers(
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(Customer).order_by(Customer.name)
    ).all()


@router.post(
    "/transactions",
    response_model=TransactionResponse,
)
def add_transaction(
    payload: TransactionCreate,
    db: Session = Depends(get_db),
):
    return create_transaction(db, payload)


@router.get(
    "/transactions",
    response_model=list[TransactionResponse],
)
def list_transactions(
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(Transaction)
        .order_by(Transaction.id.desc())
        .limit(100)
    ).all()


@router.get(
    "/customers/{customer_id}/balance",
    response_model=BalanceResponse,
)
def get_balance(
    customer_id: int,
    db: Session = Depends(get_db),
):
    customer = db.get(Customer, customer_id)

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found",
        )

    return BalanceResponse(
        customer_id=customer.id,
        customer_name=customer.name,
        outstanding_balance=calculate_balance(
            db,
            customer_id,
        ),
    )