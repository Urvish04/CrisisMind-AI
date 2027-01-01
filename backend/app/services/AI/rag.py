from typing import Any

from app.core.logging import logger
from app.services.AI.GEMINI_Client import call_deepseek
from app.services.AI.embeddings import generate_embedding
from app.services.AI.vector_store import search_similar
from app.services.AI.prompts import qa_prompt


def _format_context(hits: list[dict[str, Any]]) -> str:
    lines = []
    for i, h in enumerate(hits, start=1):
        p = h.get("payload") or {}
        lines.append(
            f"[{i}] ID {h.get('incident_id')} | {p.get('title', 'Unknown')} | "
            f"Type: {p.get('disaster_type', 'unknown')} | "
            f"Country: {p.get('country', 'unknown')} | "
            f"Severity: {p.get('severity_label', 'unknown')} | "
            f"Date: {p.get('event_date', 'unknown')} | "
            f"Source: {p.get('source_url', 'N/A')} | "
            f"Similarity: {round(h.get('score', 0), 3)}"
        )
    return "\n".join(lines)


def _extract_citations(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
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
    """
    Retrieve relevant incidents via embeddings + Qdrant, then generate an answer
    using the LLM. Always returns citations and separates facts from AI interpretation.
    """
    query_embedding = generate_embedding(question)
    hits = search_similar(query_embedding, limit=limit)

    if not hits:
        return {
            "answer": (
                "No matching incidents were found in the knowledge base for that question. "
                "Try rephrasing or ingesting more recent disaster data."
            ),
            "citations": [],
            "used_context": False,
        }

    context = _format_context(hits)
    messages = qa_prompt(question, context)

    answer = await call_deepseek(messages=messages)

    if not answer:
        fallback = (
            "The AI model is temporarily unavailable. Here are the closest matching incidents "
            "from the database:\n\n"
            + context
        )
        return {
            "answer": fallback,
            "citations": _extract_citations(hits),
            "used_context": True,
            "fallback": True,
        }

    logger.info(f"RAG answer generated for query: {question[:80]}")
    return {
        "answer": answer,
        "citations": _extract_citations(hits),
        "used_context": True,
    }