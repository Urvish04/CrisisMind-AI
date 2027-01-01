from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.data_source import DataSource
from app.models.incident import Incident
from app.services.ingestion.reliefweb import fetch_reliefweb_reports
from app.services.ingestion.usgs import fetch_usgs_earthquakes
from app.services.ingestion.weather import fetch_weather_context
from app.services.ingestion.geocoding import geocode_place, reverse_geocode
from app.services.ingestion.normalize import normalize_event
from app.services.scheduler import INGESTION_LOGS

router = APIRouter(prefix="/ingestion", tags=["Data Ingestion"])


def _get_or_create_source(
    db: Session, name: str, base_url: str, description: str
) -> DataSource:
    source = db.query(DataSource).filter(DataSource.name == name).first()
    if not source:
        source = DataSource(
            name=name, base_url=base_url, description=description
        )
        db.add(source)
        db.commit()
        db.refresh(source)
    return source


def _save_events(db: Session, source: DataSource, events: list[dict]) -> dict:
    inserted = 0
    skipped_duplicates = 0
    skipped_invalid = 0

    for raw_ev in events:
        ev = normalize_event(raw_ev, source.name)
        if not ev:
            skipped_invalid += 1
            continue

        if ev.get("source_url"):
            exists = (
                db.query(Incident)
                .filter(Incident.source_url == ev["source_url"])
                .first()
            )
            if exists:
                skipped_duplicates += 1
                continue

        incident = Incident(
            title=ev["title"],
            description=ev.get("description"),
            disaster_type=ev["disaster_type"],
            latitude=ev["latitude"],
            longitude=ev["longitude"],
            country=ev.get("country"),
            event_date=ev["event_date"],
            severity_score=ev.get("severity_score"),
            severity_label=ev.get("severity_label"),
            source_id=source.id,
            source_url=ev.get("source_url"),
        )
        db.add(incident)
        inserted += 1

    source.last_fetched_at = __import__("datetime").datetime.now(
        __import__("datetime").timezone.utc
    )
    db.commit()
    return {
        "fetched": len(events),
        "inserted": inserted,
        "skipped_duplicates": skipped_duplicates,
        "skipped_invalid": skipped_invalid,
    }


@router.post("/events")
async def ingest_events(
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    source = _get_or_create_source(
        db,
        name="GDACS",
        base_url="https://www.gdacs.org",
        description="Global Disaster Alert and Coordination System",
    )
    events = await fetch_reliefweb_reports(limit=limit)
    return _save_events(db, source, events)


@router.post("/usgs")
async def ingest_usgs(
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    source = _get_or_create_source(
        db,
        name="USGS",
        base_url="https://earthquake.usgs.gov",
        description="United States Geological Survey Earthquake Feed",
    )
    events = await fetch_usgs_earthquakes(limit=limit)
    return _save_events(db, source, events)


@router.get("/weather")
async def get_weather_context(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
):
    data = await fetch_weather_context(latitude, longitude)
    if not data:
        return {"error": "Could not fetch weather context"}
    return data


@router.get("/geocode")
async def osm_geocode(
    q: str = Query(..., min_length=2),
    limit: int = Query(default=3, ge=1, le=10),
):
    results = await geocode_place(q, limit=limit)
    return {"query": q, "results": results}


@router.get("/reverse-geocode")
async def osm_reverse_geocode(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
):
    result = await reverse_geocode(latitude, longitude)
    if not result:
        return {"error": "Could not reverse geocode coordinates"}
    return result


@router.get("/logs")
def get_ingestion_logs(limit: int = Query(default=20, ge=1, le=100)):
    return {"logs": INGESTION_LOGS[-limit:]}


@router.get("/freshness")
def get_data_freshness(db: Session = Depends(get_db)):
    sources = db.query(DataSource).all()
    return {
        "sources": [
            {
                "name": s.name,
                "last_fetched_at": s.last_fetched_at,
            }
            for s in sources
        ]
    }