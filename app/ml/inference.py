"""
EcoPack — ML Inference Engine
Loads model.joblib and provides prediction with confidence + explanation.
"""
import joblib
import numpy as np
from pathlib import Path
from typing import Dict, Any, Optional
from app.ml.preprocess import encode_features
from app.core.logging import logger

# ─── Label Mappings ───────────────────────────────────────────────────────────

MATERIAL_LABELS = [
    "Corrugated Cardboard",
    "Molded Pulp",
    "Bioplastic",
    "Recycled Plastic",
    "Foam Cushioning",
    "Glass",
    "Bamboo",
    "Hemp Fabric",
]

MATERIAL_PROPERTIES: Dict[str, Dict[str, Any]] = {
    "Corrugated Cardboard": {
        "eco_rating": "⭐⭐⭐⭐",
        "cost": "Low",
        "recyclable": True,
        "biodegradable": True,
        "best_for": ["Books", "Clothing", "Food"],
        "color": "#4CAF50",
    },
    "Molded Pulp": {
        "eco_rating": "⭐⭐⭐⭐⭐",
        "cost": "Medium",
        "recyclable": True,
        "biodegradable": True,
        "best_for": ["Electronics", "Food", "Pharmaceuticals"],
        "color": "#8BC34A",
    },
    "Bioplastic": {
        "eco_rating": "⭐⭐⭐",
        "cost": "High",
        "recyclable": False,
        "biodegradable": True,
        "best_for": ["Food", "Cosmetics"],
        "color": "#66BB6A",
    },
    "Recycled Plastic": {
        "eco_rating": "⭐⭐⭐",
        "cost": "Low",
        "recyclable": True,
        "biodegradable": False,
        "best_for": ["Toys", "Furniture", "Electronics"],
        "color": "#42A5F5",
    },
    "Foam Cushioning": {
        "eco_rating": "⭐⭐",
        "cost": "Medium",
        "recyclable": False,
        "biodegradable": False,
        "best_for": ["Electronics", "Jewelry", "Pharmaceuticals"],
        "color": "#FFA726",
    },
    "Glass": {
        "eco_rating": "⭐⭐⭐⭐",
        "cost": "High",
        "recyclable": True,
        "biodegradable": False,
        "best_for": ["Cosmetics", "Food", "Pharmaceuticals"],
        "color": "#26C6DA",
    },
    "Bamboo": {
        "eco_rating": "⭐⭐⭐⭐⭐",
        "cost": "High",
        "recyclable": True,
        "biodegradable": True,
        "best_for": ["Cosmetics", "Electronics", "Jewelry"],
        "color": "#9CCC65",
    },
    "Hemp Fabric": {
        "eco_rating": "⭐⭐⭐⭐⭐",
        "cost": "High",
        "recyclable": True,
        "biodegradable": True,
        "best_for": ["Clothing", "Cosmetics"],
        "color": "#A5D6A7",
    },
}

EXPLANATION_TEMPLATES = {
    "Corrugated Cardboard": "Corrugated cardboard is an excellent all-round choice. It's lightweight, cost-effective, and highly recyclable — ideal for products that need reliable structural protection without heavy eco impact.",
    "Molded Pulp": "Molded pulp provides premium sustainable protection. Its 3D-formed cushioning is perfect for fragile or irregular products, and it's 100% compostable at end-of-life.",
    "Bioplastic": "Bioplastic offers a sustainable alternative to conventional plastics. It's derived from renewable sources, biodegradable, and well-suited for food-contact and moisture-sensitive items.",
    "Recycled Plastic": "Recycled plastic diverts waste from landfills while providing excellent moisture resistance and durability. A pragmatic choice balancing cost and environmental responsibility.",
    "Foam Cushioning": "Foam cushioning delivers exceptional shock absorption for high-fragility products. While less eco-friendly, it remains the industry benchmark for protecting sensitive electronics and precision instruments.",
    "Glass": "Glass packaging is infinitely recyclable and chemically inert — the gold standard for premium cosmetics, food, and pharmaceutical products where material purity matters.",
    "Bamboo": "Bamboo grows rapidly without pesticides and is naturally antimicrobial. Its combination of strength, sustainability, and premium feel makes it ideal for luxury and eco-conscious brands.",
    "Hemp Fabric": "Hemp fabric is one of the most sustainable textiles available. It's durable, breathable, biodegradable, and perfect for soft packaging of clothing and organic beauty products.",
}


class PackagingPredictor:
    """Loads and runs the scikit-learn packaging recommendation model."""

    def __init__(self, model_path: Path):
        self.model_path = model_path
        self.model = None
        self._load_model()

    def _load_model(self):
        if self.model_path.exists():
            try:
                self.model = joblib.load(self.model_path)
                logger.info(f"Model loaded from {self.model_path}")
            except Exception as e:
                logger.warning(f"Could not load model: {e}. Using rule-based fallback.")
                self.model = None
        else:
            logger.warning(f"Model not found at {self.model_path}. Using rule-based fallback.")
            self.model = None

    def predict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predicts the recommended packaging material.

        Returns a dict with:
          - recommended_material (str)
          - prediction_confidence (float 0-1)
          - explanation_summary (str)
          - material_properties (dict)
        """
        features = encode_features(data)

        if self.model is not None:
            try:
                label_idx = int(self.model.predict(features)[0])
                probas = self.model.predict_proba(features)[0]
                confidence = float(np.max(probas))
                material = MATERIAL_LABELS[label_idx % len(MATERIAL_LABELS)]
            except Exception as e:
                logger.error(f"Model prediction failed: {e}")
                material, confidence = self._rule_based_predict(data)
        else:
            material, confidence = self._rule_based_predict(data)

        explanation = EXPLANATION_TEMPLATES.get(
            material,
            f"{material} is a solid packaging choice for your product requirements."
        )
        properties = MATERIAL_PROPERTIES.get(material, {})

        return {
            "recommended_material": material,
            "prediction_confidence": round(confidence, 3),
            "explanation_summary": explanation,
            "material_properties": properties,
        }

    def _rule_based_predict(self, data: Dict[str, Any]):
        """
        Rule-based fallback when model is unavailable.
        Returns (material_name, confidence).
        """
        fragility = data.get("fragility", "Medium")
        eco = data.get("eco_priority", "Medium")
        moisture = data.get("moisture_sensitivity", "Medium")
        cost = data.get("cost_sensitivity", "Medium")
        product = data.get("product_type", "Other")
        weight = data.get("weight_category", "Medium")

        # Rule cascade
        if fragility == "High" and eco == "High":
            return "Molded Pulp", 0.87
        if fragility == "High" and eco in ("Low", "Medium"):
            return "Foam Cushioning", 0.82
        if eco == "High" and product in ("Clothing", "Cosmetics"):
            return "Hemp Fabric", 0.79
        if eco == "High" and product in ("Electronics", "Jewelry"):
            return "Bamboo", 0.81
        if moisture == "High" and product == "Food":
            return "Bioplastic", 0.76
        if product in ("Cosmetics", "Pharmaceuticals") and cost in ("Low", "Medium"):
            return "Glass", 0.74
        if weight == "Heavy":
            return "Recycled Plastic", 0.73
        if cost == "Low":
            return "Corrugated Cardboard", 0.85

        return "Corrugated Cardboard", 0.72


# ─── Singleton ────────────────────────────────────────────────────────────────

_predictor: Optional[PackagingPredictor] = None


def get_predictor(model_path: Path) -> PackagingPredictor:
    global _predictor
    if _predictor is None:
        _predictor = PackagingPredictor(model_path)
    return _predictor
