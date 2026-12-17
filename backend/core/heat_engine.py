"""Heat scenario evaluation engine (separating scenario perturbation from measured climate)."""

from dataclasses import dataclass
from typing import Optional

from backend.config import settings


NAMED_SCENARIOS = {
    "baseline": 0.0,
    "+1c": 1.0,
    "+2c": 2.0,
    "+3c": 3.0,
}


@dataclass(frozen=True)
class HeatScenarioContext:
    """Evaluated hypothetical temperature scenario for one zone."""

    scenario_name: str
    base_temp_c: float
    delta_temp_c: float
    effective_temp_c: float
    temperature_concept: str
    disclaimer: str


def resolve_scenario_name(delta_temp_c: float, scenario_name: Optional[str] = None) -> str:
    """Return a clean human-readable label for a scenario."""
    if scenario_name and scenario_name.strip():
        return scenario_name.strip()
    if abs(delta_temp_c) < 1e-9:
        return "baseline"
    sign = "+" if delta_temp_c > 0 else ""
    return f"{sign}{delta_temp_c:g}°C scenario"


def validate_delta_temp(delta_temp_c: float) -> float:
    """Ensure scenario temperature perturbation stays within configured bounds."""
    low = settings.provenance.min_delta_temp_c
    high = settings.provenance.max_delta_temp_c
    if not (low <= delta_temp_c <= high):
        raise ValueError(
            f"delta_temp_c={delta_temp_c} outside supported scenario bounds [{low}, {high}] °C."
        )
    return float(delta_temp_c)


def evaluate_heat_scenario(
    base_temp_c: float,
    delta_temp_c: float = 0.0,
    scenario_name: Optional[str] = None,
) -> HeatScenarioContext:
    """Compute hypothetical effective scenario temperature without altering baseline data."""
    validated_delta = validate_delta_temp(delta_temp_c)
    label = resolve_scenario_name(validated_delta, scenario_name)
    effective_temp = round(base_temp_c + validated_delta, 4)

    return HeatScenarioContext(
        scenario_name=label,
        base_temp_c=base_temp_c,
        delta_temp_c=validated_delta,
        effective_temp_c=effective_temp,
        temperature_concept=settings.provenance.temperature_concept,
        disclaimer=settings.provenance.temperature_disclaimer,
    )
