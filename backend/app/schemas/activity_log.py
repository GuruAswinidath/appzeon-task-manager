from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict
from app.schemas.user import UserOut


class ActivityLogOut(BaseModel):
    id: int
    task_id: int
    actor_id: Optional[int]
    actor: Optional[UserOut] = None
    action: str
    old_value: Optional[str]
    new_value: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
