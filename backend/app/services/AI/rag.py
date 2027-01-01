from typing import Any

from app.core.logging import logger
from app.services.AI.GEMINI_Client import call_deepseek
from app.services.AI.embeddings import generate_embedding
from app.services.AI.vector_store import search_similar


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
    using Gemini. Always returns citations and separates facts from AI interpretation.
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
    system_prompt = (
        "You are CrisisMind AI, a disaster intelligence assistant. "
        "Answer the user's question using ONLY the retrieved incident context below. "
        "Rules:\n"
        "1. Cite sources using [1], [2], ... matching the numbered context entries.\n"
        "2. Clearly separate source-reported facts from any AI interpretation.\n"
        "3. If the context does not contain enough information, say so explicitly and do not invent facts.\n"
        "4. Never claim an unvalidated severity score is a disaster prediction.\n"
        "5. Keep the answer concise and factual."
    )
    user_prompt = f"Question: {question}\n\nRetrieved incidents:\n{context}"

    answer = await call_deepseek(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
    )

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