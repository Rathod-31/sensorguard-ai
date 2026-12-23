<div align="center">

# SensorGuard AI

**Machine Learning · Predictive Maintenance · Full-Stack Analytics**

Explore equipment failure risk, detect unusual sensor patterns, and turn historical machine telemetry into actionable diagnostic insights.

[![Live Demo](https://img.shields.io/badge/LIVE_DEMO-Launch_Application-0891B2?style=for-the-badge&logo=vercel&logoColor=white)](https://sensorguard-ai.vercel.app/)
[![API Docs](https://img.shields.io/badge/API-Interactive_Docs-059669?style=for-the-badge&logo=fastapi&logoColor=white)](https://sensorguard-api.onrender.com/docs)
[![Validate SensorGuard](https://github.com/Rathod-31/sensorguard-ai/actions/workflows/validate.yml/badge.svg?branch=master)](https://github.com/Rathod-31/sensorguard-ai/actions/workflows/validate.yml)

[**Open Live Website**](https://sensorguard-ai.vercel.app/) · [Fleet Dashboard](https://sensorguard-ai.vercel.app/dashboard) · [Try a Prediction](https://sensorguard-ai.vercel.app/predict) · [Anomaly Explorer](https://sensorguard-ai.vercel.app/anomalies)

</div>

[![SensorGuard AI live fleet dashboard showing machine risk indicators, health scores and anomaly alerts](docs/screenshots/dashboard.jpg)](https://sensorguard-ai.vercel.app/dashboard)

<div align="center">
  <sub>Actual screenshot of the deployed fleet dashboard · Click to explore the live application</sub>
</div>

## Project at a glance

Predictive maintenance helps teams identify equipment that may need closer attention before a breakdown. SensorGuard AI demonstrates how a machine-learning pipeline, a REST API and an interactive analytics interface can support that workflow.

| 10,000 | 48 | 3 |
| :---: | :---: | :---: |
| Historical dataset records | Sampled machines in the demo fleet | ML techniques used at inference |

**End-to-end:** data preparation → feature engineering → model training → inference API → interactive dashboard → cloud deployment.

> **Scope:** This is a portfolio and research demo built on the AI4I 2020 dataset. It uses historical samples and simulated event history, not connected industrial machinery. It classifies risk from an input snapshot; it does not forecast an exact failure time.

## What you can do

| Feature | What it demonstrates |
| --- | --- |
| [Fleet diagnostics](https://sensorguard-ai.vercel.app/dashboard) | Compare 48 historical machine samples using risk labels, health scores and anomaly flags. |
| [Interactive failure prediction](https://sensorguard-ai.vercel.app/predict) | Modify sensor readings or choose preset scenarios; run XGBoost inference and explore risk factors. |
| Anomaly detection and clustering | Flag unusual sensor profiles with Isolation Forest and group similar profiles with K-Means. |
| [Anomaly explorer](https://sensorguard-ai.vercel.app/anomalies) | Explore a simulated history of events with severity filters, search and sensor breakdowns. |
| Report generation | Export fleet and filtered-event CSVs, prediction JSON and a complete fleet PDF from the API. |
| [REST API](https://sensorguard-api.onrender.com/docs) | Use FastAPI's interactive Swagger documentation to explore validated endpoints. |

### Try the core workflow

1. [Open the live dashboard](https://sensorguard-ai.vercel.app/dashboard) and select **View Details** on M-001.
2. Click **Run Failure Diagnostic** to see the critical sample's model score and contributing factors.
3. Choose **Normal Operating Sample** and run again to compare the lower-risk output.
4. Explore the [Anomaly Log](https://sensorguard-ai.vercel.app/anomalies) or download a report.

> The Render backend runs on a free plan and may take extra time to respond after inactivity. Wait for the first request to complete.

## Application preview

### Interactive ML diagnostics

[![Actual live prediction view with sensor sliders, a critical status, health score and uncalibrated failure score](docs/screenshots/prediction.jpg)](https://sensorguard-ai.vercel.app/predict)

The screenshot illustrates a single historical input classified as critical, with a **94.1% uncalibrated model score** and an illustrative health score of 34. This is an example prediction, not model accuracy or a calibrated breakdown probability.

| Project homepage | Simulated anomaly analytics |
| --- | --- |
| [![SensorGuard AI live homepage](docs/screenshots/home.jpg)](https://sensorguard-ai.vercel.app/) | [![SensorGuard AI live anomaly page showing the chart, filters and event table](docs/screenshots/anomalies.jpg)](https://sensorguard-ai.vercel.app/anomalies) |
| [Open homepage](https://sensorguard-ai.vercel.app/) | [Explore anomalies](https://sensorguard-ai.vercel.app/anomalies) |

All four screenshots were captured from the deployed application on 23 December 2026.

## System architecture

```mermaid
flowchart TB
    subgraph Training["Offline ML training"]
        A["AI4I 2020 dataset"] --> B["Clean data and engineer features"]
        B --> C["Stratified split / scale / training-only SMOTE"]
        C --> D["Train and evaluate models"]
        D --> E["Saved model artifacts"]
    end
    subgraph Runtime["Deployed application"]
        F["React UI · Vercel"] <-->|"HTTPS / JSON"| G["FastAPI · Render"]
        G --> H["Input validation and feature preparation"]
        H --> I["XGBoost · Isolation Forest · K-Means"]
        I --> J["Risk score / anomaly / cluster"]
        J --> G
        G --> K["Fleet, CSV, JSON and PDF outputs"]
    end
    E --> I
    A --> G
```

The trained artifacts are loaded once at server startup. FastAPI validates input, applies the same feature transformations and scaling as the saved models, and returns diagnostic outputs to the React interface. Tabular fleet scoring uses batch inference rather than repeated single-row predictions.

## Machine learning methodology

**Dataset:** [AI4I 2020 Predictive Maintenance](SensorGuardAi/data/raw/ai4i2020.csv) — 10,000 observations, 14 original columns and 339 failure cases (3.39%). Inputs include air and process temperature, rotational speed, torque, tool wear and product type.

| Stage | Implementation |
| --- | --- |
| Data cleaning | Remove identifiers and target-derived failure-mode columns to avoid label leakage. |
| Feature engineering | Encode product type; create temperature difference, rotational-speed × torque proxy and torque/speed ratio. |
| Validation strategy | Stratified 80/20 split; fit the scaler on training rows; apply SMOTE only to the training split. |
| XGBoost | Supervised binary classification of machine-failure risk. |
| Isolation Forest | Unsupervised detection of unusual sensor combinations. |
| K-Means | Four sensor-pattern clusters; clusters are not validated risk levels. |
| Additional experiments | Random Forest and PCA are included in the training script; not used for deployed inference. |

The [training script](SensorGuardAi/train_models.py) reports accuracy, precision, recall, F1 and ROC AUC on its held-out split. The committed model artifacts do not contain a verified split manifest, so no independently verified accuracy is claimed here. Model outputs remain uncalibrated.

**Explore the analysis:** [Jupyter notebook](SensorGuardAi/notebooks/01_data_loading.ipynb) · [Correlation heatmap](SensorGuardAi/data/raw/03_correlation_heatmap.png) · [EDA and model charts](SensorGuardAi/data/raw)

## Tech stack

| Layer | Technologies |
| --- | --- |
| Frontend | React 19, TypeScript, Vite, Tailwind CSS, Recharts, Framer Motion |
| Backend | Python, FastAPI, Pydantic, Uvicorn, ReportLab |
| Machine learning | XGBoost, scikit-learn, pandas, NumPy, imbalanced-learn |
| Deployment | Vercel (frontend), Render (API) |
| Quality assurance | Python unittest, Playwright, ESLint, TypeScript build, GitHub Actions |

## Repository structure

```text
sensorguard-ai/
├── backend/                       # REST API and inference
│   ├── main.py                    # Validated endpoints and fleet PDF
│   ├── models_loader.py           # Model loading and scoring
│   ├── utils.py                   # Feature transformations and risk rules
│   ├── requirements.txt
│   └── tests/                     # Integration tests
├── frontend/                     # React analytics application
│   ├── src/
│   └── tests/smoke.py             # Browser workflow tests
├── SensorGuardAi/
│   ├── data/raw/                  # AI4I dataset and exploratory figures
│   ├── notebooks/                 # Exploratory analysis
│   ├── models/                    # Existing trained artifacts
│   └── train_models.py            # Reproducible training script
├── docs/screenshots/              # Real deployed application screenshots
├── .github/workflows/validate.yml # Automated validation
└── render.yaml                    # Render deployment configuration
```

## Run locally

**Prerequisites:** Git, Python 3.11 and Node.js 24.

```bash
git clone https://github.com/Rathod-31/sensorguard-ai.git
cd sensorguard-ai
cd backend
python -m venv .venv

# Windows: .venv\Scripts\activate
# macOS / Linux: source .venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

In another terminal, from the repository root:

```bash
cd frontend
npm ci
npm run dev
```

Open `http://localhost:5173` for the UI and `http://localhost:8000/docs` for the API documentation. The frontend defaults to the local API in development; `frontend/.env.production` contains the public production API URL.

The existing repository-owned model artifacts are sufficient to run the app. To rerun training, use a separate Python 3.11 environment, install `SensorGuardAi/requirements.txt`, then run `python SensorGuardAi/train_models.py` from the repository root. This overwrites local artifacts; evaluate and preserve their provenance before deploying replacements.

## API reference

Base URL: [sensorguard-api.onrender.com](https://sensorguard-api.onrender.com/)

| Method | Route | Purpose |
| --- | --- | --- |
| GET | [`/`](https://sensorguard-api.onrender.com/) | API introduction |
| GET | [`/api/health`](https://sensorguard-api.onrender.com/api/health) | Model readiness and dataset record count |
| POST | [`/api/predict`](https://sensorguard-api.onrender.com/docs#/default/predict_api_predict_post) | Model score, risk label, anomaly indicator and cluster |
| GET | [`/api/dashboard`](https://sensorguard-api.onrender.com/api/dashboard) | Demo fleet overview |
| GET | [`/api/anomalies`](https://sensorguard-api.onrender.com/api/anomalies) | Filterable simulated event history |
| GET | [`/api/report`](https://sensorguard-api.onrender.com/api/report) | Fleet PDF download |

<details>
<summary><strong>Example prediction request</strong></summary>

```bash
curl -X POST "https://sensorguard-api.onrender.com/api/predict" \
  -H "Content-Type: application/json" \
  -d '{"air_temperature":298,"process_temperature":308,"rotational_speed":1500,"torque":35,"tool_wear":50,"machine_type":"H"}'
```

</details>

## Testing and reliability

The GitHub Actions workflow automatically validates backend integration, frontend lint/build and actual browser workflows.

- **Backend:** model readiness, input validation, stored-model predictions, fleet consistency, anomaly filtering and complete PDF output.
- **Frontend:** TypeScript production build, lint checks, dashboard and prediction interactions, CSV/JSON downloads, and anomaly filtering.
- **Production verification:** the public API and Vercel frontend were checked end-to-end on 23 December 2026.

<details>
<summary><strong>Run the test suite</strong></summary>

```bash
# Backend (from the repository root, in the Python environment)
cd backend
pip install -r requirements-test.txt
python -m unittest discover -s tests -v

# Frontend (from the repository root)
cd frontend
npm ci
npm run lint
npm run build
```

For the browser smoke suite, install `playwright`, run `python -m playwright install chromium`, start both local servers, then run `python frontend/tests/smoke.py` from the repository root.

</details>

[View automated validation runs](https://github.com/Rathod-31/sensorguard-ai/actions/workflows/validate.yml)

## Limitations and future improvements

- Static historical data; no connected IoT equipment or continuous monitoring.
- Uncalibrated classification scores and illustrative health rules; not a safety decision, equipment-specific diagnosis, RUL estimate or validated 72-hour forecast.
- The event-history interface uses synthetic illustrative events, separately from actual Isolation Forest outputs.
- Future work: validated temporal sensor streams, model calibration, independently reproducible artifact evaluation and real event ingestion.

---

<div align="center">

**SensorGuard AI** — Applied Machine Learning, Data Analytics & Full-Stack Development

[Live application](https://sensorguard-ai.vercel.app/) · [API documentation](https://sensorguard-api.onrender.com/docs) · [Source code](https://github.com/Rathod-31/sensorguard-ai)

</div>
