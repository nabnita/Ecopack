"""
EcoPack — API Route: POST /api/predict
Module 1: Core Packaging Recommendation Engine
"""
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.packaging import PredictionRequest, PredictionResponse
from app.ml.inference import get_predictor
from app.core.config import get_settings
from app.core.logging import logger

router = APIRouter()


@router.post("/predict", response_model=PredictionResponse, summary="Predict best packaging material")
async def predict_packaging(
    request: PredictionRequest,
    settings=Depends(get_settings),
) -> PredictionResponse:
    """
    Predicts the best packaging material for a given product using the ML model.

    - Loads a pre-trained scikit-learn model (falls back to rule-based if unavailable)
    - Returns material recommendation with confidence score and explanation
    """
    logger.info(f"Prediction request: {request.product_type} / {request.fragility}")
    try:
        predictor = get_predictor(settings.model_full_path)
        result = predictor.predict(request.model_dump())
        return PredictionResponse(**result)
    except Exception as e:
        logger.error(f"Prediction failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")
