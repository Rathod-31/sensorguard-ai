# SensorGuard AI

A full-stack predictive-maintenance **research demo** built with React, FastAPI, and machine learning. It classifies machine-failure risk from sensor snapshots and explores abnormal operating patterns.

## Live demo

- [Frontend (Vercel)](https://sensorguard-ai.vercel.app)
- [Backend (Render)](https://sensorguard-api.onrender.com)
- [API health](https://sensorguard-api.onrender.com/api/health)
- [API documentation](https://sensorguard-api.onrender.com/docs)

These links point to the production version; a feature branch may contain changes that have not yet been deployed. The free backend can take time to wake after inactivity.

## What it does

- Classifies a sensor snapshot with XGBoost and reports an uncalibrated model failure score.
- Uses Isolation Forest to flag unusual multivariate sensor profiles and K-Means to group similar profiles.
- Displays a deliberately balanced demonstration fleet of up to 48 historical samples, not the true failure-rate distribution.
- Allows custom sensor values and scenario presets, with diagnostic report export.
- Displays a **synthetic example anomaly history** (separate from Isolation Forest outputs in the fleet and prediction screens).
- Exports fleet CSV, anomaly CSV, and a complete fleet PDF through the API.

## Dataset and model methodology

AI4I 2020 Predictive Maintenance dataset: 10,000 rows, 14 original columns, 3.39% machine failures. The training script removes target-derived failure-mode columns and identifiers, engineers temperature difference, power proxy and torque/speed ratio, splits rows with stratification, fits scaling on training rows, and applies SMOTE only to the training split. It trains XGBoost, Random Forest, Isolation Forest, K-Means and PCA. The server loads the saved scaler, XGBoost, Isolation Forest and K-Means artifacts.

The training script reports accuracy, recall, precision, F1 and ROC AUC on its held-out split when rerun. The saved artifacts do not include a split manifest or a signed evaluation report; results must be independently reproduced before quoting a specific metric. An uncalibrated classifier output trained on oversampled data should not be interpreted as a calibrated real-world probability.

**Limitations:** this is a static dataset and demo, with no connected IoT devices and no observed time-to-failure target. It does not demonstrate a 72-hour advance-warning capability, remaining useful life estimation, or equipment-specific safety decisions. The health score and labels are illustrative rules; cluster IDs are not validated risk categories. Synthetic history is fabricated for interface demonstration only. Do not use the demo to control industrial equipment.

## Stack and repository structure

- React 19, TypeScript, Vite, Tailwind CSS, Recharts, Framer Motion
- FastAPI, Pydantic, Uvicorn, pandas, NumPy, scikit-learn, XGBoost, ReportLab
- Vercel (frontend), Render (backend)

```text
sensorguard-ai/
├── backend/                 # FastAPI, inference and API tests
│   ├── main.py
│   ├── models_loader.py
│   ├── utils.py
│   ├── requirements.txt
│   └── tests/
├── frontend/                # React UI, API client and Vercel configuration
├── SensorGuardAi/            # Training and analysis
│   ├── train_models.py
│   ├── requirements.txt
│   ├── notebooks/
│   ├── models/              # Existing trusted, repository-owned model artifacts
│   └── data/raw/             # Dataset and exploration charts
├── render.yaml
└── README.md
```

## Local setup

Use Python 3.11 and Node.js 24. From the repository root:

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

In a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

The frontend defaults to `http://localhost:8000` for API requests. Local UI: `http://localhost:5173`. The production API base URL is set by `frontend/.env.production`; the value is a public URL, not a credential.

## Tests

```bash
cd backend
pip install -r requirements-test.txt
python -m unittest discover -s tests -v
```

The tests cover readiness, validation, inference with stored artifacts, fleet totals, synthetic-event filtering, and PDF export of every displayed machine. From `frontend`, run `npm ci`, `npm run lint`, and `npm run build`. For browser smoke tests, install `playwright`, run `python -m playwright install chromium`, start both local servers, then run `python frontend/tests/smoke.py` from the repository root.

## Reproduce training metrics

In a separate Python 3.11 environment, install `SensorGuardAi/requirements.txt`, then run `python SensorGuardAi/train_models.py` from the repository root (this retrains and replaces local model artifacts; do not overwrite deployed artifacts until evaluated). The test split is separate from SMOTE. Save the output with the exact dataset and artifact version to substantiate future performance claims.

## API routes

| Method | Route | Description |
|---|---|---|
| GET | `/` | API introduction |
| GET | `/api/health` | Readiness and dataset record count |
| POST | `/api/predict` | Snapshot classification and indicators |
| GET | `/api/dashboard` | Selected demo fleet |
| GET | `/api/anomalies` | Synthetic sample event history |
| GET | `/api/report` | Full demo fleet PDF |

## Data visualizations

Existing exploratory charts are in [`SensorGuardAi/data/raw`](SensorGuardAi/data/raw). They are historical analysis images, not evidence of live telemetry or independently verified deployed-model performance.
