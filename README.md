# HeatAfter — Predicting the Chain Reaction of Extreme Heat

Modular Python REST backend for **HeatAfter** (Pilot City: **Hyderabad, Telangana, India**).

Built with **FastAPI**, **Pydantic**, **SQLAlchemy** (SQLite for local dev, MySQL-ready for deployment), **Pandas/NumPy**, and **Pytest**.

> **Dataset Notice:** The initial 14-zone Hyderabad dataset (`zones.json`, `zones.csv`) is a **synthetic/hybrid demonstration scenario input**, not verified ward-level air temperature measurements or satellite land surface temperatures.

---

## Quickstart

### 1. Create & activate virtual environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
*(macOS / Linux: `source .venv/bin/activate`)*

### 2. Install dependencies
```powershell
python -m pip install -r requirements.txt
```

### 3. Configure environment (optional for local SQLite)
```powershell
Copy-Item .env.example .env
```

### 4. Initialize & seed the database (all 14 Hyderabad zones)
```powershell
python -m backend.database.seed
```

### 5. Run the FastAPI server
```powershell
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```
- Interactive Swagger docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

### 6. Run automated tests
```powershell
python -m pytest -v backend/tests
```

---

## Documentation

- [System Architecture](docs/ARCHITECTURE.md)
- [API Documentation & Frontend Integration](docs/API_DOCUMENTATION.md)
- [Formulas & Model Assumptions](docs/FORMULAS.md)
- [Data Sources & Provenance](docs/DATA_SOURCES.md)
- [Data Dictionary](docs/DATA_DICTIONARY.md)

---

## Collaboration Workflow

1. Sync `main`: `git checkout main && git pull origin main`
2. Create a feature branch: `git checkout -b feat/<short-description>`
3. Run `python -m pytest -v backend/tests` before committing.
4. Commit and push your branch, then open a Pull Request into `main`.
