"""Idempotent seed script to populate sample users, projects, tasks, comments, and activity logs."""

from datetime import date, timedelta
from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models import (
    ActivityLog,
    Comment,
    Project,
    ProjectMember,
    ProjectStatus,
    Task,
    TaskPriority,
    TaskStatus,
    User,
    UserRole,
)


def get_or_create_user(db, name: str, email: str, password: str, role: UserRole) -> User:
    user = db.query(User).filter(User.email == email.lower()).first()
    if user:
        return user
    user = User(
        name=name,
        email=email.lower(),
        password_hash=hash_password(password),
        role=role,
        is_active=True,
    )
    db.add(user)
    db.flush()
    return user


def get_or_create_project(
    db,
    name: str,
    description: str,
    status: ProjectStatus,
    start_date: date,
    end_date: date,
    manager: User,
    developers: list[User],
) -> Project:
    project = db.query(Project).filter(Project.name == name).first()
    if project:
        return project
    project = Project(
        name=name,
        description=description,
        status=status,
        start_date=start_date,
        end_date=end_date,
        manager_id=manager.id,
    )
    db.add(project)
    db.flush()
    for dev in developers:
        db.add(ProjectMember(project_id=project.id, user_id=dev.id))
    db.flush()
    return project


def get_or_create_task(
    db,
    title: str,
    description: str,
    project: Project,
    assignee: User,
    creator: User,
    priority: TaskPriority,
    status: TaskStatus,
    start_date: date,
    due_date: date,
    comment_text: str | None = None,
) -> Task:
    task = (
        db.query(Task)
        .filter(Task.title == title, Task.project_id == project.id)
        .first()
    )
    if task:
        return task
    task = Task(
        title=title,
        description=description,
        project_id=project.id,
        assignee_id=assignee.id,
        created_by=creator.id,
        priority=priority,
        status=status,
        start_date=start_date,
        due_date=due_date,
    )
    db.add(task)
    db.flush()

    db.add(
        ActivityLog(
            task_id=task.id,
            actor_id=creator.id,
            action="TASK_CREATED",
            old_value=None,
            new_value=status.value,
        )
    )
    db.add(
        ActivityLog(
            task_id=task.id,
            actor_id=creator.id,
            action="ASSIGNEE_CHANGED",
            old_value=None,
            new_value=str(assignee.id),
        )
    )
    if comment_text:
        db.add(Comment(task_id=task.id, author_id=assignee.id, content=comment_text))
    return task


def run_seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Users across all roles
        admin = get_or_create_user(db, "Admin User", "admin@appzeon.com", "Admin@123", UserRole.ADMIN)
        pm1 = get_or_create_user(db, "Sarah Manager", "pm@appzeon.com", "Manager@123", UserRole.PROJECT_MANAGER)
        pm2 = get_or_create_user(db, "David Lead", "pm2@appzeon.com", "Manager@123", UserRole.PROJECT_MANAGER)

        dev1 = get_or_create_user(db, "Alex Developer", "dev@appzeon.com", "Dev@123", UserRole.DEVELOPER)
        dev2 = get_or_create_user(db, "Priya Engineer", "priya@appzeon.com", "Dev@123", UserRole.DEVELOPER)
        dev3 = get_or_create_user(db, "Rahul Backend", "rahul@appzeon.com", "Dev@123", UserRole.DEVELOPER)

        today = date.today()

        # Projects
        p1 = get_or_create_project(
            db,
            name="Appzeon Platform v1",
            description="Core project & team management web application",
            status=ProjectStatus.ACTIVE,
            start_date=today - timedelta(days=14),
            end_date=today + timedelta(days=30),
            manager=pm1,
            developers=[dev1, dev2],
        )
        p2 = get_or_create_project(
            db,
            name="Mobile Companion API",
            description="REST endpoints and push notification service for mobile clients",
            status=ProjectStatus.ACTIVE,
            start_date=today - timedelta(days=10),
            end_date=today + timedelta(days=45),
            manager=pm2,
            developers=[dev2, dev3],
        )
        p3 = get_or_create_project(
            db,
            name="Q4 Infrastructure Upgrade",
            description="Database indexing, CI/CD pipelines, and monitoring setup",
            status=ProjectStatus.PLANNED,
            start_date=today + timedelta(days=5),
            end_date=today + timedelta(days=60),
            manager=pm1,
            developers=[dev1, dev3],
        )

        # Tasks covering Critical, High, Medium, Low & all statuses + overdue items
        sample_tasks = [
            (
                "Fix Production Token Expiry Bug",
                "Resolve edge case where refresh flow fails on clock skew",
                p1, dev1, pm1, TaskPriority.CRITICAL, TaskStatus.IN_PROGRESS,
                today - timedelta(days=6), today - timedelta(days=1),
                "Investigating JWT leeway parameter now."
            ),
            (
                "Enforce IDOR Checks on Task Comments",
                "Ensure developers cannot read comments from unassigned tasks",
                p1, dev2, pm1, TaskPriority.HIGH, TaskStatus.IN_REVIEW,
                today - timedelta(days=5), today + timedelta(days=2),
                "Submitted PR and unit tests for review."
            ),
            (
                "Design Project Detail Page Layout",
                "Responsive grid for team members and project tasks",
                p1, dev2, pm1, TaskPriority.MEDIUM, TaskStatus.COMPLETED,
                today - timedelta(days=12), today - timedelta(days=3),
                "Completed and verified on desktop and mobile."
            ),
            (
                "Update README Screenshots",
                "Capture screenshots of dashboards and task detail view",
                p1, dev1, pm1, TaskPriority.LOW, TaskStatus.PENDING,
                today, today + timedelta(days=7),
                None
            ),
            (
                "Implement Push Notification Webhook",
                "Async webhook worker for task assignment alerts",
                p2, dev3, pm2, TaskPriority.CRITICAL, TaskStatus.PENDING,
                today - timedelta(days=4), today - timedelta(days=2),
                None
            ),
            (
                "Optimize Task Listing Pagination Query",
                "Use composite index on (project_id, status) for fast filtering",
                p2, dev2, pm2, TaskPriority.HIGH, TaskStatus.COMPLETED,
                today - timedelta(days=9), today - timedelta(days=1),
                "Verified query plan with composite index."
            ),
            (
                "Add Priority Filter Dropdown",
                "Filter tasks by Low, Medium, High, and Critical on /tasks",
                p2, dev3, pm2, TaskPriority.MEDIUM, TaskStatus.IN_PROGRESS,
                today - timedelta(days=2), today + timedelta(days=4),
                "UI wired up; testing sort + filter combination."
            ),
            (
                "Configure Alembic Migration Baseline",
                "Document migration steps for PostgreSQL environments",
                p3, dev3, pm1, TaskPriority.LOW, TaskStatus.IN_REVIEW,
                today - timedelta(days=3), today + timedelta(days=10),
                "Ready for PM sign-off."
            ),
            (
                "Set Up GitHub Actions CI Workflow",
                "Run pytest and next build on every pull request",
                p3, dev1, pm1, TaskPriority.HIGH, TaskStatus.COMPLETED,
                today - timedelta(days=7), today - timedelta(days=2),
                "CI pipeline passing on main branch."
            ),
        ]

        for t in sample_tasks:
            get_or_create_task(db, *t)

        db.commit()
        print("Sample data seeded successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
