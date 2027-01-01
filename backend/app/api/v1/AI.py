from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.incident import Incident
from app.services.AI.rag import rag_answer
from app.services.AI.prompts import summarize_prompt, impact_prompt, risk_explanation_prompt
from app.services.AI.GEMINI_Client import call_deepseek
from app.services.duplicate_detection import find_potential_duplicates

router = APIRouter(prefix="/ai", tags=["AI Assistant"])


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=1000)
    limit: int = Field(default=5, ge=1, le=10)


@router.post("/chat")
async def ai_chat(payload: ChatRequest):
    return await rag_answer(payload.question, limit=payload.limit)


def _incident_context(incident: Incident) -> str:
    return (
        f"ID {incident.id} | {incident.title} | Type: {incident.disaster_type} | "
        f"Country: {incident.country} | Severity: {incident.severity_label} ({incident.severity_score}) | "
        f"Date: {incident.event_date} | Description: {incident.description or 'N/A'} | "
        f"Source: {incident.source_url or 'N/A'}"
    )


@router.post("/summarize/{incident_id}")
async def ai_summarize(incident_id: int, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    context = _incident_context(incident)
    answer = await call_deepseek(messages=summarize_prompt(context))
    return {"incident_id": incident_id, "summary": answer or "AI unavailable", "source_url": incident.source_url}


@router.post("/impact/{incident_id}")
async def ai_impact(incident_id: int, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    context = _incident_context(incident)
    answer = await call_deepseek(messages=impact_prompt(context))
    return {"incident_id": incident_id, "impact": answer or "AI unavailable"}


@router.post("/risk-explanation/{incident_id}")
async def ai_risk(incident_id: int, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    context = _incident_context(incident)
    answer = await call_deepseek(messages=risk_explanation_prompt(context))
    return {"incident_id": incident_id, "explanation": answer or "AI unavailable"}


@router.get("/duplicates/{incident_id}")
def check_duplicates(incident_id: int, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    matches = find_potential_duplicates(db, incident_id)
    return {"incident_id": incident_id, "potential_duplicates": matches}