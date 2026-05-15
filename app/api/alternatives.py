"""
EcoPack — API Route: POST /api/alternatives
Module 3: Smart Alternatives Engine
"""
from fastapi import APIRouter, HTTPException
from app.schemas.packaging import AlternativesRequest, AlternativesResponse
from app.services.packaging_service import get_alternatives
from app.core.logging import logger

router = APIRouter()


@router.post("/alternatives", response_model=AlternativesResponse, summary="Get top packaging alternatives")
async def alternatives(request: AlternativesRequest) -> AlternativesResponse:
    """
    Returns the top 3 alternative packaging materials with:
    - Comparative scoring
    - Pros and cons
    - Detailed reasoning
    """
    logger.info(f"Alternatives request: product={request.product_type}, current={request.current_material}")
    try:
        result = get_alternatives(request.model_dump())
        return result
    except Exception as e:
        logger.error(f"Alternatives failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Alternatives error: {str(e)}")
