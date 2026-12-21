import os
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

DATA_PATH = os.path.join("dataset", "placement_data.csv")

FEATURE_COLS = [
    "cgpa",
    "aptitude_score",
    "communication_score",
    "coding_score",
    "projects",
    "internships",
    "certifications",
    "backlogs",
]
TARGET_COL = "placed"


def get_candidate_models() -> dict:
    return {
        "Logistic Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("model", LogisticRegression(max_iter=1000, random_state=42)),
        ]),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=150, learning_rate=0.08, max_depth=3, random_state=42
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=200, max_depth=10, min_samples_leaf=2, random_state=42
        ),
        "SVM": Pipeline([
            ("scaler", StandardScaler()),
            ("model", CalibratedClassifierCV(SVC(random_state=42), cv=5, ensemble=False)),
        ]),
        "KNN": Pipeline([
            ("scaler", StandardScaler()),
            ("model", KNeighborsClassifier(n_neighbors=7)),
        ]),
        "Decision Tree": DecisionTreeClassifier(max_depth=6, random_state=42),
    }


def evaluate_models(df: pd.DataFrame) -> tuple[list[dict], dict, tuple]:
    X = df[FEATURE_COLS]
    y = df[TARGET_COL]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    results = []
    fitted_models = {}

    for name, clf in get_candidate_models().items():
        cv_scores = cross_val_score(clf, X_train, y_train, cv=cv, scoring="f1")
        clf.fit(X_train, y_train)
        preds = clf.predict(X_test)
        probs = clf.predict_proba(X_test)[:, 1] if hasattr(clf, "predict_proba") else preds

        fitted_models[name] = clf
        results.append({
            "model": name,
            "accuracy": round(float(accuracy_score(y_test, preds)) * 100, 2),
            "balanced_accuracy": round(float(balanced_accuracy_score(y_test, preds)) * 100, 2),
            "precision": round(float(precision_score(y_test, preds, zero_division=0)) * 100, 2),
            "recall": round(float(recall_score(y_test, preds, zero_division=0)) * 100, 2),
            "f1": round(float(f1_score(y_test, preds, zero_division=0)) * 100, 2),
            "roc_auc": round(float(roc_auc_score(y_test, probs)) * 100, 2),
            "cv_f1": round(float(cv_scores.mean()) * 100, 2),
        })

    results.sort(key=lambda r: (r["cv_f1"], r["roc_auc"], r["accuracy"]), reverse=True)
    return results, fitted_models, (X_test, y_test)


if __name__ == "__main__":
    df = pd.read_csv(DATA_PATH)
    results, _, _ = evaluate_models(df)
    comparison_df = pd.DataFrame(results).rename(columns={
        "model": "Model",
        "accuracy": "Accuracy%",
        "balanced_accuracy": "BalAcc%",
        "precision": "Precision%",
        "recall": "Recall%",
        "f1": "F1%",
        "roc_auc": "ROC-AUC%",
        "cv_f1": "CV-F1%",
    })
    print(f"Dataset: {len(df)} rows | Class counts: {df[TARGET_COL].value_counts().to_dict()}\n")
    print(comparison_df.to_string(index=False))
