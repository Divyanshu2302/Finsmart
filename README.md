# FinSmart – AI-Powered Wealth Analytics Dashboard

FinSmart is a full-stack data science and wealth management dashboard that aggregates personal financial metrics, applies machine learning classifiers to determine user risk profiles, and runs predictive optimization time-series loops over major market indices.

## 🚀 Live Workspace Node
**Live Deployment URL:** [https://finsmart.onrender.com](https://finsmart.onrender.com) *(Replace with your actual URL once live)*

---

## 🛠️ Unified Architecture Stack
- **Web Layer:** Python 3.11 · Flask · Flask-Login (Session Security) · Jinja2
- **Data Engineering:** Pandas · NumPy · Vectorized Array Math
- **Machine Learning Subsystem:** Scikit-learn (K-Means Spatial Clustering) · Meta Prophet (Time-Series Optimization)
- **Scrapers & Visualization:** yfinance (Live NSE Market Pulls) · Plotly.js (Asynchronous Charts)
- **Persistent Storage:** SQLite3 · SQLAlchemy ORM
- **UI Framework:** Bootstrap 5 · Bootstrap Icons

---

## 🧠 Data Science & Machine Learning Implementation

### 1. Vectorized Transactional Core (Pandas + NumPy)
Processes database transaction streams dynamically. Converts tracking metrics into clean operational DataFrames to calculate net assets, expenditure category breakdowns, and user savings margins without memory-heavy overhead.

### 2. K-Means Profile Clustering (Scikit-learn)
Rather than relying on arbitrary survey forms, the system takes your actual savings rate, equity allocation percentage, and risk metrics to pass them through a standardized feature scaling pipeline (`StandardScaler`). It classifies the user into one of three risk buckets using a pre-optimized $k=3$ cluster matrix verified via the Elbow Method.

### 3. Predictive Market Horizon Projections (Meta Prophet)
Queries up to 5 years of historical baseline prices from Yahoo Finance for indices like `^NSEBANK` or `^CNXIT`. It feeds those points into a Prophet regression model to output 1-year out-of-sample trend curves complete with dynamic upper/lower uncertainty confidence bands.

---

## 📂 Engineering Directory Layout
```text
finsmart/
├── app/
│   ├── ml/             # Data Science Subsystem
│   │   ├── advisor.py  # Clustering engine
│   │   ├── forecast.py # Prophet integration
│   │   └── analysis.py # Core math computations
│   ├── templates/      # Jinja2 Layout Canvas
│   ├── static/         # Asset bundles
│   ├── models.py       # SQL Schemas
│   └── routes.py       # API Controllers & Views
├── notebooks/          # EDA & Model Verification Experiments
├── instance/           # Local SQLite Cache Store
├── Procfile            # Cloud Infrastructure Entrypoint
└── requirements.txt    # Dependency Manifest
