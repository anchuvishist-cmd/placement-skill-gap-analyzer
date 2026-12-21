from pathlib import Path
import pandas as pd

DATA_PATH = Path("dataset/prediction_history.csv")


def load_or_fallback_df() -> pd.DataFrame:
    if DATA_PATH.exists():
        return pd.read_csv(DATA_PATH)

    print("dataset/prediction_history.csv not found — using in-memory sample rows for Day 3 check.")
    return pd.DataFrame({
        "cgpa": [8.4, 7.6, 6.5, 8.9, 7.9],
        "aptitude_score": [82, 70, 58, 90, 76],
        "backlogs": [0, 0, 2, 0, 0],
        "target_role": ["Data Analyst", "Python Developer", "ML Engineer", "ML Engineer", "Data Analyst"],
    })


def main() -> None:
    df = load_or_fallback_df()
    print("Initial shape:", df.shape)
    print("\nMissing values:\n", df.isna().sum())

    num_cols = df.select_dtypes(include="number").columns
    df[num_cols] = df[num_cols].fillna(df[num_cols].median())
    if "backlogs" in df.columns:
        df["backlogs"] = df["backlogs"].clip(lower=0)

    if "target_role" in df.columns and "cgpa" in df.columns:
        summary = df.groupby("target_role", dropna=False).agg(
            students=("cgpa", "count"),
            avg_cgpa=("cgpa", "mean"),
        ).round(2)
        print("\nRole summary:\n", summary)


if __name__ == "__main__":
    main()