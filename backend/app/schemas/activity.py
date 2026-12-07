from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class ActivityEventResponse(BaseModel):
    id: UUID
    event_type: str
    payment_id: UUID | None
    bill_reference: str | None
    provider: str | None
    amount: Decimal | None
    currency: str | None
    created_at: datetime


class ActivityPageResponse(BaseModel):
    items: list[ActivityEventResponse]
    total: int
    limit: int
    offset: int
