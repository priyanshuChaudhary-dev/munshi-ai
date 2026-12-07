from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models import AuditEvent, Payment, User
from app.schemas.activity import ActivityEventResponse, ActivityPageResponse

router = APIRouter(prefix="/activity", tags=["Activity"])


@router.get("/", response_model=ActivityPageResponse)
def get_activity(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    total = db.scalar(
        select(func.count())
        .select_from(AuditEvent)
        .where(AuditEvent.user_id == current_user.id)
    )

    rows = db.execute(
        select(
            AuditEvent,
            Payment.bill_reference,
            Payment.provider,
            Payment.amount,
            Payment.currency,
        )
        .outerjoin(Payment, AuditEvent.payment_id == Payment.id)
        .where(AuditEvent.user_id == current_user.id)
        .order_by(AuditEvent.created_at.desc(), AuditEvent.id.desc())
        .limit(limit)
        .offset(offset)
    ).all()

    items = [
        ActivityEventResponse(
            id=event.id,
            event_type=event.event_type,
            payment_id=event.payment_id,
            bill_reference=bill_reference,
            provider=provider,
            amount=amount,
            currency=currency,
            created_at=event.created_at,
        )
        for event, bill_reference, provider, amount, currency in rows
    ]

    return ActivityPageResponse(
        items=items,
        total=total or 0,
        limit=limit,
        offset=offset,
    )
