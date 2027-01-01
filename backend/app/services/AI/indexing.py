from sqlalchemy.orm import Session

from app.core.logging import logger
from app.db.database import SessionLocal
from app.models.incident import Incident
from app.services.AI.embeddings import clean_incident_text, generate_embedding
from app.services.AI.vector_store import upsert_incident_vector


def index_incident(db: Session, incident: Incident) -> None:
    text = clean_incident_text(incident.title, incident.description)
    embedding = generate_embedding(text)
    payload = {
        "incident_id": incident.id,
        "title": incident.title,
        "disaster_type": incident.disaster_type,
        "country": incident.country,
        "severity_label": incident.severity_label,
        "event_date": str(incident.event_date),
        "source_url": incident.source_url,
    }
    upsert_incident_vector(incident.id, embedding, payload)


def index_all_incidents() -> dict:
    db = SessionLocal()
    indexed = 0
    try:
        incidents = db.query(Incident).all()
        for inc in incidents:
            index_incident(db, inc)
            indexed += 1
        logger.info(f"Indexed {indexed} incidents into Qdrant")
    finally:
        db.close()
    return {"indexed": indexed}