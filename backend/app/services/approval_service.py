
import hashlib
import json
import uuid

from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from fastapi import HTTPException
from sqlalchemy import select

from app.models import Approval, Payment
from app.services.audit_service import record_audit_event


def create_payment_with_approval(
    db: Session,
    user_id: uuid.UUID,
    provider: str,
    payee: str,
    reason: str,
    bill_reference: str | None,
    amount: Decimal,
    currency: str = "INR",
):
    """
    Create a payment and its approval request together.
    No payment is executed here.
    """

    payload = {
        "provider": provider,
        "payee": payee,
        "reason": reason,
        "bill_reference": bill_reference,
        "amount": str(amount),
        "currency": currency,
    }

    # Create a stable hash of the approved payment details.
    canonical_payload = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
    )

    payload_hash = hashlib.sha256(
        canonical_payload.encode("utf-8")
    ).hexdigest()

    try:
        # Create approval request.
        approval = Approval(
            user_id=user_id,
            action_type="payment",
            action_payload=payload,
            payload_hash=payload_hash,
            amount=amount,
            currency=currency,
            status="pending",
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=15),
        )

        db.add(approval)
        db.flush()

        # Create payment record.
        payment = Payment(
            user_id=user_id,
            approval_id=approval.id,
            provider=provider,
            bill_reference=bill_reference,
            amount=amount,
            currency=currency,
            status="pending_approval",
            idempotency_key=str(uuid.uuid4()),
        )

        db.add(payment)
        db.flush()
        record_audit_event(
            db=db,
            user_id=user_id,
            payment_id=payment.id,
            event_type="payment.requested",
        )
        db.commit()

        db.refresh(payment)

        return payment

    except Exception:
        db.rollback()
        raise


def decide_payment_approval(
    db: Session,
    user_id: uuid.UUID,
    approval_id: uuid.UUID,
    decision: str,
):
    """
    Approve or reject a payment after backend validation.
    """

    if decision not in ("approved", "rejected"):
        raise HTTPException(
            status_code=400,
            detail="Invalid approval decision",
        )

    try:
        # 1. Find and lock the user's approval.
        approval = db.scalar(
            select(Approval)
            .where(
                Approval.id == approval_id,
                Approval.user_id == user_id,
            )
            .with_for_update()
        )

        if approval is None:
            raise HTTPException(
                status_code=404,
                detail="Approval not found",
            )

        # 2. Only pending approvals can be decided.
        if approval.status != "pending":
            raise HTTPException(
                status_code=409,
                detail="This approval has already been decided",
            )

        # 3. Find the associated payment.
        payment = db.scalar(
            select(Payment)
            .where(
                Payment.approval_id == approval.id,
                Payment.user_id == user_id,
            )
            .with_for_update()
        )

        if payment is None:
            raise HTTPException(
                status_code=404,
                detail="Associated payment not found",
            )

        # 4. Check expiry.
        if approval.expires_at <= datetime.now(timezone.utc):
            approval.status = "expired"
            payment.status = "cancelled"
            record_audit_event(
                db=db,
                user_id=user_id,
                payment_id=payment.id,
                event_type="approval.expired",
            )
            db.commit()

            raise HTTPException(
                status_code=409,
                detail="Approval has expired",
            )

        # 5. Verify payload integrity.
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

        # 6. Verify payment details match approved details.
        payload = approval.action_payload

        if decision == "approved" and (
            not payload.get("payee") or not payload.get("reason")
        ):
            raise HTTPException(
                status_code=400,
                detail=(
                    "This payment request lacks payee or reason details. "
                    "Create a new request with complete details."
                ),
            )

        if (
            payload.get("provider") != payment.provider
            or payload.get("bill_reference") != payment.bill_reference
            or Decimal(payload.get("amount", "0")) != payment.amount
            or payload.get("currency") != payment.currency
        ):
            raise HTTPException(
                status_code=400,
                detail="Payment details do not match approval",
            )

        # 7. Record the user's decision.
        approval.status = decision

        if decision == "approved":
            approval.approved_at = datetime.now(timezone.utc)
            event_type = "approval.approved"
        else:
            payment.status = "cancelled"
            event_type = "approval.rejected"

        record_audit_event(
            db=db,
            user_id=user_id,
            payment_id=payment.id,
            event_type=event_type,
        )

        db.commit()
        db.refresh(approval)

        return {
            "approval_id": str(approval.id),
            "payment_id": str(payment.id),
            "approval_status": approval.status,
            "payment_status": payment.status,
            "message": f"Payment {decision} successfully",
        }

    except Exception:
        db.rollback()
        raise

