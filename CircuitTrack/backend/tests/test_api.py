import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

TEST_DATABASE = Path(__file__).with_name("circuittrack_test.db")
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DATABASE.as_posix()}"
os.environ["AUTO_SEED"] = "false"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import Base, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.seed import seed_database  # noqa: E402


@pytest.fixture(scope="module")
def client():
    if TEST_DATABASE.exists():
        TEST_DATABASE.unlink()
    Base.metadata.create_all(bind=engine)
    assert seed_database() is True
    with TestClient(app) as test_client:
        yield test_client
    engine.dispose()
    if TEST_DATABASE.exists():
        TEST_DATABASE.unlink()


def test_health_dashboard_and_aggregates(client):
    assert client.get("/api/health").json() == {"status": "ok"}
    dashboard = client.get("/api/dashboard")
    assert dashboard.status_code == 200
    body = dashboard.json()
    assert body["counts"]["customers"] == 3
    assert body["counts"]["devices"] == 3
    assert body["counts"]["active_repairs"] == 2
    assert body["counts"]["completed_repairs"] == 1
    assert body["completed_cost_stats"]["avg_cost"] == 60

    costs = client.get("/api/reports/costs")
    assert costs.status_code == 200
    assert costs.json()["total_revenue"] == 60


def test_customer_creation_validation_and_search(client):
    created = client.post("/api/customers", json={
        "first_name": "  Robin  ",
        "last_name": "  Ward ",
        "email": "robin@example.com",
        "city": "Rolla",
        "state": "mo",
        "phone_numbers": ["555-444-0100", "555-444-0100"],
    })
    assert created.status_code == 201
    customer_id = created.json()["customer_id"]

    search = client.get("/api/customers", params={"q": "Robin Ward"})
    assert search.status_code == 200
    assert [row["customer_id"] for row in search.json()] == [customer_id]

    history = client.get(f"/api/customers/{customer_id}/history")
    assert history.status_code == 200
    assert history.json()["customer"]["state"] == "MO"

    assert client.post("/api/customers", json={
        "first_name": " ", "last_name": "Invalid", "phone_numbers": [],
    }).status_code == 422
    assert client.post("/api/customers", json={
        "first_name": "Invalid", "last_name": "Email",
        "email": "not-an-email", "phone_numbers": [],
    }).status_code == 422


def test_device_creation_unique_serial_and_history(client):
    customer_id = client.get("/api/customers", params={"q": "Robin Ward"}).json()[0]["customer_id"]
    device_type_id = client.get("/api/device-types").json()[0]["device_type_id"]
    payload = {
        "customer_id": customer_id,
        "device_type_id": device_type_id,
        "brand": "Valve",
        "model": "Steam Deck",
        "serial_number": "STEAM-TEST-1",
    }
    created = client.post("/api/devices", json=payload)
    assert created.status_code == 201
    device_id = created.json()["device_id"]
    assert client.post("/api/devices", json=payload).status_code == 400

    search = client.get("/api/devices", params={"q": "STEAM-TEST-1"})
    assert search.status_code == 200
    assert search.json()[0]["device_id"] == device_id

    history = client.get(f"/api/devices/{device_id}/history")
    assert history.status_code == 200
    assert history.json()["repairs"] == []


def test_repair_search_status_and_date_filters(client):
    assert len(client.get("/api/repairs", params={"status": "Completed"}).json()) == 1
    search = client.get("/api/repairs", params={"q": "MacBook"})
    assert search.status_code == 200
    assert search.json()[0]["repair_id"] == 2

    dates = client.get("/api/repairs", params={
        "start_date": "2026-09-18", "end_date": "2026-09-20",
    })
    assert dates.status_code == 200
    assert {row["repair_id"] for row in dates.json()} == {1, 2}
    assert client.get("/api/repairs", params={
        "start_date": "2026-10-01", "end_date": "2026-09-01",
    }).status_code == 400
    assert client.get("/api/repairs", params={"status": "Unknown"}).status_code == 400


