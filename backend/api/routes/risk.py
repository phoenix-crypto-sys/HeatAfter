"""API routes for risk rankings and decomposed risk drivers."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.api.schemas.response import RiskRankingsResponse
from backend.config import RiskWeightsConfig, settings
from backend.core.simulation_service import run_simulation
from backend.database.connection import get_db

router = APIRouter(prefix="/risk", tags=["Risk"])


@router.get("/rankings", response_model=RiskRankingsResponse, summary="Get ranked zones and risk breakdowns")
def get_risk_rankings(
    delta_temp_c: float = Query(
        default=0.0,
        ge=settings.provenance.min_delta_temp_c,
        le=settings.provenance.max_delta_temp_c,
        description="Optional hypothetical scenario delta in °C (0.0 for baseline).",
    ),
    power_weight: float = Query(default=settings.risk_weights.power_weight, ge=0.0, le=1.0),
    water_weight: float = Query(default=settings.risk_weights.water_weight, ge=0.0, le=1.0),
    transport_weight: float = Query(default=settings.risk_weights.transport_weight, ge=0.0, le=1.0),
    hospital_weight: float = Query(default=settings.risk_weights.hospital_weight, ge=0.0, le=1.0),
    cascade_weight: float = Query(default=settings.risk_weights.cascade_weight, ge=0.0, le=1.0),
    db: Session = Depends(get_db),
) -> RiskRankingsResponse:
    """Return all zones ranked by composite risk with transparent component scores."""
    if (power_weight + water_weight + transport_weight + hospital_weight) <= 0.0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="At least one sector weight must be greater than 0.",
        )

    weights_cfg = RiskWeightsConfig(
        power_weight=power_weight,
        water_weight=water_weight,
        transport_weight=transport_weight,
        hospital_weight=hospital_weight,
        cascade_weight=cascade_weight,
        critical_threshold=settings.risk_weights.critical_threshold,
        high_threshold=settings.risk_weights.high_threshold,
        moderate_threshold=settings.risk_weights.moderate_threshold,
        sector_high_stress_threshold=settings.risk_weights.sector_high_stress_threshold,
    )

    sim_out = run_simulation(
        db=db,
        delta_temp_c=delta_temp_c,
        weights_override=weights_cfg,
        persist=False,
    )
    rankings = [item["risk"] for item in sim_out["results"]]
    high_risk_count = sum(1 for r in rankings if r["high_risk_flag"])
    multi_sector_count = sum(1 for r in rankings if r["multi_sector_alert"])

    return RiskRankingsResponse(
        scenario_name=sim_out["scenario_name"],
        delta_temp_c=delta_temp_c,
        count=len(rankings),
        high_risk_count=high_risk_count,
        multi_sector_alert_count=multi_sector_count,
        rankings=rankings,
    )
