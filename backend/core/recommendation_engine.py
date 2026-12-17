"""Score-driven recommendation engine for Hyderabad urban heat preparedness."""

from typing import Any, Dict, List, Optional

from backend.config import RiskWeightsConfig, settings


SECTOR_ACTIONS = {
    "power": (
        "Prioritize power supply monitoring, feeder load balancing, and cooling-demand preparedness."
    ),
    "water": (
        "Prioritize water storage reserves, pumping power continuity, and emergency water distribution planning."
    ),
    "transport": (
        "Prioritize heat-exposed transport corridors, transit cooling shelters, and emergency route planning."
    ),
    "hospital": (
        "Prioritize hospital heat-illness surge preparedness, triage readiness, and cooling/power continuity."
    ),
}


def build_zone_recommendation(
    zone_name: str,
    zone_slug: str,
    final_stress: Dict[str, float],
    risk_summary: Dict[str, Any],
    cascade_summary: Dict[str, Any],
    cfg: Optional[RiskWeightsConfig] = None,
) -> Dict[str, Any]:
    """Generate transparent, score-grounded preparedness recommendations for one zone."""
    weights = cfg or settings.risk_weights
    threshold = weights.sector_high_stress_threshold

    sector_scores = {
        "power": final_stress["power_stress"],
        "water": final_stress["water_stress"],
        "transport": final_stress["transport_stress"],
        "hospital": final_stress["hospital_stress"],
    }
    ordered_sectors = sorted(sector_scores.items(), key=lambda kv: kv[1], reverse=True)
    elevated = [(name, score) for name, score in ordered_sectors if score >= threshold]

    if not elevated:
        # Still highlight the highest relative sector so every zone gets concrete guidance
        top_name, top_score = ordered_sectors[0]
        main_sectors = [top_name]
        reason = (
            f"Overall risk is {risk_summary['risk_level']} ({risk_summary['risk_score']:.2f}); "
            f"highest relative pressure is in {top_name} ({top_score:.2f})."
        )
        priority_action = (
            f"Maintain routine heatwave monitoring and baseline readiness; watch {top_name} "
            f"indicators as temperatures rise."
        )
        sector_actions = [
            {
                "sector": top_name,
                "stress_score": round(top_score, 4),
                "action": SECTOR_ACTIONS[top_name],
            }
        ]
    else:
        main_sectors = [name for name, _ in elevated]
        score_details = ", ".join(f"{name}={score:.2f}" for name, score in elevated)
        cascade_note = ""
        if cascade_summary["effective_cascade_strength"] > 0:
            cascade_note = (
                f" Inter-sector cascade strength is {cascade_summary['effective_cascade_strength']:.2f}."
            )
        reason = (
            f"{risk_summary['risk_level'].capitalize()} composite risk ({risk_summary['risk_score']:.2f}) "
            f"with elevated stress (>={threshold:.2f}) in {score_details}.{cascade_note}"
        )
        primary_sector = elevated[0][0]
        priority_action = (
            f"{SECTOR_ACTIONS[primary_sector]} "
            "Note: preparedness actions support response capacity and do not guarantee prevention of outages."
        )
        sector_actions = [
            {
                "sector": name,
                "stress_score": round(score, 4),
                "action": SECTOR_ACTIONS[name],
            }
            for name, score in elevated
        ]

    return {
        "zone_slug": zone_slug,
        "zone_name": zone_name,
        "risk_level": risk_summary["risk_level"],
        "risk_score": risk_summary["risk_score"],
        "main_contributing_sectors": main_sectors,
        "reason": reason,
        "priority_action": priority_action,
        "sector_actions": sector_actions,
    }


def generate_recommendations_for_zones(
    evaluated_items: List[Dict[str, Any]],
    cfg: Optional[RiskWeightsConfig] = None,
) -> List[Dict[str, Any]]:
    """Generate sorted recommendations matching ranked zone outputs."""
    return [
        build_zone_recommendation(
            zone_name=item["zone"],
            zone_slug=item["zone_slug"],
            final_stress=item["final_stress"],
            risk_summary=item["risk"],
            cascade_summary=item["cascade"],
            cfg=cfg,
        )
        for item in evaluated_items
    ]
