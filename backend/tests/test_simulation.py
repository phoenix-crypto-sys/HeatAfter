"""Tests for heat scenarios, sector differentiation, cascade DAG, and single-zone runs."""

import pytest
from sqlalchemy.orm import Session

from backend.core.heat_engine import validate_delta_temp
from backend.core.simulation_service import run_simulation


@pytest.mark.parametrize("delta", [0.0, 1.0, 2.0, 3.0, 2.5])
def test_all_14_zones_bounded_across_scenarios(db_session: Session, delta: float) -> None:
    out = run_simulation(db_session, delta_temp_c=delta, persist=True)
    assert out["run_id"] is not None
    assert out["zone_count"] == 14

    for item in out["results"]:
        assert item["effective_temp_c"] == pytest.approx(item["base_temp_c"] + delta, abs=1e-4)
        for val in item["final_stress"].values():
            assert 0.0 <= val <= 1.0
        assert 0.0 <= item["risk"]["risk_direct"] <= 1.0
        assert 0.0 <= item["risk"]["risk_score"] <= 1.0
        assert 0.0 <= item["cascade"]["effective_cascade_strength"] <= 1.0


def test_monotonic_stress_increase_and_cascade_dependencies(db_session: Session) -> None:
    base = run_simulation(db_session, delta_temp_c=0.0, zone_id="dilsukhnagar", persist=False)
    plus1 = run_simulation(db_session, delta_temp_c=1.0, zone_id="dilsukhnagar", persist=False)
    plus2 = run_simulation(db_session, delta_temp_c=2.0, zone_id="dilsukhnagar", persist=False)
    plus3 = run_simulation(db_session, delta_temp_c=3.0, zone_id="dilsukhnagar", persist=False)

    r0 = base["results"][0]
    r1 = plus1["results"][0]
    r2 = plus2["results"][0]
    r3 = plus3["results"][0]

    assert r0["risk"]["risk_score"] < r1["risk"]["risk_score"] < r2["risk"]["risk_score"] < r3["risk"]["risk_score"]
    # Sector stresses evolve differently rather than copying one value
    deltas_2c = r2["direct_delta"]
    assert len(set(round(v, 5) for v in deltas_2c.values())) >= 3

    # Cascade impacts exist and explain dependencies
    edges = r2["cascade"]["dependency_impacts"]
    assert len(edges) == 5
    edge_pairs = {(e["from_sector"], e["to_sector"]) for e in edges}
    assert ("power", "water") in edge_pairs
    assert ("water", "hospital") in edge_pairs
    assert ("transport", "hospital") in edge_pairs


def test_single_zone_and_invalid_inputs(db_session: Session) -> None:
    single = run_simulation(db_session, delta_temp_c=1.5, zone_id="hitec-city", persist=False)
    assert single["zone_count"] == 1
    assert single["results"][0]["zone"] == "HITEC City"

    with pytest.raises(LookupError):
        run_simulation(db_session, delta_temp_c=1.0, zone_id="non-existent-zone", persist=False)

    with pytest.raises(ValueError):
        validate_delta_temp(25.0)
