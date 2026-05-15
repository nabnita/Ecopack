"""
EcoPack — AI Chatbot Service (Groq)
Manages Groq API calls with in-memory conversation history per session.
"""
import uuid
from groq import Groq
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

GROQ_MODEL = "llama-3.1-8b-instant"  # Free tier, fast & capable


def _get_or_create_session(session_id: Optional[str]) -> str:
    sid = session_id or str(uuid.uuid4())
    if sid not in _sessions:
        _sessions[sid] = []
    return sid


def _trim_history(session_id: str):
    history = _sessions[session_id]
    if len(history) > MAX_HISTORY * 2:
        _sessions[session_id] = history[-(MAX_HISTORY * 2):]


def _build_groq_client():
    api_key = settings.groq_api_key
    if not api_key or api_key == "your-groq-api-key-here":
        return None
    return Groq(api_key=api_key)


_client = None


def _get_client():
    global _client
    if _client is None:
        _client = _build_groq_client()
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

    _sessions[sid].append({"role": "user", "content": augmented_message})

    if client is None:
        fallback = _generate_fallback_response(message)
        _sessions[sid].append({"role": "assistant", "content": fallback})
        return {"reply": fallback, "session_id": sid}

    try:
        # Build messages with system prompt + full history
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + [
            {"role": msg["role"], "content": msg["content"]}
            for msg in _sessions[sid]
        ]

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            max_tokens=1024,
        )

        reply = response.choices[0].message.content.strip()

        _sessions[sid].append({"role": "assistant", "content": reply})
        _trim_history(sid)

        logger.info(f"Groq response for session {sid[:8]}… ({len(reply)} chars)")
        return {"reply": reply, "session_id": sid}

    except Exception as e:
        logger.error(f"Groq API error: {e}")

        # Reset client on auth/config errors so it rebuilds cleanly on retry
        error_str = str(e)
        if any(code in error_str for code in ["401", "403", "404", "API_KEY"]):
            _reset_client()

        fallback = (
            "I'm having trouble connecting to the AI service right now. "
            f"Error: {error_str[:150]}"
        )
        return {"reply": fallback, "session_id": sid}


def _generate_fallback_response(message: str) -> str:
    return (
        "I'm EcoBot, your sustainable packaging AI assistant! "
        "Groq is temporarily unavailable, but the rest of EcoPack is working."
    )