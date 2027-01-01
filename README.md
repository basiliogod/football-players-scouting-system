# Football Players Scouting System (End-to-End ML & Full-Stack Web App)

**Author:** Guilherme Basílio <br>
**Domain:** Sports Data Analytics, Machine Learning & Full-Stack Engineering <br>
**Stack:** Python (Scikit-Learn, Pandas, FastAPI) • Next.js (TypeScript, Tailwind CSS, Recharts) • GitHub Actions • Render & Vercel

---

An end-to-end, production-ready **Football Player Scouting & Recruitment Platform** covering the **Top 5 European Leagues** (*Premier League, La Liga, Bundesliga, Serie A, Ligue 1*) across three consecutive seasons (**2024/25, 2025/26, and 2026/27**).

The system transforms raw multi-season match logs into recency-weighted player profiles, segments athletes into **7 mutually exclusive tactical sub-positions** (resolving hybrid roles without duplication), adjusts defensive volume for team dominance, discovers latent tactical archetypes via **Principal Component Analysis (PCA)** and **K-Means Clustering** with **dynamic semantic labels**, ranks recruitment targets using a **Hybrid Similarity Engine (Weighted Cosine + RBF-PCA Distance)**, and delivers interactive visual comparisons through a **FastAPI + Next.js** web application backed by an automated **MLOps retraining pipeline**.

---

## System Architecture & Pipeline Overview

### 1. Multi-Season ETL, Normalization & Recency Weighting (`src/data_processor.py`)
- **Transfer Consolidation & Identity Resolution:** Aggregates intra-season club transfers and constructs a deterministic unique identifier (`player_id = Name_BirthYear`) to prevent duplicate entries when players switch national team affiliations.
- **Per-90 Standardization (`_p90`):** Normalizes cumulative counting statistics into 90-minute rates to ensure fair comparisons across varying playing times, filtering out low-sample noise (`Total_Min >= 900` minutes).
- **Dynamic Recency Weighting:** Weights historical performance to prioritize current form while preserving multi-year stability:
  - **3 Seasons Available (2026/27, 2025/26, 2024/25):** `50% / 30% / 20%`
  - **2 Seasons Available:** `60% / 40%` (most recent vs. older)
  - **1 Season Available:** `100%`

### 2. Granular Tactical Sub-Position Segmentation (`src/position_splitter.py`)
- **Exclusive 7-Role Classification (Zero Duplication):** Divides the unified player pool into seven specialized tactical sub-positions so every athlete is assigned to a single primary role:
  - **Goalkeepers (`GK`)**
  - **Center-Backs (`CB`)**
  - **Full-Backs / Wing-Backs (`FB`)**
  - **Defensive & Central Midfielders (`DM_CM`)**
  - **Attacking Midfielders (`AM`)**
  - **Wingers (`W`)**
  - **Strikers (`ST`)**
- **Hybrid Role Resolution:** Players listed with dual positions (e.g., `DF,MF` or `FW,MF`) are disambiguated using positional ordering combined with on-pitch statistical indicators (such as crossing volume `Crs_p90`, shooting rates `Sh/90`, and goal contributions `G+A_p90`).
- **Strict Individual vs. Team Context Separation:** Retains team-level context metrics (`PPM`, `W_p90`, `+/-90`, `On-Off`, `Min%`) for scouting dashboards while strictly excluding them from unsupervised modeling inputs so clustering reflects individual tactical style rather than club strength.

### 3. Unsupervised Modeling & Hybrid Similarity Engine (`src/scouting_model.py`)
Each sub-position is modeled independently via `PositionScoutingModel`:
- **Team-Dominance Adjustment (PAdj Proxy):** Applies a soft, bounded scaling factor (`[0.85, 1.20]`) based on team `PPM` to defensive volume metrics (`TklW_p90`, `Int_p90`) strictly prior to modeling—correcting for the lower defensive action counts of dominant, high-possession sides while preserving raw statistics for UI display.
- **Standardization & Dimensionality Reduction:** Applies `StandardScaler` followed by **PCA** retaining $\ge 85\%$ of total explained variance, plus `PC1` and `PC2` projections for 2D tactical mapping.
- **Tactical Archetype Clustering & Dynamic Semantic Naming (`K-Means`):** Evaluates cluster cohesion via **Elbow Inertia** and **Silhouette Score**, partitioning players into interpretable tactical archetypes. Cluster centroids are automatically labeled with unique, domain-specific tactical names (`get_cluster_labels()`), ensuring robustness across automated retrains when cluster IDs shift.
- **Weighted Hybrid Similarity (`70%` Weighted Cosine + `30%` RBF-PCA):**
  - **Weighted Cosine Similarity:** Applies role-specific tactical feature weights (`FEATURE_WEIGHTS`) so core metrics (e.g., `Save%`, `Gls_p90`, `Ast_p90`, `TklW_p90`, `Crs_p90`) drive style matching while rare/noisy events (`OG_p90`, `CrdR_p90`, `PKm_p90`) are down-weighted.
  - **Euclidean RBF Kernel in PCA Space:** Incorporates absolute production magnitude so elite players are matched with candidates operating at a comparable output level.
