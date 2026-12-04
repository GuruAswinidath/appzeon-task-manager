from typing import List
from pydantic import BaseModel


class ChartItem(BaseModel):
    label: str
    count: int


class DashboardStats(BaseModel):
    role: str
    total_projects: int
    total_tasks: int
    pending_tasks: int
    in_progress_tasks: int
    in_review_tasks: int
    completed_tasks: int
    overdue_tasks: int
    completion_percentage: float
    status_breakdown: List[ChartItem]
    priority_breakdown: List[ChartItem]
