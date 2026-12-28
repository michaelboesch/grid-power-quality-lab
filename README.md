# Grid & Power Quality Lab (v1)

Interactive teaching app for apprentices and students about **active and reactive power**, **voltage drop**
and **harmonics** in a small low-voltage grid. It shows clearly how the **short-circuit power** affects power quality.

```
MV grid (Sk", R/X) ── Dyn5 transformer 17/0.4 kV ── busbar ── cable / overhead line ── load (R, L, C, non-linear)
                                                      │
                                            PFC capacitor bank (optionally detuned)
```

## Features

- Single-line diagram with live values: U, I, P, Q, cos φ, THDu, Sk", loading and losses.
- Phasor diagram at the load, a zoomed voltage-drop triangle, and power triangles at the load and the MV grid.
- Voltage and current waveforms (including neutral current), harmonic spectra with EN 50160 limits, THDi, and λ vs. cos φ₁.
- PF correction study: impedance vs. frequency with and without the capacitor bank, parallel resonance estimate, detuning reactor (5.67 / 7 / 14 %) and capacitor current check (IEC 60831).
- Formula tab that shows each formula filled in with the current numbers.
- Six preset scenarios: strong urban grid, weak rural grid, long overhead line, PFC resonance, LED office, PV feed-in.
- German/English switch.
- **Second page: Petersen coil (MV).** Resonant earthing with adjustable network (Uₙ, I_C, unbalance of C₁…C₃,
  leakage, line impedance R_L + jX_L), coil setting I_L and losses, and an optional earth fault (phase, fault
  resistance R_F). Shows an equivalent-circuit diagram with live values, the resonance curve of the displacement voltage U₀, the residual current curve for a bolted fault, a phasor diagram
  with earth at the origin, and the formulas filled in with the current numbers. Four example networks.

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

The tests check the physics: energy balance, ΔU approximation, THD ∝ source impedance, the resonance
estimate √(Sk/Qc), detuning, and that zero-sequence harmonics stay out of the MV grid. They also cross-check the 50 Hz load flow against
**pandapower**. That test is skipped if pandapower isn't installed.

## Deploy (Streamlit Community Cloud)

1. Push this folder to a GitHub repository.
2. On share.streamlit.io choose **New app**, pick the repository and set `app.py` as the main file.
3. `requirements.txt` is picked up automatically.

## Project structure

| Path | Content |
|---|---|
| `core/data.py` | Equipment data (transformers, cables, overhead lines), harmonic spectra, limits, scenarios |
| `core/model.py` | Calculation core: impedances, 50 Hz nodal solution, harmonic solution per order, frequency scan |
| `ui/sld.py` | Single-line diagram (SVG) |
| `ui/charts.py` | Plotly charts (LV page) |
| `i18n.py` | German/English texts |
| `core/petersen.py` | Petersen coil model: neutral displacement, detuning, damping, earth fault |
| `ui/petersen_charts.py` | Plotly charts for the Petersen coil page |
| `ui/petersen_sld.py` | Equivalent circuit of the Petersen coil model (SVG) |
| `views/lv_lab.py` | Streamlit page: low-voltage grid |
| `views/petersen.py` | Streamlit page: Petersen coil |
| `app.py` | Entry point: language switch and page navigation |
| `tests/` | pytest suite |

The core has **no UI dependencies**, so it can be reused (Jupyter, another UI, extension to several feeders).

## Model assumptions (simplified – teaching only)

- Balanced 3-phase system, per-phase equivalent, 50 Hz, all impedances referred to 400 V.
- Grid impedance per IEC 60909: Z_Q = c·Un²/Sk" with c = 1.1; transformer Z_T = uk·Un²/Sr, R_T = Pk/Sr·Un²/Sr.
- R, L and C parts of the load are constant impedances rated at 400 V. The non-linear load draws constant power at a typical displacement factor.
- Harmonics: the grid voltage is sinusoidal, the non-linear load is a harmonic current source with a typical spectrum, and each order is solved separately.
- Skin effect: lines R_h = R·(1 + 0.646h²/(192 + 0.518h²)); transformer/grid R_h = R·√h.
- Zero sequence (3rd, 9th, 15th…): only the transformer (Dyn, delta traps the current) and the line with R0 = 4R, X0 ≈ 3–3.5X. The PFC bank (delta) and 3-wire loads are open.
- Equipment data are typical values, not manufacturer data. Line resistances are at 20 °C.

## Ideas for v2

Several feeders on the busbar, background distortion from the MV grid, conductor temperature, D-A-CH-CZ emission assessment,
and pandapower/OpenDSS as the solver for meshed networks.
