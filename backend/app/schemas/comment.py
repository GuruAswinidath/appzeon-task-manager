from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.user import UserOut


class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=3000)


class CommentOut(BaseModel):
    id: int
    task_id: int
    author_id: Optional[int]
    author: Optional[UserOut] = None
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
