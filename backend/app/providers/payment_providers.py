
import uuid
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import MockProviderTransaction


class MockPaymentProvider:
    """
    Simulated payment provider with database-backed idempotency.
    """

    def charge(
        self,
        db: Session,
        amount: Decimal,
        currency: str,
        idempotency_key: str,
    ) -> dict:

        # 1. Check whether this request was already processed.
        existing = db.scalar(
            select(MockProviderTransaction).where(
                MockProviderTransaction.idempotency_key
                == idempotency_key
            )
        )

        if existing:
            # 2. Never reuse a key for different payment details.
            if (
                existing.amount != amount
                or existing.currency != currency
            ):
                raise HTTPException(
                    status_code=409,
                    detail="Idempotency key reused with different payment details",
                )

            # 3. Return the original transaction.
            return {
                "success": True,
                "provider_reference": existing.provider_reference,
                "amount": str(existing.amount),
                "currency": existing.currency,
                "idempotency_key": idempotency_key,
                "message": "Existing simulated transaction returned",
            }

        # 4. Create a new simulated transaction.
        provider_reference = (
            f"MOCK-{uuid.uuid4().hex[:12].upper()}"
        )

        transaction = MockProviderTransaction(
            idempotency_key=idempotency_key,
            amount=amount,
            currency=currency,
            provider_reference=provider_reference,
        )

        db.add(transaction)
        db.flush()

        return {
            "success": True,
            "provider_reference": provider_reference,
            "amount": str(amount),
            "currency": currency,
            "idempotency_key": idempotency_key,
            "message": "Simulated payment successful",
        }