- **Percentile Profiling & Serialization:** Pre-computes within-position percentiles (`0–100`) for multi-axis radar comparisons and persists complete pipelines (`scaler`, `pca`, `kmeans`, `similarity_matrix`, and enriched DataFrames) as compressed `.joblib` artifacts alongside enriched CSV exports in `data/clustered/`.

### 4. Production REST API (`api/`) & Interactive Web App (`frontend/`)
- **FastAPI Backend (`api/`):** Loads all 7 serialized `.joblib` models into memory at startup (`lifespan`) and exposes typed REST endpoints (`/api/v1/players/all`, `/api/v1/players/{position}`, `/api/v1/scouting`, `/api/v1/clusters`) with Pydantic validation, semantic cluster labels, and CORS support.
- **Next.js Frontend (`frontend/`):** Responsive dark-mode scouting dashboard featuring:
  - Unified **global player search** across all 7 sub-positions (auto-switching the active role tab upon selection).
  - Real-time age, minutes, league, and same-cluster filters.
  - Interactive **Percentile Radar Charts**, **2D PCA Tactical Scatter Maps** with semantic cluster legends, and ranked similarity tables.
  - Graceful **Render free-tier cold-start notice** triggered automatically if the initial API wake-up exceeds 3 seconds.

### 5. Automated MLOps Retraining Workflow (`.github/workflows/update_scouting_models.yml`)
- Scheduled **GitHub Actions** pipeline running twice weekly (`Mon & Thu at 08:00 UTC`) that queries the Kaggle API for updates to the `2026/2027` dataset, checks file diffs, triggers `scripts/update_pipeline.py` only when new match data is detected, commits updated `.joblib` and `.csv` artifacts across `data/raw/`, `data/processed/`, `data/clustered/`, and `models/`, and automatically triggers zero-downtime redeployment on **Render**.

---

## Sub-Position Coverage

| Tactical Sub-Position | Code | Dataset File | Model Artifact |
| :--- | :---: | :--- | :--- |
| **Goalkeepers** | `GK` | `players_gk.csv` | `scouting_model_gk.joblib` |
| **Center-Backs** | `CB` | `players_cb.csv` | `scouting_model_cb.joblib` |
| **Full-Backs** | `FB` | `players_fb.csv` | `scouting_model_fb.joblib` |
| **Defensive / Central Midfielders** | `DM_CM` | `players_dm_cm.csv` | `scouting_model_dm_cm.joblib` |
| **Attacking Midfielders** | `AM` | `players_am.csv` | `scouting_model_am.joblib` |
| **Wingers** | `W` | `players_w.csv` | `scouting_model_w.joblib` |
| **Strikers** | `ST` | `players_st.csv` | `scouting_model_st.joblib` |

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
│   │   ├── players.py                     # Global & positional player listing + detailed profiles
│   │   ├── scouting.py                    # Hybrid similarity recommendation engine endpoint
│   │   └── clusters.py                    # 2D PCA coordinates, centroids & semantic labels
│   ├── dependencies.py                    # In-memory .joblib model loader & validation
│   ├── main.py                            # FastAPI app initialization, lifespan & CORS config
│   ├── schemas.py                         # Pydantic response contracts
│   └── requirements.txt                   # Lightweight production API dependencies
│
├── frontend/                              # Next.js web application (deployed on Vercel)
│   ├── src/
│   │   ├── app/                           # App Router pages & global styling
│   │   ├── components/                    # ScoutingDashboard, ScoutingFilters, RadarComparison, ...
│   │   ├── hooks/                         # useScoutingDashboard (state, abortable requests & global search)
│   │   ├── lib/api.ts                     # Typed API client
│   │   └── types/scouting.ts              # TypeScript interfaces
│   └── package.json
│
├── data/
│   ├── raw/                               # Season datasets (2024_2025, 2025_2026, 2026_2027)
│   ├── processed/                         # Weighted master profile & 7 sub-position CSVs
│   └── clustered/                         # Enriched sub-position CSVs with Cluster, PC1/PC2 & percentiles
│
├── models/                                # Serialized production ML pipelines (.joblib)
│   ├── scouting_model_gk.joblib
│   ├── scouting_model_cb.joblib
│   ├── scouting_model_fb.joblib
│   ├── scouting_model_dm_cm.joblib
│   ├── scouting_model_am.joblib
│   ├── scouting_model_w.joblib
│   └── scouting_model_st.joblib
│
├── notebooks/
│   └── scouting_pipeline.ipynb            # End-to-end exploratory & modeling notebook
│
├── scripts/
│   └── update_pipeline.py                 # Non-interactive ETL & retraining script for CI/CD
│
├── src/                                   # Core Python ML & ETL package
│   ├── data_processor.py                  # Multi-season cleaning, Per-90 & recency weighting
│   ├── position_splitter.py               # Exclusive 7 sub-position tactical segmentation
│   └── scouting_model.py             # Dominance adjustment, PCA, K-Means, semantic labels & hybrid similarity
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