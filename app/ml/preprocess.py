"""
EcoPack — ML Preprocessing Pipeline
Handles feature encoding and transformation for model input.
"""
import numpy as np
import pandas as pd
from typing import Dict, Any, List

# ─── Feature Mappings ─────────────────────────────────────────────────────────

ORDINAL_MAP = {
    "Low": 0,
    "Medium": 1,
    "High": 2,
}

PRODUCT_TYPES = [
    "Electronics",
    "Food",
    "Cosmetics",
    "Clothing",
    "Furniture",
    "Pharmaceuticals",
    "Toys",
    "Books",
    "Jewelry",
    "Other",
]

FEATURE_COLUMNS = [
    "fragility_enc",
    "moisture_sensitivity_enc",
    "weight_category_enc",
    "eco_priority_enc",
    "cost_sensitivity_enc",
] + [f"product_type_{pt}" for pt in PRODUCT_TYPES]


def encode_features(data: Dict[str, Any]) -> np.ndarray:
    """
    Encodes raw input dict into a numeric feature vector.

    Args:
        data: dict with keys matching PredictionRequest fields.

    Returns:
        numpy array of shape (1, n_features)
    """
    row: Dict[str, float] = {}

    # Ordinal encoding for level fields
    row["fragility_enc"] = ORDINAL_MAP.get(data.get("fragility", "Medium"), 1)
    row["moisture_sensitivity_enc"] = ORDINAL_MAP.get(data.get("moisture_sensitivity", "Medium"), 1)
    row["weight_category_enc"] = ORDINAL_MAP.get(data.get("weight_category", "Medium"), 1)
    row["eco_priority_enc"] = ORDINAL_MAP.get(data.get("eco_priority", "Medium"), 1)
    row["cost_sensitivity_enc"] = ORDINAL_MAP.get(data.get("cost_sensitivity", "Medium"), 1)

    # One-hot encoding for product_type
    product_type = data.get("product_type", "Other")
    for pt in PRODUCT_TYPES:
        row[f"product_type_{pt}"] = 1.0 if pt.lower() == product_type.lower() else 0.0

    # Build ordered array
    feature_vector = np.array([[row.get(col, 0.0) for col in FEATURE_COLUMNS]], dtype=np.float32)
    return feature_vector


def build_training_dataframe(records: List[Dict[str, Any]]) -> pd.DataFrame:
    """
    Encodes a list of raw records into a training-ready DataFrame.
    """
    rows = []
    for record in records:
        encoded = encode_features(record)
        rows.append(encoded[0])
    return pd.DataFrame(rows, columns=FEATURE_COLUMNS)
