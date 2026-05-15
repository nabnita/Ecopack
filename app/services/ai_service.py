"""
EcoPack — AI Chatbot Service (Google Gemini)
Manages Gemini API calls with in-memory conversation history per session.
"""
import uuid
import google.generativeai as genai
from typing import Dict, Any, Optional, List
from app.core.config import get_settings
from app.core.logging import logger

settings = get_settings()

SYSTEM_PROMPT = """You are EcoBot, an expert AI assistant specializing in sustainable packaging solutions. 
You have deep knowledge about:
- Packaging materials (cardboard, bioplastics, molded pulp, bamboo, hemp, glass, recycled plastics, foam)
- Environmental impact, recyclability, and biodegradability
- Packaging optimization for cost, protection, and sustainability
- Industry regulations and eco-certifications
- What-if analysis for packaging decisions

Guidelines:
- Be concise but informative (3-5 sentences unless detail is requested)
- Use concrete numbers when citing sustainability stats
- Always consider the triple bottom line: Planet, People, Profit
- When comparing materials, use structured pros/cons
- Be encouraging about sustainable choices
"""

_sessions: Dict[str, List[Dict[str, str]]] = {}
MAX_HISTORY = 20


def _get_or_create_session(session_id: Optional[str]) -> str:
    sid = session_id or str(uuid.uuid4())
    if sid not in _sessions:
        _sessions[sid] = []
    return sid


def _trim_history(session_id: str):
    history = _sessions[session_id]
    if len(history) > MAX_HISTORY * 2:
        _sessions[session_id] = history[-(MAX_HISTORY * 2):]


def _build_gemini_client():
    api_key = settings.gemini_api_key
    if not api_key or api_key == "your-gemini-api-key-here":
        return None

    genai.configure(api_key=api_key)

    return genai.GenerativeModel(
        model_name="models/gemini-2.0-flash",  # ✅ Fixed: updated from gemini-1.5-flash
        system_instruction=SYSTEM_PROMPT,
    )


_client = None


def _get_client():
    global _client
    if _client is None:
        _client = _build_gemini_client()
    return _client


def _reset_client():
    """Reset the cached client so it gets rebuilt on the next call."""
    global _client
    _client = None


async def chat(
    message: str,
    session_id: Optional[str] = None,
    context: Optional[Dict[str, Any]] = None,
) -> Dict[str, str]:

    sid = _get_or_create_session(session_id)
    client = _get_client()

    augmented_message = message
    if context:
        ctx_str = ", ".join(f"{k}: {v}" for k, v in context.items())
        augmented_message = f"[User context: {ctx_str}]\n\n{message}"

    _sessions[sid].append({"role": "user", "parts": augmented_message})

    if client is None:
        fallback = _generate_fallback_response(message)
        _sessions[sid].append({"role": "model", "parts": fallback})
        return {"reply": fallback, "session_id": sid}

    try:
        history = [
            {"role": msg["role"], "parts": [msg["parts"]]}
            for msg in _sessions[sid][:-1]
        ]

        response = client.generate_content(
            contents=history + [
                {"role": "user", "parts": [augmented_message]}
            ]
        )

        reply = response.text.strip()

        _sessions[sid].append({"role": "model", "parts": reply})
        _trim_history(sid)

        logger.info(f"Gemini response for session {sid[:8]}… ({len(reply)} chars)")
        return {"reply": reply, "session_id": sid}

    except Exception as e:
        logger.error(f"Gemini API error: {e}")

        # ✅ Reset client on config-level errors so it rebuilds cleanly on retry
        error_str = str(e)
        if any(code in error_str for code in ["404", "403", "API_KEY", "not found"]):
            _reset_client()

        fallback = (
            "I'm having trouble connecting to the AI service right now. "
            f"Error: {error_str[:150]}"
        )
        return {"reply": fallback, "session_id": sid}


def _generate_fallback_response(message: str) -> str:
    return (
        "I'm EcoBot, your sustainable packaging AI assistant! "
        "Gemini is temporarily unavailable, but the rest of EcoPack is working."
    )