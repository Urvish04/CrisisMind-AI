from math import radians, sin, cos, sqrt, atan2
from typing import Any

from sqlalchemy.orm import Session

from app.models.incident import Incident


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return R * 2 * atan2(sqrt(a), sqrt(1 - a))


def find_potential_duplicates(
    db: Session,
    incident_id: int,
    distance_threshold_km: float = 150.0,
    similarity_threshold: float = 0.80,
) -> list[dict[str, Any]]:
    """
    Identify potentially duplicate incident reports using embedding similarity
    and geographic distance. Disabled in cloud mode (no embeddings model).
    """
    from app.services.AI.cloud_mode import is_cloud_mode

    if is_cloud_mode():
        # Cloud mode: embeddings/Qdrant are not available on free tier
        return []

    # Lazy imports so cloud mode never loads heavy ML libraries
    from app.services.AI.embeddings import generate_embedding
    from app.services.AI.vector_store import search_similar

    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        return []

    text = f"{incident.title or ''} {incident.description or ''}".strip()
    embedding = generate_embedding(text or incident.title or "incident")
    hits = search_similar(embedding, limit=10)

    matches: list[dict[str, Any]] = []
    for h in hits:
        other_id = h.get("incident_id")
        if other_id == incident_id:
            continue

        other = db.query(Incident).filter(Incident.id == other_id).first()
        if not other:
            continue

        distance_km = _haversine_km(
            incident.latitude, incident.longitude, other.latitude, other.longitude
        )
        same_type = (incident.disaster_type or "").lower() == (other.disaster_type or "").lower()
        score = float(h.get("score") or 0.0)

        if same_type and score >= similarity_threshold and distance_km <= distance_threshold_km:
            matches.append(
                {
                    "incident_id": other.id,
                    "title": other.title,
                    "similarity": round(score, 3),
                    "distance_km": round(distance_km, 1),
                    "disaster_type": other.disaster_type,
                    "source_url": other.source_url,
                }
            )

    return matches