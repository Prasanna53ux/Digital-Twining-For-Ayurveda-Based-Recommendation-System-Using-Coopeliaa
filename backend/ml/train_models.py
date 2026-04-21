"""Train Random Forest (primary) and Gradient Boosting (comparison); save metrics + artifacts."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

FEATURE_COLS = [
    "age",
    "gender",
    "heart_rate",
    "body_temperature_c",
    "sleep_hours",
    "stress_level",
    "digestion_score",
    "activity_level",
]
TARGET_COL = "dosha"


def build_preprocessor() -> ColumnTransformer:
    numeric = [
        "age",
        "heart_rate",
        "body_temperature_c",
        "sleep_hours",
        "stress_level",
        "digestion_score",
        "activity_level",
    ]
    categorical = ["gender"]
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric),
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
        ]
    )


def train(
    csv_path: Path,
    artifacts_dir: Path,
    test_size: float = 0.2,
    random_state: int = 42,
) -> dict:
    df = pd.read_csv(csv_path)
    X = df[FEATURE_COLS]
    y = df[TARGET_COL]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    preprocessor = build_preprocessor()

    models = {
        "random_forest": RandomForestClassifier(
            n_estimators=300,
            max_depth=20,
            min_samples_leaf=2,
            class_weight="balanced",
            random_state=random_state,
            n_jobs=-1,
        ),
        "gradient_boosting": GradientBoostingClassifier(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.08,
            random_state=random_state,
        ),
    }

    artifacts_dir.mkdir(parents=True, exist_ok=True)
    results: dict = {}

    for name, estimator in models.items():
        pipe = Pipeline([("prep", preprocessor), ("clf", estimator)])
        pipe.fit(X_train, y_train)
        pred = pipe.predict(X_test)
        acc = float(accuracy_score(y_test, pred))
        f1 = float(f1_score(y_test, pred, average="weighted"))
        report = classification_report(y_test, pred, output_dict=True)

        results[name] = {
            "accuracy": acc,
            "f1_weighted": f1,
            "classification_report": report,
        }

        out_path = artifacts_dir / f"{name}_pipeline.joblib"
        joblib.dump(pipe, out_path)
        print(f"{name}: accuracy={acc:.4f} f1_weighted={f1:.4f} -> {out_path}")

    import shutil

    primary = artifacts_dir / "dosha_model.joblib"
    shutil.copy2(artifacts_dir / "random_forest_pipeline.joblib", primary)

    metrics_path = artifacts_dir / "metrics.json"
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Metrics written to {metrics_path}")

    return results


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "data" / "dosha_synthetic.csv",
    )
    parser.add_argument(
        "--artifacts",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "artifacts",
    )
    args = parser.parse_args()
    train(args.data, args.artifacts)


if __name__ == "__main__":
    main()
