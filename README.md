# Football Players Scouting System (End-to-End ML & Full-Stack Web App)

**Author:** Guilherme Basílio <br>
**Domain:** Sports Data Analytics, Machine Learning & Full-Stack Engineering <br>
**Stack:** Python (Scikit-Learn, Pandas, FastAPI) • Next.js (TypeScript, Tailwind CSS, Recharts) • GitHub Actions • Render & Vercel

---

An end-to-end, production-ready **Football Player Scouting & Recruitment Platform** covering the **Top 5 European Leagues** (*Premier League, La Liga, Bundesliga, Serie A, Ligue 1*) across three consecutive seasons (**2024/25, 2025/26, and 2026/27**).

The system transforms raw multi-season match logs into recency-weighted player profiles, segments athletes into tactical macro-positions (including hybrid roles), discovers latent tactical archetypes via **Principal Component Analysis (PCA)** and **K-Means Clustering**, ranks recruitment targets using **Cosine Similarity**, and delivers interactive visual comparisons through a **FastAPI + Next.js** web application backed by an automated **MLOps retraining pipeline**.

---

## System Architecture & Pipeline Overview

### 1. Multi-Season ETL, Normalization & Recency Weighting (`src/data_processor.py`)
- **Transfer Consolidation & Identity Resolution:** Aggregates intra-season club transfers and constructs a deterministic unique identifier (`player_id = Name_BirthYear`) to prevent duplicate entries when players switch national team affiliations.
- **Per-90 Standardization (`_p90`):** Normalizes cumulative counting statistics into 90-minute rates to ensure fair comparisons across varying playing times, filtering out low-sample noise (`Total_Min >= 900` minutes).
- **Dynamic Recency Weighting:** Weights historical performance to prioritize current form while preserving multi-year stability:
  - **3 Seasons Available (2026/27, 2025/26, 2024/25):** `50% / 30% / 20%`
  - **2 Seasons Available:** `60% / 40%` (most recent vs. older)
  - **1 Season Available:** `100%`

### 2. Position Segmentation & Feature Isolation (`src/position_splitter.py`)
- **Hybrid Role Inclusion:** Splits the unified player pool into four specialized macro-positions—**Goalkeepers (`GK`)**, **Defenders (`DF`)**, **Midfielders (`MF`)**, and **Forwards (`FW`)**. Players registered with dual roles (e.g., `FW,MF` or `DF,MF`) are evaluated across both positional datasets so versatile profiles are never missed in recruitment searches.
- **Strict Individual vs. Team Context Separation:** Retains team-level context metrics (`PPM`, `W_p90`, `+/-90`, `On-Off`, `Min%`) for scouting dashboards while strictly excluding them from unsupervised modeling inputs so clustering reflects individual tactical style rather than club strength.

### 3. Unsupervised Modeling & Similarity Engine (`src/scouting_model.py`)
Each position is modeled independently via `PositionScoutingModel`:
- **Standardization & Dimensionality Reduction:** Applies `StandardScaler` followed by **PCA** retaining $\ge 85\%$ of total explained variance (`8` to `10` principal components across positions), plus `PC1` and `PC2` projections for 2D tactical mapping.
- **Tactical Archetype Clustering (`K-Means`):** Evaluates cluster cohesion via **Elbow Inertia** and **Silhouette Score**, partitioning players into interpretable tactical archetypes (`K = 3` for `GK`; `K = 4` for `DF`, `MF`, and `FW`).
- **Cosine Similarity & Percentile Profiling:** Computes pairwise **Cosine Similarity** (`0–100%`) across standardized individual features and pre-computes within-position percentiles (`0–100`) for multi-axis radar comparisons.
- **Artifact Serialization:** Persists complete trained pipelines (`scaler`, `pca`, `kmeans`, `similarity_matrix`, and enriched DataFrames) as compressed `.joblib` artifacts alongside enriched CSV exports in `data/clustered/`.

### 4. Production REST API (`api/`) & Interactive Web App (`frontend/`)
- **FastAPI Backend (`api/`):** Loads serialized `.joblib` models into memory at startup (`lifespan`) and exposes typed REST endpoints (`/api/v1/players`, `/api/v1/scouting`, `/api/v1/clusters`) with Pydantic validation and CORS support.
- **Next.js Frontend (`frontend/`):** Responsive dark-mode scouting dashboard featuring real-time player search, age/minutes/league/cluster filters, interactive **Percentile Radar Charts**, **2D PCA Tactical Scatter Maps**, and ranked similarity tables.

### 5. Automated MLOps Retraining Workflow (`.github/workflows/update_scouting_models.yml`)
- Scheduled **GitHub Actions** pipeline running twice weekly (`Mon & Thu at 08:00 UTC`) that queries the Kaggle API for updates to the `2026/2027` dataset, checks file diffs, triggers `scripts/update_pipeline.py` only when new match data is detected, commits updated `.joblib` and `.csv` artifacts, and automatically triggers zero-downtime redeployment on **Render**.

