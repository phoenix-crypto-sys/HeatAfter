"""End-to-end REST API endpoint tests using FastAPI TestClient."""

from fastapi.testclient import TestClient


def test_root_health_and_metadata(client: TestClient) -> None:
    r_root = client.get("/")
    assert r_root.status_code == 200
    assert r_root.json()["pilot_city"] == "Hyderabad, Telangana, India"

    r_health = client.get("/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "ok"
    assert r_health.json()["zones_loaded"] == 14

    r_meta = client.get("/metadata")
    assert r_meta.status_code == 200
    meta = r_meta.json()
    assert meta["data_status"] == "synthetic_hybrid_scenario_input"
    assert "units" in meta
    assert meta["quality_summary"]["record_count"] == 14


def test_zones_endpoints(client: TestClient) -> None:
    r_list = client.get("/zones")
    assert r_list.status_code == 200
    assert r_list.json()["count"] == 14

    r_slug = client.get("/zones/dilsukhnagar")
    assert r_slug.status_code == 200
    assert r_slug.json()["name"] == "Dilsukhnagar"

    r_rank = client.get("/zones/5")
    assert r_rank.status_code == 200
    assert r_rank.json()["name"] == "HITEC City"

    r_missing = client.get("/zones/does-not-exist")
    assert r_missing.status_code == 404


def test_risk_rankings_and_recommendations_endpoints(client: TestClient) -> None:
    r_rank = client.get("/risk/rankings?delta_temp_c=2.0")
    assert r_rank.status_code == 200
    data = r_rank.json()
    assert data["count"] == 14
    assert data["rankings"][0]["scenario_rank"] == 1

    r_bad_weights = client.get(
        "/risk/rankings?power_weight=0&water_weight=0&transport_weight=0&hospital_weight=0"
    )
    assert r_bad_weights.status_code == 422

    r_rec = client.get("/recommendations?delta_temp_c=1.0")
    assert r_rec.status_code == 200
    assert r_rec.json()["count"] == 14

    r_rec_missing = client.get("/recommendations?zone_id=unknown")
    assert r_rec_missing.status_code == 404


def test_simulate_endpoint_scenarios_and_validation(client: TestClient) -> None:
    for payload in [
        {"scenario": "baseline"},
        {"scenario": "+1C"},
        {"scenario": "+2C"},
        {"scenario": "+3C"},
        {"delta_temp_c": 2.25},
    ]:
        resp = client.post("/simulate", json=payload)
        assert resp.status_code == 200
        body = resp.json()
        assert body["zone_count"] == 14
        assert body["run_id"] is not None

    single = client.post("/simulate", json={"delta_temp_c": 2.0, "zone_id": "uppal"})
    assert single.status_code == 200
    assert single.json()["zone_count"] == 1
    assert single.json()["results"][0]["zone"] == "Uppal"

    bad_delta = client.post("/simulate", json={"delta_temp_c": 50.0})
    assert bad_delta.status_code == 422

    bad_preset = client.post("/simulate", json={"scenario": "+99C"})
    assert bad_preset.status_code == 422

    missing_zone = client.post("/simulate", json={"delta_temp_c": 1.0, "zone_id": "no-such-zone"})
    assert missing_zone.status_code == 404
