from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class CustomerCreate(BaseModel):
    name: str = Field(
        min_length=1,
        max_length=120,
    )


class CustomerResponse(BaseModel):
    id: int
    name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TransactionCreate(BaseModel):
    customer_id: int = Field(gt=0)

    kind: Literal["credit", "repayment"]

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    idempotency_key: str = Field(
        min_length=8,
        max_length=64,
    )

    transcript: str | None = Field(
        default=None,
        max_length=1000,
    )

    confirmed: Literal[True]


class TransactionResponse(BaseModel):
    id: int
    customer_id: int
    kind: str
    amount: Decimal
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BalanceResponse(BaseModel):
    customer_id: int
    customer_name: str
    outstanding_balance: Decimal