"""Google Gemini API client with graceful degradation.

Thin wrapper around ``google-generativeai``. It returns generated text when a
Gemini API key is configured and the call succeeds, and ``None`` otherwise so the
caller can transparently fall back to the rule-based engine. This mirrors the
SRS "Fallback Logic Implementation": the platform must run fully even without an
active Gemini key.
"""
from __future__ import annotations

import importlib
from typing import Optional

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


def is_available() -> bool:
    """Return whether a Gemini API key is configured."""
    return settings.gemini_enabled


def generate_text(prompt: str) -> Optional[str]:
    """Generate text with Gemini, or ``None`` if unavailable/failed.

    The function never raises: any missing key, missing dependency, or API error
    results in ``None`` so the negotiation service can use the fallback engine.

    Args:
        prompt: The fully-rendered prompt to send to the model.

    Returns:
        The model's text output (stripped), or ``None`` to trigger fallback.
    """
    if not settings.gemini_enabled:
        return None

    try:
        genai = importlib.import_module("google.generativeai")
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        model = genai.GenerativeModel(settings.GEMINI_MODEL)
        response = model.generate_content(prompt)
    except ImportError:
        logger.warning(
            "google-generativeai not installed; using rule-based fallback engine."
        )
        return None
    except Exception as exc:  # noqa: BLE001 - defensive: never break the request
        logger.warning("Gemini API call failed (%s); using fallback engine.", exc)
        return None

    text = getattr(response, "text", None)
    if text and text.strip():
        return text.strip()

    logger.warning("Gemini returned an empty response; using fallback engine.")
    return None
