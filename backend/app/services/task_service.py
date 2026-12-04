from datetime import date
from math import ceil
from typing import Optional
from sqlalchemy.orm import Session, selectinload
from app.core.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.models.activity_log import ActivityLog
from app.models.project import Project
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User, UserRole
from app.schemas.task import TaskCreate, TaskOut, TaskUpdate
from app.schemas.user import UserOut


def serialize_task(task: Task) -> TaskOut:
    today = date.today()
    is_overdue = bool(
        task.due_date is not None
        and task.due_date < today
        and task.status != TaskStatus.COMPLETED
    )
    return TaskOut(
        id=task.id,
        title=task.title,
        description=task.description,
        project_id=task.project_id,
        project_name=task.project.name if task.project else None,
        assignee_id=task.assignee_id,
        assignee=UserOut.model_validate(task.assignee) if task.assignee else None,
        created_by=task.created_by,
        priority=task.priority,
        status=task.status,
        start_date=task.start_date,
        due_date=task.due_date,
        is_overdue=is_overdue,
        created_at=task.created_at,
        updated_at=task.updated_at,
    )


def ensure_task_access(db: Session, task_id: int, current_user: User) -> Task:
    """Fetch a task and enforce strict object-level RBAC (prevents IDOR)."""
    task = (
        db.query(Task)
        .options(selectinload(Task.project), selectinload(Task.assignee))
        .filter(Task.id == task_id)
        .first()
    )
    if not task:
        raise NotFoundError("Task not found")

    if current_user.role == UserRole.ADMIN:
        return task
    if current_user.role == UserRole.PROJECT_MANAGER and task.project and task.project.manager_id == current_user.id:
        return task
    if current_user.role == UserRole.DEVELOPER and task.assignee_id == current_user.id:
        return task

    raise ForbiddenError("You do not have permission to access this task")


def list_tasks(
    db: Session,
    current_user: User,
    project_id: Optional[int] = None,
    status_filter: Optional[TaskStatus] = None,
    priority_filter: Optional[TaskPriority] = None,
    search: Optional[str] = None,
    sort_by: str = "due_date",
    sort_order: str = "asc",
    page: int = 1,
    limit: int = 10,
) -> dict:
    query = db.query(Task).options(selectinload(Task.project), selectinload(Task.assignee))

    if current_user.role == UserRole.PROJECT_MANAGER:
        query = query.join(Project).filter(Project.manager_id == current_user.id)
    elif current_user.role == UserRole.DEVELOPER:
        query = query.filter(Task.assignee_id == current_user.id)

    if project_id is not None:
        query = query.filter(Task.project_id == project_id)
    if status_filter:
        query = query.filter(Task.status == status_filter)
    if priority_filter:
        query = query.filter(Task.priority == priority_filter)
    if search:
        query = query.filter(Task.title.ilike(f"%{search.strip()}%"))

    sort_col = Task.due_date if sort_by == "due_date" else Task.created_at
    if sort_order.lower() == "desc":
        query = query.order_by(sort_col.desc())
    else:
        query = query.order_by(sort_col.asc())

    total = query.count()
    tasks = query.offset((page - 1) * limit).limit(limit).all()

    return {
        "items": [serialize_task(t) for t in tasks],
        "total": total,
        "page": page,
        "limit": limit,
        "pages": max(1, ceil(total / limit)) if total else 1,
    }


def _record_activity(
    db: Session,
    task_id: int,
    actor_id: int,
    action: str,
    old_value: Optional[str],
    new_value: Optional[str],
) -> None:
    db.add(
        ActivityLog(
            task_id=task_id,
            actor_id=actor_id,
            action=action,
            old_value=old_value,
            new_value=new_value,
        )
    )


