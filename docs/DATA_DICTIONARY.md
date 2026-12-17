# Data Dictionary

## 1. Canonical Zone Fields (`zones.json` / `zones.csv` & `zones` table)

| Field | Type | Range / Format | Description |
| :--- | :--- | :--- | :--- |
| `zone_slug` | `string` | URL-safe slug (e.g., `dilsukhnagar`) | Deterministic identifier derived from `zone` |
| `rank` | `integer` | `1..14` | Baseline rank in the supplied starter dataset |
| `name` (`zone` in raw) | `string` | Non-empty unique name | Hyderabad zone or corridor name |
| `temp_c` | `float` | `[20.0, 60.0]` °C | Scenario reference temperature in Celsius (NOT observed air temp or satellite LST) |
| `power_stress` | `float` | `[0.0, 1.0]` | Normalized electricity/power infrastructure stress |
| `water_stress` | `float` | `[0.0, 1.0]` | Normalized water supply and pumping stress |
| `transport_stress` | `float` | `[0.0, 1.0]` | Normalized road/transit thermal and operational stress |
| `hospital_stress` | `float` | `[0.0, 1.0]` | Normalized healthcare/hospital capacity and heat-illness stress |
| `cascade_strength` | `float` | `[0.0, 1.0]` | Normalized inter-sector chain-reaction intensity |
| `risk_direct` | `float` | `[0.0, 1.0]` | Unweighted average of the 4 direct sector stress scores |
| `risk_score` | `float` | `[0.0, 1.0]` | Composite risk combining `risk_direct` and weighted `cascade_strength` |

## 2. Provenance & Audit Fields

| Field | Value in Starter Dataset | Meaning |
| :--- | :--- | :--- |
| `data_status` | `synthetic_hybrid_scenario_input` | Marks records as demonstration scenario inputs rather than empirical measurements |
| `confidence` | `low_prototype_scenario` | Indicates uncalibrated hackathon starter confidence |
| `source_note` | Descriptive provenance string | Explains dataset origin and non-observational nature |
| `dataset_version` | `1.0.0-starter-hybrid` | Version identifier stored in `dataset_metadata` and `zones` |
| `last_updated` | ISO-8601 UTC timestamp | Timestamp of database ingestion/update |

## 3. Simulation & Database Tables

- **`dataset_metadata`**: Version, provenance, record count, and serialized `data_quality_report.json`.
- **`zones`**: Canonical 14 Hyderabad zones with baseline stress values and provenance metadata.
- **`simulation_runs`**: Scenario metadata (`scenario_name`, `delta_temp_c`, `target_zone_slug`, `config_snapshot_json`, `created_at`).
- **`simulation_results`**: Per-zone simulated sector stresses, `cascade_strength`, `risk_direct`, `cascade_contribution`, `risk_score`, `scenario_rank`, `risk_level`, and JSON dependency explanations.
- **`recommendations`**: Zone-level priority action records tied to a `SimulationRun`.
