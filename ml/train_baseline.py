import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

DATASET_PATH = os.path.join("dataset", "placement_data.csv")
MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "placement_model.pkl")


def create_sample_data(n_samples: int = 500, seed: int = 42) -> pd.DataFrame:
    """Create a realistic sample dataset if CSV is not yet placed in dataset/."""
    rng = np.random.default_rng(seed)

    cgpa = np.round(rng.uniform(5.5, 9.8, n_samples), 2)
    aptitude_score = np.round(rng.uniform(35, 98, n_samples), 1)
    communication_score = np.round(rng.uniform(35, 95, n_samples), 1)
    coding_score = np.round(rng.uniform(25, 100, n_samples), 1)
    projects = rng.integers(0, 6, n_samples)
    internships = rng.integers(0, 4, n_samples)
    certifications = rng.integers(0, 6, n_samples)
    backlogs = rng.integers(0, 5, n_samples)

    # Weighted employability score to generate realistic binary labels
    score = (
        (cgpa - 6.0) * 1.4
        + (aptitude_score - 50) * 0.04
        + (communication_score - 50) * 0.035
        + (coding_score - 50) * 0.045
        + projects * 0.45
        + internships * 0.85
        + certifications * 0.25
        - backlogs * 0.75
        + rng.normal(0, 1.2, n_samples)
    )
    placed = (score > 2.2).astype(int)

    return pd.DataFrame(
        {
            "cgpa": cgpa,
            "aptitude_score": aptitude_score,
            "communication_score": communication_score,
            "coding_score": coding_score,
            "projects": projects,
            "internships": internships,
            "certifications": certifications,
            "backlogs": backlogs,
            "placed": placed,
        }
    )


def load_and_clean_data() -> pd.DataFrame:
    if os.path.exists(DATASET_PATH):
        df = pd.read_csv(DATASET_PATH)
        print(f"Loaded dataset from {DATASET_PATH} with shape {df.shape}")
    else:
        print(f"{DATASET_PATH} not found. Generating sample data for Day-1 practice...")
        df = create_sample_data()

    # Basic cleaning: remove duplicates and fill missing numeric values with median
    df = df.drop_duplicates().copy()
    for col in df.columns:
        if df[col].isna().sum() > 0:
            df[col] = df[col].fillna(df[col].median())

    return df


def main():
    df = load_and_clean_data()

    feature_cols = [
        "cgpa",
        "aptitude_score",
        "communication_score",
        "coding_score",
        "projects",
        "internships",
        "certifications",
        "backlogs",
    ]
    target_col = "placed"

    X = df[feature_cols]
    y = df[target_col]

    # 80% train, 20% test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Model 1: Logistic Regression (with scaling)
    lr_pipeline = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )
    lr_pipeline.fit(X_train, y_train)
    lr_preds = lr_pipeline.predict(X_test)
    lr_acc = accuracy_score(y_test, lr_preds)

    # Model 2: Random Forest
    rf_model = RandomForestClassifier(
        n_estimators=150, max_depth=8, random_state=42
    )
    rf_model.fit(X_train, y_train)
    rf_preds = rf_model.predict(X_test)
    rf_acc = accuracy_score(y_test, rf_preds)

    print(f"\nLogistic Regression Test Accuracy: {lr_acc:.4f}")
    print(f"Random Forest Test Accuracy:       {rf_acc:.4f}")

    best_model = rf_model if rf_acc >= lr_acc else lr_pipeline
    best_name = "Random Forest" if rf_acc >= lr_acc else "Logistic Regression"
    best_preds = rf_preds if rf_acc >= lr_acc else lr_preds

    print(f"\nSelected Best Model: {best_name}")
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, best_preds))
    print("\nClassification Report:")
    print(classification_report(y_test, best_preds, target_names=["Not Placed", "Placed"]))

    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(best_model, MODEL_PATH)
    print(f"Saved trained model to {MODEL_PATH}")


if __name__ == "__main__":
    main()