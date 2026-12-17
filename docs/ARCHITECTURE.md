# Architecture

**HeatAfter** separates data ingestion, analytical modeling, and interactive visualization into clean layers.

## Layer Overview

1. **Entry Point (`app.py`)**
   - Configures the Streamlit application and delegates rendering to `components.dashboard`.

2. **Analytics Modules (`modules/`)**
   - `data_loader.py`: Resolves paths across `data/{raw,processed,sample,metadata}` and loads tabular/JSON inputs.
   - `heat_analysis.py`: Computes temperature anomalies, heatwave durations, and exposure metrics.
   - `vulnerability.py`: Builds composite socio-economic and infrastructure vulnerability indices.
   - `impact_engine.py`: Combines heat exposure and vulnerability into regional impact scores.
   - `recommendations.py`: Translates impact scores into prioritized mitigation actions.

3. **UI Components (`components/`)**
   - `map_view.py`: Renders geospatial heat and vulnerability overlays.
   - `charts.py`: Renders distribution, trend, and comparison visualizations.
   - `dashboard.py`: Coordinates filters, layout columns, and module outputs.

## Development Guidelines

- Keep analytical logic inside `modules/` free of UI dependencies so functions can be unit-tested independently.
- Keep `components/` focused on presentation and user interaction.
