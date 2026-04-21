"""FastAPI backend: dosha prediction, explainability, PDF, recommendations."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.explainability import build_explanation
from app.health_summary import compute_health_summary
from app.pdf_report import build_pdf
from app.recommendations import get_daily_routine, get_recommendations, simulation_hints

BASE = Path(__file__).resolve().parent.parent
ARTIFACT = BASE / "artifacts" / "dosha_model.joblib"
METRICS = BASE / "artifacts" / "metrics.json"
DATA_CSV = BASE / "data" / "dosha_synthetic.csv"

_model = None


def load_model():
    global _model
    if _model is None:
        if not ARTIFACT.exists():
            raise RuntimeError(
                f"Model not found at {ARTIFACT}. Run: python -m ml.generate_dataset && python -m ml.train_models"
            )
        _model = joblib.load(ARTIFACT)
    return _model


class HealthInput(BaseModel):
    age: int = Field(ge=5, le=120)
    gender: str = Field(pattern="^(M|F|Other)$")
    heart_rate: float = Field(ge=40, le=200)
    body_temperature_c: float = Field(ge=35.0, le=40.0)
    sleep_hours: float = Field(ge=2.0, le=14.0)
    stress_level: int = Field(ge=1, le=10)
    digestion_score: float = Field(ge=1, le=10)
    activity_level: float = Field(ge=1, le=10)


class ReportPayload(BaseModel):
    """Same payload the UI receives from /api/predict, plus original input."""

    input: HealthInput
    result: dict[str, Any]


app = FastAPI(
    title="Ayurveda Digital Twin API",
    description="Dosha prediction, explainable AI, and personalized recommendations (demo / educational).",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(
        ","
    ),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _row_from_input(inp: HealthInput) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "age": inp.age,
                "gender": inp.gender,
                "heart_rate": inp.heart_rate,
                "body_temperature_c": inp.body_temperature_c,
                "sleep_hours": inp.sleep_hours,
                "stress_level": inp.stress_level,
                "digestion_score": inp.digestion_score,
                "activity_level": inp.activity_level,
            }
        ]
    )


@app.get("/api/health")
def health():
    ok = ARTIFACT.exists()
    return {"status": "ok" if ok else "degraded", "model_loaded": ok}


@app.get("/api/metrics")
def metrics():
    import json

    if not METRICS.exists():
        return {"detail": "Train models first"}
    with open(METRICS, encoding="utf-8") as f:
        return json.load(f)


@app.post("/api/predict")
def predict(inp: HealthInput):
    try:
        model = load_model()
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e)) from e

    row = _row_from_input(inp)
    dosha = str(model.predict(row)[0])

    probs: dict[str, float] | None = None
    dosha_percentages: dict[str, float] = {}
    if hasattr(model, "predict_proba"):
        classes = list(model.classes_)
        pr = model.predict_proba(row)[0]
        probs = {str(classes[i]): float(pr[i]) for i in range(len(classes))}
        order = ["Vata", "Pitta", "Kapha"]
        dosha_percentages = {c: round(probs.get(c, 0.0) * 100, 2) for c in order}

    explanation = build_explanation(model, row, dosha, DATA_CSV if DATA_CSV.exists() else None)
    health_summary = compute_health_summary(inp)
    rec = get_recommendations(dosha)
    sim = simulation_hints(dosha)
    daily = get_daily_routine(dosha)

    return {
        "dosha": dosha,
        "probabilities": probs,
        "dosha_percentages": dosha_percentages,
        "explanation": explanation,
        "health_summary": health_summary,
        "recommendations": rec,
        "simulation": sim,
        "daily_routine": daily,
    }


def _pdf_response(payload: ReportPayload) -> Response:
    try:
        pdf_bytes = build_pdf(
            payload.input.model_dump(),
            payload.result,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF build failed: {e}") from e
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="ayur-twin-report.pdf"'},
    )


@app.post("/api/report/pdf")
@app.post("/api/report/pdf/")
@app.post("/api/pdf-report")
def report_pdf(payload: ReportPayload) -> Response:
    return _pdf_response(payload)
