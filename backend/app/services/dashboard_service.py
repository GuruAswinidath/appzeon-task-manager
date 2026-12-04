from datetime import date
from sqlalchemy.orm import Session
from app.models.project import Project, ProjectMember
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User, UserRole
from app.schemas.dashboard import ChartItem, DashboardStats


def get_dashboard_stats(db: Session, current_user: User, role_view: str) -> DashboardStats:
    """Compute real-time dashboard analytics from database records."""
    project_query = db.query(Project)
    task_query = db.query(Task)

    if current_user.role == UserRole.PROJECT_MANAGER:
        project_query = project_query.filter(Project.manager_id == current_user.id)
        task_query = task_query.join(Project).filter(Project.manager_id == current_user.id)
    elif current_user.role == UserRole.DEVELOPER:
        project_query = project_query.join(ProjectMember).filter(ProjectMember.user_id == current_user.id)
        task_query = task_query.filter(Task.assignee_id == current_user.id)

    total_projects = project_query.count()
    tasks = task_query.all()
    total_tasks = len(tasks)

    today = date.today()
    pending = sum(1 for t in tasks if t.status == TaskStatus.PENDING)
    in_progress = sum(1 for t in tasks if t.status == TaskStatus.IN_PROGRESS)
    in_review = sum(1 for t in tasks if t.status == TaskStatus.IN_REVIEW)
    completed = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
    overdue = sum(
        1 for t in tasks if t.due_date is not None and t.due_date < today and t.status != TaskStatus.COMPLETED
    )
    completion_pct = round((completed / total_tasks) * 100, 1) if total_tasks > 0 else 0.0

    status_breakdown = [
        ChartItem(label=TaskStatus.PENDING.value, count=pending),
        ChartItem(label=TaskStatus.IN_PROGRESS.value, count=in_progress),
        ChartItem(label=TaskStatus.IN_REVIEW.value, count=in_review),
        ChartItem(label=TaskStatus.COMPLETED.value, count=completed),
    ]
    priority_breakdown = [
        ChartItem(label=p.value, count=sum(1 for t in tasks if t.priority == p))
        for p in TaskPriority
    ]

    return DashboardStats(
        role=role_view,
        total_projects=total_projects,
        total_tasks=total_tasks,
        pending_tasks=pending,
        in_progress_tasks=in_progress,
        in_review_tasks=in_review,
        completed_tasks=completed,
        overdue_tasks=overdue,
        completion_percentage=completion_pct,
        status_breakdown=status_breakdown,
        priority_breakdown=priority_breakdown,
    )
