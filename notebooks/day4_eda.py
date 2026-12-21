from pathlib import Path
import os
import matplotlib

if os.environ.get("SHOW_PLOTS") != "1":
    matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

BG_FIG = "#10181c"
BG_AX = "#182329"
GOLD = "#d4a843"
MATCHA = "#3f6b56"
CREAM = "#f7e7be"
TEXT = "#eef5f1"
SPINE = "#465a63"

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


def _style_ax(ax, title: str, xlabel: str, ylabel: str) -> None:
    ax.set_facecolor(BG_AX)
    ax.set_title(title, color=CREAM, fontsize=11.5, fontweight="bold", pad=10)
    ax.set_xlabel(xlabel, color=TEXT, fontsize=9.5)
    ax.set_ylabel(ylabel, color=TEXT, fontsize=9.5)
    ax.tick_params(colors=TEXT, labelsize=8.8)
    ax.grid(axis="y", linestyle="--", alpha=0.2, color=TEXT)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color(SPINE)
    ax.spines["left"].set_color(SPINE)


def _save_fig(fig, out_dir: Path, filename: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / filename
    plt.tight_layout()
    fig.savefig(path, facecolor=fig.get_facecolor(), dpi=140)
    if os.environ.get("SHOW_PLOTS") == "1":
        plt.show()
    plt.close(fig)


def load_data() -> pd.DataFrame:
    dataset_path = Path("dataset/placement.csv")
    history_path = Path("prediction_history.csv")

    if dataset_path.exists():
        df = pd.read_csv(dataset_path)
    elif history_path.exists():
        df = pd.read_csv(history_path)
    else:
        raise FileNotFoundError("Neither dataset/placement.csv nor prediction_history.csv found.")

    if "status" not in df.columns:
        if "prediction" in df.columns:
            df["status"] = df["prediction"]
        elif "placed" in df.columns:
            df["status"] = df["placed"].map({1: "Placed", 0: "Not Placed"})

    if "placed" not in df.columns and "status" in df.columns:
        df["placed"] = df["status"].map({"Placed": 1, "Not Placed": 0})

    return df


def main() -> None:
    df = load_data()
    out_dir = Path("static/images/eda")

    # 1-8. Basic inspection
    print("\nFIRST 5 ROWS")
    print(df.head())

    print("\nDATASET SHAPE")
    print("Rows:", df.shape[0], "| Columns:", df.shape[1])

    print("\nCOLUMN NAMES")
    print(df.columns.tolist())

    print("\nDATASET INFORMATION")
    df.info()

    print("\nSTATISTICAL SUMMARY")
    print(df.describe(include="all").round(2))

    print("\nMISSING VALUES")
    print(df.isnull().sum())

    print("\nDUPLICATE RECORDS")
    print(int(df.duplicated().sum()))

    # 9-12. Status, averages, probability/readiness summaries
    if "status" in df.columns:
        print("\nPLACEMENT STATUS")
        status_counts = df["status"].value_counts()
        print(status_counts)

        fig, ax = plt.subplots(figsize=(7, 4.5))
        fig.patch.set_facecolor(BG_FIG)
        status_counts.plot(kind="bar", ax=ax, color=MATCHA, edgecolor=GOLD, linewidth=1.1)
        _style_ax(ax, "Placement Status", "Placement Status", "Number of Students")
        plt.xticks(rotation=0)
        _save_fig(fig, out_dir, "01_placement_status.png")

    if "cgpa" in df.columns:
        print("\nAVERAGE CGPA")
        if "status" in df.columns:
            print(df.groupby("status")["cgpa"].mean().round(2))

        fig, ax = plt.subplots(figsize=(7, 4.5))
        fig.patch.set_facecolor(BG_FIG)
        df["cgpa"].dropna().plot(kind="hist", bins=10, ax=ax, color=GOLD, edgecolor=MATCHA)
        _style_ax(ax, "CGPA Distribution", "CGPA", "Number of Students")
        _save_fig(fig, out_dir, "02_cgpa_hist.png")

    score_cols = [c for c in ["aptitude_score", "communication_score", "coding_score"] if c in df.columns]
    if score_cols:
        print("\nAVERAGE CORE SCORES")
        print(df[score_cols].mean().round(2))

        fig, ax = plt.subplots(figsize=(7.5, 4.5))
        fig.patch.set_facecolor(BG_FIG)
        means = df[score_cols].mean()
        means.plot(kind="bar", ax=ax, color=[MATCHA, GOLD, "#6e9e86"][: len(means)], edgecolor=CREAM)
        _style_ax(ax, "Average Assessment Scores", "Metric", "Average Score")
        plt.xticks(rotation=15)
        _save_fig(fig, out_dir, "03_avg_scores.png")

    if "probability" in df.columns:
        placed_df = df[df["status"] == "Placed"] if "status" in df.columns else df
        print("\nAVERAGE PROBABILITY (PLACED)")
        print(round(placed_df["probability"].mean(), 2))

        fig, ax = plt.subplots(figsize=(7, 4.5))
        fig.patch.set_facecolor(BG_FIG)
        placed_df["probability"].dropna().plot(kind="hist", bins=10, ax=ax, color=GOLD, edgecolor=CREAM)
        _style_ax(ax, "Probability Distribution (Placed)", "Probability (%)", "Records")
        _save_fig(fig, out_dir, "04_probability_hist.png")

    # 15-17. Crosstabs (Target Role vs Status)
    if "target_role" in df.columns and "status" in df.columns:
        role_ct = pd.crosstab(df["target_role"], df["status"])
        print("\nTARGET ROLE VS PLACEMENT")
        print(role_ct)

        fig, ax = plt.subplots(figsize=(8, 4.8))
        fig.patch.set_facecolor(BG_FIG)
        role_ct.plot(kind="bar", ax=ax, color=[GOLD, MATCHA], edgecolor=CREAM)
        _style_ax(ax, "Target Role vs Placement Status", "Target Role", "Number of Students")
        plt.xticks(rotation=20)
        _save_fig(fig, out_dir, "05_role_vs_status.png")

    # 18-22. Group means by status for numeric features
    if "status" in df.columns:
        for col in FEATURE_COLS:
            if col not in df.columns:
                continue
            grp = df.groupby("status")[col].mean()
            print(f"\nAVERAGE {col.upper()} VS PLACEMENT")
            print(grp.round(2))

            fig, ax = plt.subplots(figsize=(7, 4.2))
            fig.patch.set_facecolor(BG_FIG)
            grp.plot(kind="bar", ax=ax, color=GOLD, edgecolor=MATCHA, linewidth=1.1)
            _style_ax(ax, f"Average {col} vs Placement Status", "Placement Status", f"Average {col}")
            plt.xticks(rotation=0)
            _save_fig(fig, out_dir, f"mean_{col}_vs_status.png")

    # 24. Correlation heatmap
    corr_cols = [
        c for c in [
            "cgpa",
            "aptitude_score",
            "communication_score",
            "coding_score",
            "projects",
            "internships",
            "certifications",
            "backlogs",
            "role_readiness_pct",
            "probability",
        ]
        if c in df.columns
    ]
    if len(corr_cols) >= 2:
        corr = df[corr_cols].corr()
        print("\nCORRELATION MATRIX")
        print(corr.round(2))

        fig, ax = plt.subplots(figsize=(8.5, 6.2))
        fig.patch.set_facecolor(BG_FIG)
        im = ax.imshow(corr, cmap="YlGnBu", interpolation="nearest", vmin=-1, vmax=1)
        cbar = fig.colorbar(im, ax=ax)
        cbar.ax.yaxis.set_tick_params(color=TEXT)
        plt.setp(cbar.ax.get_yticklabels(), color=TEXT)
        ax.set_xticks(range(len(corr.columns)))
        ax.set_yticks(range(len(corr.columns)))
        ax.set_xticklabels(corr.columns, rotation=40, ha="right", color=TEXT)
        ax.set_yticklabels(corr.columns, color=TEXT)
        ax.set_title("Correlation Analysis", color=CREAM, fontsize=12, fontweight="bold", pad=12)
        _save_fig(fig, out_dir, "06_correlation_heatmap.png")

    # 25. Prepare X and y for ML
    available_features = [c for c in FEATURE_COLS if c in df.columns]
    X = df[available_features].copy()
    y = df["placed"].copy() if "placed" in df.columns else df["status"].copy()

    print("\nINPUT FEATURES")
    print(X.head())
    print("\nTARGET VARIABLE")
    print(y.head())
    print("\nINPUT DATA SHAPE:", X.shape, "| TARGET DATA SHAPE:", y.shape)
    print("FEATURE COLUMNS:", X.columns.tolist())
    print(f"\nSaved EDA charts in: {out_dir}")


if __name__ == "__main__":
    main()