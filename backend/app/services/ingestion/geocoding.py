import httpx
from typing import Any

from app.core.logging import logger

NOMINATIM_SEARCH_URL = "https://nominatim.openstreetmap.org/search"
NOMINATIM_REVERSE_URL = "https://nominatim.openstreetmap.org/reverse"
HEADERS = {"User-Agent": "CrisisMind-AI/0.1 (portfolio project)"}


async def geocode_place(query: str, limit: int = 3) -> list[dict[str, Any]]:
    """Convert a place name into coordinates using OpenStreetMap Nominatim."""
    params = {"q": query, "format": "jsonv2", "limit": limit}
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                NOMINATIM_SEARCH_URL, params=params, headers=HEADERS
            )
            response.raise_for_status()
            data = response.json()
    except Exception as exc:
        logger.error(f"OSM geocode failed: {exc}")
        return []

    return [
        {
            "display_name": item.get("display_name"),
            "latitude": float(item.get("lat", 0.0)),
            "longitude": float(item.get("lon", 0.0)),
            "type": item.get("type"),
        }
        for item in data
    ]


async def reverse_geocode(latitude: float, longitude: float) -> dict[str, Any] | None:
    """Convert coordinates into a human-readable place name using OpenStreetMap."""
    params = {
        "lat": latitude,
        "lon": longitude,
        "format": "jsonv2",
    }
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                NOMINATIM_REVERSE_URL, params=params, headers=HEADERS
            )
            response.raise_for_status()
            data = response.json()
    except Exception as exc:
        logger.error(f"OSM reverse geocode failed: {exc}")
        return None

    return {
        "display_name": data.get("display_name"),
        "country": (data.get("address") or {}).get("country"),
        "state": (data.get("address") or {}).get("state"),
        "city": (data.get("address") or {}).get("city"),
    }