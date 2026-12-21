import os
import numpy as np
import pandas as pd

os.makedirs("dataset", exist_ok=True)
rng = np.random.default_rng(42)

n = 1500
cgpa = np.round(np.clip(rng.normal(7.4, 1.0, n), 4.5, 10.0), 2)
aptitude_score = np.round(np.clip(rng.normal(68, 14, n), 25, 100), 1)
communication_score = np.round(np.clip(rng.normal(70, 13, n), 30, 100), 1)
coding_score = np.round(np.clip(rng.normal(66, 16, n), 20, 100), 1)
projects = rng.integers(0, 6, n)
internships = rng.integers(0, 4, n)
certifications = rng.integers(0, 6, n)
backlogs = rng.choice([0, 1, 2, 3, 4], size=n, p=[0.55, 0.20, 0.12, 0.08, 0.05])

# Realistic employability score with balanced outcome distribution and slight noise
score = (
    (cgpa - 5.0) * 8.0
    + aptitude_score * 0.22
    + communication_score * 0.20
    + coding_score * 0.30
    + projects * 4.0
    + internships * 7.5
    + certifications * 1.8
    - backlogs * 8.5
    + rng.normal(0, 7.5, n)
)

# Threshold tuned so placed vs not-placed classes are realistically balanced (~55% / 45%)
placed = (score >= 84.0).astype(int)

df = pd.DataFrame({
    "cgpa": cgpa,
    "aptitude_score": aptitude_score,
    "communication_score": communication_score,
    "coding_score": coding_score,
    "projects": projects,
    "internships": internships,
    "certifications": certifications,
    "backlogs": backlogs,
    "placed": placed,
})

out_path = os.path.join("dataset", "placement_data.csv")
df.to_csv(out_path, index=False)

counts = df["placed"].value_counts().to_dict()
placed_pct = round(counts.get(1, 0) / len(df) * 100, 1)
print(f"Saved {len(df)} rows to {out_path}")
print(f"Class balance -> Placed: {counts.get(1, 0)} ({placed_pct}%), Not Placed: {counts.get(0, 0)} ({round(100 - placed_pct, 1)}%)")
