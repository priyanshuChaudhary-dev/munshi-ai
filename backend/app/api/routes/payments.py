
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.payment import PaymentCreate, PaymentHistoryResponse, PaymentResponse
from app.services.approval_service import create_payment_with_approval
from app.services.payment_service import execute_payment
from app.models import Payment, User

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/", response_model=PaymentResponse, status_code=201)
def create_payment(
    payment_data: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        payment = create_payment_with_approval(
            db=db,
            user_id=current_user.id,
            provider=payment_data.provider,
            bill_reference=payment_data.bill_reference,
            amount=payment_data.amount,
            currency=payment_data.currency.upper(),
        )

        return payment

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not create payment request",
        )


@router.post("/{payment_id}/execute")
def run_payment(
    payment_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return execute_payment(
            db=db,
            user_id=current_user.id,
            payment_id=payment_id,
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Payment execution failed",
        )


@router.get("/", response_model=list[PaymentHistoryResponse])
def get_payment_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    payments = db.scalars(
        select(Payment)
        .where(Payment.user_id == current_user.id)
        .order_by(Payment.created_at.desc())
    ).all()

    return payments
