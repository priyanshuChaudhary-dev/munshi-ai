from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.models import User
from app.schemas.assistant import AssistantPlanResponse, AssistantTaskRequest
from app.services.assistant_service import plan_assistant_task

router = APIRouter(prefix="/assistant", tags=["Assistant"])


@router.post("/plan", response_model=AssistantPlanResponse)
def create_assistant_plan(
    task: AssistantTaskRequest,
    current_user: User = Depends(get_current_user),
):
    return plan_assistant_task(task)
