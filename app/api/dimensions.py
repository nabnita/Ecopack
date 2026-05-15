"""
EcoPack — API Route: POST /api/dimensions
Module 4: Packaging Dimension Optimizer
"""
from fastapi import APIRouter, HTTPException
from app.schemas.packaging import DimensionsRequest, DimensionsResponse
from app.services.packaging_service import calculate_dimensions
from app.core.logging import logger

router = APIRouter()


@router.post("/dimensions", response_model=DimensionsResponse, summary="Calculate optimal packaging dimensions")
async def dimensions(request: DimensionsRequest) -> DimensionsResponse:
    """
    Estimates optimal packaging dimensions with padding allowances.

    - Calculates padding based on fragility level
    - Reports empty space percentage and material savings
    - Returns shipping efficiency score
    """
    logger.info(f"Dimensions request: {request.product_length}x{request.product_width}x{request.product_height}cm, {request.product_weight}kg")
    try:
        result = calculate_dimensions(request.model_dump())
        return result
    except Exception as e:
        logger.error(f"Dimensions failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Dimensions error: {str(e)}")
