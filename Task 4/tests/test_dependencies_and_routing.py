from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def headers(user_id, role="user"):
    return {
        "X-User-Id": str(user_id),
        "X-User-Role": role
    }


def clear_storage():
    storage["tasks"].clear()
    storage["next_id"] = 1


def test_users_me():
    response = client.get(
        "/users/me",
        headers=headers(10)
    )

    assert response.status_code == 200
    assert response.json()["id"] == 10


def test_missing_user_id():
    response = client.get("/users/me")

    assert response.status_code == 401


def test_user_cannot_access_admin():
    response = client.get(
        "/admin/stats",
        headers=headers(1)
    )

    assert response.status_code == 403


def test_admin_gets_stats():
    clear_storage()

    client.post(
        "/tasks",
        headers=headers(1),
        json={
            "title": "Task",
            "description": "",
            "status": "todo",
            "priority": 1
        }
    )

    response = client.get(
        "/admin/stats",
        headers=headers(99, "admin")
    )

    data = response.json()

    assert response.status_code == 200
    assert data["total_tasks"] == 1
    assert data["by_status"]["todo"] == 1


def test_user_cannot_delete_foreign_task():
    clear_storage()

    response = client.post(
        "/tasks",
        headers=headers(1),
        json={
            "title": "Task",
            "description": "",
            "status": "todo",
            "priority": 1
        }
    )

    task_id = response.json()["id"]

    delete_response = client.delete(
        f"/tasks/{task_id}",
        headers=headers(2)
    )

    assert delete_response.status_code == 404


def test_admin_can_delete_foreign_task():
    clear_storage()

    response = client.post(
        "/tasks",
        headers=headers(1),
        json={
            "title": "Task",
            "description": "",
            "status": "todo",
            "priority": 1
        }
    )

    task_id = response.json()["id"]

    delete_response = client.delete(
        f"/admin/tasks/{task_id}",
        headers=headers(99, "admin")
    )

    assert delete_response.status_code == 204


def test_swagger_tags():
    response = client.get("/openapi.json")

    data = response.json()

    tags = []

    for path in data["paths"].values():
        for method in path.values():
            tags.extend(method.get("tags", []))

    assert "tasks" in tags
    assert "users" in tags
    assert "admin" in tags