def create_task(db: Session, payload: TaskCreate, current_user: User) -> TaskOut:
    project = db.query(Project).filter(Project.id == payload.project_id).first()
    if not project:
        raise NotFoundError("Project not found")

    if current_user.role == UserRole.PROJECT_MANAGER and project.manager_id != current_user.id:
        raise ForbiddenError("You can only create tasks in projects assigned to you")

    if payload.assignee_id is not None:
        assignee = db.query(User).filter(User.id == payload.assignee_id).first()
        if not assignee:
            raise BadRequestError("Assigned developer does not exist")

    task = Task(
        title=payload.title.strip(),
        description=payload.description.strip(),
        project_id=payload.project_id,
        assignee_id=payload.assignee_id,
        created_by=current_user.id,
        priority=payload.priority,
        status=payload.status,
        start_date=payload.start_date,
        due_date=payload.due_date,
    )
    db.add(task)
    db.flush()

    _record_activity(db, task.id, current_user.id, "TASK_CREATED", None, task.status.value)
    if task.assignee_id is not None:
        _record_activity(db, task.id, current_user.id, "ASSIGNEE_CHANGED", None, str(task.assignee_id))

    db.commit()
    refreshed = (
        db.query(Task)
        .options(selectinload(Task.project), selectinload(Task.assignee))
        .filter(Task.id == task.id)
        .first()
    )
    return serialize_task(refreshed)


def update_task(db: Session, task_id: int, payload: TaskUpdate, current_user: User) -> TaskOut:
    task = ensure_task_access(db, task_id, current_user)
    if current_user.role == UserRole.DEVELOPER:
        raise ForbiddenError("Developers can only update task status via the status endpoint")

    update_data = payload.model_dump(exclude_unset=True)
    new_start = update_data.get("start_date", task.start_date)
    new_due = update_data.get("due_date", task.due_date)
    if new_start and new_due and new_due < new_start:
        raise BadRequestError("due_date cannot be earlier than start_date")

    if "assignee_id" in update_data and update_data["assignee_id"] is not None:
        assignee = db.query(User).filter(User.id == update_data["assignee_id"]).first()
        if not assignee:
            raise BadRequestError("Assigned developer does not exist")

    old_status = task.status.value
    old_assignee = str(task.assignee_id) if task.assignee_id is not None else None

    for field, value in update_data.items():
        setattr(task, field, value)

    if "status" in update_data and task.status.value != old_status:
        _record_activity(db, task.id, current_user.id, "STATUS_CHANGED", old_status, task.status.value)

    new_assignee = str(task.assignee_id) if task.assignee_id is not None else None
    if "assignee_id" in update_data and new_assignee != old_assignee:
        _record_activity(db, task.id, current_user.id, "ASSIGNEE_CHANGED", old_assignee, new_assignee)

    db.commit()
    refreshed = (
        db.query(Task)
        .options(selectinload(Task.project), selectinload(Task.assignee))
        .filter(Task.id == task.id)
        .first()
    )
    return serialize_task(refreshed)


def update_task_status(db: Session, task_id: int, new_status: TaskStatus, current_user: User) -> TaskOut:
    task = ensure_task_access(db, task_id, current_user)

    if current_user.role == UserRole.DEVELOPER and new_status == TaskStatus.COMPLETED:
        raise ForbiddenError("Developers must submit tasks as 'In Review'; Project Managers mark tasks 'Completed'")

    old_status = task.status.value
    if old_status != new_status.value:
        task.status = new_status
        _record_activity(db, task.id, current_user.id, "STATUS_CHANGED", old_status, new_status.value)
        db.commit()

    refreshed = (
        db.query(Task)
        .options(selectinload(Task.project), selectinload(Task.assignee))
        .filter(Task.id == task.id)
        .first()
    )
    return serialize_task(refreshed)


def delete_task(db: Session, task_id: int, current_user: User) -> None:
    task = ensure_task_access(db, task_id, current_user)
    if current_user.role == UserRole.DEVELOPER:
        raise ForbiddenError("Developers cannot delete tasks")
    db.delete(task)
    db.commit()
