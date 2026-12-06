
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.approval import ApprovalDecision
from app.services.approval_service import decide_payment_approval

router = APIRouter(prefix="/approvals", tags=["Approvals"])


@router.post("/{approval_id}/decision")
def make_approval_decision(
    approval_id: UUID,
    decision_data: ApprovalDecision,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return decide_payment_approval(
            db=db,
            user_id=current_user.id,
            approval_id=approval_id,
            decision=decision_data.decision,
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not process approval decision",
        )
