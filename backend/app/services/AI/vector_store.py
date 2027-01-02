import os
from typing import Any

from app.core.logging import logger

COLLECTION_NAME = "crisis_incidents"
VECTOR_SIZE = 384  # all-MiniLM-L6-v2

QDRANT_URL = os.getenv("QDRANT_URL")

_client = None


def get_client():
    global _client
    from qdrant_client import QdrantClient

    if _client is None:
        if QDRANT_URL:
            _client = QdrantClient(url=QDRANT_URL)
            logger.info(f"Qdrant client connected to server at {QDRANT_URL}")
        else:
            from pathlib import Path
            local_path = Path(__file__).resolve().parents[4] / "qdrant_data"
            local_path.mkdir(parents=True, exist_ok=True)
            _client = QdrantClient(path=str(local_path))
            logger.info(f"Qdrant local client initialized at {local_path}")
    return _client


def ensure_collection() -> None:
    from qdrant_client.models import Distance, VectorParams

    client = get_client()
    existing = [c.name for c in client.get_collections().collections]
    if COLLECTION_NAME not in existing:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
        )
        logger.info(f"Created Qdrant collection: {COLLECTION_NAME}")


def upsert_incident_vector(
    incident_id: int,
    embedding: list[float],
    payload: dict[str, Any] | None = None,
) -> None:
    from qdrant_client.models import PointStruct

    ensure_collection()
    client = get_client()
    client.upsert(
        collection_name=COLLECTION_NAME,
        points=[
            PointStruct(
                id=incident_id,
                vector=embedding,
                payload=payload or {"incident_id": incident_id},
            )
        ],
    )


def search_similar(
    query_embedding: list[float],
    limit: int = 5,
) -> list[dict[str, Any]]:
    ensure_collection()
    client = get_client()
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding,
        limit=limit,
    )
    return [
        {
            "incident_id": r.id,
            "score": r.score,
            "payload": r.payload,
        }
        for r in results.points
    ]