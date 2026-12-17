# HeatAfter Formulas & Model Assumptions

> **Transparency Note:** All scenario coefficients below are **uncalibrated prototype scenario parameters** centralized in [backend/config.py](file:///d:/HeatAfter/backend/config.py). They are designed for explainable sensitivity exploration, not calibrated physical outage prediction.

---

## 1. Baseline Canonical Formulas (Preserved at `ΔT = 0°C`)

From `backend/data/raw/README.md`:

$$\text{risk\_direct} = \frac{\text{power\_stress} + \text{water\_stress} + \text{transport\_stress} + \text{hospital\_stress}}{4}$$

$$\text{risk\_score} = \text{risk\_direct} + 0.1 \times \text{cascade\_strength}$$

At `delta_temp_c = 0.0` with default equal weights (`0.25` each) and `cascade_weight = 0.10`, the simulation engine reproduces the canonical baseline scores without altering any source values.

---

## 2. Hypothetical Heat Scenario (`heat_engine.py`)

$$T_{\text{eff}} = T_{\text{base}} + \Delta T$$

- Supported presets: `baseline` (`0°C`), `+1C` (`+1°C`), `+2C` (`+2°C`), `+3C` (`+3°C`), or any custom `delta_temp_c` within `[-5.0, +10.0]` °C.
- `T_base` and `T_eff` represent **hypothetical scenario reference temperatures**, kept conceptually distinct from IMD air temperature, satellite LST, and Urban Heat Island (UHI) intensity.

---

## 3. Direct Sector Drivers (`impact_engine.py`)

Each sector computes its own smooth direct change $\Delta S_{\text{direct}}$ bounded within `[0, 1]` using remaining headroom $(1 - S_{\text{base}})$ for positive perturbations:

$$\Delta S_{\text{direct}} = \min\!\Big(1 - S_{\text{base}},\; \big[\Delta T \cdot \alpha_s \cdot (f_{\text{load}} + f_{\text{amp}} \cdot S_{\text{base}}) + R_s\big] \cdot (1 - S_{\text{base}})\Big)$$

For negative (cooling) perturbations, $\Delta S_{\text{direct}} = \max(-S_{\text{base}}, \text{raw} \cdot S_{\text{base}})$.

| Sector | Driver Rationale | $\alpha_s$ (`/°C`) | $(f_{\text{load}}, f_{\text{amp}})$ | High-Heat Smooth Ramp $R_s$ |
| :--- | :--- | :---: | :---: | :--- |
| **Electricity** (`power`) | Cooling & air-conditioning surge | `0.048` | `(0.60, 0.40)` | None |
| **Water** (`water`) | Direct heat demand & evaporation (pumping modeled in cascade) | `0.032` | `(0.50, 0.50)` | None |
| **Transportation** (`transport`) | Road/transit thermal exposure | `0.036` | `(0.50, 0.50)` | $0.004 \cdot \big(\phi(T_{\text{eff}}, 40) - \phi(T_{\text{base}}, 40)\big)$ |
| **Healthcare** (`hospital`) | Heat-illness admissions & exposure | `0.038` | `(0.50, 0.50)` | $0.005 \cdot \big(\phi(T_{\text{eff}}, 41) - \phi(T_{\text{base}}, 41)\big)$ |

Where $\phi(T, T_0) = \max(0, T - T_0)^{1.2}$ is a continuous, threshold-jump-free excess function.

---

## 4. Directed Acyclic Cascade Engine (`cascade_engine.py`)

To **prevent cyclic double counting**, indirect effects propagate strictly in a 1-pass Directed Acyclic Graph (DAG):

1. `power -> water` (`coeff = 0.35`): Additional power stress pressures water pumping/distribution.
2. `power -> transport` (`coeff = 0.20`): Additional power stress pressures traffic signals and powered transit.
3. `power -> hospital` (`coeff = 0.25`): Power strain affects hospital cooling and backup load.
4. `water -> hospital` (`coeff = 0.30`): Combined water strain (`direct + power_to_water`) affects sanitation and cooling towers.
5. `transport -> hospital` (`coeff = 0.20`): Combined transport strain (`direct + power_to_transport`) slows emergency access.

Each edge uses smooth headroom attenuation:

$$\Delta S_{u \to v} = \min\big(1 - S_v^{\text{cur}},\; \Delta S_u \cdot c_{u \to v} \cdot (1 - S_v^{\text{cur}})\big)$$

Final sector stress:

$$S_v^{\text{final}} = \text{clamp}_{[0,1]}\big(S_v^{\text{direct}} + \Delta S_v^{\text{indirect}}\big)$$

Effective cascade strength combines baseline cascade strength with scaled cumulative indirect impacts:

$$C_{\text{eff}} = \text{clamp}_{[0,1]}\Big(C_{\text{base}} + 2.5 \sum_{v} \Delta S_v^{\text{indirect}}\Big)$$

---

## 5. Composite Risk & Ranking (`vulnerability_engine.py`)

Given configurable sector weights normalized to sum to 1 ($w_p, w_w, w_t, w_h$, default `0.25` each) and cascade weight $w_c$ (default `0.10`):

$$\text{risk\_direct} = w_p S_{\text{power}}^{\text{final}} + w_w S_{\text{water}}^{\text{final}} + w_t S_{\text{transport}}^{\text{final}} + w_h S_{\text{hospital}}^{\text{final}}$$

$$\text{cascade\_contribution} = w_c \cdot C_{\text{eff}}$$

$$\text{risk\_score} = \text{clamp}_{[0,1]}\big(\text{risk\_direct} + \text{cascade\_contribution}\big)$$

### Risk Bands & Multi-Sector Flag
- `critical`: `risk_score >= 0.70`
- `high`: `0.60 <= risk_score < 0.70`
- `moderate`: `0.45 <= risk_score < 0.60`
- `low`: `risk_score < 0.45`
- `multi_sector_alert = true` whenever 2 or more sectors have `final_stress >= 0.60`.

---

## 6. Model Limitations

1. **No empirical calibration:** Coefficients (`0.048`, `0.35`, etc.) are transparent scenario defaults awaiting calibration against real GHMC/TSGENCO/HMWSSB/hospital records.
2. **No spatial adjacency spillover yet:** Zones currently cascade internally across sectors; cross-zone grid/feeder topology is not included in the 14-zone starter dataset.
3. **Preparedness disclaimer:** Recommendations prioritize monitoring and response readiness and do not guarantee prevention of outages or heat-related events.
