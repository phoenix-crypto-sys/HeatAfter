"""Pydantic schemas for Zone resources and risk breakdowns."""

from datetime import datetime
from typing import Dict, List
from pydantic import BaseModel, Field


class ZoneOut(BaseModel):
    """Canonical zone baseline record with provenance metadata."""

    zone_slug: str
    rank: int
    name: str
    temp_c: float
    power_stress: float = Field(ge=0.0, le=1.0)
    water_stress: float = Field(ge=0.0, le=1.0)
    transport_stress: float = Field(ge=0.0, le=1.0)
    hospital_stress: float = Field(ge=0.0, le=1.0)
    cascade_strength: float = Field(ge=0.0, le=1.0)
    risk_direct: float = Field(ge=0.0, le=1.0)
    risk_score: float = Field(ge=0.0, le=1.0)
    data_status: str
    confidence: str
    source_note: str
    dataset_version: str
    last_updated: datetime


class RiskBreakdownOut(BaseModel):
    """Decomposed risk calculation and ranking explanation for a single zone."""

    zone: str
    zone_slug: str
    baseline_rank: int
    scenario_rank: int
    risk_direct: float
    cascade_contribution: float
    risk_score: float
    risk_level: str
    high_risk_flag: bool
    multi_sector_alert: bool
    stressed_sectors: List[str]
    top_contributing_sectors: List[str]
    why_ranked_high: str
    weights_applied: Dict[str, float]


class SectorActionOut(BaseModel):
    """Sector-specific preparedness recommendation."""

    sector: str
    stress_score: float
    action: str


class ZoneRecommendationOut(BaseModel):
    """Zone-level priority recommendation tied to simulated stress scores."""

    zone_slug: str
    zone_name: str
    risk_level: str
    risk_score: float
    main_contributing_sectors: List[str]
    reason: str
    priority_action: str
    sector_actions: List[SectorActionOut]
