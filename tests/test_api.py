from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


def test_task_lifecycle():
    with TestClient(app) as client:

        def create(resource, **fields):
            response = client.post("/v1/" + resource, json=fields)
            assert response.status_code == 201, response.text
            row = response.json()
            assert client.get(f"/v1/{resource}/{row['id']}").json() == row
            assert row in client.get(f"/v1/{resource}").json()
            return row

        def delete(resource, row):
            url = f"/v1/{resource}/{row['id']}"
            result = client.delete(url)
            assert result.status_code == 204 and not result.content
            assert client.get(url).status_code == 404

        def patch(resource, row, **fields):
            response = client.patch(f"/v1/{resource}/{row['id']}", json=fields)
            assert response.status_code == 200
            assert fields.items() <= response.json().items()
            return response.json()

        assert client.get("/health").json() == {"status": "ok"}
        assert client.get("/docs").status_code == 200
        name = uuid4().hex
        project = create("projects", name=name)
        patch("projects", project, description="Homework")
        label = create("labels", name=name)
        patch("labels", label, color="#ffffff")
        assert client.post("/v1/labels", json={"name": name}).status_code == 409
        user = create("users", email=name + "@example.org", display_name="Author")
        assignee = create(
            "users", email=name + "2@example.org", display_name="Operator"
        )
        patch("users", user, role="admin")
        task = create(
            "tasks",
            project_id=project["id"],
            title="Read",
            label_id=label["id"],
            assignee_id=assignee["id"],
        )
        updated = patch("tasks", task, status="done")
        assert updated["updated_at"] > task["updated_at"]
        task_url = f"/v1/tasks/{task['id']}"
        assert client.patch(task_url, json={"title": None}).status_code == 422
        assert client.patch(task_url, json={"updated_at": "ignored"}).status_code == 422
        assert client.patch(task_url, json={"project_id": -1}).status_code == 409
        filters = {"project_id": project["id"], "status": "done"}
        assert client.get("/v1/tasks", params=filters).json() == [updated]
        assert (
            client.get("/v1/tasks", params={**filters, "status": "open"}).json() == []
        )
        fields = {"task_id": task["id"], "author_id": user["id"]}
        comment = create("comments", **fields, body="Review")
        edited = patch("comments", comment, body="Reviewed")
        assert client.get("/v1/comments", params={"task_id": task["id"]}).json() == [
            edited
        ]
        assert client.delete(f"/v1/users/{user['id']}").status_code == 409
        delete("users", assignee)
        delete("labels", label)
        row = client.get(task_url).json()
        assert row["assignee_id"] is None and row["label_id"] is None
        delete("comments", comment)
        comment = create("comments", **fields, body="Cascade")
        extra = create("tasks", title="Extra", project_id=project["id"])
        delete("tasks", extra)
        delete("projects", project)
        assert client.get(task_url).status_code == 404
        assert client.get(f"/v1/comments/{comment['id']}").status_code == 404
        delete("users", user)
