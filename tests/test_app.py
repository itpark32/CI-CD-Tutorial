from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_health_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert "environment" in response.json()


def test_app_config_exposes_runtime_values() -> None:
    response = client.get("/app-config.js")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/javascript")
    assert "window.APP_CONFIG" in response.text
    assert "apiBaseUrl" in response.text
    assert "appEnv" in response.text


def test_create_lead_success(monkeypatch) -> None:
    calls: list[dict[str, str]] = []

    def fake_send(name: str, contact: str, comment: str) -> None:
        calls.append(
            {
                "name": name,
                "contact": contact,
                "comment": comment,
            }
        )

    monkeypatch.setattr("backend.main.send_telegram_notification", fake_send)

    response = client.post(
        "/api/lead",
        json={
            "name": "Анна",
            "contact": "@anna",
            "comment": "Хочу узнать детали",
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert len(calls) == 1
    assert calls[0]["name"] == "Анна"


def test_create_lead_validation_error() -> None:
    response = client.post(
        "/api/lead",
        json={
            "name": " ",
            "contact": " ",
            "comment": "test",
        },
    )

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)
    assert any("name" in item for item in response.json()["detail"])


def test_create_lead_returns_502_when_telegram_fails(monkeypatch) -> None:
    def fake_send(*_args, **_kwargs) -> None:
        raise RuntimeError("telegram is unavailable")

    monkeypatch.setattr("backend.main.send_telegram_notification", fake_send)

    response = client.post(
        "/api/lead",
        json={
            "name": "Иван",
            "contact": "@ivan",
            "comment": "Жду старта",
        },
    )

    assert response.status_code == 502
    assert "Telegram" in response.json()["detail"]
