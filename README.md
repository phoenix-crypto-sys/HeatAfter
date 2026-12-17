# HeatAfter — Predicting the Chain Reaction of Extreme Heat

Modular Python REST backend for **HeatAfter** (Pilot City: **Hyderabad, Telangana, India**; Problem Statement `8.3`).

> **Dataset Notice:** The canonical starter dataset (`heatafter-data-v2.zip`, `2.0.0-starter-hybrid`) is a **Synthetic/Hybrid Hyderabad Demonstration Dataset** containing locality anchor coordinates (`lat`, `lng`), **not** verified ward-level air temperature measurements, satellite LST, or surveyed polygon boundaries.

---

## Key Capabilities

- **Cascading Failure Intelligence:** Separate direct heat/disruption impacts and topological DAG propagation (`Heat -> Electricity -> Water -> Healthcare`, `Transport -> Healthcare`).
- **What-If Scenario Engine:** Baseline, `43°C`, `45°C`, `47°C`, or custom temperature; `0%`, `10%`, `20%`, `30%`, or custom grid capacity reduction; water & transport disruptions; single-zone or all-14-zone runs.
- **Assumption Sensitivity / Uncertainty Bands:** Runs scenarios across `LOW`, `CENTRAL`, and `HIGH` profiles (`POST /simulate/uncertainty`) to reveal risk ranges and rank stability.
- **Map-Ready GeoJSON:** `GET /map/geojson` exports RFC 7946 `Point` features (`[lng, lat]`) with `heat_intensity`, `extrusion_height_m`, `color_rgb`, and `cascade_connections` for **MapLibre GL JS + Deck.gl**.

---

## Quickstart

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m backend.database.seed
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

- Swagger UI: `http://127.0.0.1:8000/docs`
- GeoJSON endpoint: `http://127.0.0.1:8000/map/geojson`
- Run tests: `python -m pytest -v backend/tests`

---

## Documentation

- [System Architecture](docs/ARCHITECTURE.md)
- [API Documentation & Frontend Integration](docs/API_DOCUMENTATION.md)
- [Formulas & Model Assumptions](docs/FORMULAS.md)
- [Data Sources & Provenance](docs/DATA_SOURCES.md)
- [Data Dictionary](docs/DATA_DICTIONARY.md)
