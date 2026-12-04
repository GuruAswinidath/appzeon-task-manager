from tests.conftest import auth_headers, register_user_token


def test_dashboard_live_analytics(client):
    admin_tok, _ = register_user_token(client, "Admin", "admin@appzeon.dev", "admin")
    pm_tok, pm = register_user_token(client, "PM", "pm@appzeon.dev", "project_manager")
    dev_tok, dev = register_user_token(client, "Dev", "dev@appzeon.dev", "developer")

    proj = client.post(
        "/api/v1/projects",
        json={"name": "Analytics App", "manager_id": pm["id"], "developer_ids": [dev["id"]]},
        headers=auth_headers(admin_tok),
    ).json()

    t1 = client.post(
        "/api/v1/tasks",
        json={"title": "Task 1", "project_id": proj["id"], "assignee_id": dev["id"], "priority": "Critical"},
        headers=auth_headers(pm_tok),
    ).json()
    client.post(
        "/api/v1/tasks",
        json={"title": "Task 2", "project_id": proj["id"], "assignee_id": dev["id"], "priority": "Low"},
        headers=auth_headers(pm_tok),
    )
    client.patch(
        f"/api/v1/tasks/{t1['id']}/status",
        json={"status": "Completed"},
        headers=auth_headers(pm_tok),
    )

    admin_dash = client.get("/api/v1/dashboard/admin", headers=auth_headers(admin_tok))
    assert admin_dash.status_code == 200
    data = admin_dash.json()
    assert data["total_projects"] == 1
    assert data["total_tasks"] == 2
    assert data["completed_tasks"] == 1
    assert data["completion_percentage"] == 50.0

    dev_dash = client.get("/api/v1/dashboard/developer", headers=auth_headers(dev_tok))
    assert dev_dash.status_code == 200
    assert dev_dash.json()["total_tasks"] == 2
