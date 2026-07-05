"""AI module — Gemini integration, prompt engineering and rule-based fallback.

Public surface:

* :mod:`app.ai.gemini_client`      - Gemini API wrapper (returns None to fall back).
* :mod:`app.ai.fallback_engine`    - deterministic rule-based generation.
* :mod:`app.ai.negotiation_service`- orchestration + AI-history persistence.
"""
