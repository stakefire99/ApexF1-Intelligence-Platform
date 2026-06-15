# 🏎️ ApexF1 AI — F1 Analytics & Race Prediction Platform

> *A premium Formula 1 analytics platform with AI-powered race predictions, driver intelligence, circuit analysis, live championship simulation, and a full visual identity built from real F1 assets.*

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.4+-orange)
![Plotly](https://img.shields.io/badge/Plotly-5.18+-purple)

---

## 📌 Problem Statement

Formula 1 analysts, fans and data scientists need a single platform to:
- Track championship standings in real time with visual context
- Compare driver and team performance across seasons and circuits
- Understand qualifying's statistical impact on race outcomes
- Generate data-driven race winner predictions with real confidence scoring
- Simulate what-if scenarios for the remaining championship interactively

ApexF1 AI solves this with a full-stack analytics product — not a tutorial, a product.

---

## 🗂️ Project Structure

```
apexf1-ai/
├── app.py                           # Module 1: Championship Dashboard (entry)
├── pages/
│   ├── 2_Driver_Intelligence.py     # Module 2: Head-to-head driver comparison
│   ├── 3_Circuit_Intelligence.py    # Module 3: Track history & circuit analytics
│   ├── 4_Race_Prediction.py         # Module 4: AI race prediction engine
│   ├── 5_Qualifying_Impact.py       # Module 5: Qualifying vs race outcome analysis
│   ├── 6_Team_Performance.py        # Module 6: Constructor comparison hub
│   └── 7_Championship_Simulator.py  # Module 7: Race Battle Simulator
├── data/
│   ├── raw/                         # Place Kaggle CSVs here
│   ├── processed/                   # Auto-generated parquet files
│   ├── data_loader.py               # ETL pipeline
│   └── generate_sample_data.py      # Demo data generator
├── models/
│   └── train_model.py               # Standalone ML training script
├── assets/                          # Driver photos, team cars, F1 logo (sliced)
├── utils/
│   ├── theme.py                     # Carbon Black / Red premium theme
│   ├── charts.py                    # Reusable Plotly chart builders
│   └── assets.py                    # Base64 image registry (auto-generated)
├── screenshots/
├── .streamlit/
│   └── config.toml
└── requirements.txt
```

---

## 🚀 Quick Start

### Option A — Demo Mode (no downloads needed)

```bash
git clone https://github.com/stakefire99/apexf1-ai.git
cd apexf1-ai
pip install -r requirements.txt
python data/generate_sample_data.py
python data/data_loader.py
streamlit run app.py
```

### Option B — Real F1 Data (recommended for portfolio)

1. Download **Formula 1 World Championship (1950–2024)** from Kaggle:
   👉 https://www.kaggle.com/datasets/rohanrao/formula-1-world-championship-1950-2020
2. Place all CSVs into `data/raw/`
3. Run:
```bash
python data/data_loader.py
streamlit run app.py
```

---

## 🧩 Modules

| # | Module | Description |
|---|--------|-------------|
| 1 | **Championship Dashboard** | Hero section with F1 logo + driver photo, dynamic storyline, KPI cards, driver photo strip, team car gallery, standings cards, points progression with Top 5/10/All toggle, driver search, driver vs driver radar, team vs team comparison, smart insights, quick facts sidebar |
| 2 | **Driver Intelligence** | Full head-to-head: radar, bar, cumulative trend, DNF analysis |
| 3 | **Circuit Intelligence** | Track history, winning teams, grid position win rates |
| 4 | **Race Prediction Engine** | RandomForest + heuristic fallback, win/podium probability charts |
| 5 | **Qualifying Impact Analysis** | Grid vs finish scatter, win rates by starting group, correlation stats |
| 6 | **Team Performance Hub** | Constructor KPIs, heatmap, reliability, trend charts |
| 7 | **Race Battle Simulator** | Pick any drivers, choose circuit, AI scores and predicts head-to-head |

---

## 🎨 Design System

| Token | Value |
|-------|-------|
| Background | `#0B0D12` |
| Card background | `#161A22` |
| Border | `#1F2430` |
| Accent red | `#E10600` |
| Gold | `#FFD700` |
| Font | Titillium Web (F1 broadcast font) |

### Visual Assets
- **Driver photos** — sliced from 2025 driver grid image, served as base64
- **Team cars** — sliced from constructor car poster grid
- **F1 logo** — embedded in hero and sidebar
- **Team colors** — per-team hex values used throughout charts and cards

---

## 🤖 Machine Learning

**Model**: `RandomForestClassifier` (scikit-learn)
**Task**: Binary classification — predict podium finish (Top 3)
**Features**: Grid Position · Driver · Constructor · Circuit · Recent Points
**Win Probability**: Softmax-normalized from podium probability estimates
**Confidence Scoring**: Weighted formula using recent form + win rate + podium rate + track factor
**Fallback**: Transparent heuristic scoring when training data is small (demo mode)

---

## 📊 Data Sources

| Source | Description |
|--------|-------------|
| Kaggle — Ergast F1 Dataset | Race results, qualifying, standings, circuits (1950–2024) |
| FastF1 | Live telemetry, lap times, tyre data (Python library) |
| Sample Data Generator | Synthetic 2023–2024 demo data for offline/demo use |

---

## 🌐 Live Deployment

> **[Live App →](https://apexf1-ai.streamlit.app)**
> Deployed on Streamlit Cloud.

---

## 🔮 Future Improvements

- [ ] Live race weekend data via FastF1 API
- [ ] Weather as a prediction feature
- [ ] Tyre strategy modelling
- [ ] XGBoost upgrade with hyperparameter tuning
- [ ] Driver career arc visualisation
- [ ] Mobile-optimised layout

---

## 👩‍💻 About

Built by **Lakshita** — MCA (Data Analytics), Jain University.
GitHub: [stakefire99](https://github.com/stakefire99) | LinkedIn: [linkedin.com/in/lakshita-047439224](https://linkedin.com/in/lakshita-047439224)

*ApexF1 AI is a data analytics portfolio project and is not affiliated with Formula 1, FOM, or the FIA.*
