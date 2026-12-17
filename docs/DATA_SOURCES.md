# Data Sources & Provenance

## 1. Canonical Starter Dataset (`1.0.0-starter-hybrid`)

The repository currently uses the supplied 14-zone Hyderabad demonstration dataset preserved unchanged in:
- [backend/data/raw/zones.json](file:///d:/HeatAfter/backend/data/raw/zones.json)
- [backend/data/raw/zones.csv](file:///d:/HeatAfter/backend/data/raw/zones.csv)
- [backend/data/raw/README.md](file:///d:/HeatAfter/backend/data/raw/README.md)

Original archive preserved locally in [data/raw/heatafter-data.zip](file:///d:/HeatAfter/data/raw/heatafter-data.zip) (ignored by Git).

### Important Limitations & Provenance Disclosure

- **Data status:** `synthetic_hybrid_scenario_input` (confidence: `low_prototype_scenario`).
- **Not verified measurements:** Values are hackathon demonstration inputs, **not** verified ward-level IMD station air temperatures, **not** satellite Land Surface Temperature (LST), and **not** real utility outage/hospital capacity logs.
- **Data quality audit findings** (automatically generated in [data_quality_report.json](file:///d:/HeatAfter/backend/data/metadata/data_quality_report.json)):
  1. `zones.json` and `zones.csv` have **exact 14-row / 10-column parity**.
  2. All stress scores are within `[0.0, 1.0]` and temperatures range from `38.5°C` (`Jubilee Hills`) to `42.7°C` (`Dilsukhnagar`, `Uppal`).
  3. Formula verification shows stored `risk_direct` and `risk_score` use **full-precision floating-point intermediates rounded half-up to 2 decimal places** (e.g., `Charminar / Old City` & `LB Nagar` at `0.6250 -> 0.63`; `Uppal` at `0.6275 + 0.006 = 0.6335 -> 0.63`).
  4. Ranks `2`, `3`, and `4` (`Charminar / Old City`, `LB Nagar`, `Uppal`) are tied at `risk_score = 0.63` when rounded to 2 decimals.
  5. Baseline `cascade_strength` is non-zero in 4 zones (`Dilsukhnagar: 0.14`, `Uppal: 0.06`, `HITEC City: 0.21`, `Patancheru (industrial): 0.17`) and `0.0` in the remaining 10 zones.
  6. Baseline `risk_direct` does not directly include `temp_c`; dynamic temperature scenarios (`+1°C`, `+2°C`, `+3°C`, custom) introduce explicit sector temperature drivers.

---

## 2. Candidate Real Datasets for Future Integration

> **Status note:** None of the external datasets below have been downloaded, retrieved, or validated inside this MVP yet. They are documented here for post-MVP integration while keeping **air temperature**, **satellite LST**, and **UHI intensity** strictly separate.

| Dataset Name | Provider | Geographic Coverage | Spatial Resolution | Temporal Coverage | Units | Access Method | Licence / Usage Conditions | Future Integration Role |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Landsat 8/9 Collection 2 Level-2 LST** | USGS EROS | Global (Hyderabad tiles) | 100 m native TIRS thermal, resampled to 30 m product | 2013–present (8–16 day revisit, cloud-free passes) | Kelvin (converted to °C **LST** — keep separate from air temp) | USGS EarthExplorer / Planetary Computer / Earth Engine | Public domain (USGS citation requested) | Intra-urban **LST** hotspots & NDVI vegetation cooling contrast per GHMC zone |
| **ERA5-Land** | ECMWF / Copernicus CDS | Global land | ~9 km native (`0.1° × 0.1°` regular grid) | 1950–present (hourly & monthly, ~2–3 mo latency) | K (2m air temp & skin temp), `m/s`, `m` precip | Copernicus Climate Data Store (CDS) API | Licence to Use Copernicus Products (free with attribution) | Regional **2m air temperature** & meteorological heatwave duration context |
| **Surface Weather & Heatwave Bulletins** | India Meteorological Department (IMD) | India / Hyderabad stations (Begumpet, etc.) | Station-level point observations | Historical archives & daily operational bulletins | °C (daily Tmax/Tmin air temp), % RH | IMD data portal / official request / DataSupply | Government of India / IMD terms & attribution | Ground-truth **observed air temperature** calibration & Heat Index |
| **GHMC Ward Boundaries & Civic Assets** | GHMC / Telangana Open Data Portal | Greater Hyderabad Municipal Corporation (~650 sq km) | Ward / circle polygon boundaries | Periodic municipal releases | GeoJSON / Shapefile / tabular counts | Telangana Open Data Portal / GHMC portals | Government open-data licence (check per dataset) | Authoritative spatial boundaries to replace string zone names |
| **WorldPop Gridded Population** | WorldPop (Univ. of Southampton) | Global / India | ~100 m (3 arc-seconds) | 2000–2020+ annual estimates | Estimated headcount per grid cell | WorldPop REST API / GeoTIFF download | CC BY 4.0 | Population exposure weighting for **healthcare** and cooling demand |
| **OpenStreetMap (OSM)** | OpenStreetMap contributors | Global / Hyderabad | Vector features (points/lines/polygons) | Continuous community updates | Geometry + tags (`highway`, `amenity=hospital`, `power=substation`) | Overpass API / Geofabrik extracts | ODbL 1.0 (attribution + share-alike) | Road density, hospital/clinic locations, and substation proximity indicators |
| **GHSL (`GHS-BUILT-S`, `GHS-POP`)** | European Commission JRC / Copernicus | Global | 100 m (plus 10 m built-up derivatives) | Multi-epoch (1975–2030 projections) | `m²` built-up surface, population count | Copernicus GHSL portal | Open & free EU/Copernicus data with attribution | Impervious built-up density proxy for **UHI** and **transport** exposure |
| **Hyderabad Urban Heat Assessments** | Centre for Science and Environment (CSE) | Major Indian cities incl. Hyderabad | City / hotspot comparative studies | Periodic research reports | °C (air temp + LST), Heat Index | Published CSE Urban Lab reports | Research citation / CSE copyright terms | Qualitative validation of Hyderabad heat hotspots and night-time cooling loss |
