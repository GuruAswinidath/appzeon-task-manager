from datetime import date, timedelta
from tests.conftest import auth_headers, register_user_token


def test_task_lifecycle_comments_and_activity(client):
    admin_tok, _ = register_user_token(client, "Admin", "admin@appzeon.dev", "admin")
    pm_tok, pm = register_user_token(client, "PM", "pm@appzeon.dev", "project_manager")
    dev_tok, dev = register_user_token(client, "Dev", "dev@appzeon.dev", "developer")

    proj = client.post(
        "/api/v1/projects",
        json={"name": "Portal", "manager_id": pm["id"], "developer_ids": [dev["id"]]},
        headers=auth_headers(admin_tok),
    ).json()

    yesterday = (date.today() - timedelta(days=1)).isoformat()
    task_resp = client.post(
        "/api/v1/tasks",
        json={
            "title": "Build Login API",
            "description": "JWT endpoint",
            "project_id": proj["id"],
            "assignee_id": dev["id"],
            "priority": "High",
            "due_date": yesterday,
        },
        headers=auth_headers(pm_tok),
    )
    assert task_resp.status_code == 201
    task = task_resp.json()
    assert task["is_overdue"] is True

    # Developer moves task to In Progress and In Review
    r1 = client.patch(
        f"/api/v1/tasks/{task['id']}/status",
        json={"status": "In Progress"},
        headers=auth_headers(dev_tok),
    )
    assert r1.status_code == 200
    assert r1.json()["status"] == "In Progress"

    r2 = client.patch(
        f"/api/v1/tasks/{task['id']}/status",
        json={"status": "In Review"},
        headers=auth_headers(dev_tok),
    )
    assert r2.status_code == 200

    # PM approves task as Completed
    r3 = client.patch(
        f"/api/v1/tasks/{task['id']}/status",
        json={"status": "Completed"},
        headers=auth_headers(pm_tok),
    )
    assert r3.status_code == 200
    assert r3.json()["is_overdue"] is False

    # Developer posts a comment and PM responds
    c1 = client.post(
        f"/api/v1/tasks/{task['id']}/comments",
        json={"content": "Ready for review!"},
        headers=auth_headers(dev_tok),
    )
    assert c1.status_code == 201

    comments = client.get(f"/api/v1/tasks/{task['id']}/comments", headers=auth_headers(pm_tok))
    assert comments.status_code == 200
    assert len(comments.json()) == 1

    # Activity history recorded status changes
    activity = client.get(f"/api/v1/tasks/{task['id']}/activity", headers=auth_headers(pm_tok))
    assert activity.status_code == 200
    actions = [a["action"] for a in activity.json()]
    assert "TASK_CREATED" in actions
    assert "STATUS_CHANGED" in actions
