"""Direct infrastructure impact engine with distinct transparent drivers per sector."""

from dataclasses import dataclass
from typing import Dict, Optional

from backend.config import SectorSensitivityConfig, settings
from backend.core.heat_engine import HeatScenarioContext


def clamp01(value: float) -> float:
    """Clamp normalized stress and risk metrics strictly within [0.0, 1.0]."""
    return max(0.0, min(1.0, value))


def _smooth_excess(temp_c: float, pivot_c: float, power: float = 1.2) -> float:
    """Continuous zero-floor excess function avoiding sudden threshold jumps."""
    if temp_c <= pivot_c:
        return 0.0
    return (temp_c - pivot_c) ** power


def _compute_sector_delta(
    baseline_stress: float,
    delta_temp_c: float,
    sensitivity: float,
    load_factor: float,
    amp_factor: float,
    extra_ramp: float = 0.0,
) -> float:
    """Compute smooth, headroom-attenuated direct stress change for one sector."""
    if abs(delta_temp_c) < 1e-9 and abs(extra_ramp) < 1e-9:
        return 0.0

    raw_response = delta_temp_c * sensitivity * (load_factor + amp_factor * baseline_stress) + extra_ramp
    if raw_response >= 0.0:
        headroom = 1.0 - baseline_stress
        return min(headroom, raw_response * headroom)
    # Cooling scenario attenuates smoothly toward 0 without crossing below 0
    return max(-baseline_stress, raw_response * baseline_stress)


@dataclass(frozen=True)
class DirectImpactResult:
    """Direct post-heat sector stresses prior to inter-sector cascade propagation."""

    baseline_stress: Dict[str, float]
    direct_delta: Dict[str, float]
    direct_stress: Dict[str, float]
    driver_notes: Dict[str, str]


def compute_direct_impacts(
    baseline_power: float,
    baseline_water: float,
    baseline_transport: float,
    baseline_hospital: float,
    heat_ctx: HeatScenarioContext,
    sensitivity_cfg: Optional[SectorSensitivityConfig] = None,
) -> DirectImpactResult:
    """Calculate direct stress changes independently for Electricity, Water, Transport, and Healthcare."""
    cfg = sensitivity_cfg or settings.sector_sensitivity
    dt = heat_ctx.delta_temp_c

    # 1. Electricity: driven by cooling and air-conditioning demand surge
    d_power = _compute_sector_delta(
        baseline_stress=baseline_power,
        delta_temp_c=dt,
        sensitivity=cfg.power_temp_sensitivity,
        load_factor=cfg.power_baseline_load_factor,
        amp_factor=cfg.power_baseline_amp_factor,
    )

    # 2. Water: driven by direct heat demand and evaporation pressure (pumping cascade modeled separately)
    d_water = _compute_sector_delta(
        baseline_stress=baseline_water,
        delta_temp_c=dt,
        sensitivity=cfg.water_temp_sensitivity,
        load_factor=cfg.water_baseline_load_factor,
        amp_factor=cfg.water_baseline_amp_factor,
    )

    # 3. Transportation: thermal road/transit exposure + smooth high-heat amplification above pivot
    transport_ramp_delta = cfg.transport_heat_ramp_gain * (
        _smooth_excess(heat_ctx.effective_temp_c, cfg.transport_heat_ramp_pivot_c)
        - _smooth_excess(heat_ctx.base_temp_c, cfg.transport_heat_ramp_pivot_c)
    )
    d_transport = _compute_sector_delta(
        baseline_stress=baseline_transport,
        delta_temp_c=dt,
        sensitivity=cfg.transport_temp_sensitivity,
        load_factor=cfg.transport_baseline_load_factor,
        amp_factor=cfg.transport_baseline_amp_factor,
        extra_ramp=transport_ramp_delta,
    )

    # 4. Healthcare: heat-illness demand & exposure + smooth high-heat amplification above pivot
    hospital_ramp_delta = cfg.hospital_heat_ramp_gain * (
        _smooth_excess(heat_ctx.effective_temp_c, cfg.hospital_heat_ramp_pivot_c)
        - _smooth_excess(heat_ctx.base_temp_c, cfg.hospital_heat_ramp_pivot_c)
    )
    d_hospital = _compute_sector_delta(
        baseline_stress=baseline_hospital,
        delta_temp_c=dt,
        sensitivity=cfg.hospital_temp_sensitivity,
        load_factor=cfg.hospital_baseline_load_factor,
        amp_factor=cfg.hospital_baseline_amp_factor,
        extra_ramp=hospital_ramp_delta,
    )

    baseline = {
        "power_stress": baseline_power,
        "water_stress": baseline_water,
        "transport_stress": baseline_transport,
        "hospital_stress": baseline_hospital,
    }
    direct_delta = {
        "power_stress": d_power,
        "water_stress": d_water,
        "transport_stress": d_transport,
        "hospital_stress": d_hospital,
    }
    direct_stress = {
        key: clamp01(baseline[key] + direct_delta[key]) for key in baseline
    }

    driver_notes = {
        "power_stress": (
            f"Cooling/AC demand driver (sensitivity={cfg.power_temp_sensitivity}/°C, ΔT={dt:+g}°C): "
            f"baseline {baseline_power:.2f} -> direct {direct_stress['power_stress']:.4f}."
        ),
        "water_stress": (
            f"Direct heat-demand driver (sensitivity={cfg.water_temp_sensitivity}/°C, ΔT={dt:+g}°C; "
            f"electricity pumping dependence handled in cascade): "
            f"baseline {baseline_water:.2f} -> direct {direct_stress['water_stress']:.4f}."
        ),
        "transport_stress": (
            f"Road/transit thermal exposure driver (sensitivity={cfg.transport_temp_sensitivity}/°C, "
            f"smooth ramp >{cfg.transport_heat_ramp_pivot_c}°C): "
            f"baseline {baseline_transport:.2f} -> direct {direct_stress['transport_stress']:.4f}."
        ),
        "hospital_stress": (
            f"Heat-illness demand & exposure driver (sensitivity={cfg.hospital_temp_sensitivity}/°C, "
            f"smooth ramp >{cfg.hospital_heat_ramp_pivot_c}°C; multi-sector strain added in cascade): "
            f"baseline {baseline_hospital:.2f} -> direct {direct_stress['hospital_stress']:.4f}."
        ),
    }

    return DirectImpactResult(
        baseline_stress=baseline,
        direct_delta=direct_delta,
        direct_stress=direct_stress,
        driver_notes=driver_notes,
    )
