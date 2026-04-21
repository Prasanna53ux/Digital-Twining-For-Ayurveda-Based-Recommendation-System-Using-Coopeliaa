"""
Synthetic Ayurvedic dosha dataset (5000+ balanced samples).
Labels derived from interpretable rules inspired by classical Ayurvedic tendencies,
with controlled noise for realism. Not a substitute for clinical diagnosis.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)

FEATURES = [
    "age",
    "gender",
    "heart_rate",
    "body_temperature_c",
    "sleep_hours",
    "stress_level",
    "digestion_score",
    "activity_level",
]
TARGET = "dosha"
CLASSES = ["Vata", "Pitta", "Kapha"]


def _sample_features_for_class(cls: str, n: int) -> pd.DataFrame:
    """Sample feature vectors consistent with stylized dosha archetypes."""
    if cls == "Vata":
        age = RNG.integers(18, 75, size=n)
        gender = RNG.choice(["M", "F", "Other"], size=n, p=[0.48, 0.48, 0.04])
        heart_rate = np.clip(RNG.normal(82, 12, n), 55, 115)
        body_temp = np.clip(RNG.normal(36.45, 0.35, n), 35.8, 37.2)
        sleep = np.clip(RNG.normal(5.8, 1.2, n), 3.0, 9.0)
        stress = np.clip(RNG.integers(4, 11, size=n) + RNG.integers(0, 2, size=n), 1, 10)
        digestion = np.clip(RNG.normal(4.5, 1.4, n), 1, 10)
        activity = np.clip(RNG.normal(6.2, 1.5, n), 1, 10)
    elif cls == "Pitta":
        age = RNG.integers(20, 70, size=n)
        gender = RNG.choice(["M", "F", "Other"], size=n, p=[0.5, 0.46, 0.04])
        heart_rate = np.clip(RNG.normal(74, 10, n), 52, 105)
        body_temp = np.clip(RNG.normal(37.0, 0.25, n), 36.4, 37.6)
        sleep = np.clip(RNG.normal(6.8, 0.9, n), 4.5, 9.5)
        stress = np.clip(RNG.normal(6.5, 1.8, n), 1, 10)
        digestion = np.clip(RNG.normal(7.8, 1.1, n), 1, 10)
        activity = np.clip(RNG.normal(7.5, 1.2, n), 1, 10)
    else:  # Kapha
        age = RNG.integers(22, 78, size=n)
        gender = RNG.choice(["M", "F", "Other"], size=n, p=[0.46, 0.5, 0.04])
        heart_rate = np.clip(RNG.normal(68, 8, n), 50, 95)
        body_temp = np.clip(RNG.normal(36.65, 0.28, n), 35.9, 37.1)
        sleep = np.clip(RNG.normal(8.0, 0.85, n), 5.5, 10.0)
        stress = np.clip(RNG.normal(4.0, 1.6, n), 1, 10)
        digestion = np.clip(RNG.normal(5.5, 1.5, n), 1, 10)
        activity = np.clip(RNG.normal(4.2, 1.4, n), 1, 10)

    df = pd.DataFrame(
        {
            "age": age.astype(int),
            "gender": gender,
            "heart_rate": np.round(heart_rate, 1),
            "body_temperature_c": np.round(body_temp, 2),
            "sleep_hours": np.round(sleep, 1),
            "stress_level": np.round(stress).astype(int),
            "digestion_score": np.round(digestion, 1),
            "activity_level": np.round(activity, 1),
        }
    )
    return df


def generate_balanced(n_per_class: int = 2000) -> pd.DataFrame:
    parts = []
    for cls in CLASSES:
        parts.append(_sample_features_for_class(cls, n_per_class))
    df = pd.concat(parts, ignore_index=True)
    df[TARGET] = np.repeat(CLASSES, n_per_class)
    df = df.sample(frac=1.0, random_state=42).reset_index(drop=True)
    return df


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--per-class", type=int, default=2000, help="Samples per dosha class")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "data" / "dosha_synthetic.csv",
    )
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df = generate_balanced(n_per_class=args.per_class)
    df.to_csv(args.out, index=False)
    print(f"Wrote {len(df)} rows to {args.out}")
    print(df[TARGET].value_counts())


if __name__ == "__main__":
    main()
