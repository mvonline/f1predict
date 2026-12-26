# F1 Battle Radar

**Predicts Formula 1 on-track battles 30–90 seconds before they happen.**

F1 Battle Radar is not another timing tower or telemetry dashboard. It runs a single causal **Rust** stream engine (`tokio` + `axum` SSE) paired with a calibrated **Gradient Boosted Decision Tree** model (`gbdt-v0.3-stints`) to answer one question in real time:

> *"Which pair of cars is about to fight in the next 60 seconds, and why?"*

---

## Key Features

- **Real-time Battle Alerts (SSE):** Top 3 active battles with calibrated probability, horizon, plain-English reason, and click-to-inspect feature breakdown.
- **Causal Outcome Resolution:** Tracks every alert for 90s and resolves it live as `OVERTAKE`, `DEFENDED` (`<0.5s` fight held off), or `FAILED`.
- **Animated Circuit Radar:** Real OpenF1 GPS circuit outline with 60fps interpolated car dots in official team colors and pulsing red battle rings.
- **All Overtakes & Driver Stint Sidebar:** Complete on-track overtake log (`RADAR ✓` / `LIVE` / `LAP 1`) alongside a full 20-car tyre compound and stint duration sidebar.
- **Zero-Backend GitHub Pages Mode:** One command exports a self-contained static bundle (`docs/`, ~7.8 MB for 89 races across 2023–2026) using the exact same UI.

---

## How It Works (Architecture & Logic)

```
OpenF1 (Live or Cached JSON)
        │
        ▼
┌───────────────────────────────────────────────────────────┐
│  Single Causal Rust StreamEngine (src/engine.rs)          │
│  • Zero future leakage (verified by automated tests)      │
│  • 19 causal features per adjacent car pair               │
│  • Pure-Rust 120-tree GBDT + Platt calibration (JSON)     │
│  • 90s per-pair cooldown + causal outcome resolution      │
└──────────────┬─────────────────────────┬──────────────────┘
               │                         │
    ┌──────────▼──────────┐   ┌──────────▼──────────┐
    │ Live / Replay SSE   │   │ Offline Training    │
    │ (axum /events + UI) │   │ (data/dataset.csv)  │
    │ or docs/ Static     │   │  → ml/train.py      │
    └─────────────────────┘   │  → battle_model.json│
                              └─────────────────────┘
```

### 1. Eligibility & Exclusions
Alerts are evaluated only for adjacent non-lapped pairs on **Lap ≥ 2**, under **GREEN** flag (no Safety Car or Red Flag), outside a **45s pit window**, with current gap in **`[0.5s, 2.5s]`**.

### 2. 19 Causal Features (Computed Once in Rust)
To guarantee **zero training-serving skew**, the exact same Rust engine computes features for offline training export, historical replay, and live streaming:
- **Gap & Closing Dynamics:** current `gap_s`, rolling closing rates over `5s`, `15s`, `30s`, and `60s`, plus 30s `min` and `std-dev` (filters corner accordion noise).
- **Pace & Traffic:** previous-lap pace delta (causal `LapStart` timestamps only) and the defender's gap to the car ahead (DRS train / traffic detection).
- **Tyres (Causal Stints):** current compound (`S/M/H`), compound delta, and tyre age delta — revealed strictly when `lap == lap_start` (`lap_end` is never read).
- **Context:** current lap and track position.

### 3. Model, Calibration & Guardrails
- **Model:** 120-tree Gradient Boosted Decision Tree (`models/battle_model.json`), evaluated directly in pure Rust (`src/model.rs`) with zero ONNX/C++ dependencies.
- **Calibration:** Platt sigmoid calibration fit on held-out validation races (`P = 1 / (1 + exp(-(a·raw + b)))`).
- **Cooldown:** 90-second per-`(chaser, ahead)` cooldown to prevent alert fatigue.
- **Leakage Gate:** Every race replay passes an automated future-leakage check (truncating all events after timestamp `T` must produce byte-identical predictions up to `T`).

---

## Benchmark (8 Untouched Holdout Races)

Evaluated on the last 8 chronological races (never seen during training, validation, or calibration):

