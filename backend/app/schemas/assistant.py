from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AssistantTaskRequest(BaseModel):
    task: str = Field(min_length=1, max_length=2000)

    @field_validator("task")
    @classmethod
    def task_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Describe the task you want help with")
        return value


class PaymentDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")

    payee: str = Field(min_length=2, max_length=100)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    currency: Literal["INR"]
    reason: str = Field(min_length=1, max_length=300)
    bill_reference: str | None = Field(max_length=255)


class PreparePaymentDraftArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")

    payee: str = Field(min_length=2, max_length=100)
    amount: str = Field(pattern=r"^[0-9]{1,10}(\.[0-9]{1,2})?$")
    currency: Literal["INR"]
    reason: str = Field(min_length=1, max_length=300)
    bill_reference: str | None = Field(max_length=255)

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

    @field_validator("amount")
    @classmethod
    def amount_must_be_positive(cls, value: str) -> str:
        amount = Decimal(value)
        if not amount.is_finite() or amount <= 0:
            raise ValueError("Amount must be a positive finite number")
        return value


class AssistantNoActionArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["needs_clarification", "unsupported"]
    summary: str = Field(min_length=1, max_length=300)
    clarification: str | None = Field(default=None, max_length=300)


class AssistantPlanResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["ready", "needs_clarification", "unsupported"]
    summary: str = Field(max_length=300)
    clarification: str | None = Field(default=None, max_length=300)
    payment: PaymentDraft | None = None
