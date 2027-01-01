from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.v1.auth import get_current_user
from app.db.database import get_db
from app.models.incident import Incident
from app.models.user import User
from app.schemas.incident import IncidentCreate, IncidentOut, IncidentUpdate
from app.services.severity import assess_severity

router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.get("", response_model=list[IncidentOut])
def list_incidents(
    disaster_type: Optional[str] = None,
    country: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    min_severity: Optional[float] = Query(default=None, ge=0, le=10),
    max_severity: Optional[float] = Query(default=None, ge=0, le=10),
    q: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Incident)

    if disaster_type:
        query = query.filter(Incident.disaster_type == disaster_type)
    if country:
        query = query.filter(Incident.country.ilike(f"%{country}%"))
    if start_date:
        query = query.filter(Incident.event_date >= start_date)
    if end_date:
        query = query.filter(Incident.event_date <= end_date)
    if min_severity is not None:
        query = query.filter(Incident.severity_score >= min_severity)
    if max_severity is not None:
        query = query.filter(Incident.severity_score <= max_severity)
    if q:
        like = f"%{q}%"
        query = query.filter(
            Incident.title.ilike(like) | Incident.description.ilike(like)
        )

    offset = (page - 1) * limit
    return query.order_by(Incident.event_date.desc()).offset(offset).limit(limit).all()


@router.get("/{incident_id}", response_model=IncidentOut)
def get_incident(incident_id: int, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.post("", response_model=IncidentOut, status_code=status.HTTP_201_CREATED)
def create_incident(
    payload: IncidentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    incident = Incident(**payload.model_dump())
    db.add(incident)
    db.commit()
    db.refresh(incident)
    return incident


@router.put("/{incident_id}", response_model=IncidentOut)
def update_incident(
    incident_id: int,
    payload: IncidentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(incident, field, value)

    db.commit()
    db.refresh(incident)
    return incident


@router.delete("/{incident_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_incident(
    incident_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    db.delete(incident)
    db.commit()
    return None


@router.get("/{incident_id}/severity")
def get_incident_severity(incident_id: int, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return assess_severity(
        disaster_type=incident.disaster_type,
        severity_score=incident.severity_score,
        country=incident.country,
    )


@router.post("/{incident_id}/severity/recalculate")
def recalculate_incident_severity(
    incident_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    result = assess_severity(
        disaster_type=incident.disaster_type,
        severity_score=incident.severity_score,
        country=incident.country,
    )
    incident.severity_score = result["score"]
    incident.severity_label = result["label"]
    db.commit()
    db.refresh(incident)
    return result