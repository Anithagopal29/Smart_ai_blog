"""
OpenRouter API client for blog post generation.

This module handles all communication with the OpenRouter API.
It is designed to be called from Django views but has no Django imports
itself (except settings) so it stays testable.
"""

import json
import logging

import httpx
from django.conf import settings

logger = logging.getLogger(__name__)

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

SYSTEM_PROMPT = """\
You are a professional blog writer. When given a topic or prompt,
produce a well-structured blog post in JSON with these keys:

{
  "title": "An engaging, SEO-friendly title",
  "excerpt": "A 1-2 sentence summary for previews",
  "content": "The full article body in plain text with paragraph breaks",
  "tags": ["tag1", "tag2", "tag3"]
}

Return ONLY valid JSON. No markdown fences, no preamble.
"""


def generate_post(prompt: str, model: str | None = None) -> dict:
    """
    Call OpenRouter and return structured blog post data.

    Returns dict with keys: title, excerpt, content, tags, model_used, tokens_used.
    Raises RuntimeError on API or parsing failure.
    """
    model = model or settings.OPENROUTER_DEFAULT_MODEL
    api_key = settings.OPENROUTER_API_KEY

    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY is not set in your environment.")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "Smart AI Blog Generator",
    }

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.7,
        "max_tokens": 2000,
    }

    try:
        with httpx.Client(timeout=60) as client:
            response = client.post(OPENROUTER_URL, headers=headers, json=payload)
            response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        logger.error("OpenRouter HTTP error: %s", exc.response.text)
        raise RuntimeError(f"OpenRouter API returned {exc.response.status_code}") from exc
    except httpx.RequestError as exc:
        logger.error("OpenRouter request error: %s", exc)
        raise RuntimeError("Could not reach OpenRouter API") from exc

    data = response.json()
    content_text = data["choices"][0]["message"]["content"]
    tokens_used = data.get("usage", {}).get("total_tokens", 0)

    # Strip markdown fences if the model ignored our instruction
    clean = content_text.strip()
    if clean.startswith("```"):
        clean = clean.split("\n", 1)[1]  # drop opening fence line
    if clean.endswith("```"):
        clean = clean.rsplit("```", 1)[0]
    clean = clean.strip()

    try:
        result = json.loads(clean)
    except json.JSONDecodeError as exc:
        logger.error("Failed to parse AI response as JSON: %s", clean[:300])
        raise RuntimeError("AI response was not valid JSON") from exc

    result["model_used"] = model
    result["tokens_used"] = tokens_used
    return result
