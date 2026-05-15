"""
EcoPack -- Model Training Pipeline
Run this script once to generate models/model.joblib

Usage:
    python train_model.py
"""
import sys
import os
import joblib
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, accuracy_score
from sklearn.preprocessing import LabelEncoder

# ─── Resolve paths ────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "sample_dataset.csv"
MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "model.joblib"
ENCODER_PATH = MODEL_DIR / "label_encoder.joblib"

sys.path.insert(0, str(BASE_DIR))
from app.ml.preprocess import build_training_dataframe
from app.ml.inference import MATERIAL_LABELS

ORDINAL_MAP = {"Low": 0, "Medium": 1, "High": 2}


def load_data(path: Path) -> pd.DataFrame:
    print(f"[INFO] Loading dataset from {path}")
    df = pd.read_csv(path)
    print(f"   Loaded {len(df)} rows, columns: {df.columns.tolist()}")
    return df


def preprocess(df: pd.DataFrame):
    """Encode all features and labels."""
    records = df.to_dict(orient="records")
    X_df = build_training_dataframe(records)

    label_enc = LabelEncoder()
    # Ensure consistent label ordering
    label_enc.fit(MATERIAL_LABELS)
    y = label_enc.transform(df["recommended_material"].values)

    return X_df.values, y, label_enc


def train(X: np.ndarray, y: np.ndarray):
    """Trains a RandomForest and evaluates with cross-validation."""
    print("\n[INFO] Training RandomForestClassifier...")
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        min_samples_split=2,
        random_state=42,
        class_weight="balanced",
    )

    cv_scores = cross_val_score(model, X, y, cv=5, scoring="accuracy")
    print(f"   Cross-validation accuracy: {cv_scores.mean():.3f} ± {cv_scores.std():.3f}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"   Test accuracy: {acc:.3f}")

    label_enc = LabelEncoder().fit(MATERIAL_LABELS)
    print("\n[INFO] Classification Report:")
    print(
        classification_report(
            y_test, y_pred,
            target_names=label_enc.classes_,
            zero_division=0,
        )
    )
    return model


def save_model(model, label_enc, model_path: Path, enc_path: Path):
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, model_path)
    joblib.dump(label_enc, enc_path)
    print(f"\n[OK] Model saved to {model_path}")
    print(f"[OK] Label encoder saved to {enc_path}")


def main():
    print("=" * 60)
    print("  EcoPack -- Packaging Recommendation Model Training")
    print("=" * 60)

    if not DATA_PATH.exists():
        print(f"[ERROR] Dataset not found at {DATA_PATH}")
        sys.exit(1)

    df = load_data(DATA_PATH)
    X, y, label_enc = preprocess(df)
    print(f"\n[INFO] Feature matrix: {X.shape}, Labels: {np.unique(y)}")

    model = train(X, y)
    save_model(model, label_enc, MODEL_PATH, ENCODER_PATH)

    print("\n[DONE] Training complete! Run the app with:")
    print("   uvicorn main:app --reload")
    print("=" * 60)


if __name__ == "__main__":
    main()
