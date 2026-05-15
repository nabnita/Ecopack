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

# ─── System Prompt ────────────────────────────────────────────────────────────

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
- If asked about a specific product, tailor advice to that context

You are integrated into the EcoPack Sustainable Packaging Recommendation System. Users may ask about:
- Specific material recommendations and why
- Comparisons between packaging options
- What happens if they change eco priority, fragility, or other inputs
- Industry best practices and certifications
- Cost vs sustainability trade-offs
"""

# ─── Session Memory ───────────────────────────────────────────────────────────

# In-memory store: session_id → list of {role, text} dicts
_sessions: Dict[str, List[Dict[str, str]]] = {}
MAX_HISTORY = 20  # Maximum message pairs to retain per session


def _get_or_create_session(session_id: Optional[str]) -> str:
    sid = session_id or str(uuid.uuid4())
    if sid not in _sessions:
        _sessions[sid] = []
    return sid


def _trim_history(session_id: str):
    history = _sessions[session_id]
    if len(history) > MAX_HISTORY * 2:
        _sessions[session_id] = history[-(MAX_HISTORY * 2):]


# ─── Gemini Client ────────────────────────────────────────────────────────────

def _build_gemini_client():
    api_key = settings.gemini_api_key
    if not api_key or api_key == "your-gemini-api-key-here":
        return None
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(
        model_name=settings.gemini_model,
        system_instruction=SYSTEM_PROMPT,
    )


_client = None


def _get_client():
    global _client
    if _client is None:
        _client = _build_gemini_client()
    return _client


# ─── Chat Function ────────────────────────────────────────────────────────────

async def chat(
    message: str,
    session_id: Optional[str] = None,
    context: Optional[Dict[str, Any]] = None,
) -> Dict[str, str]:
    """
    Sends a message to Gemini and returns the reply with session tracking.

    Args:
        message: User's chat message.
        session_id: Optional existing session ID for conversation continuity.
        context: Optional dict with current packaging context (e.g., last recommendation).

    Returns:
        dict with 'reply' and 'session_id'.
    """
    sid = _get_or_create_session(session_id)
    client = _get_client()

    # Build context-aware message
    augmented_message = message
    if context:
        ctx_str = ", ".join(f"{k}: {v}" for k, v in context.items())
        augmented_message = f"[User context: {ctx_str}]\n\n{message}"

    # Store user message
    _sessions[sid].append({"role": "user", "parts": augmented_message})

    if client is None:
        # Graceful fallback when API key is not configured
        fallback = _generate_fallback_response(message)
        _sessions[sid].append({"role": "model", "parts": fallback})
        return {"reply": fallback, "session_id": sid}

    try:
        # Build Gemini history (exclude current message — already added above)
        history = [
            {"role": msg["role"], "parts": [msg["parts"]]}
            for msg in _sessions[sid][:-1]
        ]

        chat_session = client.start_chat(history=history)
        response = chat_session.send_message(augmented_message)
        reply = response.text.strip()

        _sessions[sid].append({"role": "model", "parts": reply})
        _trim_history(sid)

        logger.info(f"Gemini response for session {sid[:8]}… ({len(reply)} chars)")
        return {"reply": reply, "session_id": sid}

    except Exception as e:
        logger.error(f"Gemini API error: {e}")
        fallback = (
            "I'm having trouble connecting to the AI service right now. "
            "Please check your API key configuration or try again shortly. "
            f"Error: {str(e)[:100]}"
        )
        return {"reply": fallback, "session_id": sid}


def _generate_fallback_response(message: str) -> str:
    """Provides intelligent fallback responses when Gemini is unavailable."""
    msg_lower = message.lower()

    if any(w in msg_lower for w in ["cardboard", "corrugated"]):
        return (
            "Corrugated cardboard is one of the most popular sustainable packaging materials. "
            "It's 70-90% recycled content, widely recyclable, and biodegradable. "
            "It offers good protection for non-fragile items and is very cost-effective. "
            "⚠️ Note: Gemini AI is not configured. Add your GEMINI_API_KEY to .env for full AI responses."
        )
    if any(w in msg_lower for w in ["molded pulp", "pulp"]):
        return (
            "Molded pulp is an eco-champion — made from recycled paper, 100% compostable, "
            "and provides excellent custom-fit protection for fragile products. "
            "Companies like Apple use it for their packaging. "
            "⚠️ Note: Gemini AI is not configured. Add your GEMINI_API_KEY to .env for full AI responses."
        )
    if any(w in msg_lower for w in ["bamboo"]):
        return (
            "Bamboo is one of the fastest-growing plants on Earth — it can grow 90cm/day! "
            "It's naturally antimicrobial, biodegradable, and incredibly strong. "
            "Ideal for premium eco-conscious brands looking for a distinctive aesthetic. "
            "⚠️ Note: Gemini AI is not configured. Add your GEMINI_API_KEY to .env for full AI responses."
        )
    if any(w in msg_lower for w in ["compare", "vs", "versus", "difference"]):
        return (
            "Great question! When comparing packaging materials, consider three dimensions: "
            "1) Sustainability (eco impact, recyclability, biodegradability), "
            "2) Protection (shock absorption, moisture resistance), "
            "3) Cost (material, shipping, manufacturing). "
            "Use our Optimization page for a detailed scored comparison! "
            "⚠️ Note: Gemini AI is not configured. Add your GEMINI_API_KEY to .env for full AI responses."
        )
    if any(w in msg_lower for w in ["fragile", "electronics", "delicate"]):
        return (
            "For fragile electronics, Molded Pulp and custom Foam Cushioning are top choices. "
            "Molded Pulp offers sustainable custom-fit protection, while foam provides maximum shock absorption. "
            "If eco priority is high, go with molded pulp and avoid styrofoam. "
            "⚠️ Note: Gemini AI is not configured. Add your GEMINI_API_KEY to .env for full AI responses."
        )

    return (
        "I'm EcoBot, your sustainable packaging AI assistant! I can help you with: "
        "📦 Material comparisons, 🌱 Sustainability analysis, 💡 What-if scenarios, "
        "and 📊 Packaging optimization insights. "
        "⚠️ Note: Gemini AI is not configured — please add GEMINI_API_KEY to your .env file for full AI-powered responses. "
        "In the meantime, feel free to ask about specific materials!"
    )
