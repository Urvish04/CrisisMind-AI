from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.data_source import DataSource
from app.models.incident import Incident
from app.services.ingestion.reliefweb import fetch_reliefweb_reports

router = APIRouter(prefix="/ingestion", tags=["Data Ingestion"])


@router.post("/events")
async def ingest_events(
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    # Ensure GDACS source exists
    source = db.query(DataSource).filter(DataSource.name == "GDACS").first()
    if not source:
        source = DataSource(
            name="GDACS",
            base_url="https://www.gdacs.org",
            description="Global Disaster Alert and Coordination System",
        )
        db.add(source)
        db.commit()
        db.refresh(source)

    events = await fetch_reliefweb_reports(limit=limit)
    inserted = 0
    skipped = 0

    for ev in events:
        # Simple duplicate check by source_url
        if ev.get("source_url"):
            exists = (
                db.query(Incident)
                .filter(Incident.source_url == ev["source_url"])
                .first()
            )
            if exists:
                skipped += 1
                continue

        incident = Incident(
            title=ev["title"][:500],
            description=ev.get("description"),
            disaster_type=ev.get("disaster_type", "other"),
            latitude=ev.get("latitude", 0.0),
            longitude=ev.get("longitude", 0.0),
            country=ev.get("country"),
            event_date=ev["event_date"],
            severity_score=ev.get("severity_score"),
            severity_label=ev.get("severity_label"),
            source_id=source.id,
            source_url=ev.get("source_url"),
        )
        db.add(incident)
        inserted += 1

    db.commit()
    return {
        "fetched": len(events),
        "inserted": inserted,
        "skipped_duplicates": skipped,
    }