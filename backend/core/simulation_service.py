"""End-to-end simulation pipeline orchestrating heat, impact, cascade, ranking, and recommendations."""

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from backend.config import RiskWeightsConfig, settings
from backend.core.cascade_engine import compute_cascade_impacts
from backend.core.heat_engine import evaluate_heat_scenario
from backend.core.impact_engine import compute_direct_impacts
from backend.core.recommendation_engine import generate_recommendations_for_zones
from backend.core.vulnerability_engine import evaluate_zone_risk, rank_evaluated_zones
from backend.database.models import Zone
from backend.database.repository import get_zone_by_identifier, list_zones, save_simulation_run


def run_simulation(
    db: Session,
    delta_temp_c: float = 0.0,
    scenario_name: Optional[str] = None,
    zone_id: Optional[str] = None,
    weights_override: Optional[RiskWeightsConfig] = None,
    persist: bool = True,
) -> Dict[str, Any]:
    """Run a heatwave cascade simulation for one zone or all 14 zones."""
    weights_cfg = weights_override or settings.risk_weights

    if zone_id:
        zone = get_zone_by_identifier(db, zone_id)
        if zone is None:
            raise LookupError(f"Zone '{zone_id}' was not found.")
        target_zones: List[Zone] = [zone]
        target_slug: Optional[str] = zone.zone_slug
    else:
        target_zones = list_zones(db)
        if not target_zones:
            raise RuntimeError("No zones loaded in database; run database seed first.")
        target_slug = None

    evaluated_items: List[Dict[str, Any]] = []
    resolved_name = ""

    for z in target_zones:
        heat_ctx = evaluate_heat_scenario(
            base_temp_c=z.temp_c,
            delta_temp_c=delta_temp_c,
            scenario_name=scenario_name,
        )
        resolved_name = heat_ctx.scenario_name

        direct_res = compute_direct_impacts(
            baseline_power=z.power_stress,
            baseline_water=z.water_stress,
            baseline_transport=z.transport_stress,
            baseline_hospital=z.hospital_stress,
            heat_ctx=heat_ctx,
        )

        cascade_res = compute_cascade_impacts(
            direct_result=direct_res,
            baseline_cascade_strength=z.cascade_strength,
        )

        risk_summary = evaluate_zone_risk(
            zone_name=z.name,
            zone_slug=z.zone_slug,
            baseline_rank=z.rank,
            direct_result=direct_res,
            cascade_result=cascade_res,
            weights_cfg=weights_cfg,
        )

        evaluated_items.append(
            {
                "zone_slug": z.zone_slug,
                "zone": z.name,
                "baseline_rank": z.rank,
                "base_temp_c": z.temp_c,
                "delta_temp_c": heat_ctx.delta_temp_c,
                "effective_temp_c": heat_ctx.effective_temp_c,
                "baseline_stress": {
                    k: round(v, 4) for k, v in direct_res.baseline_stress.items()
                },
                "direct_delta": {
                    k: round(v, 4) for k, v in direct_res.direct_delta.items()
                },
                "direct_stress": {
                    k: round(v, 4) for k, v in direct_res.direct_stress.items()
                },
                "indirect_delta": {
                    k: round(v, 4) for k, v in cascade_res.indirect_delta.items()
                },
                "final_stress": {
                    k: round(v, 4) for k, v in cascade_res.final_stress.items()
                },
                "driver_notes": direct_res.driver_notes,
                "cascade": {
                    "baseline_cascade_strength": round(cascade_res.baseline_cascade_strength, 4),
                    "dynamic_cascade_delta": round(cascade_res.dynamic_cascade_delta, 4),
                    "effective_cascade_strength": round(cascade_res.effective_cascade_strength, 4),
                    "dependency_impacts": cascade_res.dependency_impacts,
                },
                "risk": risk_summary,
            }
        )

    ranked_items = rank_evaluated_zones(evaluated_items)
    recommendations = generate_recommendations_for_zones(ranked_items, cfg=weights_cfg)

    run_id: Optional[int] = None
    if persist:
        config_snapshot = {
            "sector_sensitivity": settings.sector_sensitivity.model_dump(),
            "cascade": settings.cascade.model_dump(),
            "risk_weights": weights_cfg.model_dump(),
        }
        run_record = save_simulation_run(
            db=db,
            scenario_name=resolved_name,
            delta_temp_c=delta_temp_c,
            target_zone_slug=target_slug,
            config_snapshot=config_snapshot,
            simulated_items=ranked_items,
            recommendation_items=recommendations,
        )
        run_id = run_record.id

    return {
        "run_id": run_id,
        "scenario_name": resolved_name,
        "delta_temp_c": delta_temp_c,
        "target_zone_slug": target_slug,
        "zone_count": len(ranked_items),
        "temperature_concept": settings.provenance.temperature_concept,
        "temperature_disclaimer": settings.provenance.temperature_disclaimer,
        "data_status": settings.provenance.data_status,
        "results": ranked_items,
        "recommendations": recommendations,
    }
