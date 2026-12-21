from pathlib import Path
import numpy as np
import pandas as pd

DATA_PATH = Path("dataset/prediction_history.csv")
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


def load_or_fallback_df() -> pd.DataFrame:
    if DATA_PATH.exists():
        return pd.read_csv(DATA_PATH)

    print("dataset/prediction_history.csv not found — using in-memory sample rows for Day 2 check.")
    return pd.DataFrame([
        [8.4, 82, 85, 80, 3, 1, 3, 0],
        [7.6, 70, 74, 68, 2, 1, 2, 0],
        [6.5, 58, 60, 52, 1, 0, 1, 2],
        [8.9, 90, 88, 92, 4, 2, 4, 0],
        [7.9, 76, 78, 74, 2, 1, 2, 0],
    ], columns=FEATURE_COLS)


def main() -> None:
    df = load_or_fallback_df()
    available_cols = [c for c in FEATURE_COLS if c in df.columns]
    matrix = df[available_cols].to_numpy(dtype=np.float64)

    print("Shape:", matrix.shape)
    print("Column means:", np.round(np.mean(matrix, axis=0), 2))
    print("Column stds: ", np.round(np.std(matrix, axis=0), 2))

    col_min = np.min(matrix, axis=0)
    col_max = np.max(matrix, axis=0)
    denom = np.where((col_max - col_min) == 0, 1.0, col_max - col_min)
    scaled = (matrix - col_min) / denom

    weights = np.linspace(0.1, 0.2, len(available_cols))
    weights = weights / np.sum(weights)
    readiness_index = np.round(scaled @ weights * 100, 2)
    print("Sample readiness index:", readiness_index[:5])


if __name__ == "__main__":
    main()