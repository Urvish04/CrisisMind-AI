import re
from datetime import datetime, timezone
from typing import Any

VALID_TYPES = {"earthquake", "flood", "wildfire", "storm", "other"}

_TYPE_ALIASES = {
    "eq": "earthquake",
    "earthquake": "earthquake",
    "fl": "flood",
    "flood": "flood",
    "wf": "wildfire",
    "wildfire": "wildfire",
    "forest fire": "wildfire",
    "fire": "wildfire",
    "tc": "storm",
    "ss": "storm",
    "storm": "storm",
    "cyclone": "storm",
    "hurricane": "storm",
    "typhoon": "storm",
    "dr": "other",
    "drought": "other",
}


def clean_text(text: str | None) -> str | None:
    if not text:
        return None
    text = re.sub(r"<[^>]+>", " ", text)  # strip HTML tags
    text = re.sub(r"\s+", " ", text).strip()  # collapse whitespace
    return text or None


def normalize_disaster_type(raw: str | None) -> str:
    if not raw:
        return "other"
    key = raw.strip().lower()
    if key in VALID_TYPES:
        return key
    if key in _TYPE_ALIASES:
        return _TYPE_ALIASES[key]
    for alias, mapped in _TYPE_ALIASES.items():
        if alias in key:
            return mapped
    return "other"


def normalize_date(raw: str | None) -> str:
    if not raw:
        return datetime.now(timezone.utc).isoformat()
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat()
    except Exception:
        return datetime.now(timezone.utc).isoformat()


def valid_coordinates(latitude: float | None, longitude: float | None) -> bool:
    if latitude is None or longitude is None:
        return False
    if not (-90 <= latitude <= 90):
        return False
    if not (-180 <= longitude <= 180):
        return False
    # Reject exactly (0, 0) placeholder unless explicitly allowed
    if latitude == 0 and longitude == 0:
        return False
    return True


def normalize_event(ev: dict[str, Any], source_name: str) -> dict[str, Any] | None:
    """
    Normalize and validate a raw disaster event.
    Returns None if the record is invalid and should be skipped.
    """
    title = clean_text(ev.get("title"))
    if not title:
        return None

    lat = ev.get("latitude")
    lon = ev.get("longitude")
    if not valid_coordinates(lat, lon):
        return None

    return {
        "title": title[:500],
        "description": clean_text(ev.get("description")),
        "disaster_type": normalize_disaster_type(ev.get("disaster_type")),
        "latitude": float(lat),
        "longitude": float(lon),
        "country": clean_text(ev.get("country")),
        "event_date": normalize_date(ev.get("event_date")),
        "severity_score": ev.get("severity_score"),
        "severity_label": ev.get("severity_label"),
        "source_url": ev.get("source_url"),
        "source_name": source_name,
    }