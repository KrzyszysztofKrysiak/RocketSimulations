# Programming Learning Plan – Python & Scientific Machine Learning

**Goal**: Become comfortable with Python core language, NumPy, and introductory ML while continuing work on the Orzeł 7 engine simulator.

## Week 1 – Python Foundations + NumPy

| Day | Topic | Mini‑lecture | Hands‑on (project) | Practice |
|-----|-------|--------------|-------------------|----------|
| 1 | Python syntax & data types | variables, lists, dicts, tuples | Add a debug endpoint (`/api/debug`) returning simulation parameters | `debug_params.py` script prints peak thrust |
| 2 | Control flow | `if/elif/else`, loops, list comprehensions | Refactor pressure‑recording loop to a list comprehension | Convert thrust list to NumPy array and compute max |
| 3 | Functions & modules | defining, defaults, imports | Create `utils/math_helpers.py` with `celsius_to_kelvin` | Function returning average O/F for a time window |
| 4 | Error handling | `try/except`, custom exceptions | Wrap JSON loading of `summary.json` in safe helper | Raise `SimulationError` for invalid grain length |
| 5 | Intro to NumPy | arrays, broadcasting | Store thrust values as `np.ndarray` in `plot_results.py` | Moving‑average of thrust with `np.convolve` |
| 6 | Indexing & slicing | boolean masks | Add `/api/thrust?min=` filter endpoint | Extract last 20 % of O/F curve and compute mean |
| 7 | Vectorised math | `np.exp`, `np.log` | Implement exponential decay model for oxidiser flow | Plot linear vs exponential O/F curves |

## Week 2 – Scientific Python & Tiny ML

| Day | Topic | Mini‑lecture | Hands‑on (project) | Practice |
|-----|-------|--------------|-------------------|----------|
| 8 | SciPy basics | integration (`np.trapz`) | Add total‑impulse API (`/api/impulse`) | Compute impulse for first 5 s |
| 9 | Data visualisation | Matplotlib vs. Recharts | Static PNG export button | Export O/F curve PNG and embed in Markdown |
|10 | Linear regression | `np.linalg.lstsq` | Fit‑line endpoint (`/api/fit`) | Predict thrust at 15 s |
|11 | Intro to ML | supervised learning, `LinearRegression` | Train a model (grain length → peak thrust) | Predict for grain = 210 mm |
|12 | Model evaluation | MAE, R², cross‑validation | Model‑stats endpoint (`/api/model`) | Report new MAE after 70/30 split |
|13 | Persisting models | `joblib.dump/load` | Save model, create predict POST endpoint | Verify prediction matches API |
|14 | Wrap‑up & next steps | roadmap to deeper ML (PyTorch) | Add `ml_roadmap.md` file | Choose next item to implement |

### How to use this note
- Open `learing_python_plam.md` in the project root for a quick refresher.
- Follow the daily agenda while we develop the simulator; each step is tied to a concrete code change.
- Feel free to adjust the pacing or dive deeper into any topic.

---
*Created on 2026‑06‑01 by Antigravity (your coding assistant & mentor).*
