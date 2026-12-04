from tests.conftest import auth_headers, register_user_token


def test_project_crud_and_validation(client):
    admin_tok, _ = register_user_token(client, "Admin", "admin@appzeon.dev", "admin")
    pm_tok, pm = register_user_token(client, "PM", "pm@appzeon.dev", "project_manager")
    _, dev = register_user_token(client, "Dev", "dev@appzeon.dev", "developer")

    # Invalid date range rejected
    bad_dates = client.post(
        "/api/v1/projects",
        json={"name": "Bad Dates", "start_date": "2026-05-10", "end_date": "2026-05-01"},
        headers=auth_headers(admin_tok),
    )
    assert bad_dates.status_code == 422

    # Valid project creation
    created = client.post(
        "/api/v1/projects",
        json={
            "name": "Appzeon Core",
            "description": "Main platform",
            "status": "active",
            "start_date": "2026-05-01",
            "end_date": "2026-06-01",
            "manager_id": pm["id"],
            "developer_ids": [dev["id"]],
        },
        headers=auth_headers(admin_tok),
    )
    assert created.status_code == 201
    project = created.json()
    assert project["manager"]["id"] == pm["id"]
    assert len(project["developers"]) == 1

    # PM lists assigned projects
    listed = client.get("/api/v1/projects?search=Appzeon", headers=auth_headers(pm_tok))
    assert listed.status_code == 200
    assert listed.json()["total"] == 1

    # Admin updates project
    updated = client.patch(
        f"/api/v1/projects/{project['id']}",
        json={"status": "completed"},
        headers=auth_headers(admin_tok),
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "completed"
