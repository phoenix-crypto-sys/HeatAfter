"""Shared API response wrappers for health, lists, rankings, and metadata."""

from typing import Any, Dict, List
from pydantic import BaseModel

from backend.api.schemas.zone import RiskBreakdownOut, ZoneOut, ZoneRecommendationOut


class RootInfoResponse(BaseModel):
    """Root service discovery payload."""

    project: str
    pilot_city: str
    version: str
    data_status: str
    docs_url: str
    endpoints: Dict[str, str]


class HealthResponse(BaseModel):
    """Service and database readiness payload."""

    status: str
    database: str
    zones_loaded: int
    app_env: str


class ZoneListResponse(BaseModel):
    """List wrapper for all canonical zones."""

    count: int
    data_status: str
    temperature_disclaimer: str
    zones: List[ZoneOut]


class RiskRankingsResponse(BaseModel):
    """Ranked zones response with scenario metadata."""

    scenario_name: str
    delta_temp_c: float
    count: int
    high_risk_count: int
    multi_sector_alert_count: int
    rankings: List[RiskBreakdownOut]


class RecommendationsResponse(BaseModel):
    """Priority recommendations response."""

    scenario_name: str
    delta_temp_c: float
    count: int
    recommendations: List[ZoneRecommendationOut]


class MetadataResponse(BaseModel):
    """Provenance, units, assumptions, and quality audit summary."""

    dataset_name: str
    dataset_version: str
    pilot_city: str
    data_status: str
    confidence: str
    source_note: str
    temperature_concept: str
    temperature_disclaimer: str
    units: Dict[str, str]
    sector_sensitivity_assumptions: Dict[str, Any]
    cascade_dependency_coefficients: Dict[str, Any]
    risk_weights: Dict[str, Any]
    quality_summary: Dict[str, Any]
