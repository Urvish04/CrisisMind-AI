from datetime import datetime, timezone
from collections import Counter

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.incident import Incident
from app.models.data_source import DataSource

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary")
def analytics_summary(db: Session = Depends(get_db)):
    incidents = db.query(Incident).all()

    total = len(incidents)
    by_category = Counter((i.disaster_type or "other") for i in incidents)
    by_severity = Counter((i.severity_label or "unknown") for i in incidents)

    recent = sorted(
        incidents,
        key=lambda i: i.event_date or datetime.min.replace(tzinfo=timezone.utc),
        reverse=True,
    )[:5]

    trend_counter = Counter()
    for i in incidents:
        if i.event_date:
            trend_counter[i.event_date.strftime("%Y-%m-%d")] += 1
    trends = [{"date": d, "count": c} for d, c in sorted(trend_counter.items())]

    sources = db.query(DataSource).all()
    freshness = [
        {
            "name": s.name,
            "last_fetched_at": s.last_fetched_at.isoformat() if s.last_fetched_at else None,
        }
        for s in sources
    ]

    return {
        "total_incidents": total,
        "by_category": [{"category": k, "count": v} for k, v in by_category.items()],
        "by_severity": [{"severity": k, "count": v} for k, v in by_severity.items()],
        "recent_incidents": [
            {
                "id": i.id,
                "title": i.title,
                "disaster_type": i.disaster_type,
                "country": i.country,
                "severity_label": i.severity_label,
                "event_date": i.event_date.isoformat() if i.event_date else None,
            }
            for i in recent
        ],
        "trends": trends,
        "freshness": freshness,
    }