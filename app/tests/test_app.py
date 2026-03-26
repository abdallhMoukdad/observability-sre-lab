from fastapi.testclient import TestClient

from main import app


def test_health_and_version_endpoints():
    with TestClient(app) as client:
        health = client.get("/healthz")
        version = client.get("/version")

    assert health.status_code == 200
    assert health.json() == {"status": "ok"}
    assert version.status_code == 200
    assert version.json()["app"] == "sre-demo-storefront"


def test_process_order_success():
    with TestClient(app) as client:
        response = client.get("/api/orders?tenant=retail&mode=normal")

    assert response.status_code == 200
    assert response.json()["status"] == "processed"


def test_fault_configuration_can_force_unready():
    with TestClient(app) as client:
        update = client.put(
            "/admin/faults",
            json={"latency_ms": 0, "error_rate": 0, "force_unready": True},
        )
        ready = client.get("/readyz")
        reset = client.post("/admin/faults/reset")
        ready_again = client.get("/readyz")

    assert update.status_code == 200
    assert ready.status_code == 503
    assert reset.status_code == 200
    assert ready_again.status_code == 200


def test_fault_configuration_can_force_errors():
    with TestClient(app) as client:
        client.put(
            "/admin/faults",
            json={"latency_ms": 0, "error_rate": 1, "force_unready": False},
        )
        response = client.get("/api/orders?tenant=ops&mode=normal")
        client.post("/admin/faults/reset")

    assert response.status_code == 503
