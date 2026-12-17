# HeatAfter

**HeatAfter** is a collaborative Python analytics and decision-support platform for assessing post-heatwave impacts, neighborhood vulnerability, and targeted heat-mitigation recommendations.

## Project Structure

```text
HeatAfter/
├── app.py                     # Application entry point
├── requirements.txt           # Python dependencies
├── README.md                  # Project documentation
├── .gitignore                 # Git ignore rules (Python + raw datasets)
├── data/
│   ├── raw/                   # Raw source datasets (ignored by Git)
│   ├── processed/             # Cleaned/transformed datasets (ignored by Git)
│   ├── sample/                # Lightweight sample datasets for local dev
│   └── metadata/              # Data dictionaries and source schemas
├── modules/
│   ├── data_loader.py         # Dataset & metadata loading utilities
│   ├── heat_analysis.py       # Heat exposure and anomaly analysis
│   ├── impact_engine.py       # Multi-factor heat impact modeling
│   ├── vulnerability.py       # Socio-economic & infrastructure vulnerability scoring
│   └── recommendations.py     # Actionable mitigation & cooling recommendations
├── components/
│   ├── map_view.py            # Interactive geospatial map view
│   ├── charts.py              # Analytical charts and trend visualizations
│   └── dashboard.py           # Main dashboard layout and state coordination
└── docs/
    ├── DATA_SOURCES.md        # Dataset catalog and provenance documentation
    └── ARCHITECTURE.md        # System architecture and module responsibilities
```

## Quickstart

### 1. Clone the repository

```bash
git clone https://github.com/phoenix-crypto-sys/HeatAfter.git
cd HeatAfter
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the application

```bash
python -m streamlit run app.py
```

## Data Policy

- Do **not** commit large raw datasets (`data/raw/`) or intermediate processed outputs (`data/processed/`) to Git.
- Use `data/sample/` for small, non-sensitive sample fixtures needed to run tests or demo the UI.
- Document all external datasets, licenses, and refresh cadences in [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).

## Collaboration Workflow

1. Sync `main`: `git checkout main && git pull origin main`
2. Create a feature branch: `git checkout -b feat/<short-description>`
3. Commit small, focused changes and push: `git push -u origin feat/<short-description>`
4. Open a Pull Request targeting `main` for teammate review.
