"""Structured Ayurvedic-style recommendations by predicted dosha (educational demo)."""
from __future__ import annotations

from typing import Any

Dosha = str

RECOMMENDATIONS: dict[Dosha, dict[str, list[str]]] = {
    "Vata": {
        "diet": [
            "Favor warm, cooked, moist foods; soups, stews, and grains like rice and oats.",
            "Include healthy fats (ghee, olive oil) in small amounts; reduce raw salads and cold drinks.",
            "Eat at regular times; avoid skipping meals to stabilize energy and digestion.",
        ],
        "lifestyle": [
            "Keep a steady daily routine: consistent sleep and wake times.",
            "Stay warm; protect extremities in cold weather; gentle abhyanga (oil massage) can be grounding.",
            "Reduce sensory overload: quiet periods, warm baths, and limited screen time before bed.",
        ],
        "yoga": [
            "Slow, grounding asanas: Tadasana, Balasana, Virabhadrasana I-II, gentle twists.",
            "Pranayama: Nadi Shodhana (alternate nostril) for 5-10 minutes; avoid forceful breathing.",
            "Prefer longer holds and smooth transitions; avoid rushing between poses.",
        ],
    },
    "Pitta": {
        "diet": [
            "Favor cooling, bitter, and sweet tastes; cucumber, leafy greens, coconut, and sweet fruits.",
            "Reduce very spicy, salty, and fried foods; moderate caffeine and alcohol.",
            "Eat in a calm environment; avoid eating when angry or overheated.",
        ],
        "lifestyle": [
            "Schedule cooling breaks; avoid prolonged exposure to intense midday sun when possible.",
            "Practice moderation in competition; build in leisure and nature time.",
            "Maintain regular sleep; cool bedroom environment can support restful sleep.",
        ],
        "yoga": [
            "Moon salutations or moderate flow without overheating; forward folds and side bends.",
            "Pranayama: Sheetali or gentle Ujjayi; avoid forceful Kapalabhati if feeling heated.",
            "Emphasize relaxation in Savasana; avoid pushing to exhaustion.",
        ],
    },
    "Kapha": {
        "diet": [
            "Favor light, warm, and spicy-in-moderation foods; vegetables, legumes, and lighter grains.",
            "Reduce heavy dairy, excessive sweets, and large late-night meals.",
            "Stimulate digestion with warming spices (ginger, black pepper) in appropriate amounts.",
        ],
        "lifestyle": [
            "Wake early; incorporate brisk movement and variety to avoid stagnation.",
            "Keep environments bright and airy; break up long sedentary periods.",
            "Use dry brushing or warm showers in the morning to feel lighter and more alert.",
        ],
        "yoga": [
            "Dynamic sequences: Sun salutations, standing poses, backbends with steady breath.",
            "Pranayama: Bhastrika or Kapalabhati only if appropriate for your health; otherwise energizing breath.",
            "Shorter holds with active engagement; build heat gradually and consistently.",
        ],
    },
}


def _normalize_dosha(dosha: str) -> str:
    m = {"vata": "Vata", "pitta": "Pitta", "kapha": "Kapha"}
    return m.get(dosha.strip().lower(), dosha.strip().capitalize())


def get_recommendations(dosha: str) -> dict[str, Any]:
    key = _normalize_dosha(dosha)
    if key not in RECOMMENDATIONS:
        key = "Vata"
    data = RECOMMENDATIONS[key]
    return {
        "dosha": key,
        "diet": data["diet"],
        "lifestyle": data["lifestyle"],
        "yoga": data["yoga"],
    }


DAILY_ROUTINES: dict[Dosha, dict[str, list[str]]] = {
    "Vata": {
        "morning": [
            "Wake at a fixed time; drink warm water or herbal tea first.",
            "10-15 minutes of gentle stretching or slow Sun Salutation.",
            "Warm breakfast (porridge, cooked grains); avoid cold smoothies.",
        ],
        "midday": [
            "Lunch as the main meal: warm, well-cooked foods with healthy oils.",
            "Short grounding walk; avoid skipping meals if energy dips.",
        ],
        "evening": [
            "Light dinner before sunset when possible; favor soups and cooked vegetables.",
            "Oil massage or warm bath; screen curfew 60 minutes before bed.",
            "Nadi Shodhana or quiet breathing for 5-10 minutes before sleep.",
        ],
    },
    "Pitta": {
        "morning": [
            "Cool-moderate shower; avoid intense heat early if already feeling warm.",
            "Moderate yoga or swim; favor cooling pranayama (Sheetali) if appropriate.",
            "Breakfast with sweet/bitter notes: fruit, oats, coconut water.",
        ],
        "midday": [
            "Largest meal at lunch with leafy greens and moderate protein.",
            "Take breaks from competitive tasks; short nature or shade breaks.",
        ],
        "evening": [
            "Earlier, lighter dinner; reduce spice, salt, and alcohol.",
            "Calm activities only; cool bedroom; gentle forward folds or meditation.",
        ],
    },
    "Kapha": {
        "morning": [
            "Wake early; warm water with ginger or lemon to stimulate digestion.",
            "Brisk movement: Sun Salutations, walking, or light cardio.",
            "Light, warm breakfast; avoid heavy cold dairy first thing.",
        ],
        "midday": [
            "Stay active: stand meetings, stairs, or short walks after lunch.",
            "Favor warm, spiced vegetables and legumes; avoid large oily meals.",
        ],
        "evening": [
            "Earlier dinner, smaller portion; reduce sweets after meals.",
            "Stimulating but steady yoga; avoid napping late in the day.",
        ],
    },
}


def get_daily_routine(dosha: str) -> dict[str, Any]:
    key = _normalize_dosha(dosha)
    if key not in DAILY_ROUTINES:
        key = "Vata"
    return {"dosha": key, **DAILY_ROUTINES[key]}


def simulation_hints(dosha: str) -> dict[str, Any]:
    """Parameters for CoppeliaSim / digital twin visualization."""
    key = _normalize_dosha(dosha)
    if key not in ("Vata", "Pitta", "Kapha"):
        key = "Vata"
    hints = {
        "Vata": {
            "movement_speed_factor": 1.35,
            "animation_speed": 1.2,
            "tint_rgb": [0.85, 0.92, 1.0],
            "label": "Light, quick motion (airy qualities)",
        },
        "Pitta": {
            "movement_speed_factor": 1.0,
            "animation_speed": 1.0,
            "tint_rgb": [1.0, 0.55, 0.45],
            "label": "Warm tone, balanced pace (fiery qualities)",
        },
        "Kapha": {
            "movement_speed_factor": 0.65,
            "animation_speed": 0.7,
            "tint_rgb": [0.75, 0.88, 0.78],
            "label": "Slower, steady motion (earthy qualities)",
        },
    }
    return {"dosha": key, **hints[key]}
