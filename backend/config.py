"""Central configuration and transparent scenario assumptions for the HeatAfter backend."""

from pathlib import Path
from typing import Dict, List
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = Path(__file__).resolve().parent
RAW_DATA_DIR = BACKEND_DIR / "data" / "raw"
PROCESSED_DATA_DIR = BACKEND_DIR / "data" / "processed"
METADATA_DATA_DIR = BACKEND_DIR / "data" / "metadata"


class DatasetProvenanceConfig(BaseModel):
    """Explicit provenance and limitations for the starter demonstration dataset."""

    dataset_name: str = "HeatAfter Hyderabad 14-Zone Starter Dataset"
    dataset_version: str = "1.0.0-starter-hybrid"
    pilot_city: str = "Hyderabad, Telangana, India"
    data_status: str = "synthetic_hybrid_scenario_input"
    confidence: str = "low_prototype_scenario"
    source_note: str = (
        "Synthetic/hybrid 14-zone demonstration inputs supplied for WoxHack Problem Statement 8.3. "
        "Not verified ward-level sensor measurements, official utility outages, or satellite LST."
    )
    temperature_concept: str = "scenario_reference_temperature_c"
    temperature_disclaimer: str = (
        "temp_c is a hypothetical scenario reference temperature in Celsius, not observed IMD air "
        "temperature, satellite land surface temperature (LST), or Urban Heat Island (UHI) intensity."
    )
    units: Dict[str, str] = Field(
        default_factory=lambda: {
            "temp_c": "degrees_celsius (scenario reference)",
            "delta_temp_c": "degrees_celsius (hypothetical scenario perturbation)",
            "power_stress": "normalized_index [0.0, 1.0]",
            "water_stress": "normalized_index [0.0, 1.0]",
            "transport_stress": "normalized_index [0.0, 1.0]",
            "hospital_stress": "normalized_index [0.0, 1.0]",
            "cascade_strength": "normalized_index [0.0, 1.0]",
            "risk_direct": "normalized_score [0.0, 1.0]",
            "risk_score": "normalized_score [0.0, 1.0]",
        }
    )
    min_temp_c: float = 20.0
    max_temp_c: float = 60.0
    min_delta_temp_c: float = -5.0
    max_delta_temp_c: float = 10.0


class SectorSensitivityConfig(BaseModel):
    """Configurable uncalibrated scenario sensitivities per infrastructure sector."""

    # Electricity: cooling & AC surge sensitivity per +1C
    power_temp_sensitivity: float = 0.048
    power_baseline_load_factor: float = 0.60
    power_baseline_amp_factor: float = 0.40

    # Water: heat-driven evaporation & demand sensitivity per +1C
    water_temp_sensitivity: float = 0.032
    water_baseline_load_factor: float = 0.50
    water_baseline_amp_factor: float = 0.50

    # Transportation: thermal road/transit exposure sensitivity per +1C + smooth high-heat ramp
    transport_temp_sensitivity: float = 0.036
    transport_baseline_load_factor: float = 0.50
    transport_baseline_amp_factor: float = 0.50
    transport_heat_ramp_pivot_c: float = 40.0
    transport_heat_ramp_gain: float = 0.004

    # Healthcare: heat-illness & exposure demand sensitivity per +1C + smooth high-heat ramp
    hospital_temp_sensitivity: float = 0.038
    hospital_baseline_load_factor: float = 0.50
    hospital_baseline_amp_factor: float = 0.50
    hospital_heat_ramp_pivot_c: float = 41.0
    hospital_heat_ramp_gain: float = 0.005

    calibration_status: str = (
        "Scenario prototype parameters (uncalibrated). Intended for transparent sensitivity exploration, "
        "not empirical outage forecasting."
    )


class CascadeDependencyConfig(BaseModel):
    """Directed acyclic cascade coupling coefficients (uncalibrated scenario parameters)."""

    # Directed edges (DAG order: power -> water, transport -> hospital)
    power_to_water: float = 0.35
    power_to_transport: float = 0.20
    power_to_hospital: float = 0.25
    water_to_hospital: float = 0.30
    transport_to_hospital: float = 0.20

    # Multiplier converting cumulative indirect sector deltas into dynamic cascade strength
    cascade_strength_scale: float = 2.5


class RiskWeightsConfig(BaseModel):
    """Configurable weights for direct risk, cascade contribution, and risk bands."""

    power_weight: float = 0.25
    water_weight: float = 0.25
    transport_weight: float = 0.25
    hospital_weight: float = 0.25
    cascade_weight: float = 0.10

    # Risk severity classification thresholds
    critical_threshold: float = 0.70
    high_threshold: float = 0.60
    moderate_threshold: float = 0.45

    # Multi-sector stress alert threshold
    sector_high_stress_threshold: float = 0.60


class Settings(BaseSettings):
    """Application settings loaded from environment variables or defaults."""

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "HeatAfter Backend API"
    app_version: str = "0.1.0"
    app_env: str = "development"
    debug: bool = True

    database_url: str = f"sqlite:///{(PROCESSED_DATA_DIR / 'heatafter.db').as_posix()}"
    cors_origins: str = (
        "http://localhost:3000,http://127.0.0.1:3000,"
        "http://localhost:5173,http://127.0.0.1:5173"
    )
    log_level: str = "INFO"

    provenance: DatasetProvenanceConfig = Field(default_factory=DatasetProvenanceConfig)
    sector_sensitivity: SectorSensitivityConfig = Field(default_factory=SectorSensitivityConfig)
    cascade: CascadeDependencyConfig = Field(default_factory=CascadeDependencyConfig)
    risk_weights: RiskWeightsConfig = Field(default_factory=RiskWeightsConfig)

    @property
    def cors_origin_list(self) -> List[str]:
        """Parse comma-separated CORS origins cleanly."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
