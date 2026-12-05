# Appzeon — Project & Team Management Platform

A full-stack project and team management platform built with **Next.js (React, JavaScript)**, **FastAPI (Python)**, **PostgreSQL**, and **JWT Authentication**. Designed to support role-based collaboration across **Admins**, **Project Managers**, and **Developers** with real-time database-driven analytics, task tracking, comments, and audit activity logs.

---

## Table of Contents

1. [Features & User Roles](#features--user-roles)
2. [Technology Stack](#technology-stack)
3. [Project Structure](#project-structure)
4. [Database Schema & Indexing Decisions](#database-schema--indexing-decisions)
5. [API Endpoints Overview](#api-endpoints-overview)
6. [Prerequisites](#prerequisites)
7. [Environment Setup](#environment-setup)
8. [Running & Stopping the Application](#running--stopping-the-application)
9. [Running Automated Tests](#running-automated-tests)
10. [API Documentation & Screenshots](#api-documentation--screenshots)

---

## Features & User Roles

Role-based access control (RBAC) is strictly enforced on the backend via FastAPI dependencies and ownership checks (preventing IDOR and unauthorized mutations).

| Role | Capabilities |
| :--- | :--- |
| **Admin** | Register/manage users, create/edit/delete projects, assign project managers, view all projects & tasks, monitor overall team performance and analytics. |
| **Project Manager** | View assigned projects, create & assign tasks to developers, set priorities/deadlines, monitor progress, review `In Review` tasks, and comment on tasks. |
| **Developer** | View assigned tasks, update task status (`Pending` → `In Progress` → `In Review`), add comments/progress updates, and view personal task statistics. |

### Core Modules
- **Authentication & Security**: JWT bearer authentication, bcrypt password hashing, protected frontend routes, backend RBAC dependencies, centralized exception handling, and IDOR protection.
- **Project Management**: Full CRUD, manager assignment, multi-developer membership, start/end dates, status tracking, search, and filtering.
- **Task Management**: Priorities (`Low`, `Medium`, `High`, `Critical`), statuses (`Pending`, `In Progress`, `In Review`, `Completed`), due dates, overdue detection, title search, filtering, and due-date sorting.
- **Comments & Activity History**: Threaded task comments and automatic audit logging for task status and assignment changes with actor and timestamp.
- **Role-Specific Dashboards**: Separate Admin, Project Manager, and Developer dashboards powered by live database queries with at least two visual charts (e.g., status distribution, priority breakdown / completion trends).

---

## Technology Stack

- **Frontend**: Next.js (App Router), React.js, HTML5, CSS3, JavaScript (ES6+)
- **Backend**: Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2.0, Uvicorn
- **Database**: PostgreSQL 15+ (with Alembic migrations)
- **Authentication**: JWT (`PyJWT` / `python-jose`) + `passlib[bcrypt]`
- **Testing**: `pytest`, `httpx` (`TestClient`)
- **Version Control**: Git & GitHub

---

## Project Structure

```text
Appzeon/
├── .env.example                  # Root environment template for start.sh & services
├── .gitignore                    # Git ignore rules (venv, node_modules, .env, .pids)
├── README.md                     # Project documentation, setup, and indexing guide
├── start.sh                      # One-command startup script (FastAPI + Next.js)
├── stop.sh                       # Graceful shutdown script for all started services
│
├── backend/
│   ├── .env.example              # Backend environment variables template
│   ├── requirements.txt          # Pinned Python dependencies
│   ├── alembic.ini               # Alembic database migration configuration
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/             # Database migration scripts
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py               # FastAPI app entrypoint, CORS, exception handlers, routers
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py         # Settings management via pydantic-settings
│   │   │   ├── database.py       # SQLAlchemy engine, session factory, Base
│   │   │   ├── security.py       # Password hashing (bcrypt) & JWT creation/decoding
│   │   │   └── exceptions.py     # Custom exception classes & global handlers
│   │   ├── dependencies/
│   │   │   ├── __init__.py
│   │   │   └── auth.py           # get_current_user & require_roles RBAC dependencies
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py           # User model (id, name, email, password_hash, role, is_active)
│   │   │   ├── project.py        # Project & ProjectMember association models
│   │   │   ├── task.py           # Task model (priority, status, dates, assignee, project)
│   │   │   ├── comment.py        # Comment model (task_id, author_id, content)
│   │   │   └── activity_log.py   # ActivityLog model (task_id, actor_id, action, details)
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── common.py         # Pagination & standard response schemas
│   │   │   ├── auth.py           # Login, Register, Token schemas
│   │   │   ├── user.py           # UserCreate, UserUpdate, UserOut
│   │   │   ├── project.py        # ProjectCreate, ProjectUpdate, ProjectOut
│   │   │   ├── task.py           # TaskCreate, TaskUpdate, TaskStatusUpdate, TaskOut
│   │   │   ├── comment.py        # CommentCreate, CommentOut
│   │   │   ├── activity_log.py   # ActivityLogOut
│   │   │   └── dashboard.py      # Role-specific analytics response schemas
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py           # /api/v1/auth/* (login, register, me)
│   │   │   ├── users.py          # /api/v1/users/* (Admin user management)
│   │   │   ├── projects.py       # /api/v1/projects/* (CRUD, assign manager/devs)
│   │   │   ├── tasks.py          # /api/v1/tasks/* (CRUD, status, filter, sort)
│   │   │   ├── comments.py       # /api/v1/tasks/{task_id}/comments
│   │   │   ├── activity.py       # /api/v1/tasks/{task_id}/activity
│   │   │   └── dashboard.py      # /api/v1/dashboard/{admin|manager|developer}
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── auth_service.py
│   │       ├── project_service.py
│   │       ├── task_service.py   # Includes automatic activity log recording
│   │       └── dashboard_service.py
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py           # Test DB setup, fixtures, auth token helpers
│       ├── test_auth.py          # Login, registration, invalid credentials
│       ├── test_rbac.py          # Role enforcement & IDOR prevention tests
│       ├── test_projects.py      # Project CRUD & member assignment tests
│       ├── test_tasks.py         # Task CRUD, status transitions, overdue, validation
│       └── test_dashboard.py     # Live DB analytics accuracy tests
│
└── frontend/
    ├── .env.example              # Frontend environment variables template
    ├── package.json              # Next.js dependencies and scripts
    ├── package-lock.json         # Locked dependency tree
    ├── next.config.mjs           # Next.js configuration
    └── src/
        ├── app/
        │   ├── layout.js         # Root layout & global styles
        │   ├── page.js           # Landing / role-based redirect
        │   ├── login/
        │   │   └── page.js       # Login page
        │   ├── register/
        │   │   └── page.js       # Registration page
        │   ├── dashboard/
        │   │   ├── admin/
        │   │   │   └── page.js   # Admin dashboard + charts
        │   │   ├── manager/
        │   │   │   └── page.js   # Project Manager dashboard + charts
        │   │   └── developer/
        │   │       └── page.js   # Developer dashboard + charts
        │   ├── users/
        │   │   └── page.js       # Admin user management page
        │   ├── projects/
        │   │   ├── page.js       # Project listing, search, filter, create modal
        │   │   └── [id]/
        │   │       └── page.js   # Project details, assigned team, project tasks
        │   ├── tasks/
        │   │   ├── page.js       # Task listing, search, filter, sort, pagination
        │   │   └── [id]/
        │   │       └── page.js   # Task details, status update, comments, activity log
        │   └── profile/
        │       └── page.js       # User profile & account info page
        ├── components/
        │   ├── layout/
        │   │   ├── Navbar.jsx
        │   │   ├── Sidebar.jsx
        │   │   └── ProtectedRoute.jsx
        │   ├── common/
        │   │   ├── LoadingSpinner.jsx
        │   │   ├── EmptyState.jsx
        │   │   ├── ErrorBanner.jsx
        │   │   ├── Pagination.jsx
        │   │   └── StatusBadge.jsx
        │   ├── charts/
        │   │   ├── TaskStatusChart.jsx
        │   │   └── TaskPriorityChart.jsx
        │   ├── projects/
        │   │   ├── ProjectCard.jsx
        │   │   └── ProjectFormModal.jsx
        │   └── tasks/
        │       ├── TaskTable.jsx
        │       ├── TaskFormModal.jsx
        │       ├── CommentSection.jsx
        │       └── ActivityTimeline.jsx
        ├── context/
        │   └── AuthContext.jsx   # JWT session state, login/logout, current user
        ├── services/
        │   └── api.js            # Fetch/Axios client with JWT header & error handling
        └── styles/
            └── globals.css       # Responsive CSS3 styling & design tokens
```

---

## Database Schema & Indexing Decisions

### Entities & Relationships
- **`users`**: `id` (PK), `name`, `email` (Unique), `password_hash`, `role` (`admin` | `project_manager` | `developer`), `is_active`, `created_at`, `updated_at`.
- **`projects`**: `id` (PK), `name`, `description`, `status` (`planned` | `active` | `completed` | `on_hold`), `start_date`, `end_date`, `manager_id` (FK → `users.id`), `created_at`, `updated_at`.
- **`project_members`**: `project_id` (PK, FK → `projects.id`), `user_id` (PK, FK → `users.id`), `joined_at`. (Supports assigning multiple developers to a project.)
- **`tasks`**: `id` (PK), `title`, `description`, `project_id` (FK → `projects.id`), `assignee_id` (FK → `users.id`), `created_by` (FK → `users.id`), `priority` (`Low` | `Medium` | `High` | `Critical`), `status` (`Pending` | `In Progress` | `In Review` | `Completed`), `start_date`, `due_date`, `created_at`, `updated_at`.
- **`comments`**: `id` (PK), `task_id` (FK → `tasks.id`), `author_id` (FK → `users.id`), `content`, `created_at`.
- **`activity_logs`**: `id` (PK), `task_id` (FK → `tasks.id`), `actor_id` (FK → `users.id`), `action` (e.g., `STATUS_CHANGED`, `ASSIGNEE_CHANGED`), `old_value`, `new_value`, `created_at`.

### Indexing Decisions
1. **`users.email` (Unique B-Tree Index)**: Login and registration always look up users by email; a unique index enforces uniqueness at the database level and guarantees $O(\log n)$ lookup time.
2. **`users.role` (B-Tree Index)**: Admin user-management filters and manager/developer dropdown queries filter frequently by role.
3. **`projects.manager_id` & `projects.status` (B-Tree Indexes)**: Project Managers view only their assigned projects (`WHERE manager_id = :id`), and project listings filter by status.
4. **`tasks(project_id, status)` & `tasks(assignee_id, status)` (Composite B-Tree Indexes)**:
   - Project Managers and Admins frequently filter tasks within a project by status.
   - Developers frequently query their own tasks (`WHERE assignee_id = :id`) and dashboard aggregations group by `status`.
   - Composite indexes satisfy both single-column prefix filters (`project_id` or `assignee_id`) and combined `(owner, status)` queries without extra index overhead.
5. **`tasks.due_date` (B-Tree Index)**: Task listings support sorting by `due_date`, and dashboard analytics calculate overdue tasks (`WHERE due_date < NOW() AND status != 'Completed'`).
6. **`tasks.priority` (B-Tree Index)**: Supports task filtering by priority (`Low`, `Medium`, `High`, `Critical`).
7. **`comments(task_id, created_at)` & `activity_logs(task_id, created_at)` (Composite Indexes)**: Task detail pages load comments and activity history chronologically for a specific `task_id`; indexing `(task_id, created_at)` enables fast index-ordered scans without in-memory sorting.

---

## API Endpoints Overview

Full interactive documentation is available via Swagger UI at `http://localhost:8000/docs` and ReDoc at `http://localhost:8000/redoc`.

| Group | Endpoints |
| :--- | :--- |
| **Auth** | `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me` |
| **Users** | `GET /api/v1/users`, `POST /api/v1/users`, `PATCH /api/v1/users/{id}`, `DELETE /api/v1/users/{id}` |
| **Projects** | `GET /api/v1/projects`, `POST /api/v1/projects`, `GET /api/v1/projects/{id}`, `PATCH /api/v1/projects/{id}`, `DELETE /api/v1/projects/{id}`, `PUT /api/v1/projects/{id}/members` |
| **Tasks** | `GET /api/v1/tasks`, `POST /api/v1/tasks`, `GET /api/v1/tasks/{id}`, `PATCH /api/v1/tasks/{id}`, `PATCH /api/v1/tasks/{id}/status`, `DELETE /api/v1/tasks/{id}` |
| **Comments & Activity** | `GET /api/v1/tasks/{id}/comments`, `POST /api/v1/tasks/{id}/comments`, `GET /api/v1/tasks/{id}/activity` |
| **Dashboard** | `GET /api/v1/dashboard/admin`, `GET /api/v1/dashboard/manager`, `GET /api/v1/dashboard/developer` |

---

## Prerequisites

- **Python**: 3.11 or higher
- **Node.js**: 18.x or higher (with `npm`)
- **PostgreSQL**: 15 or higher (running locally or via Docker)
- **Bash shell**: Git Bash / WSL on Windows, or native Bash on macOS/Linux (for `start.sh` and `stop.sh`)

---

## Environment Setup

1. **Clone the repository**:
   ```bash
   git clone <your-github-repo-url>
   cd Appzeon
   ```

2. **Configure environment variables**:
   ```bash
   cp .env.example .env
   cp backend/.env.example backend/.env
   cp frontend/.env.example frontend/.env.local
   ```
   Update `backend/.env` with your PostgreSQL connection string (`DATABASE_URL`) and a strong `JWT_SECRET_KEY`.

3. **Backend setup**:
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate   # On Windows Git Bash: source venv/Scripts/activate
   pip install -r requirements.txt
   alembic upgrade head
   cd ..
   ```

4. **Frontend setup**:
   ```bash
   cd frontend
   npm install
   cd ..
   ```

### Ports
- **Frontend (Next.js)**: `http://localhost:3000`
- **Backend (FastAPI)**: `http://localhost:8000`
- **Swagger API Docs**: `http://localhost:8000/docs`

---

## Running & Stopping the Application

Make the scripts executable (first time on Linux/macOS):
```bash
chmod +x start.sh stop.sh
```

### Start All Services
```bash
./start.sh
```
`start.sh` validates environment files and dependencies, starts the FastAPI backend (`uvicorn`) and Next.js frontend (`npm run dev` / `npm start`), stores their PIDs safely, and keeps both services available.

### Stop All Services
```bash
./stop.sh
```
`stop.sh` gracefully terminates only the backend and frontend process trees started by `start.sh` and cleans up PID files without affecting unrelated system processes.

---

## Running Automated Tests

Run the FastAPI backend test suite with `pytest`:
```bash
cd backend
pytest -v
```
Tests cover authentication, RBAC enforcement, IDOR prevention, project CRUD, task CRUD & assignment, input validation, and dashboard analytics.

---

## API Documentation & Screenshots

- **GitHub Repository**: https://github.com/GuruAswinidath/appzeon-task-manager
- **Swagger UI**: `http://localhost:8000/docs`
- **Demo Video**: [Appzeon Demo Video (Google Drive)](https://drive.google.com/file/d/1QWZwjUM23Ux2cKuJvcIlPgUHahWheeSM/view)
- **Screenshots PDF (16 Pages)**: [appzeon_screenshots.pdf](docs/appzeon_screenshots.pdf) — covers Login, Admin, Project Manager, and Developer dashboards, User Management, Projects, Tasks, Task Details, Profile, and Swagger UI.