---

## Model Summary & Dataset Coverage

| Macro-Position | Code | Qualified Players | Individual Features | PCA Components | Explained Variance | Tactical Clusters ($K$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Goalkeepers** | `GK` | $177$ | $12$ | $8$ | $90.9\%$ | $3$ |
| **Defenders** | `DF` | $917$ | $14$ | $9$ | $87.2\%$ | $4$ |
| **Midfielders** | `MF` | $1\,259$ | $19$ | $10$ | $85.8\%$ | $4$ |
| **Forwards** | `FW` | $551$ | $20$ | $10$ | $86.4\%$ | $4$ |

---

## Repository Structure

```text
football-players-scouting-system/
│
├── .github/
│   └── workflows/
│       └── update_scouting_models.yml     # Automated Kaggle fetch & model retraining CI/CD
│
├── api/                                   # FastAPI backend (deployed on Render)
│   ├── routes/
│   │   ├── players.py                     # Player listing & detailed percentile profile endpoints
│   │   ├── scouting.py                    # Cosine similarity recommendation engine endpoint
│   │   └── clusters.py                    # 2D PCA coordinates & cluster centroid profiles
│   ├── dependencies.py                    # In-memory .joblib model loader & validation
│   ├── main.py                            # FastAPI app initialization, lifespan & CORS config
│   ├── schemas.py                         # Pydantic response contracts
│   └── requirements.txt                   # Lightweight production API dependencies
│
├── frontend/                              # Next.js web application (deployed on Vercel)
│   ├── src/
│   │   ├── app/                           # App Router pages & global styling
│   │   ├── components/                    # RadarComparison, ClusterScatterMap, RecommendationsTable
│   │   ├── lib/api.ts                     # Typed API client
│   │   └── types/scouting.ts              # TypeScript interfaces
│   └── package.json
│
├── data/
│   ├── raw/                               # Season datasets (2024_2025, 2025_2026, 2026_2027)
│   ├── processed/                         # Weighted master profile & position-split CSVs
│   └── clustered/                         # Enriched positional CSVs with Cluster, PC1/PC2 & percentiles
│
├── models/                                # Serialized production ML pipelines (.joblib)
│   ├── scouting_model_gk.joblib
│   ├── scouting_model_df.joblib
│   ├── scouting_model_mf.joblib
│   └── scouting_model_fw.joblib
│
├── notebooks/
│   └── scouting_pipeline_completo.ipynb   # End-to-end exploratory & modeling notebook
│
├── scripts/
│   └── update_pipeline.py                 # Non-interactive ETL & retraining script for CI/CD
│
├── src/                                   # Core Python ML & ETL package
│   ├── data_processor.py                  # Multi-season cleaning, Per-90 & recency weighting
│   ├── position_splitter.py               # Hybrid-aware positional segmentation
│   └── scouting_model.py                  # StandardScaler, PCA, K-Means, Cosine Similarity & persistence
│
├── main.py                                # Interactive CLI runner for local pipeline execution
├── requirements.txt                       # Full local development dependencies
└── README.md                              # Project documentation
```

---

## Local Setup & Execution Guide

### 1. Clone & Python Environment Setup
```bash
git clone https://github.com/basiliogod/football-players-scouting-system.git
cd football-players-scouting-system

python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the ML Pipeline (CLI or Automated Script)
- **Interactive CLI Menu** (ETL, model training, or console similarity testing):
  ```bash
  python main.py
  ```
- **Non-Interactive Full Retrain:**
  ```bash
  python scripts/update_pipeline.py
  ```

### 3. Start the FastAPI Backend
```bash
uvicorn api.main:app --reload --port 8000
```
Interactive Swagger API documentation is available at `http://localhost:8000/docs`.

### 4. Start the Next.js Frontend
```bash
cd frontend
npm install
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1" > .env.local
npm run dev
```
Access the web application at `http://localhost:3000`.


---

## Data Sources & Acknowledgments

This project relies on multi-season player performance statistics across Europe's Top 5 leagues compiled and maintained by **Hubert Sidorowicz** ([hubertsid](https://github.com/hubertsid)):

- **2024/2025 Season Dataset:** [Football Players Stats (2024–2025) — Kaggle](https://www.kaggle.com/datasets/hubertsidorowicz/football-players-stats-2024-2025)
- **2025/2026 Season Dataset:** [Football Players Stats (2025–2026) — Kaggle](https://www.kaggle.com/datasets/hubertsidorowicz/football-players-stats-2025-2026)
- **2026/2027 Season Dataset:** [Football Players Stats (2026–2027) — Kaggle](https://www.kaggle.com/datasets/hubertsidorowicz/football-players-stats-2026-2027)
- **Upstream Data Collection Pipeline:** [football-data-scraper — GitHub](https://github.com/hubertsid/football-data-scraper)

Special thanks to the author for maintaining structured, regularly updated match logs that power the automated retraining workflow of this system.