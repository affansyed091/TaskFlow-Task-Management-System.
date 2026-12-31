def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_create_and_list_task(client):
    created = client.post("/api/tasks", json={"title": "Finish cloud project", "description": "Deploy TaskFlow"})
    assert created.status_code == 201
    assert created.json["title"] == "Finish cloud project"
    listed = client.get("/api/tasks")
    assert len(listed.json) == 1
    assert listed.json[0]["description"] == "Deploy TaskFlow"


def test_update_and_delete_task(client):
    created = client.post("/api/tasks", json={"title": "Write tests"})
    task_id = created.json["id"]
    updated = client.patch(f"/api/tasks/{task_id}", json={"completed": True})
    assert updated.status_code == 200
    assert updated.json["completed"] == 1
    deleted = client.delete(f"/api/tasks/{task_id}")
    assert deleted.status_code == 200
    assert client.get("/api/tasks").json == []


def test_reject_empty_title(client):
    response = client.post("/api/tasks", json={"title": "  "})
    assert response.status_code == 400
