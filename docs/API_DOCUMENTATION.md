# HeatAfter REST API Documentation

Base URL (local development): `http://127.0.0.1:8000`  
Interactive Swagger UI: `http://127.0.0.1:8000/docs`  
ReDoc UI: `http://127.0.0.1:8000/redoc`

---

## CORS Configuration

CORS origins are controlled by `CORS_ORIGINS` in `.env` (default allows `http://localhost:3000`, `http://127.0.0.1:3000`, `http://localhost:5173`, `http://127.0.0.1:5173`). Avoid setting `*` in production deployments.

---

## Endpoints

### 1. `GET /` — Service Discovery
Returns project name, pilot city, version, `data_status`, and endpoint paths.

### 2. `GET /health` — Health & DB Readiness
Verifies database connectivity (`SELECT 1`) and confirms `zones_loaded` (`14`).

**Example Response (`200 OK`):**
```json
{
  "status": "ok",
  "database": "connected",
  "zones_loaded": 14,
  "app_env": "development"
}
```

### 3. `GET /zones` — List All 14 Zones
Returns all canonical Hyderabad baseline zones ordered by `rank`, plus `data_status` and `temperature_disclaimer`.

### 4. `GET /zones/{zone_id}` — Get Single Zone
`zone_id` accepts:
- URL slug (e.g., `dilsukhnagar`, `charminar-old-city`, `hitec-city`)
- Integer rank (`1`..`14`)
- Exact zone name (`Dilsukhnagar`)

Returns `404 Not Found` if no matching zone exists.

### 5. `GET /risk/rankings` — Risk Rankings & Component Breakdown
Query parameters (all optional):
- `delta_temp_c` (`float`, default `0.0`, range `[-5.0, 10.0]`)
- `power_weight`, `water_weight`, `transport_weight`, `hospital_weight` (`float`, `0.0..1.0`, default `0.25`)
- `cascade_weight` (`float`, `0.0..1.0`, default `0.10`)

Returns `422 Unprocessable Content` if all 4 sector weights are `0`.

### 6. `POST /simulate` — Run Heat Scenario Simulation
**Request Body:**
```json
{
  "scenario": "+2C",
  "zone_id": null,
  "persist": true
}
```
Or custom temperature & custom weights:
```json
{
  "delta_temp_c": 2.5,
  "zone_id": "dilsukhnagar",
  "weights": {
    "power_weight": 0.4,
    "water_weight": 0.2,
    "transport_weight": 0.2,
    "hospital_weight": 0.2,
    "cascade_weight": 0.1
  },
  "persist": true
}
```
- Preset `scenario` accepts `"baseline"`, `"+1C"`, `"+2C"`, `"+3C"`.
- Returns `200 OK` with `run_id`, `results` (baseline/direct/indirect/final stress, edge-by-edge `dependency_impacts`, and `risk` breakdown), and `recommendations`.
- Returns `404 Not Found` for unknown `zone_id` and `422 Unprocessable Content` for invalid `scenario` or out-of-bounds `delta_temp_c`.

### 7. `GET /recommendations` — Priority Actions by Zone
Optional query parameters:
- `delta_temp_c` (`float`, default `0.0`)
- `zone_id` (`string`, optional filter)

### 8. `GET /metadata` — Provenance, Units & Assumptions
Returns `dataset_version`, `data_status`, `confidence`, `units`, `temperature_disclaimer`, `sector_sensitivity_assumptions`, `cascade_dependency_coefficients`, `risk_weights`, and the automated `quality_summary`.

---

## Frontend Integration Example (JavaScript / React / Next.js)

```js
const API_BASE = "http://127.0.0.1:8000";

export async function fetchZones() {
  const res = await fetch(`${API_BASE}/zones`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

export async function runHeatSimulation(deltaTempC, zoneId = null) {
  const res = await fetch(`${API_BASE}/simulate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ delta_temp_c: deltaTempC, zone_id: zoneId }),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  return res.json();
}
```