def test_inventory_transaction_and_repair_total(client):
    before = next(p for p in client.get("/api/parts").json() if p["part_id"] == 2)
    added = client.post("/api/repairs/1/parts", json={"part_id": 2, "quantity_used": 2})
    assert added.status_code == 200
    after = next(p for p in client.get("/api/parts").json() if p["part_id"] == 2)
    assert after["quantity_in_stock"] == before["quantity_in_stock"] - 2

    details = client.get("/api/repairs/1").json()
    assert details["parts_total"] == 17
    assert details["total_cost"] == 42

    rejected = client.post("/api/repairs/1/parts", json={"part_id": 2, "quantity_used": 99})
    assert rejected.status_code == 409
    unchanged = next(p for p in client.get("/api/parts").json() if p["part_id"] == 2)
    assert unchanged["quantity_in_stock"] == after["quantity_in_stock"]


def test_diagnostics_assignments_and_completion(client):
    assert client.post("/api/repairs/2/technicians", json={
        "technician_id": 1, "hours_worked": 1.25,
    }).status_code == 200
    assert client.post("/api/repairs/2/technicians", json={
        "technician_id": 1, "hours_worked": -1,
    }).status_code == 422

    assert client.post("/api/repairs/1/diagnostics", json={
        "technician_id": 1,
        "description": "Too early",
        "date_performed": "2026-09-19",
    }).status_code == 400
    diagnostic = client.post("/api/repairs/1/diagnostics", json={
        "technician_id": 1,
        "description": "Measured charging voltage",
        "result": "Voltage is stable",
        "date_performed": "2026-10-01",
    })
    assert diagnostic.status_code == 200
    assert diagnostic.json()["step_number"] == 2

    completed = client.patch("/api/repairs/2/status", json={"status": "Completed"})
    assert completed.status_code == 200
    assert client.get("/api/repairs/2").json()["repair"]["completion_date"] is not None
    reopened = client.patch("/api/repairs/2/status", json={"status": "Repairing"})
    assert reopened.status_code == 200
    assert client.get("/api/repairs/2").json()["repair"]["completion_date"] is None


def test_supplier_quote_inventory_edit_and_protected_delete(client):
    supplier = client.post("/api/suppliers", json={
        "supplier_name": "Test Components",
        "email": "sales@testcomponents.example",
        "phone_number": "555-555-0100",
    })
    assert supplier.status_code == 201
    supplier_id = supplier.json()["supplier_id"]

    part = client.post("/api/parts", json={
        "part_name": "Test Fuse",
        "description": "Temporary test inventory",
        "unit_cost": 1.25,
        "quantity_in_stock": 4,
    })
    assert part.status_code == 201
    part_id = part.json()["part_id"]

    edited = client.put(f"/api/parts/{part_id}", json={
        "part_name": "Test Fuse",
        "description": "Updated inventory",
        "unit_cost": 1.50,
        "quantity_in_stock": 6,
    })
    assert edited.status_code == 200
    quote = client.put("/api/supplier-quotes", json={
        "supplier_id": supplier_id,
        "part_id": part_id,
        "supplier_price": 1.10,
    })
    assert quote.status_code == 200
    quotes = client.get(f"/api/parts/{part_id}/suppliers").json()
    assert quotes[0]["supplier_price"] == 1.1

    assert client.post("/api/repairs/1/parts", json={
        "part_id": part_id, "quantity_used": 1,
    }).status_code == 200
    assert client.delete(f"/api/parts/{part_id}").status_code == 409

    unused = client.post("/api/parts", json={
        "part_name": "Disposable Test Part",
        "unit_cost": 0.5,
        "quantity_in_stock": 1,
    }).json()["part_id"]
    assert client.delete(f"/api/parts/{unused}").status_code == 200


def test_reports_and_low_stock_query(client):
    workload = client.get("/api/reports/workload")
    assert workload.status_code == 200
    assert len(workload.json()) == 2
    low_stock = client.get("/api/parts", params={"low_stock": 5})
    assert low_stock.status_code == 200
    assert all(part["quantity_in_stock"] <= 5 for part in low_stock.json())
    assert client.get("/api/parts", params={"low_stock": -1}).status_code == 400
