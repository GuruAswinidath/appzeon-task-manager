from tests.conftest import auth_headers, register_user_token


def test_rbac_and_idor_prevention(client):
    admin_tok, _ = register_user_token(client, "Admin", "admin@appzeon.dev", "admin")
    pm1_tok, pm1 = register_user_token(client, "PM One", "pm1@appzeon.dev", "project_manager")
    pm2_tok, _ = register_user_token(client, "PM Two", "pm2@appzeon.dev", "project_manager")
    dev1_tok, dev1 = register_user_token(client, "Dev One", "dev1@appzeon.dev", "developer")
    dev2_tok, _ = register_user_token(client, "Dev Two", "dev2@appzeon.dev", "developer")

    # Developer cannot create a project
    dev_proj = client.post(
        "/api/v1/projects",
        json={"name": "Unauthorized Project", "manager_id": pm1["id"]},
        headers=auth_headers(dev1_tok),
    )
    assert dev_proj.status_code == 403

    # Admin creates project assigned to PM1 and Dev1
    proj_resp = client.post(
        "/api/v1/projects",
        json={"name": "Alpha", "manager_id": pm1["id"], "developer_ids": [dev1["id"]]},
        headers=auth_headers(admin_tok),
    )
    assert proj_resp.status_code == 201
    project_id = proj_resp.json()["id"]

    # PM2 cannot access PM1's project (IDOR check)
    idor_proj = client.get(f"/api/v1/projects/{project_id}", headers=auth_headers(pm2_tok))
    assert idor_proj.status_code == 403

    # PM1 creates a task assigned to Dev1
    task_resp = client.post(
        "/api/v1/tasks",
        json={"title": "Private Task", "project_id": project_id, "assignee_id": dev1["id"]},
        headers=auth_headers(pm1_tok),
    )
    assert task_resp.status_code == 201
    task_id = task_resp.json()["id"]

    # Dev2 cannot access Dev1's task by modifying task ID (IDOR check)
    idor_task = client.get(f"/api/v1/tasks/{task_id}", headers=auth_headers(dev2_tok))
    assert idor_task.status_code == 403

    # Dev1 cannot mark task Completed directly (must submit as In Review)
    complete_resp = client.patch(
        f"/api/v1/tasks/{task_id}/status",
        json={"status": "Completed"},
        headers=auth_headers(dev1_tok),
    )
    assert complete_resp.status_code == 403
