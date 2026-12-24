import os
import sys
import pytest
from fastapi.testclient import TestClient

# Ensure backend root is importable
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Use an isolated test database
os.environ["DATABASE_URL"] = "sqlite:///./test_smartmall.db"

from app.database import Base, SessionLocal, engine
from app.main import app
from app.seed import seed_demo_mall


@pytest.fixture(scope="module")
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_demo_mall(db)
    finally:
        db.close()

    with TestClient(app) as c:
        yield c

    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    if os.path.exists("./test_smartmall.db"):
        os.remove("./test_smartmall.db")


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_malls_and_floors(client):
    malls_res = client.get("/api/malls")
    assert malls_res.status_code == 200
    malls = malls_res.json()
    assert len(malls) == 1
    assert malls[0]["name"] == "Phoenix SmartMall"

    floors_res = client.get(f"/api/malls/{malls[0]['id']}/floors")
    assert floors_res.status_code == 200
    floors = floors_res.json()
    assert [f["code"] for f in floors] == ["G", "F1", "F2"]

    map_res = client.get(f"/api/floors/{floors[0]['id']}/map")
    assert map_res.status_code == 200
    map_data = map_res.json()
    assert len(map_data["nodes"]) >= 5
    assert len(map_data["edges"]) >= 5


def test_product_search_and_budget_filter(client):
    # Search for black XL T-shirt
    res = client.get("/api/search/products", params={"q": "black xl t-shirt"})
    assert res.status_code == 200
    items = res.json()
    assert len(items) >= 1
    assert any(item["store_name"] == "Urban Threadz" for item in items)

    # Search formal shoes under 1500
    res_shoes = client.get("/api/search/products", params={"q": "formal shoes", "max_price": 1500})
    assert res_shoes.status_code == 200
    shoes = res_shoes.json()
    assert len(shoes) == 1
    assert shoes[0]["price"] <= 1500
    assert shoes[0]["store_name"] == "Metro Footwear"


def test_store_search(client):
    res = client.get("/api/search/stores", params={"q": "TechZone"})
    assert res.status_code == 200
    stores = res.json()
    assert len(stores) == 1
    assert stores[0]["floor_code"] == "F1"


def test_checkpoint_lookup_and_invalid_qr(client):
    res = client.get("/api/checkpoints")
    assert res.status_code == 200
    cps = res.json()
    assert len(cps) == 6

    valid = client.get("/api/checkpoints/QR-G1-ENTRANCE")
    assert valid.status_code == 200
    assert valid.json()["floor_code"] == "G"

    invalid = client.get("/api/checkpoints/QR-INVALID-999")
    assert invalid.status_code == 404
    assert "Unknown" in invalid.json()["detail"]


def test_same_floor_and_multi_floor_routing(client):
    stores = client.get("/api/search/stores").json()
    urban = next(s for s in stores if s["name"] == "Urban Threadz")
    techzone = next(s for s in stores if s["name"] == "TechZone Electronics")

    # Same floor: Ground entrance -> Urban Threadz (Ground)
    same_res = client.post(
        "/api/route",
        json={"checkpoint_qr": "QR-G1-ENTRANCE", "store_id": urban["store_id"]},
    )
    assert same_res.status_code == 200
    same_data = same_res.json()
    assert same_data["floors_traversed"] == ["G"]
    assert same_data["total_distance_meters"] > 0
    assert len(same_data["steps"]) >= 2

    # Multi-floor: Ground entrance -> TechZone Electronics (First Floor)
    multi_res = client.post(
        "/api/route",
        json={"checkpoint_qr": "QR-G1-ENTRANCE", "store_id": techzone["store_id"]},
    )
    assert multi_res.status_code == 200
    multi_data = multi_res.json()
    assert multi_data["floors_traversed"] == ["G", "F1"]
    assert any(step["edge_type"] in ("lift", "escalator") for step in multi_data["steps"])
