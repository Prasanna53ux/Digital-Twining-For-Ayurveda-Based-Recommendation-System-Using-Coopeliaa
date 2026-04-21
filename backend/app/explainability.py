"""Explainable AI: SHAP-style contributions from Random Forest + heuristic fallback."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

FEATURE_LABELS = {
    "age": "Age",
    "heart_rate": "Heart rate",
    "body_temperature_c": "Body temperature",
    "sleep_hours": "Sleep duration",
    "stress_level": "Stress level",
    "digestion_score": "Digestion score",
    "activity_level": "Activity level",
    "gender": "Gender",
}


def _pretty_transformed_name(name: str) -> str:
    if name.startswith("num__"):
        key = name.replace("num__", "")
        return FEATURE_LABELS.get(key, key.replace("_", " ").title())
    if "gender" in name:
        part = name.split("_")[-1]
        return f"Gender ({part})"
    return name.replace("__", " ").replace("_", " ").title()


def _fallback_explanation(
    row: pd.DataFrame,
    predicted: str,
    training_path: Path | None,
) -> dict[str, Any]:
    """Compare user row to per-class means on raw features (no SHAP)."""
    bullets: list[dict[str, Any]] = []
    if training_path is None or not training_path.exists():
        return {
            "method": "heuristic",
            "summary": (
                f"The model classified your profile as predominantly {predicted}. "
                "Enable the training CSV path for finer factor breakdown."
            ),
            "factors": [],
        }

    df = pd.read_csv(training_path)
    if "dosha" not in df.columns:
        return {"method": "heuristic", "summary": f"Dominant tendency: {predicted}.", "factors": []}

    sub = df[df["dosha"] == predicted]
    if len(sub) < 5:
        sub = df

    numeric = [
        "age",
        "heart_rate",
        "body_temperature_c",
        "sleep_hours",
        "stress_level",
        "digestion_score",
        "activity_level",
    ]
    scores: list[tuple[str, float, str]] = []
    for col in numeric:
        u = float(row[col].iloc[0])
        m = float(sub[col].mean())
        s = float(sub[col].std()) or 1.0
        z = abs((u - m) / s)
        direction = "higher" if u > m else "lower"
        scores.append((col, z, direction))

    scores.sort(key=lambda x: -x[1])
    for col, z, direction in scores[:5]:
        label = FEATURE_LABELS.get(col, col)
        val = float(row[col].iloc[0])
        bullets.append(
            {
                "feature": col,
                "label": label,
                "your_value": val,
                "typical_for_prediction": f"Your {label.lower()} is {direction} than the typical range "
                f"associated with {predicted} profiles in the training data (approx. deviation score {z:.2f}).",
                "strength": float(min(1.0, z / 3.0)),
            }
        )

    summary = (
        f"The strongest signals for this {predicted} estimate come from "
        + ", ".join(b["label"] for b in bullets[:3])
        + ". These features were most different from the class average in the reference data."
    )
    return {"method": "class_mean_contrast", "summary": summary, "factors": bullets}


def build_explanation(
    model: Any,
    row: pd.DataFrame,
    predicted: str,
    training_csv: Path | None = None,
) -> dict[str, Any]:
    """Return summary + ranked factors using SHAP TreeExplainer when available."""
    try:
        import shap  # type: ignore
    except ImportError:
        return _fallback_explanation(row, predicted, training_csv)

    try:
        prep = model.named_steps["prep"]
        clf = model.named_steps["clf"]
        X_t = prep.transform(row)
        names = prep.get_feature_names_out()
        explainer = shap.TreeExplainer(clf)
        sv = explainer.shap_values(X_t)
        classes = list(clf.classes_)
        ci = classes.index(predicted)
        sv_arr = np.asarray(sv)
        if sv_arr.ndim == 3:
            # (n_samples, n_features, n_classes)
            contrib = sv_arr[0, :, ci]
        elif isinstance(sv, list):
            contrib = np.asarray(sv[ci])[0]
        else:
            contrib = sv_arr[0]

        order = np.argsort(np.abs(contrib))[::-1][:8]
        factors: list[dict[str, Any]] = []
        for i in order:
            fname = str(names[i])
            val = float(contrib[i])
            factors.append(
                {
                    "feature": fname,
                    "label": _pretty_transformed_name(fname),
                    "shap_value": val,
                    "direction": "toward this class" if val > 0 else "away from this class",
                    "strength": float(min(1.0, abs(val) / (float(np.max(np.abs(contrib))) + 1e-9))),
                }
            )

        top_labels = [f["label"] for f in factors[:3]]
        summary = (
            f"The Random Forest's internal attribution highlights {', '.join(top_labels)} as the "
            f"strongest drivers for the {predicted} prediction in this model. "
            "Positive SHAP values push the score toward this dosha class; negative values pull away."
        )
        return {"method": "shap_tree", "summary": summary, "factors": factors}
    except Exception:
        return _fallback_explanation(row, predicted, training_csv)
