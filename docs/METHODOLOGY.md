# Methodology: Ayurveda Digital Twin System

This document describes how the end-to-end system was designed and implemented for an academic / demonstration setting. **It is not medical advice.** The dosha labels in the training data are **synthetic** and rule-based, not derived from clinical Ayurvedic assessment.

## 1. Problem framing

**Goal:** From routine lifestyle and vital-style inputs, estimate a **dominant dosha tendency** (Vata, Pitta, or Kapha) and surface **structured recommendations** (diet, lifestyle, yoga) plus **simulation parameters** for a CoppeliaSim digital twin.

**Constraints:**

- At least **5,000** labeled samples with balanced classes.
- **Random Forest** as the primary classifier, compared against at least one other model.
- Full stack: **UI → API → ML → (optional) CoppeliaSim**.

## 2. Dataset design

### 2.1 Public datasets

Public health datasets rarely include Ayurvedic dosha labels. To keep labels interpretable and reproducible, the project uses a **synthetic dataset** generated under stylized archetypes:

| Dosha  | Stylized signal pattern (simplified)                                      |
| ------ | ------------------------------------------------------------------------- |
| Vata   | Higher variability in sleep/stress, lighter/colder tendency, higher HR    |
| Pitta  | Warmer temperature, stronger digestion/activity, higher stress reactivity |
| Kapha  | Slower HR, more sleep, lower activity, steadier stress                    |

Each class contributes **2,000** samples (**6,000** total). Features:

- `age`, `gender`, `heart_rate`, `body_temperature_c`, `sleep_hours`, `stress_level`, `digestion_score`, `activity_level`
- Target: `dosha` ∈ {Vata, Pitta, Kapha}

**Generation:** `backend/ml/generate_dataset.py`  
**Output:** `backend/data/dosha_synthetic.csv`

### 2.2 Balance and realism

- Classes are **exactly balanced** by construction.
- Numeric draws use **bounded normal / uniform** mixtures so values stay in plausible ranges.
- This yields a clean ML benchmark; **real-world deployment** would require validated labels and domain review.

## 3. Machine learning pipeline

### 3.1 Preprocessing

- **Numeric** columns: `StandardScaler`
- **Categorical** `gender`: `OneHotEncoder(handle_unknown="ignore")`
- Implemented via `sklearn.compose.ColumnTransformer` inside a `Pipeline`.

### 3.2 Models

| Model               | Role                          |
| ------------------- | ----------------------------- |
| Random Forest       | **Primary** (deployed)        |
| Gradient Boosting   | **Comparison**                |

**Training:** stratified train/test split (80/20), metrics persisted to `backend/artifacts/metrics.json`.

**Artifacts:**

- `random_forest_pipeline.joblib` → copied to `dosha_model.joblib` (API default)
- `gradient_boosting_pipeline.joblib`

### 3.3 Evaluation

Reported metrics include **accuracy**, **weighted F1**, and **per-class precision/recall** (from `classification_report`).

On the synthetic benchmark, both models typically achieve **~94%** accuracy (exact value in `metrics.json` after training).

## 4. Recommendation layer

Rule-based content keyed by predicted dosha (educational wording), covering:

- Diet  
- Lifestyle  
- Yoga / pranayama  

Source: `backend/app/recommendations.py`

## 5. Digital twin (CoppeliaSim)

The API returns **simulation hints** (RGB tint, movement speed factor, animation speed). A **Python ZMQ Remote API** client (`simulation/coppelia_remote_client.py`) applies:

- **Shape color** on an object named `Twin`
- **`twin_speed` string signal** for a Lua child script to scale joint motion
- Optional **joint velocity** on `TwinJoint` if present

Scene setup and script paths are documented in `simulation/README.md`.

## 6. System architecture

```mermaid
flowchart LR
  subgraph UI["React SPA (Vite)"]
    L[Landing]
    A[Assessment form]
    R[Results]
  end
  subgraph API["FastAPI"]
    P["/api/predict"]
    M["/api/metrics"]
  end
  subgraph ML["Artifacts"]
    RF["dosha_model.joblib\n(Random Forest pipeline)"]
  end
  subgraph SIM["CoppeliaSim"]
    ZMQ["ZMQ Remote API"]
    LUA["child_script.lua"]
  end
  A -->|JSON| P
  P --> RF
  P -->|dosha + probs + recs + hints| R
  R -->|optional manual step| ZMQ
  ZMQ --> LUA
```

**Flow:**

1. User submits the form → `POST /api/predict`.
2. Backend loads the trained pipeline, returns label, probabilities, recommendations, simulation hints.
3. Developer runs CoppeliaSim + `coppelia_remote_client.py` to mirror hints in the 3D scene.

## 7. How to reproduce

1. **Dataset + train:** from `backend/`, run `python -m ml.generate_dataset` then `python -m ml.train_models`.
2. **API:** `uvicorn app.main:app --reload --host 127.0.0.1 --port 8000` (working directory: `backend/`).
3. **UI:** from `frontend/`, `npm run dev` (proxies `/api` to port 8000).
4. **Simulation:** install `simulation/requirements.txt`, open CoppeliaSim scene, start simulation, run the remote client with `--dosha`.

---

*This project demonstrates software integration and ML workflow design. Clinical use would require ethics review, validated data, and professional oversight.*
