# HeatAfter System Architecture

**HeatAfter — Predicting the Chain Reaction of Extreme Heat** (Pilot: **Hyderabad, Telangana, India**)

## Overview

The backend is built as a standalone, frontend-independent Python REST API using **FastAPI**, **Pydantic**, **SQLAlchemy**, **Pandas/NumPy**, and **SQLite** (with **PyMySQL** installed for future MySQL deployment).

Other teams (Next.js/React frontend and 2D animation) consume structured JSON endpoints directly without needing access to backend internals.

## Directory Layout

```text
HeatAfter/
├── backend/
│   ├── main.py                        # FastAPI app, CORS, lifespan seeding, /, /health, /metadata
│   ├── config.py                      # Centralized settings, scenario coefficients, weights, bounds
│   ├── api/
│   │   ├── routes/
│   │   │   ├── zones.py               # GET /zones, GET /zones/{zone_id}
│   │   │   ├── simulation.py          # POST /simulate
│   │   │   ├── risk.py                # GET /risk/rankings
│   │   │   └── recommendations.py     # GET /recommendations
│   │   └── schemas/                   # Pydantic request & response models
│   ├── core/
│   │   ├── data_loader.py             # JSON/CSV readers and URL-safe zone slug generator
│   │   ├── data_validator.py          # Schema, bounds, parity, and formula quality audit
│   │   ├── heat_engine.py             # Hypothetical scenario temperature perturbation (ΔT)
│   │   ├── impact_engine.py           # Sector-specific direct stress calculation
│   │   ├── cascade_engine.py          # 1-pass DAG indirect cascade propagation
│   │   ├── vulnerability_engine.py    # Weighted risk decomposition and zone ranking
│   │   ├── recommendation_engine.py   # Score-tied preparedness actions
│   │   └── simulation_service.py      # End-to-end simulation pipeline orchestrator
│   ├── database/
│   │   ├── connection.py              # SQLAlchemy engine/session factory (SQLite / MySQL)
│   │   ├── models.py                  # ORM tables (zones, metadata, runs, results, recommendations)
│   │   ├── repository.py              # Idempotent seeding & query helpers
│   │   └── seed.py                    # CLI seed entry point
│   ├── data/
│   │   ├── raw/                       # Canonical starter files (zones.json, zones.csv, README.md)
│   │   ├── processed/                 # Local SQLite DB (ignored by Git)
│   │   └── metadata/                  # Generated data_quality_report.json
│   └── tests/                         # Pytest unit and integration tests
└── docs/                              # Architecture, data sources, dictionary, formulas, API docs
```

## Request Execution Flow

1. **Startup (`lifespan` in `backend/main.py`)**:
   - Calls `init_db()` to create tables if missing.
   - Calls `seed_initial_data()` to validate `backend/data/raw/zones.json` and `zones.csv`, generate `backend/data/metadata/data_quality_report.json`, and seed all 14 zones idempotently.
2. **Scenario Simulation (`POST /simulate`)**:
   - `heat_engine.evaluate_heat_scenario()` computes `effective_temp_c = base_temp_c + delta_temp_c`.
   - `impact_engine.compute_direct_impacts()` calculates sector-specific direct deltas for electricity, water, transportation, and healthcare.
   - `cascade_engine.compute_cascade_impacts()` propagates indirect shocks over a Directed Acyclic Graph (`power -> water, transport -> hospital`) to prevent cyclic double-counting.
   - `vulnerability_engine.evaluate_zone_risk()` and `rank_evaluated_zones()` decompose `risk_direct`, `cascade_contribution`, and `risk_score`, then rank zones.
   - `recommendation_engine.generate_recommendations_for_zones()` produces priority actions directly tied to elevated simulated sector scores.
   - `repository.save_simulation_run()` persists the run configuration, per-zone results, and recommendations.

## Database Portability (SQLite -> MySQL)

- Development defaults to `sqlite:///./backend/data/processed/heatafter.db`.
- All ORM `String` columns specify explicit lengths (required by MySQL `VARCHAR`), and `create_db_engine()` uses `pool_pre_ping=True`.
- Switching to MySQL requires only setting `DATABASE_URL=mysql+pymysql://user:password@host:3306/heatafter` in `.env`.
