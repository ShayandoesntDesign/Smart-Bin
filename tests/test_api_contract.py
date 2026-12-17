from fastapi.testclient import TestClient
from kailabd.app import Application


def test_status_exposes_simulation_dashboard_contract(tmp_path):
    app = Application(tmp_path / "api.db")
    client = TestClient(app.api)
    response = client.get("/api/v1/status")
    assert response.status_code == 200
    body = response.json()
    assert body["mode"] == "simulation"
    for key in ("connection", "camera", "ai", "esp32", "controller_state", "classification", "confidence", "destination", "bin_availability", "recent_operations", "faults", "statistics"):
        assert key in body
    app.shutdown()


def test_api_rejects_bad_pagination_consistently(tmp_path):
    app = Application(tmp_path / "api.db")
    response = TestClient(app.api).get("/api/v1/operations?limit=0")
    assert response.status_code == 422
    assert "detail" in response.json()
    app.shutdown()


def test_api_capture_error_shape(tmp_path):
    app = Application(tmp_path / "api.db")
    app.camera.connected = False
    response = TestClient(app.api).post("/api/v1/simulate/classify-sort")
    assert response.status_code == 422
    assert response.json()["detail"] == "camera_unavailable"
    app.shutdown()
