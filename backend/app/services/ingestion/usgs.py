import httpx
from datetime import datetime, timezone
from typing import Any

from app.core.logging import logger

USGS_API_URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson"


def _severity_from_magnitude(mag: float | None) -> tuple[float, str]:
    if mag is None:
        return 1.0, "low"
    if mag >= 7.0:
        return 9.0, "critical"
    if mag >= 6.0:
        return 8.0, "critical"
    if mag >= 5.0:
        return 7.0, "high"
    if mag >= 4.0:
        return 5.5, "medium"
    if mag >= 3.0:
        return 4.0, "low"
    return 2.0, "low"


async def fetch_usgs_earthquakes(limit: int = 20) -> list[dict[str, Any]]:
    """
    Fetch latest earthquakes from USGS public GeoJSON feed (no API key required).
    """
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(USGS_API_URL)
            response.raise_for_status()
            data = response.json()
    except Exception as exc:
        logger.error(f"USGS API fetch failed: {exc}")
        return []

    features = data.get("features", [])
    # Sort newest first
    features.sort(key=lambda f: f.get("properties", {}).get("time", 0), reverse=True)

    events: list[dict[str, Any]] = []
    for item in features[:limit]:
        props = item.get("properties", {})
        coords = item.get("geometry", {}).get("coordinates", [0.0, 0.0, 0.0])

        lon = float(coords[0]) if len(coords) > 0 else 0.0
        lat = float(coords[1]) if len(coords) > 1 else 0.0
        depth = float(coords[2]) if len(coords) > 2 else 0.0

        mag = props.get("mag")
        severity_score, severity_label = _severity_from_magnitude(mag)

        event_ts = props.get("time")
        if event_ts:
            event_date = datetime.fromtimestamp(event_ts / 1000, tz=timezone.utc).isoformat()
        else:
            event_date = datetime.now(timezone.utc).isoformat()

        place = props.get("place") or "Unknown location"
        title = f"Earthquake M{mag} - {place}" if mag is not None else f"Earthquake - {place}"

        events.append(
            {
                "title": title[:500],
                "description": (
                    f"Magnitude {mag} earthquake at depth {depth:.1f} km. "
                    f"Location: {place}."
                ),
                "disaster_type": "earthquake",
                "latitude": lat,
                "longitude": lon,
                "country": place,
                "event_date": event_date,
                "severity_score": severity_score,
                "severity_label": severity_label,
                "source_url": props.get("url"),
                "source_name": "USGS",
            }
        )

    logger.info(f"Fetched {len(events)} USGS earthquakes")
    return events