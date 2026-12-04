from fastapi.testclient import TestClient

from travel_planner.main import app

client = TestClient(app)


def test_list_cities() -> None:
    response = client.get("/cities")
    assert response.status_code == 200
    assert "Podgorica" in response.json()


def test_route_ok() -> None:
    response = client.post(
        "/route", json={"start": "Podgorica", "end": "Kotor", "optimize": "cost"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["path"] == ["Podgorica", "Cetinje", "Kotor"]
    assert body["total_cost_eur"] == 9


def test_route_unknown_city_returns_404() -> None:
    response = client.post("/route", json={"start": "Podgorica", "end": "Atlantis"})
    assert response.status_code == 404


def test_route_invalid_optimize_returns_422() -> None:
    response = client.post(
        "/route", json={"start": "Podgorica", "end": "Kotor", "optimize": "fun"}
    )
    assert response.status_code == 422


def test_route_empty_city_returns_422() -> None:
    response = client.post("/route", json={"start": "", "end": "Kotor"})
    assert response.status_code == 422
