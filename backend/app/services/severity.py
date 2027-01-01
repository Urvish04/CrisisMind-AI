from typing import Any


def assess_severity(
    disaster_type: str,
    magnitude: float | None = None,
    severity_score: float | None = None,
    country: str | None = None,
) -> dict[str, Any]:
    """
    Transparent rule-based severity assessment.
    Returns score (0-10), label, and factor breakdown.
    NOTE: This is a rule-based assessment, not a disaster prediction.
    """
    factors: list[dict[str, Any]] = []
    score = 0.0

    # 1. Disaster type base weight
    type_weights = {
        "earthquake": 2.0,
        "flood": 1.5,
        "wildfire": 1.5,
        "storm": 1.5,
        "other": 1.0,
    }
    base = type_weights.get((disaster_type or "other").lower(), 1.0)
    score += base
    factors.append({"factor": "disaster_type", "value": disaster_type, "points": base})

    # 2. Magnitude / intensity if available
    if magnitude is not None:
        if magnitude >= 7.0:
            mag_points = 4.0
        elif magnitude >= 6.0:
            mag_points = 3.5
        elif magnitude >= 5.0:
            mag_points = 2.5
        elif magnitude >= 4.0:
            mag_points = 1.5
        else:
            mag_points = 0.5
        score += mag_points
        factors.append({"factor": "magnitude", "value": magnitude, "points": mag_points})

    # 3. Existing source-reported severity score (if any), capped
    if severity_score is not None:
        src_points = min(max(severity_score, 0.0), 10.0) * 0.4
        score += src_points
        factors.append(
            {"factor": "source_severity_score", "value": severity_score, "points": round(src_points, 2)}
        )

    # 4. Geographic exposure (simple placeholder rule using known country)
    if country and country.strip():
        geo_points = 0.5
        score += geo_points
        factors.append({"factor": "geographic_exposure", "value": country, "points": geo_points})

    score = round(min(score, 10.0), 2)

    if score >= 8.0:
        label = "critical"
    elif score >= 6.0:
        label = "high"
    elif score >= 4.0:
        label = "medium"
    else:
        label = "low"

    return {
        "score": score,
        "label": label,
        "factors": factors,
        "disclaimer": "Transparent rule-based severity assessment. Not a validated disaster prediction.",
    }