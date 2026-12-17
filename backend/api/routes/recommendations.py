"""API routes for priority zone preparedness recommendations."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.api.schemas.response import RecommendationsResponse
from backend.config import settings
from backend.core.simulation_service import run_simulation
from backend.database.connection import get_db

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


@router.get("", response_model=RecommendationsResponse, summary="Get priority actions by zone")
def get_recommendations(
    delta_temp_c: float = Query(
        default=0.0,
        ge=settings.provenance.min_delta_temp_c,
        le=settings.provenance.max_delta_temp_c,
        description="Optional hypothetical scenario delta in °C (0.0 for baseline).",
    ),
    zone_id: Optional[str] = Query(
        default=None,
        description="Optional zone slug, name, or rank to filter recommendations.",
    ),
    db: Session = Depends(get_db),
) -> RecommendationsResponse:
    """Return actionable preparedness recommendations tied to simulated sector scores."""
    try:
        sim_out = run_simulation(
            db=db,
            delta_temp_c=delta_temp_c,
            zone_id=zone_id,
            persist=False,
        )
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    recs = sim_out["recommendations"]
    return RecommendationsResponse(
        scenario_name=sim_out["scenario_name"],
        delta_temp_c=delta_temp_c,
        count=len(recs),
        recommendations=recs,
    )
