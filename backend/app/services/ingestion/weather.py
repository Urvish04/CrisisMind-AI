import httpx
from typing import Any

from app.core.logging import logger

OPEN_METEO_API_URL = "https://api.open-meteo.com/v1/forecast"


async def fetch_weather_context(latitude: float, longitude: float) -> dict[str, Any] | None:
    """
    Fetch current weather context for a given coordinate using Open-Meteo (no API key).
    Weather is returned as contextual information only — not proof of a disaster.
    """
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,precipitation,wind_speed_10m,weather_code",
        "timezone": "auto",
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(OPEN_METEO_API_URL, params=params)
            response.raise_for_status()
            data = response.json()
    except Exception as exc:
        logger.error(f"Open-Meteo API fetch failed: {exc}")
        return None

    current = data.get("current", {})
    return {
        "temperature_c": current.get("temperature_2m"),
        "precipitation_mm": current.get("precipitation"),
        "wind_speed_kmh": current.get("wind_speed_10m"),
        "weather_code": current.get("weather_code"),
        "timezone": data.get("timezone"),
        "note": "Weather data is contextual information only and does not confirm a disaster.",
    }