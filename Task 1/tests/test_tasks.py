from fastapi.testclient import TestClient

from app.main import app, tasks

client = TestClient(app)


def auth_headers(user_id=10):
    return {"X-User-Id": str(user_id)}


def clear_tasks():
    tasks.clear()


def test_create_task():
    clear_tasks()

    response = client.post(
        "/tasks",
        headers=auth_headers(),
        json={
            "title": "Test task",
            "description": "Test description",
            "status": "todo",
            "priority": 3
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "Test task"
    assert data["owner_id"] == 10


def test_title_too_short():
    clear_tasks()

    response = client.post(
        "/tasks",
        headers=auth_headers(),
        json={
            "title": "ab",
            "description": "desc",
            "status": "todo",
            "priority": 2
        }
    )

    assert response.status_code == 422


def test_missing_header():
    clear_tasks()

    response = client.post(
        "/tasks",
        json={
            "title": "Valid title",
            "description": "desc",
            "status": "todo",
            "priority": 2
        }
    )

    assert response.status_code == 422


def test_user_sees_only_own_tasks():
    clear_tasks()

    client.post(
        "/tasks",
        headers=auth_headers(1),
        json={
            "title": "User1 task",
            "description": "",
            "status": "todo",
            "priority": 1
        }
    )

    client.post(
        "/tasks",
        headers=auth_headers(2),
        json={
            "title": "User2 task",
            "description": "",
            "status": "done",
            "priority": 5
        }
    )

    response = client.get(
        "/tasks",
        headers=auth_headers(1)
    )

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "User1 task"


def test_filter_tasks():
    clear_tasks()

    client.post(
        "/tasks",
        headers=auth_headers(),
        json={
            "title": "Task1",
            "description": "",
            "status": "todo",
            "priority": 2
        }
    )

    client.post(
        "/tasks",
        headers=auth_headers(),
        json={
            "title": "Task2",
            "description": "",
            "status": "done",
            "priority": 5
        }
    )

    response = client.get(
        "/tasks?status=done&min_priority=4",
        headers=auth_headers()
    )

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "Task2"


def test_update_status():
    clear_tasks()

    create_response = client.post(
        "/tasks",
        headers=auth_headers(),
        json={
            "title": "Task",
            "description": "",
            "status": "todo",
            "priority": 1
        }
    )

    task_id = create_response.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}/status",
        headers=auth_headers(),
        json={
            "status": "done"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_or_missing_task():
    clear_tasks()

    create_response = client.post(
        "/tasks",
        headers=auth_headers(1),
        json={
            "title": "Private task",
            "description": "",
            "status": "todo",
            "priority": 1
        }
    )

    task_id = create_response.json()["id"]

    response = client.get(
        f"/tasks/{task_id}",
        headers=auth_headers(2)
    )

    assert response.status_code == 404


def test_delete_task():
    clear_tasks()

    create_response = client.post(
        "/tasks",
        headers=auth_headers(),
        json={
            "title": "Delete me",
            "description": "",
            "status": "todo",
            "priority": 1
        }
    )

    task_id = create_response.json()["id"]

    response = client.delete(
        f"/tasks/{task_id}",
        headers=auth_headers()
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/tasks/{task_id}",
        headers=auth_headers()
    )

    assert get_response.status_code == 404


def test_health():
    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"