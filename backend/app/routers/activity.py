from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, selectinload
from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.models.activity_log import ActivityLog
from app.models.user import User
from app.schemas.activity_log import ActivityLogOut
from app.services.task_service import ensure_task_access

router = APIRouter(prefix="/tasks/{task_id}/activity", tags=["Activity History"])


@router.get("", response_model=List[ActivityLogOut])
def list_activity_logs(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ensure_task_access(db, task_id, current_user)
    return (
        db.query(ActivityLog)
        .options(selectinload(ActivityLog.actor))
        .filter(ActivityLog.task_id == task_id)
        .order_by(ActivityLog.created_at.desc())
        .all()
    )
