"""
EcoPack — Pydantic Schemas
All request and response models for the API.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum


# ─── Enums ───────────────────────────────────────────────────────────────────

class FragilityLevel(str, Enum):
    low = "Low"
    medium = "Medium"
    high = "High"


class SensitivityLevel(str, Enum):
    low = "Low"
    medium = "Medium"
    high = "High"


class WeightCategory(str, Enum):
    light = "Light"
    medium = "Medium"
    heavy = "Heavy"


class PriorityLevel(str, Enum):
    low = "Low"
    medium = "Medium"
    high = "High"


# ─── Module 1: Prediction ────────────────────────────────────────────────────

class PredictionRequest(BaseModel):
    product_type: str = Field(..., examples=["Electronics"], description="Type of product to package")
    fragility: FragilityLevel = Field(..., examples=["High"])
    moisture_sensitivity: SensitivityLevel = Field(..., examples=["Low"])
    weight_category: WeightCategory = Field(..., examples=["Light"])
    eco_priority: PriorityLevel = Field(..., examples=["High"])
    cost_sensitivity: PriorityLevel = Field(..., examples=["Medium"])


class PredictionResponse(BaseModel):
    success: bool = True
    recommended_material: str
    prediction_confidence: float
    explanation_summary: str
    material_properties: Dict[str, Any]


# ─── Module 2: Optimization ───────────────────────────────────────────────────

class OptimizationRequest(BaseModel):
    product_type: str = Field(..., examples=["Food"])
    fragility: FragilityLevel = Field(..., examples=["Low"])
    moisture_sensitivity: SensitivityLevel = Field(..., examples=["High"])
    weight_category: WeightCategory = Field(..., examples=["Medium"])
    eco_priority: PriorityLevel = Field(..., examples=["High"])
    cost_sensitivity: PriorityLevel = Field(..., examples=["Low"])


class MaterialScore(BaseModel):
    material: str
    sustainability_score: float
    protection_score: float
    cost_score: float
    total_score: float
    rank: int


class OptimizationResponse(BaseModel):
    success: bool = True
    ranked_materials: List[MaterialScore]
    weights: Dict[str, float]
    top_recommendation: str


# ─── Module 3: Alternatives ───────────────────────────────────────────────────

class AlternativesRequest(BaseModel):
    product_type: str = Field(..., examples=["Cosmetics"])
    fragility: FragilityLevel = Field(..., examples=["Medium"])
    moisture_sensitivity: SensitivityLevel = Field(..., examples=["Medium"])
    weight_category: WeightCategory = Field(..., examples=["Light"])
    eco_priority: PriorityLevel = Field(..., examples=["High"])
    cost_sensitivity: PriorityLevel = Field(..., examples=["Medium"])
    current_material: Optional[str] = Field(None, examples=["Cardboard"])


class Alternative(BaseModel):
    rank: int
    material: str
    eco_score: float
    cost_index: float
    protection_rating: str
    pros: List[str]
    cons: List[str]
    reasoning: str


class AlternativesResponse(BaseModel):
    success: bool = True
    alternatives: List[Alternative]
    comparison_summary: str


# ─── Module 4: Dimensions ────────────────────────────────────────────────────

class DimensionsRequest(BaseModel):
    product_length: float = Field(..., gt=0, examples=[15.0], description="cm")
    product_width: float = Field(..., gt=0, examples=[10.0], description="cm")
    product_height: float = Field(..., gt=0, examples=[8.0], description="cm")
    product_weight: float = Field(..., gt=0, examples=[0.5], description="kg")
    fragility: FragilityLevel = Field(..., examples=["High"])


class DimensionsResponse(BaseModel):
    success: bool = True
    package_length: float
    package_width: float
    package_height: float
    padding_thickness: float
    empty_space_percentage: float
    material_saved_estimate: str
    shipping_efficiency_score: float
    volume_product: float
    volume_package: float
    recommendation_note: str


# ─── Module 5: Chatbot ───────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[str] = Field(None, description="Session ID for conversation memory")
    context: Optional[Dict[str, Any]] = Field(None, description="Optional packaging context")


class ChatResponse(BaseModel):
    success: bool = True
    reply: str
    session_id: str
