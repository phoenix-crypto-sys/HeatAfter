"""Tests for risk calculation, ranking engine, and recommendation generation."""

from sqlalchemy.orm import Session

from backend.config import RiskWeightsConfig
from backend.core.simulation_service import run_simulation


def test_baseline_risk_matches_canonical_top_and_bottom(db_session: Session) -> None:
    out = run_simulation(db_session, delta_temp_c=0.0, persist=False)
    assert out["zone_count"] == 14

    top = out["results"][0]
    bottom = out["results"][-1]
    assert top["zone"] == "Dilsukhnagar"
    assert top["risk"]["scenario_rank"] == 1
    assert abs(top["risk"]["risk_direct"] - 0.685) < 1e-4
    assert abs(top["risk"]["risk_score"] - 0.699) < 1e-4

    assert bottom["zone"] == "Jubilee Hills"
    assert bottom["risk"]["scenario_rank"] == 14
    assert abs(bottom["risk"]["risk_score"] - 0.3275) < 1e-4


def test_custom_risk_weights_reweight_composite_score(db_session: Session) -> None:
    power_heavy = RiskWeightsConfig(
        power_weight=0.70,
        water_weight=0.10,
        transport_weight=0.10,
        hospital_weight=0.10,
        cascade_weight=0.10,
    )
    out = run_simulation(db_session, delta_temp_c=0.0, weights_override=power_heavy, persist=False)
    by_slug = {item["zone_slug"]: item for item in out["results"]}
    # HITEC City has highest baseline power_stress (0.66)
    hitec = by_slug["hitec-city"]
    assert hitec["risk"]["weights_applied"]["power_weight"] == 0.7
    assert hitec["risk"]["risk_direct"] > 0.59


def test_recommendations_tied_to_elevated_sectors(db_session: Session) -> None:
    out = run_simulation(db_session, delta_temp_c=2.0, persist=False)
    recs = {r["zone_slug"]: r for r in out["recommendations"]}
    assert len(recs) == 14

    dilsukh = recs["dilsukhnagar"]
    assert dilsukh["risk_level"] in {"high", "critical"}
    assert len(dilsukh["main_contributing_sectors"]) >= 2
    assert "do not guarantee prevention" in dilsukh["priority_action"].lower()
