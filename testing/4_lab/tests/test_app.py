import json
import sqlite3

import pytest

from lab4.app import create_app, export_tasks, init_db, load_tasks


@pytest.fixture
def resources(tmp_path):
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    app = create_app(db_path, export_path)
    return app.test_client(), db_path, export_path


def read_db(db_path):
    with sqlite3.connect(db_path) as connection:
        return connection.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()


def read_json(export_path):
    return json.loads(export_path.read_text(encoding="utf-8"))


# ---------- HTTP + SQLite + JSON ----------

def test_create_task(resources):
    client, db_path, export_path = resources

    response = client.post("/tasks", json={"title": "Вивчити pytest"})

    assert response.status_code == 201
    assert response.get_json() == {"id": 1, "title": "Вивчити pytest"}
    assert read_db(db_path) == [(1, "Вивчити pytest")]
    assert read_json(export_path) == [{"id": 1, "title": "Вивчити pytest"}]


def test_get_tasks(resources):
    client, _, _ = resources
    client.post("/tasks", json={"title": "Перше завдання"})
    client.post("/tasks", json={"title": "Друге завдання"})

    response = client.get("/tasks")

    assert response.status_code == 200
    assert [task["title"] for task in response.get_json()] == ["Перше завдання", "Друге завдання"]


def test_get_tasks_empty(resources):
    client, _, _ = resources
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.get_json() == []


def test_two_tasks_order_in_db(resources):
    client, db_path, _ = resources
    client.post("/tasks", json={"title": "Купити зошит"})
    client.post("/tasks", json={"title": "Здати лабораторну"})

    assert read_db(db_path) == [(1, "Купити зошит"), (2, "Здати лабораторну")]


@pytest.mark.parametrize("body", [{}, {"title": ""}, {"title": "   "}, {"name": "Без title"}])
def test_create_task_requires_title(resources, body):
    client, db_path, export_path = resources

    response = client.post("/tasks", json=body)

    assert response.status_code == 400
    assert "title" in response.get_json()["error"]
    assert read_db(db_path) == []
    assert not export_path.exists()


def test_create_task_not_json(resources):
    client, _, export_path = resources
    response = client.post("/tasks", data="просто текст")
    assert response.status_code == 400
    assert not export_path.exists()


def test_delete_task(resources):
    client, db_path, export_path = resources
    client.post("/tasks", json={"title": "Перше"})
    client.post("/tasks", json={"title": "Друге"})

    response = client.delete("/tasks/1")

    assert response.status_code == 200
    assert response.get_json() == {"deleted": 1}
    assert read_db(db_path) == [(2, "Друге")]
    assert read_json(export_path) == [{"id": 2, "title": "Друге"}]
    assert client.get("/tasks").get_json() == [{"id": 2, "title": "Друге"}]


def test_delete_unknown_task(resources):
    client, db_path, export_path = resources
    client.post("/tasks", json={"title": "Єдине"})

    response = client.delete("/tasks/99")

    assert response.status_code == 404
    assert read_db(db_path) == [(1, "Єдине")]
    assert read_json(export_path) == [{"id": 1, "title": "Єдине"}]


# ---------- SQLite + файлова система ----------

def test_export_empty_list(tmp_path):
    db_path = tmp_path / "tasks.db"
    export_path = tmp_path / "tasks.json"
    init_db(db_path)

    export_tasks(db_path, export_path)

    assert export_path.read_text(encoding="utf-8") == "[]"
    assert load_tasks(export_path) == []


def test_load_corrupted_json(tmp_path):
    export_path = tmp_path / "tasks.json"
    export_path.write_text('[{"id": 1, "title": ', encoding="utf-8")

    with pytest.raises(ValueError, match="пошкоджений"):
        load_tasks(export_path)


def test_export_and_load(resources):
    client, _, export_path = resources
    client.post("/tasks", json={"title": "Перевірити JSON"})

    assert load_tasks(export_path) == [{"id": 1, "title": "Перевірити JSON"}]
