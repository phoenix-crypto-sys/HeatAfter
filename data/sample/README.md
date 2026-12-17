# HeatAfter — Hyderabad Starter Dataset

Verified 14-zone dataset for **WoxHack Problem Statement 8.3 (HeatAfter: Predicting the Chain Reaction of Extreme Heat)**.

## Files Included
- `zones.json` — Ready-to-import JSON array for Next.js / React frontend state.
- `zones.csv` — Same dataset in CSV format for Excel, Sheets, or Python inspection.
- `README.md` — Formulas and integration instructions.

## Scoring Formulas
All values are transparently calculated and rounded to 2 decimal places:

- **`risk_direct`** = `(power_stress + water_stress + transport_stress + hospital_stress) / 4`
- **`risk_score`** = `risk_direct + (0.1 * cascade_strength)`

## Quick Next.js Integration
1. Drop `zones.json` into `src/data/zones.json`.
2. Import it directly in any client or server component:
   ```ts
   import zonesData from "@/data/zones.json";
   ```
3. Use `useState(zonesData)` to power your live "What-If" heatwave / power-outage cascade simulator.
