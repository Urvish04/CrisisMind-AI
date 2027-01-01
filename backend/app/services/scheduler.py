from datetime import datetime, timezone
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.core.logging import logger
from app.db.database import SessionLocal
from app.models.data_source import DataSource
from app.models.incident import Incident
from app.services.ingestion.reliefweb import fetch_reliefweb_reports
from app.services.ingestion.usgs import fetch_usgs_earthquakes
from app.services.ingestion.normalize import normalize_event

scheduler = AsyncIOScheduler()
INGESTION_LOGS: list[dict] = []


def _get_or_create_source(db, name: str, base_url: str, description: str) -> DataSource:
    source = db.query(DataSource).filter(DataSource.name == name).first()
    if not source:
        source = DataSource(name=name, base_url=base_url, description=description)
        db.add(source)
        db.commit()
        db.refresh(source)
    return source


def _store_events(db, source: DataSource, events: list[dict]) -> dict:
    inserted = 0
    skipped_duplicates = 0
    skipped_invalid = 0

    for raw_ev in events:
        ev = normalize_event(raw_ev, source.name)
        if not ev:
            skipped_invalid += 1
            continue

        if ev.get("source_url"):
            exists = db.query(Incident).filter(Incident.source_url == ev["source_url"]).first()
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

    source.last_fetched_at = datetime.now(timezone.utc)
    db.commit()
    return {
        "fetched": len(events),
        "inserted": inserted,
        "skipped_duplicates": skipped_duplicates,
        "skipped_invalid": skipped_invalid,
    }


async def scheduled_gdacs_update():
    db = SessionLocal()
    try:
        source = _get_or_create_source(
            db,
            "GDACS",
            "https://www.gdacs.org",
            "Global Disaster Alert and Coordination System",
        )
        events = await fetch_reliefweb_reports(limit=10)
        result = _store_events(db, source, events)
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": "GDACS",
            **result,
        }
        INGESTION_LOGS.append(entry)
        logger.info(f"Scheduled GDACS update: {result}")
    except Exception as exc:
        logger.error(f"Scheduled GDACS update failed: {exc}")
    finally:
        db.close()


async def scheduled_usgs_update():
    db = SessionLocal()
    try:
        source = _get_or_create_source(
            db,
            "USGS",
            "https://earthquake.usgs.gov",
            "United States Geological Survey Earthquake Feed",
        )
        events = await fetch_usgs_earthquakes(limit=10)
        result = _store_events(db, source, events)
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": "USGS",
            **result,
        }
        INGESTION_LOGS.append(entry)
        logger.info(f"Scheduled USGS update: {result}")
    except Exception as exc:
        logger.error(f"Scheduled USGS update failed: {exc}")
    finally:
        db.close()


def start_scheduler():
    scheduler.add_job(
        scheduled_gdacs_update,
        "interval",
        minutes=60,
        id="gdacs_update",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    scheduler.add_job(
        scheduled_usgs_update,
        "interval",
        minutes=30,
        id="usgs_update",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    scheduler.start()
    logger.info("Background ingestion scheduler started")