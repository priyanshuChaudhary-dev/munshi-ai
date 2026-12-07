import hashlib
import json

from decimal import Decimal
from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Approval, Payment

from app.providers.payment_providers import MockPaymentProvider
from app.services.audit_service import record_audit_event


def validate_payment_approval(
    db: Session,
    user_id: UUID,
    payment_id: UUID,
):
    """
    Verify that a payment has valid approval
    before allowing execution.
    """

    # Lock the payment row to prevent concurrent processing.
    payment = db.scalar(
        select(Payment)
        .where(
            Payment.id == payment_id,
            Payment.user_id == user_id,
        )
        .with_for_update()
    )

    if payment is None:
        raise HTTPException(
            status_code=404,
            detail="Payment not found",
        )

    # Lock and retrieve the associated approval.
    approval = db.scalar(
        select(Approval)
        .where(
            Approval.id == payment.approval_id,
            Approval.user_id == user_id,
        )
        .with_for_update()
    )

    if approval is None:
        raise HTTPException(
            status_code=403,
            detail="Valid payment approval not found",
        )

    # Check approval type.
    if approval.action_type != "payment":
        raise HTTPException(
            status_code=400,
            detail="This approval is not for a payment",
        )

    # Check approval status.
    if approval.status != "approved":
        raise HTTPException(
            status_code=403,
            detail="Payment has not been approved",
        )

    # Check expiration.
    # Check expiration.
    if approval.expires_at <= datetime.now(timezone.utc):

        # Mark approval as expired.
        approval.status = "expired"

        # Cancel the associated payment.
        payment.status = "cancelled"

        # Save both changes before raising the exception.
        record_audit_event(
            db=db,
            user_id=user_id,
            payment_id=payment.id,
            event_type="approval.expired",
        )
        db.commit()

        raise HTTPException(
            status_code=409,
            detail="Payment approval has expired",
        )

    # Check payment amount and currency.
    if approval.amount != payment.amount:
        raise HTTPException(
            status_code=400,
            detail="Payment amount does not match approval",
        )

    if approval.currency != payment.currency:
        raise HTTPException(
            status_code=400,
            detail="Payment currency does not match approval",
        )

    
    # Verify approval payload integrity.
    canonical_payload = json.dumps(
        approval.action_payload,
        sort_keys=True,
        separators=(",", ":"),
    )

    calculated_hash = hashlib.sha256(
        canonical_payload.encode("utf-8")
    ).hexdigest()

    if calculated_hash != approval.payload_hash:
        raise HTTPException(
            status_code=400,
            detail="Approval payload integrity check failed",
        )

    # Verify payment details against the original payload.
    payload = approval.action_payload

    if not payload.get("payee") or not payload.get("reason"):
        raise HTTPException(
            status_code=400,
            detail=(
                "This payment lacks payee or reason details and cannot be "
                "executed. Create a new request with complete details."
            ),
        )

    if payload.get("provider") != payment.provider:
        raise HTTPException(
            status_code=400,
            detail="Payment provider does not match approval",
        )

    if payload.get("bill_reference") != payment.bill_reference:
        raise HTTPException(
            status_code=400,
            detail="Bill reference does not match approval",
        )

    if Decimal(payload.get("amount", "0")) != payment.amount:
        raise HTTPException(
            status_code=400,
            detail="Payment amount does not match approved payload",
        )

    if payload.get("currency") != payment.currency:
        raise HTTPException(
            status_code=400,
            detail="Payment currency does not match approved payload",
        )

    # Only allow the simulated provider.
    if payment.provider != "mock":
        raise HTTPException(
            status_code=400,
            detail="Unsupported payment provider",
        )


    # Prevent duplicate execution.
    if payment.status != "pending_approval":
        raise HTTPException(
            status_code=409,
            detail="Payment has already been processed or is not executable",
        )

    return payment, approval





def execute_payment(
    db: Session,
    user_id: UUID,
    payment_id: UUID,
):
    """
    Execute a payment only after backend approval validation.
    """

    try:
        # 1. Validate payment and approval.
        payment, approval = validate_payment_approval(
            db=db,
            user_id=user_id,
            payment_id=payment_id,
        )

        # 2. Mark payment as processing.
        payment.status = "processing"
        db.flush()

        # 3. Call the simulated provider.
        provider = MockPaymentProvider()

        result = provider.charge(
            db=db,
            amount=payment.amount,
            currency=payment.currency,
            idempotency_key=payment.idempotency_key,
        )

        # 4. Save the provider result.
        if result["success"]:
            payment.status = "succeeded"
            payment.provider_reference = result["provider_reference"]

        else:
            payment.status = "failed"

        record_audit_event(
            db=db,
            user_id=user_id,
            payment_id=payment.id,
            event_type=(
                "payment.succeeded" if result["success"] else "payment.failed"
            ),
        )
        db.commit()

        return {
            "payment_id": str(payment.id),
            "status": payment.status,
            "provider_reference": payment.provider_reference,
            "message": result["message"],
        }

    except Exception:
        db.rollback()
        raise

