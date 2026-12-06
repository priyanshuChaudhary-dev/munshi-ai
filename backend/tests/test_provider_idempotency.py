
import uuid
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select, func

from app.database.session import SessionLocal
from app.models import MockProviderTransaction
from app.providers.payment_providers import MockPaymentProvider


def test_idempotency():
    db = SessionLocal()
    provider = MockPaymentProvider()
    key = f"TEST-{uuid.uuid4().hex}"

    try:
        # Test 1: First transaction
        first = provider.charge(
            db=db,
            amount=Decimal("1250.00"),
            currency="INR",
            idempotency_key=key,
        )

        print("Test 1:", first)

        # Test 2: Same key and same payment details
        second = provider.charge(
            db=db,
            amount=Decimal("1250.00"),
            currency="INR",
            idempotency_key=key,
        )

        assert (
            first["provider_reference"]
            == second["provider_reference"]
        )

        print("Test 2: PASSED - Original transaction returned")

        # Test 3: Same key but different amount
        try:
            provider.charge(
                db=db,
                amount=Decimal("2500.00"),
                currency="INR",
                idempotency_key=key,
            )
        except HTTPException as exc:
            assert exc.status_code == 409
            print("Test 3: PASSED - Different amount rejected")
        else:
            raise AssertionError("Different amount was accepted")

        # Test 4: Different key
        third = provider.charge(
            db=db,
            amount=Decimal("1250.00"),
            currency="INR",
            idempotency_key=f"TEST-{uuid.uuid4().hex}",
        )

        assert (
            first["provider_reference"]
            != third["provider_reference"]
        )

        print("Test 4: PASSED - New transaction created")

        # Test 5: Check duplicate database records
        count = db.scalar(
            select(func.count())
            .select_from(MockProviderTransaction)
            .where(
                MockProviderTransaction.idempotency_key == key
            )
        )

        assert count == 1

        print("Test 5: PASSED - Only one transaction exists")
        print("\nALL TESTS PASSED")

    finally:
        db.rollback()
        db.close()


if __name__ == "__main__":
    test_idempotency()