| Model | Horizon | Precision | Recall | Med Lead (s) | FP / Race | Min Race Prec | Brier | Calib (60–80%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **ML (`gbdt-v0.3-stints`, thr=0.59)** | **60s** | **62.4%** | 23.3% | 28.8 | 17.0 | **52.9%** | **0.236** | **62.6%** |
| **ML (`gbdt-v0.3-stints`, thr=0.59)** | **90s** | **72.7%** | 27.2% | 32.2 | **12.4** | **52.9%** | **0.200** | **74.7%** |
| Rule Baseline (`gap≤1.2s & closing`) | 60s | 24.9% | 22.7% | 32.2 | 83.1 | 13.7% | 0.360 | 25.5% |
| Rule Baseline (`gap≤1.2s & closing`) | 90s | 31.5% | 28.8% | 38.6 | 75.8 | 18.6% | 0.338 | 31.9% |
| Gap-Only Baseline (`gap≤1.2s`) | 60s | 19.1% | 57.3% | 34.3 | 294.4 | 11.3% | 0.365 | 19.1% |

---

## Deploy on GitHub Pages (No Backend Required)

The `docs/` directory contains a pre-built static bundle (`~7.8 MB`, 89 races across 2023–2026). The UI (`docs/index.html`) automatically detects the absence of the Rust backend and plays the static bundles directly in the browser with full track animation, lap seek slider, pause/reset, outcomes, and tyre stints.

1. Push this repo to GitHub.
2. Open **Settings → Pages**.
3. Under **Build and deployment**, set **Source** to `Deploy from a branch`, **Branch** to `main`, and **Folder** to `/docs`.

To regenerate or customize which races are included in `docs/`:
```bash
cargo build --release
./target/release/f1predict export-static 7779 9472 9558 10006 9896 11436
```

---

## Run Locally (Full Rust SSE + All 2023–2026 Races + Live Mode)

### Prerequisites
- Rust toolchain (`rustc` / `cargo`)
- Python 3 + `venv` (only for retraining)

```bash
# Build single binary (embeds web/index.html)
cargo build --release

# Start SSE server + UI (opens with Year → Circuit dropdown for all 2023–2026 races)
./target/release/f1predict serve --port 3000
```
Open **`http://127.0.0.1:3000`**. Uncached races selected from the dropdown download on-demand from OpenF1.

### CLI Commands
```bash
# Replay a specific session at 15x speed
./target/release/f1predict serve --replay 9472 --speed 15 --port 3000

# Live mode (configure OpenF1 Bearer token in UI ⚙ SETTINGS)
./target/release/f1predict serve --live <session_key> --port 3000

# Download & cache a race locally
./target/release/f1predict fetch 9472
```

---

## Retraining & Tests

```bash
# 1. One-time Python environment
python3 -m venv .venv
.venv/bin/pip install numpy scikit-learn

# 2. Export causal features from Rust -> data/dataset.csv
./target/release/f1predict export-dataset

# 3. Train & Platt-calibrate on race-level split -> models/battle_model.json
.venv/bin/python ml/train.py

# 4. Evaluate on untouched 8-race holdout + reproducibility & leakage check
./target/release/f1predict eval-holdout

# 5. Run unit tests
cargo test
```

---

## Project Structure

- `src/openf1.rs` — OpenF1 client, local cache, track outline loader, Bearer auth
- `src/engine.rs` — Causal `StreamEngine` (features, baseline, ML inference, overtakes, outcomes, stints)
- `src/model.rs` — Zero-dependency Rust GBDT + Platt calibration evaluator
- `src/eval.rs` — Offline ground-truth battle labeler & holdout evaluator
- `src/server.rs` — `axum` + `tokio` SSE server, replay/live/seek/pause/settings APIs, and `export-static`
- `ml/train.py` — Race-level GBDT trainer & JSON exporter
- `web/index.html` — Embedded F1 UI (auto-switches between live SSE and static GitHub Pages mode)
- `docs/` — Pre-built static GitHub Pages bundle
- `models/battle_model.json` — Exported trained model

---

## Support & Contact

- **Support / Feedback:** [f1predict@vafa.one](mailto:f1predict@vafa.one)
- **Support the project:** [Buy Me a Coffee](https://buymeacoffee.com/vafaone)

---

## Data & License Notice

Telemetry and timing data is sourced from [OpenF1](https://openf1.org/) (unofficial, independent of Formula 1). OpenF1 is intended for educational, personal, and non-commercial research use; commercial deployment requires explicit data licensing. This project is not affiliated with Formula 1, FIA, or any F1 team.
