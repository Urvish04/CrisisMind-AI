import httpx
from typing import Any

from app.core.config import get_settings
from app.core.logging import logger

settings = get_settings()

# Gemini OpenAI-compatible model name
GEMINI_MODEL = "gemini-3.5-flash-lite"

async def call_deepseek(
    messages: list[dict[str, str]],
    temperature: float = 0.3,
    max_tokens: int = 800,
    timeout: float = 60.0,
) -> str | None:
    """
    Send a chat completion request to Gemini's OpenAI-compatible endpoint.
    Returns the assistant text, or None on failure.
    """
    api_key = settings.GEMINI_API_KEY or settings.DEEPSEEK_API_KEY
    if not api_key:
        logger.error("Gemini API key is not configured")
        return None

    base_url = settings.DEEPSEEK_BASE_URL.rstrip("/")
    url = f"{base_url}/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload: dict[str, Any] = {
        "model": GEMINI_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False,
    }

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        body = exc.response.text[:500]
        logger.error(f"Gemini API HTTP {status}: {body}")
        if status == 429:
            return "I'm currently rate-limited by the AI provider. Please try again shortly."
        return None
    except Exception as exc:
        logger.error(f"Gemini API call failed: {exc}")
        return None