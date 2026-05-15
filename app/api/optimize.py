"""
EcoPack — API Route: POST /api/optimize
Module 2: Packaging Optimization Engine
"""
from fastapi import APIRouter, HTTPException
from app.schemas.packaging import OptimizationRequest, OptimizationResponse
from app.services.packaging_service import optimize_packaging
from app.core.logging import logger

router = APIRouter()


@router.post("/optimize", response_model=OptimizationResponse, summary="Optimize and rank packaging materials")
async def optimize(request: OptimizationRequest) -> OptimizationResponse:
    """
    Scores all packaging materials with weighted criteria:
    - Sustainability: 50%
    - Protection: 30%
    - Cost: 20%

    Returns a ranked list of materials with score breakdown.
    """
    logger.info(f"Optimization request: eco={request.eco_priority}, fragility={request.fragility}")
    try:
        result = optimize_packaging(request.model_dump())
        return result
    except Exception as e:
        logger.error(f"Optimization failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Optimization error: {str(e)}")
