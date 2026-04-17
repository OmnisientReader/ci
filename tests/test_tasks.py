from fastapi.testclient import TestClient


def test_create_task_and_display_on_index(tmp_path, monkeypatch):
    db_file = tmp_path / "task_tracker_test.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")

    from app.main import create_app

    client = TestClient(create_app())
    response = client.post(
        "/tasks",
        data={
            "title": "Купить молоко",
            "description": "2 литра",
            "is_done": "on",
        },
        follow_redirects=False,
    )

    assert response.status_code == 303

    index_page = client.get("/")
    assert index_page.status_code == 200
    assert "Купить молоко" in index_page.text
    assert "2 литра" in index_page.text
    assert "Выполнена" in index_page.text
