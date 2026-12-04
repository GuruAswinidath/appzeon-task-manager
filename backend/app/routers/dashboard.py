from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.dependencies.auth import require_roles
from app.models.user import User, UserRole
from app.schemas.dashboard import DashboardStats
from app.services import dashboard_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard Analytics"])


@router.get("/admin", response_model=DashboardStats)
def admin_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    return dashboard_service.get_dashboard_stats(db, current_user, "admin")


@router.get("/manager", response_model=DashboardStats)
def manager_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.PROJECT_MANAGER, UserRole.ADMIN)),
):
    return dashboard_service.get_dashboard_stats(db, current_user, "project_manager")


@router.get("/developer", response_model=DashboardStats)
def developer_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.DEVELOPER, UserRole.PROJECT_MANAGER, UserRole.ADMIN)),
):
    return dashboard_service.get_dashboard_stats(db, current_user, "developer")
