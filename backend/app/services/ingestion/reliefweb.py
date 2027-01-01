import httpx
from datetime import datetime, timezone
from typing import Any

from app.core.logging import logger

GDACS_API_URL = "https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH"


def _map_disaster_type(raw: str | None) -> str:
    code = (raw or "").upper()
    mapping = {
        "EQ": "earthquake",
        "FL": "flood",
        "TC": "storm",
        "SS": "storm",
        "WF": "wildfire",
        "DR": "drought",
    }
    if code in mapping:
        return mapping[code]
    lowered = (raw or "").lower()
    if "earthquake" in lowered:
        return "earthquake"
    if "flood" in lowered:
        return "flood"
    if "storm" in lowered or "cyclone" in lowered:
        return "storm"
    if "fire" in lowered:
        return "wildfire"
    return "other"


async def fetch_reliefweb_reports(limit: int = 10) -> list[dict[str, Any]]:
    """
    Fetch real-world global disaster events (no API key required).
    Uses official GDACS disaster feed and normalizes to CrisisMind format.
    """
    params = {
        "fromDate": "2025-01-01",
        "toDate": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "alertlevel": "Green;Orange;Red",
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(GDACS_API_URL, params=params)
            response.raise_for_status()
            data = response.json()
    except Exception as exc:
        logger.error(f"Disaster API fetch failed: {exc}")
        return []

    features = data.get("features", [])
    reports = []

    for item in features[:limit]:
        props = item.get("properties", {})
        coords = item.get("geometry", {}).get("coordinates", [0.0, 0.0])

        lon = float(coords[0]) if len(coords) > 0 else 0.0
        lat = float(coords[1]) if len(coords) > 1 else 0.0

        disaster_type = _map_disaster_type(props.get("eventtype"))
        alert = (props.get("alertlevel") or "green").lower()
        severity_map = {
            "green": (3.0, "low"),
            "orange": (6.5, "high"),
            "red": (9.0, "critical"),
        }
        severity_score, severity_label = severity_map.get(alert, (3.0, "low"))

        url_obj = props.get("url")
        source_url = None
        if isinstance(url_obj, dict):
            source_url = url_obj.get("report") or url_obj.get("details")
        elif isinstance(url_obj, str):
            source_url = url_obj
        if not source_url:
            source_url = props.get("link")

        reports.append(
            {
                "title": props.get("name") or props.get("eventname") or "Disaster Event",
                "description": props.get("description") or props.get("htmldescription") or "",
                "disaster_type": disaster_type,
                "latitude": lat,
                "longitude": lon,
                "country": props.get("country") or None,
                "event_date": props.get("fromdate") or datetime.now(timezone.utc).isoformat(),
                "severity_score": severity_score,
                "severity_label": severity_label,
                "source_url": source_url,
                "source_name": "GDACS",
            }
        )

    logger.info(f"Fetched {len(reports)} real-world disaster events")
    return reports