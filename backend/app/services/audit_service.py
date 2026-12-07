from typing import Literal
from uuid import UUID

from sqlalchemy.orm import Session

from app.models import AuditEvent

AuditEventType = Literal[
    "payment.requested",
    "approval.approved",
    "approval.rejected",
    "approval.expired",
    "payment.succeeded",
    "payment.failed",
]


def record_audit_event(
    db: Session,
    user_id: UUID,
    payment_id: UUID | None,
    event_type: AuditEventType,
) -> None:
    db.add(
        AuditEvent(
            user_id=user_id,
            payment_id=payment_id,
            event_type=event_type,
        )
    )
