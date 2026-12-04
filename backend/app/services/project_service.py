from math import ceil
from typing import List, Optional
from sqlalchemy.orm import Session, selectinload
from app.core.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.models.project import Project, ProjectMember, ProjectStatus
from app.models.user import User, UserRole
from app.schemas.project import ProjectCreate, ProjectOut, ProjectUpdate
from app.schemas.user import UserOut


def serialize_project(project: Project) -> ProjectOut:
    developers = [UserOut.model_validate(m.user) for m in project.members if m.user is not None]
    return ProjectOut(
        id=project.id,
        name=project.name,
        description=project.description,
        status=project.status,
        start_date=project.start_date,
        end_date=project.end_date,
        manager_id=project.manager_id,
        manager=UserOut.model_validate(project.manager) if project.manager else None,
        developers=developers,
        created_at=project.created_at,
        updated_at=project.updated_at,
    )


def ensure_project_access(db: Session, project_id: int, current_user: User) -> Project:
    """Fetch a project and enforce role-based + ownership access (IDOR protection)."""
    project = (
        db.query(Project)
        .options(
            selectinload(Project.manager),
            selectinload(Project.members).selectinload(ProjectMember.user),
        )
        .filter(Project.id == project_id)
        .first()
    )
    if not project:
        raise NotFoundError("Project not found")

    if current_user.role == UserRole.ADMIN:
        return project
    if current_user.role == UserRole.PROJECT_MANAGER and project.manager_id == current_user.id:
        return project
    if current_user.role == UserRole.DEVELOPER:
        is_member = any(m.user_id == current_user.id for m in project.members)
        if is_member:
            return project

    raise ForbiddenError("You do not have access to this project")


def list_projects(
    db: Session,
    current_user: User,
    search: Optional[str] = None,
    status_filter: Optional[ProjectStatus] = None,
    page: int = 1,
    limit: int = 10,
) -> dict:
    query = db.query(Project).options(
        selectinload(Project.manager),
        selectinload(Project.members).selectinload(ProjectMember.user),
    )

    if current_user.role == UserRole.PROJECT_MANAGER:
        query = query.filter(Project.manager_id == current_user.id)
    elif current_user.role == UserRole.DEVELOPER:
        query = query.join(ProjectMember).filter(ProjectMember.user_id == current_user.id)

    if search:
        query = query.filter(Project.name.ilike(f"%{search.strip()}%"))
    if status_filter:
        query = query.filter(Project.status == status_filter)

    total = query.count()
    projects = (
        query.order_by(Project.created_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    return {
        "items": [serialize_project(p) for p in projects],
        "total": total,
        "page": page,
        "limit": limit,
        "pages": max(1, ceil(total / limit)) if total else 1,
    }


def _validate_manager(db: Session, manager_id: Optional[int]) -> None:
    if manager_id is None:
        return
    manager = db.query(User).filter(User.id == manager_id).first()
    if not manager:
        raise BadRequestError("Assigned project manager does not exist")
    if manager.role not in (UserRole.PROJECT_MANAGER, UserRole.ADMIN):
        raise BadRequestError("Assigned manager must have Project Manager or Admin role")


def _sync_project_members(db: Session, project: Project, developer_ids: List[int]) -> None:
    db.query(ProjectMember).filter(ProjectMember.project_id == project.id).delete()
    if not developer_ids:
        return
    unique_ids = list(dict.fromkeys(developer_ids))
    devs = db.query(User).filter(User.id.in_(unique_ids)).all()
    if len(devs) != len(unique_ids):
        raise BadRequestError("One or more specified developer IDs do not exist")
    for dev in devs:
        db.add(ProjectMember(project_id=project.id, user_id=dev.id))


def create_project(db: Session, payload: ProjectCreate) -> ProjectOut:
    _validate_manager(db, payload.manager_id)
    project = Project(
        name=payload.name.strip(),
        description=payload.description.strip(),
        status=payload.status,
        start_date=payload.start_date,
        end_date=payload.end_date,
        manager_id=payload.manager_id,
    )
    db.add(project)
    db.flush()
    _sync_project_members(db, project, payload.developer_ids)
    db.commit()

    refreshed = (
        db.query(Project)
        .options(
            selectinload(Project.manager),
            selectinload(Project.members).selectinload(ProjectMember.user),
        )
        .filter(Project.id == project.id)
        .first()
    )
    return serialize_project(refreshed)


def update_project(db: Session, project_id: int, payload: ProjectUpdate) -> ProjectOut:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise NotFoundError("Project not found")

    if payload.manager_id is not None:
        _validate_manager(db, payload.manager_id)

    update_data = payload.model_dump(exclude_unset=True)
    new_start = update_data.get("start_date", project.start_date)
    new_end = update_data.get("end_date", project.end_date)
    if new_start and new_end and new_end < new_start:
        raise BadRequestError("end_date cannot be earlier than start_date")

    for field, value in update_data.items():
        setattr(project, field, value)

    db.commit()
    refreshed = (
        db.query(Project)
        .options(
            selectinload(Project.manager),
            selectinload(Project.members).selectinload(ProjectMember.user),
        )
        .filter(Project.id == project.id)
        .first()
    )
    return serialize_project(refreshed)


def update_project_members(db: Session, project_id: int, developer_ids: List[int]) -> ProjectOut:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise NotFoundError("Project not found")
    _sync_project_members(db, project, developer_ids)
    db.commit()

    refreshed = (
        db.query(Project)
        .options(
            selectinload(Project.manager),
            selectinload(Project.members).selectinload(ProjectMember.user),
        )
        .filter(Project.id == project.id)
        .first()
    )
    return serialize_project(refreshed)


def delete_project(db: Session, project_id: int) -> None:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise NotFoundError("Project not found")
    db.delete(project)
    db.commit()
