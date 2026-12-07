
from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class PaymentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider: Literal["mock"]
    payee: str = Field(min_length=2, max_length=100)
    reason: str = Field(min_length=1, max_length=300)
    bill_reference: str | None = Field(default=None, max_length=255)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency: Literal["INR"] = "INR"

    @field_validator("payee", "reason")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field must not be blank")
        return value

    @field_validator("bill_reference")
    @classmethod
    def strip_optional_reference(cls, value: str | None) -> str | None:
        value = value.strip() if value is not None else None
        return value or None


class PaymentResponse(BaseModel):
    id: UUID
    approval_id: UUID
    provider: str
    payee: str
    reason: str
    amount: Decimal
    currency: str
    status: str

    model_config = {"from_attributes": True}

class PaymentHistoryResponse(BaseModel):
    id: UUID
    approval_id: UUID
    provider: str
    payee: str | None
    reason: str | None
    bill_reference: str | None
    amount: Decimal
    currency: str
    status: str
    approval_status: str
    provider_reference: str | None

    created_at: datetime

    model_config = {"from_attributes": True}    
