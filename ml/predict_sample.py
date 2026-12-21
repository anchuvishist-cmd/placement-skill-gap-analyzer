import os
import joblib
import pandas as pd

MODEL_PATH = os.path.join("models", "placement_model.pkl")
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


def predict_student_placement(student_data: dict, model=None) -> dict:
    if model is None:
        model = joblib.load(MODEL_PATH)

    df_input = pd.DataFrame([[student_data[col] for col in FEATURE_COLS]], columns=FEATURE_COLS)
    pred_class = int(model.predict(df_input)[0])
    if hasattr(model, "predict_proba"):
        prob_placed = float(model.predict_proba(df_input)[0][1])
        prob_pct = round(prob_placed * 100, 2)
    else:
        prob_pct = 100.0 if pred_class == 1 else 0.0

    return {
        "prediction": "Placed" if pred_class == 1 else "Not Placed",
        "placement_probability_pct": prob_pct,
    }


if __name__ == "__main__":
    loaded_model = joblib.load(MODEL_PATH)
    samples = {
        "strong": {
            "cgpa": 9.1,
            "aptitude_score": 92.0,
            "communication_score": 90.0,
            "coding_score": 94.0,
            "projects": 4,
            "internships": 2,
            "certifications": 5,
            "backlogs": 0,
        },
        "average": {
            "cgpa": 7.8,
            "aptitude_score": 75.0,
            "communication_score": 80.0,
            "coding_score": 72.0,
            "projects": 2,
            "internships": 1,
            "certifications": 3,
            "backlogs": 0,
        },
        "needs_work": {
            "cgpa": 6.4,
            "aptitude_score": 55.0,
            "communication_score": 58.0,
            "coding_score": 48.0,
            "projects": 1,
            "internships": 0,
            "certifications": 1,
            "backlogs": 2,
        },
    }

    for label, student in samples.items():
        print(f"[{label}] -> {predict_student_placement(student, loaded_model)}")
