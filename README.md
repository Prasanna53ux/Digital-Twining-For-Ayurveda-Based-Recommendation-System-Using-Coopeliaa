# Digital Twin for Ayurveda-Based Personalized Recommendation System

End-to-end project combining **machine learning** (dosha tendency classification from lifestyle-style features), a **FastAPI** backend, a **React (Vite)** web UI, and **CoppeliaSim** hooks for a digital twin visualization.

> **Disclaimer:** This is an **educational / demonstration** system. Training labels are **synthetic**. Output is **not** a medical diagnosis. Consult qualified professionals for health decisions.

## Features

- **6,000+ balanced samples** (configurable) with features: age, gender, heart rate, body temperature, sleep, stress, digestion, activity.
- **Random Forest** (primary) vs **Gradient Boosting** (comparison), with metrics saved under `backend/artifacts/metrics.json`.
- **Dosha percentage distribution** (Vata / Pitta / Kapha) from model probabilities.
- **Explainable AI**: SHAP TreeExplainer on the forest (with class-mean fallback if SHAP is unavailable).
- **Health dashboard** (UI): stress vs sleep scatter, wellness component bars, heuristic overall index.
- **Daily routine generator**: morning / midday / evening blocks per dosha.
- **PDF report** via `POST /api/report/pdf` (inputs, percentages, XAI text, recommendations, routine, health snapshot).
- **Structured recommendations** (diet, lifestyle, yoga) per predicted dosha.
- **Simulation hints** (color + speed) for CoppeliaSim; optional Python remote client under `simulation/`.

## Repository layout

```
AIOT_Project/
├── backend/           # FastAPI + ML training
│   ├── app/           # API and recommendation text
│   ├── ml/            # Dataset generation + training
│   ├── data/          # dosha_synthetic.csv (generated)
│   └── artifacts/     # Trained pipelines + metrics
├── frontend/          # React SPA (landing, form, results)
├── simulation/        # CoppeliaSim ZMQ client + Lua script
└── docs/              # Methodology + architecture (see METHODOLOGY.md)
```

## Quick start

### 1. Python environment

```powershell
cd backend
python -m pip install -r requirements.txt
python -m ml.generate_dataset --per-class 2000
python -m ml.train_models
```

### 2. Run API

```powershell
cd backend
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 3. Run UI

```powershell
cd frontend
npm install
npm run dev
```

Open **http://127.0.0.1:5173** — the dev server proxies `/api` to port **8000**.

**PDF / API in production builds:** `npm run build` and `npm run preview` do not use the dev proxy. The UI defaults to `http://127.0.0.1:8000` for API calls unless you set `VITE_API_URL` when building (e.g. `VITE_API_URL=https://api.example.com npm run build`).

### 4. CoppeliaSim (optional)

See `simulation/README.md`: create object `Twin`, add the Lua child script, start simulation, then:

```powershell
pip install -r simulation/requirements.txt
cd simulation
python coppelia_remote_client.py --dosha Pitta
```

## Documentation

- **Methodology & architecture diagram:** [`docs/METHODOLOGY.md`](docs/METHODOLOGY.md)

## API

| Endpoint        | Description                    |
| --------------- | ------------------------------ |
| `GET /api/health` | Model file presence / status |
| `GET /api/metrics` | Training metrics (JSON)     |
| `POST /api/predict` | Health fields → dosha, `dosha_percentages`, `explanation`, `health_summary`, `daily_routine`, recommendations, simulation |
| `POST /api/report/pdf` | JSON `{ "input": HealthInput, "result": <predict response> }` → PDF download |

## License

Provided for academic and portfolio use; verify licenses of third-party assets (e.g. Unsplash image URL in CSS) for your deployment context.
