import re
from typing import Any

from sentence_transformers import SentenceTransformer

from app.core.logging import logger

MODEL_NAME = "all-MiniLM-L6-v2"
_model: SentenceTransformer | None = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        logger.info(f"Loading embedding model: {MODEL_NAME}")
        _model = SentenceTransformer(MODEL_NAME)
        logger.info("Embedding model loaded")
    return _model


def clean_incident_text(title: str | None, description: str | None) -> str:
    """
    Step 32: Clean and normalize incident text before embedding.
    - Removes HTML tags
    - Normalizes whitespace
    - Handles missing descriptions gracefully
    - Preserves meaningful information
    """
    parts = []
    if title:
        parts.append(title)
    if description and description.strip() and description.strip() != (title or "").strip():
        parts.append(description)

    text = " ".join(parts)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text or "Untitled disaster incident"


def generate_embedding(text: str) -> list[float]:
    """Step 33: Convert cleaned text into a vector embedding."""
    cleaned = clean_incident_text(text, None)
    model = get_model()
    vector = model.encode(cleaned, normalize_embeddings=True)
    return vector.tolist()


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    model = get_model()
    cleaned = [clean_incident_text(t, None) for t in texts]
    vectors = model.encode(cleaned, normalize_embeddings=True)
    return [v.tolist() for v in vectors]