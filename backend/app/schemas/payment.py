
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field


class PaymentCreate(BaseModel):
    provider: str = Field(min_length=2, max_length=100)
    bill_reference: str | None = Field(default=None, max_length=255)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency: str = Field(default="INR", min_length=3, max_length=3)



class PaymentResponse(BaseModel):
    id: UUID
    approval_id: UUID
    provider: str
    amount: Decimal
    currency: str
    status: str

    model_config = {"from_attributes": True}

class PaymentHistoryResponse(BaseModel):
    id: UUID
    approval_id: UUID
    provider: str
    bill_reference: str | None
    amount: Decimal
    currency: str
    status: str
    provider_reference: str | None

    created_at: datetime

    model_config = {"from_attributes": True}    
