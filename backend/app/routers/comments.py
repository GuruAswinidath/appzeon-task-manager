from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session, selectinload
from app.core.database import get_db
from app.dependencies.auth import get_current_user
from app.models.comment import Comment
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentOut
from app.services.task_service import ensure_task_access

router = APIRouter(prefix="/tasks/{task_id}/comments", tags=["Comments"])


@router.get("", response_model=List[CommentOut])
def list_comments(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ensure_task_access(db, task_id, current_user)
    return (
        db.query(Comment)
        .options(selectinload(Comment.author))
        .filter(Comment.task_id == task_id)
        .order_by(Comment.created_at.asc())
        .all()
    )


@router.post("", response_model=CommentOut, status_code=status.HTTP_201_CREATED)
def add_comment(
    task_id: int,
    payload: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ensure_task_access(db, task_id, current_user)
    comment = Comment(task_id=task_id, author_id=current_user.id, content=payload.content.strip())
    db.add(comment)
    db.commit()
    return (
        db.query(Comment)
        .options(selectinload(Comment.author))
        .filter(Comment.id == comment.id)
        .first()
    )
