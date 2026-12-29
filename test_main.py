from fastapi.testclient import TestClient

from main import Task, app, tasks

client = TestClient(app)
seed_tasks = [
    Task(id=1, title="Learn FastAPI", done=False),
    Task(id=2, title="Build a CRUD API", done=False),
    Task(id=3, title="Publish to GitHub", done=False),
]


def reset_tasks():
    tasks.clear()
    tasks.extend(Task.model_validate(task) for task in seed_tasks)


def setup_function():
    reset_tasks()


def test_root_and_health():
    assert client.get("/").status_code == 200
    assert client.get("/").json()["endpoints"] == ["/tasks"]
    assert client.get("/health").json() == {"status": "ok"}


def test_openapi_documents_api_error_statuses():
    paths = client.get("/openapi.json").json()["paths"]
    expected = {
        ("/tasks", "post"): {"201", "400"},
        ("/tasks/{task_id}", "get"): {"200", "400", "404"},
        ("/tasks/{task_id}", "put"): {"200", "400", "404"},
        ("/tasks/{task_id}", "delete"): {"204", "400", "404"},
    }

    for (path, method), statuses in expected.items():
        responses = paths[path][method]["responses"]
        assert statuses <= set(responses)
        assert "422" not in responses


def test_read_tasks_and_404():
    response = client.get("/tasks")
    assert response.status_code == 200
    assert len(response.json()) == 3

    response = client.get("/tasks/1")
    assert response.status_code == 200
    assert response.json()["title"] == "Learn FastAPI"

    response = client.get("/tasks/99")
    assert response.status_code == 404
    assert response.json() == {"error": "Task 99 not found"}


def test_create_validation_and_success():
    assert client.post("/tasks", json={}).status_code == 400
    assert client.post("/tasks", json={"title": "   "}).status_code == 400

    response = client.post("/tasks", json={"title": "Buy milk"})
    assert response.status_code == 201
    assert response.json() == {"id": 4, "title": "Buy milk", "done": False}


def test_update_and_delete():
    response = client.put("/tasks/1", json={"title": "Learn Python", "done": True})
    assert response.status_code == 200
    assert response.json() == {"id": 1, "title": "Learn Python", "done": True}

    assert client.put("/tasks/99", json={"done": True}).status_code == 404
    assert client.put("/tasks/1", json={}).status_code == 400

    response = client.delete("/tasks/1")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/tasks/1").status_code == 404
