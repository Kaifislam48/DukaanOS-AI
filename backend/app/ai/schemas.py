from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class IntentRequest(BaseModel):
    transcript: str = Field(min_length=1, max_length=1000)


class ExtractedIntent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    intent: Literal[
        "record_credit",
        "record_repayment",
        "check_balance",
        "confirm",
        "correct",
        "cancel",
        "unknown",
    ]

    customer_name: str | None = Field(
        default=None,
        max_length=120,
    )

    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2,
    )

    currency: Literal["INR"] = "INR"
