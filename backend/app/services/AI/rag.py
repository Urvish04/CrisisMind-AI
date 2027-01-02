from typing import Any

from app.core.logging import logger
from app.services.AI.GEMINI_Client import call_deepseek
from app.services.AI.cloud_mode import is_cloud_mode
from app.services.AI.prompts import qa_prompt
from app.db.database import SessionLocal
from app.models.incident import Incident


def _format_db_context(incidents: list[Incident]) -> str:
    lines = []
    for i, inc in enumerate(incidents, start=1):
        lines.append(
            f"[{i}] ID {inc.id} | {inc.title} | Type: {inc.disaster_type} | "
            f"Country: {inc.country} | Severity: {inc.severity_label} | "
            f"Date: {inc.event_date} | Source: {inc.source_url}"
        )
    return "\n".join(lines)


def _db_citations(incidents: list[Incident]) -> list[dict[str, Any]]:
    return [
        {
            "incident_id": inc.id,
            "title": inc.title,
            "source_url": inc.source_url,
            "score": 0.0,
        }
        for inc in incidents
    ]


def _format_vector_context(hits: list[dict[str, Any]]) -> str:
    lines = []
    for i, h in enumerate(hits, start=1):
        p = h.get("payload") or {}
        lines.append(
            f"[{i}] ID {h.get('incident_id')} | {p.get('title', 'Unknown')} | "
            f"Type: {p.get('disaster_type', 'unknown')} | "
            f"Country: {p.get('country', 'unknown')} | "
            f"Severity: {p.get('severity_label', 'unknown')} | "
            f"Date: {p.get('event_date', 'unknown')} | "
            f"Source: {p.get('source_url', 'N/A')}"
        )
    return "\n".join(lines)


def _vector_citations(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "incident_id": h.get("incident_id"),
            "title": (h.get("payload") or {}).get("title"),
            "source_url": (h.get("payload") or {}).get("source_url"),
            "score": round(h.get("score", 0), 3),
        }
        for h in hits
    ]


async def rag_answer(question: str, limit: int = 5) -> dict[str, Any]:
    if is_cloud_mode():
        # Cloud mode: skip embeddings/Qdrant, use latest incidents from DB
        db = SessionLocal()
        try:
            incidents = (
                db.query(Incident)
                .order_by(Incident.event_date.desc())
                .limit(limit)
                .all()
            )
        finally:
            db.close()

        if not incidents:
            return {
                "answer": "No incidents are available yet.",
                "citations": [],
                "used_context": False,
            }

        context = _format_db_context(incidents)
        answer = await call_deepseek(messages=qa_prompt(question, context))

        if not answer:
            return {
                "answer": (
                    "The AI model is temporarily unavailable. Here are the most recent "
                    "incidents from the database:\n\n" + context
                ),
                "citations": _db_citations(incidents),
                "used_context": True,
                "fallback": True,
            }

        logger.info(f"[cloud] RAG answer generated for: {question[:80]}")
        return {
            "answer": answer,
            "citations": _db_citations(incidents),
            "used_context": True,
        }

    # Local mode: embeddings + Qdrant (imports delayed until this branch runs)
    from app.services.AI.embeddings import generate_embedding
    from app.services.AI.vector_store import search_similar

    query_embedding = generate_embedding(question)
    hits = search_similar(query_embedding, limit=limit)

    if not hits:
        return {
            "answer": "No matching incidents were found.",
            "citations": [],
            "used_context": False,
        }

    context = _format_vector_context(hits)
    answer = await call_deepseek(messages=qa_prompt(question, context))

    if not answer:
        return {
            "answer": "The AI model is temporarily unavailable.\n\n" + context,
            "citations": _vector_citations(hits),
            "used_context": True,
            "fallback": True,
        }

    return {
        "answer": answer,
        "citations": _vector_citations(hits),
        "used_context": True,
    }