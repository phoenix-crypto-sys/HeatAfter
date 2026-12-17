"""API route for executing heatwave cascade simulations."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.api.schemas.simulation import SimulationRequest, SimulationResponse
from backend.config import RiskWeightsConfig, settings
from backend.core.simulation_service import run_simulation
from backend.database.connection import get_db

router = APIRouter(prefix="/simulate", tags=["Simulation"])


@router.post("", response_model=SimulationResponse, summary="Run a heat scenario simulation")
def simulate_heat_scenario(
    payload: SimulationRequest,
    db: Session = Depends(get_db),
) -> SimulationResponse:
    """Simulate direct sector stress, cascade propagation, rankings, and recommendations."""
    weights_cfg = None
    if payload.weights is not None:
        weights_cfg = RiskWeightsConfig(
            power_weight=payload.weights.power_weight,
            water_weight=payload.weights.water_weight,
            transport_weight=payload.weights.transport_weight,
            hospital_weight=payload.weights.hospital_weight,
            cascade_weight=payload.weights.cascade_weight,
            critical_threshold=settings.risk_weights.critical_threshold,
            high_threshold=settings.risk_weights.high_threshold,
            moderate_threshold=settings.risk_weights.moderate_threshold,
            sector_high_stress_threshold=settings.risk_weights.sector_high_stress_threshold,
        )

    try:
        output = run_simulation(
            db=db,
            delta_temp_c=float(payload.delta_temp_c or 0.0),
            scenario_name=payload.scenario,
            zone_id=payload.zone_id,
            weights_override=weights_cfg,
            persist=payload.persist,
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)) from exc

    return SimulationResponse.model_validate(output)
