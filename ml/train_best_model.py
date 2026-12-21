import json
import os
import sys
from datetime import datetime, timezone
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

# Allow running directly as `python ml/train_best_model.py` or as module `python -m ml.train_best_model`
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ml.compare_models import DATA_PATH, FEATURE_COLS, TARGET_COL, evaluate_models

MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "placement_model.pkl")
META_PATH = os.path.join(MODEL_DIR, "model_metadata.json")


def extract_feature_importances(model, feature_cols: list[str]) -> list[dict]:
    estimator = model
    if hasattr(model, "named_steps") and "model" in model.named_steps:
        estimator = model.named_steps["model"]

    if hasattr(estimator, "feature_importances_"):
        raw = np.asarray(estimator.feature_importances_, dtype=float)
    elif hasattr(estimator, "coef_"):
        raw = np.abs(np.asarray(estimator.coef_[0], dtype=float))
    else:
        return [{"feature": col, "importance": 0.0} for col in feature_cols]

    total = raw.sum()
    if total > 0:
        normalized = (raw / total) * 100.0
    else:
        normalized = raw

    pairs = sorted(zip(feature_cols, normalized), key=lambda x: x[1], reverse=True)
    return [{"feature": k, "importance": round(float(v), 2)} for k, v in pairs]


def main():
    df = pd.read_csv(DATA_PATH).drop_duplicates().copy()
    for col in FEATURE_COLS:
        if df[col].isna().any():
            df[col] = df[col].fillna(df[col].median())

    results, fitted_models, (X_test, y_test) = evaluate_models(df)
    best_row = results[0]
    best_name = best_row["model"]
    best_model = fitted_models[best_name]

    preds = best_model.predict(X_test)
    cm = confusion_matrix(y_test, preds, labels=[0, 1]).tolist()

    for row in results:
        row["is_active"] = row["model"] == best_name
        row["status"] = "Active (models/placement_model.pkl)" if row["is_active"] else "Benchmarked"

    counts = df[TARGET_COL].value_counts().to_dict()
    metadata = {
        "active_model": best_name,
        "trained_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "dataset_path": DATA_PATH.replace("\\", "/"),
        "dataset_rows": int(len(df)),
        "train_rows": int(len(df) - len(y_test)),
        "test_rows": int(len(y_test)),
        "class_distribution": {
            "placed": int(counts.get(1, 0)),
            "not_placed": int(counts.get(0, 0)),
        },
        "feature_cols": FEATURE_COLS,
        "benchmarks": results,
        "confusion_matrix": {
            "labels": ["Not Placed", "Placed"],
            "matrix": cm,
        },
        "feature_importances": extract_feature_importances(best_model, FEATURE_COLS),
    }

    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(best_model, MODEL_PATH)
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print(f"Selected Best Model: {best_name}")
    print(
        f"Accuracy: {best_row['accuracy']}% | F1: {best_row['f1']}% | "
        f"CV-F1: {best_row['cv_f1']}% | ROC-AUC: {best_row['roc_auc']}%"
    )
    print(f"Confusion Matrix [Not Placed, Placed]: {cm}")
    print(f"Saved model to {MODEL_PATH}")
    print(f"Saved metadata to {META_PATH}")


if __name__ == "__main__":
    main()
