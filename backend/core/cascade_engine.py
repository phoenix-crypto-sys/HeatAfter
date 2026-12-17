"""Directed acyclic cascade engine modeling cross-sector chain reactions without double counting."""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from backend.config import CascadeDependencyConfig, settings
from backend.core.impact_engine import DirectImpactResult, clamp01


@dataclass(frozen=True)
class CascadeResult:
    """Indirect chain-reaction impacts and final bounded sector stress scores."""

    indirect_delta: Dict[str, float]
    final_stress: Dict[str, float]
    baseline_cascade_strength: float
    dynamic_cascade_delta: float
    effective_cascade_strength: float
    dependency_impacts: List[Dict[str, Any]]


def _propagate_edge(source_delta: float, coeff: float, target_current: float) -> float:
    """Propagate a single DAG dependency edge smoothly within [0, 1] bounds."""
    if abs(source_delta) < 1e-12 or coeff <= 0.0:
        return 0.0
    if source_delta > 0.0:
        headroom = max(0.0, 1.0 - target_current)
        return min(headroom, source_delta * coeff * headroom)
    return max(-target_current, source_delta * coeff * target_current)


def compute_cascade_impacts(
    direct_result: DirectImpactResult,
    baseline_cascade_strength: float,
    cascade_cfg: Optional[CascadeDependencyConfig] = None,
) -> CascadeResult:
    """
    Propagate indirect stress across a 1-pass DAG:
      power -> water
      power -> transport
      power, water, transport -> hospital

    Using a DAG prevents cyclic double-counting of the same shock.
    """
    cfg = cascade_cfg or settings.cascade

    d_power = direct_result.direct_delta["power_stress"]
    d_water = direct_result.direct_delta["water_stress"]
    d_transport = direct_result.direct_delta["transport_stress"]

    s_power = direct_result.direct_stress["power_stress"]
    s_water = direct_result.direct_stress["water_stress"]
    s_transport = direct_result.direct_stress["transport_stress"]
    s_hospital = direct_result.direct_stress["hospital_stress"]

    dependencies: List[Dict[str, Any]] = []

    # Edge 1: Electricity -> Water (pumping & distribution dependence)
    c_power_water = _propagate_edge(d_power, cfg.power_to_water, s_water)
    if abs(c_power_water) > 1e-9:
        dependencies.append(
            {
                "from_sector": "power",
                "to_sector": "water",
                "coefficient": cfg.power_to_water,
                "added_stress": round(c_power_water, 6),
                "explanation": (
                    f"Additional power stress ({d_power:+.4f}) increases water pumping and "
                    f"distribution pressure by {c_power_water:+.4f}."
                ),
            }
        )

    # Edge 2: Electricity -> Transportation (signals, metro/rail traction, transit cooling)
    c_power_transport = _propagate_edge(d_power, cfg.power_to_transport, s_transport)
    if abs(c_power_transport) > 1e-9:
        dependencies.append(
            {
                "from_sector": "power",
                "to_sector": "transport",
                "coefficient": cfg.power_to_transport,
                "added_stress": round(c_power_transport, 6),
                "explanation": (
                    f"Additional power stress ({d_power:+.4f}) adds operational pressure to "
                    f"powered transit and traffic systems ({c_power_transport:+.4f})."
                ),
            }
        )

    # Total upstream deltas entering hospital (each edge added sequentially within headroom)
    total_water_delta = d_water + c_power_water
    total_transport_delta = d_transport + c_power_transport

    # Edge 3: Electricity -> Healthcare
    c_power_hosp = _propagate_edge(d_power, cfg.power_to_hospital, s_hospital)
    hospital_running = clamp01(s_hospital + c_power_hosp)
    if abs(c_power_hosp) > 1e-9:
        dependencies.append(
            {
                "from_sector": "power",
                "to_sector": "hospital",
                "coefficient": cfg.power_to_hospital,
                "added_stress": round(c_power_hosp, 6),
                "explanation": (
                    f"Power stress ({d_power:+.4f}) increases hospital cooling and backup-power "
                    f"strain ({c_power_hosp:+.4f})."
                ),
            }
        )

    # Edge 4: Water -> Healthcare
    c_water_hosp = _propagate_edge(total_water_delta, cfg.water_to_hospital, hospital_running)
    hospital_running = clamp01(hospital_running + c_water_hosp)
    if abs(c_water_hosp) > 1e-9:
        dependencies.append(
            {
                "from_sector": "water",
                "to_sector": "hospital",
                "coefficient": cfg.water_to_hospital,
                "added_stress": round(c_water_hosp, 6),
                "explanation": (
                    f"Combined water stress ({total_water_delta:+.4f}) adds sanitation and facility "
                    f"cooling strain to hospitals ({c_water_hosp:+.4f})."
                ),
            }
        )

    # Edge 5: Transportation -> Healthcare
    c_transport_hosp = _propagate_edge(total_transport_delta, cfg.transport_to_hospital, hospital_running)
    if abs(c_transport_hosp) > 1e-9:
        dependencies.append(
            {
                "from_sector": "transport",
                "to_sector": "hospital",
                "coefficient": cfg.transport_to_hospital,
                "added_stress": round(c_transport_hosp, 6),
                "explanation": (
                    f"Combined transport stress ({total_transport_delta:+.4f}) impairs emergency "
                    f"access and ambulance/staff mobility ({c_transport_hosp:+.4f})."
                ),
            }
        )

    indirect_delta = {
        "power_stress": 0.0,
        "water_stress": c_power_water,
        "transport_stress": c_power_transport,
        "hospital_stress": c_power_hosp + c_water_hosp + c_transport_hosp,
    }

    final_stress = {
        key: clamp01(direct_result.direct_stress[key] + indirect_delta[key])
        for key in direct_result.direct_stress
    }

    cumulative_indirect = sum(indirect_delta.values())
    dynamic_cascade_delta = cumulative_indirect * cfg.cascade_strength_scale
    effective_cascade_strength = clamp01(baseline_cascade_strength + dynamic_cascade_delta)

    return CascadeResult(
        indirect_delta=indirect_delta,
        final_stress=final_stress,
        baseline_cascade_strength=baseline_cascade_strength,
        dynamic_cascade_delta=dynamic_cascade_delta,
        effective_cascade_strength=effective_cascade_strength,
        dependency_impacts=dependencies,
    )
