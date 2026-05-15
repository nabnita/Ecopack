"""
EcoPack — API Route: POST /api/chat
Module 5: AI Packaging Assistant (Google Gemini)
"""
from fastapi import APIRouter, HTTPException
from app.schemas.packaging import ChatRequest, ChatResponse
from app.services.ai_service import chat
from app.core.logging import logger

router = APIRouter()


@router.post("/chat", response_model=ChatResponse, summary="Chat with EcoBot AI assistant")
async def chat_endpoint(request: ChatRequest) -> ChatResponse:
    """
    Chat with EcoBot — an AI packaging expert powered by Google Gemini.

    - Maintains conversation history per session
    - Supports context injection (e.g., current recommendation)
    - Falls back gracefully if Gemini is not configured
    """
    logger.info(f"Chat request session={request.session_id}, msg_len={len(request.message)}")
    try:
        result = await chat(
            message=request.message,
            session_id=request.session_id,
            context=request.context,
        )
        return ChatResponse(
            success=True,
            reply=result["reply"],
            session_id=result["session_id"],
        )
    except Exception as e:
        logger.error(f"Chat failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")
