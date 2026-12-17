"""Pydantic schemas for scenario simulation requests and responses."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, model_validator

from backend.config import settings
from backend.core.heat_engine import NAMED_SCENARIOS
from backend.api.schemas.zone import RiskBreakdownOut, ZoneRecommendationOut


class CustomRiskWeightsIn(BaseModel):
    """Optional configurable weights overriding default risk calculation."""

    power_weight: float = Field(default=0.25, ge=0.0, le=1.0)
    water_weight: float = Field(default=0.25, ge=0.0, le=1.0)
    transport_weight: float = Field(default=0.25, ge=0.0, le=1.0)
    hospital_weight: float = Field(default=0.25, ge=0.0, le=1.0)
    cascade_weight: float = Field(default=0.10, ge=0.0, le=1.0)

    @model_validator(mode="after")
    def validate_sector_sum(self) -> "CustomRiskWeightsIn":
        total = self.power_weight + self.water_weight + self.transport_weight + self.hospital_weight
        if total <= 0.0:
            raise ValueError("At least one sector weight must be greater than 0.")
        return self


class SimulationRequest(BaseModel):
    """Request body for running a hypothetical temperature scenario."""

    scenario: Optional[str] = Field(
        default=None,
        description="Optional preset scenario: 'baseline', '+1C', '+2C', '+3C'.",
    )
    delta_temp_c: Optional[float] = Field(
        default=None,
        ge=settings.provenance.min_delta_temp_c,
        le=settings.provenance.max_delta_temp_c,
        description="Hypothetical temperature change in degrees Celsius.",
    )
    zone_id: Optional[str] = Field(
        default=None,
        description="Optional zone slug, exact name, or rank (1-14). Omit to simulate all zones.",
    )
    weights: Optional[CustomRiskWeightsIn] = Field(
        default=None,
        description="Optional custom weighting overrides for direct and cascade risk.",
    )
    persist: bool = Field(
        default=True,
        description="Whether to save this simulation run and its outputs to the database.",
    )

    @model_validator(mode="after")
    def resolve_delta(self) -> "SimulationRequest":
        if self.delta_temp_c is not None:
            return self
        if self.scenario:
            key = self.scenario.strip().lower().replace("°", "")
            if key in NAMED_SCENARIOS:
                self.delta_temp_c = NAMED_SCENARIOS[key]
                return self
            raise ValueError(
                f"Unknown preset scenario '{self.scenario}'. Use one of {list(NAMED_SCENARIOS.keys())} "
                "or provide numeric 'delta_temp_c'."
            )
        self.delta_temp_c = 0.0
        return self


class SectorStressMap(BaseModel):
    """Bounded normalized stress scores across all four infrastructure sectors."""

    power_stress: float
    water_stress: float
    transport_stress: float
    hospital_stress: float


class CascadeDependencyEdgeOut(BaseModel):
    """Single directed inter-sector dependency impact."""

    from_sector: str
    to_sector: str
    coefficient: float
    added_stress: float
    explanation: str


class CascadeBreakdownOut(BaseModel):
    """Cascade strength summary and dependency explanations."""

    baseline_cascade_strength: float
    dynamic_cascade_delta: float
    effective_cascade_strength: float
    dependency_impacts: List[CascadeDependencyEdgeOut]


class SimulatedZoneOut(BaseModel):
    """Complete per-zone simulation result."""

    zone_slug: str
    zone: str
    baseline_rank: int
    base_temp_c: float
    delta_temp_c: float
    effective_temp_c: float
    baseline_stress: SectorStressMap
    direct_delta: SectorStressMap
    direct_stress: SectorStressMap
    indirect_delta: SectorStressMap
    final_stress: SectorStressMap
    driver_notes: Dict[str, str]
    cascade: CascadeBreakdownOut
    risk: RiskBreakdownOut


class SimulationResponse(BaseModel):
    """Full response returned by POST /simulate."""

    run_id: Optional[int] = None
    scenario_name: str
    delta_temp_c: float
    target_zone_slug: Optional[str] = None
    zone_count: int
    temperature_concept: str
    temperature_disclaimer: str
    data_status: str
    results: List[SimulatedZoneOut]
    recommendations: List[ZoneRecommendationOut]
