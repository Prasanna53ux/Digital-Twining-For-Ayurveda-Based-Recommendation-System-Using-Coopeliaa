"""Aggregate health indicators from raw inputs (demo heuristic, not clinical)."""
from __future__ import annotations

from typing import Any


def _clamp(x: float, a: float, b: float) -> float:
    return max(a, min(b, x))


def compute_health_summary(inp: Any) -> dict[str, Any]:
    """Return 0-100 style scores and labels for dashboard display."""
    sleep = float(inp.sleep_hours)
    stress = float(inp.stress_level)
    hr = float(inp.heart_rate)
    temp = float(inp.body_temperature_c)
    digest = float(inp.digestion_score)
    act = float(inp.activity_level)

    # Sleep: peak around 7-8h
    sleep_score = 100 - abs(sleep - 7.5) * 12
    sleep_score = _clamp(sleep_score, 0, 100)

    stress_score = 100 - (stress - 1) * (100 / 9)
    stress_score = _clamp(stress_score, 0, 100)

    hr_score = 100 - abs(hr - 72) * 1.2
    hr_score = _clamp(hr_score, 0, 100)

    temp_score = 100 - abs(temp - 36.8) * 80
    temp_score = _clamp(temp_score, 0, 100)

    digest_score = (digest - 1) * (100 / 9)
    digest_score = _clamp(digest_score, 0, 100)

    act_score = (act - 1) * (100 / 9)
    act_score = _clamp(act_score, 0, 100)

    overall = (
        sleep_score * 0.22
        + stress_score * 0.22
        + hr_score * 0.15
        + temp_score * 0.13
        + digest_score * 0.14
        + act_score * 0.14
    )
    overall = round(_clamp(overall, 0, 100), 1)

    flags: list[str] = []
    if stress >= 7:
        flags.append("Elevated self-reported stress")
    if sleep < 6 or sleep > 10:
        flags.append("Sleep duration outside common 6-10h band")
    if hr > 100 or hr < 55:
        flags.append("Heart rate outside typical resting band for demo model")
    if temp > 37.3:
        flags.append("Elevated temperature reading — verify if unwell")
    if not flags:
        flags.append("No extreme flags on raw inputs")

    return {
        "overall_wellness_index": overall,
        "components": {
            "sleep": round(sleep_score, 1),
            "stress_resilience": round(stress_score, 1),
            "heart_rate_balance": round(hr_score, 1),
            "temperature_stability": round(temp_score, 1),
            "digestion": round(digest_score, 1),
            "activity": round(act_score, 1),
        },
        "flags": flags,
        "stress_sleep_ratio": round(stress / max(sleep, 0.1), 3),
    }
