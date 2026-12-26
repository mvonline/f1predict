# F1 Battle Radar

**Live Demo:** [f1predict.vafa.one](https://f1predict.vafa.one) · **OBS Overlay:** [f1predict.vafa.one/?overlay=1](https://f1predict.vafa.one/?overlay=1)

**Predicts Formula 1 on-track battles, completed overtakes, undercut windows, tyre cliffs, and MGU-K clipping in real time.**

F1 Battle Radar is not another timing tower. It runs a single causal **Rust** stream engine (`tokio` + `axum` SSE) paired with two calibrated **Gradient Boosted Decision Tree** models (`gbdt-v0.3-stints` + `gbdt-pass-v0.1`), a qualitative **Energy & Clipping Radar**, an **Undercut / Overcut Pit Window Radar**, and synced **Team Radio** audio — running either locally via Rust SSE or 100% client-side on GitHub Pages.

---

## Key Features

- **2-Head Battle & Pass Radar (`BATTLE % · PASS %`):** Top 3 active battles with separate calibrated probabilities for an imminent wheel-to-wheel battle (60s) and a completed on-track pass (90s), click-to-inspect 19 causal features, and live causal outcomes (`OVERTAKE` / `DEFENDED` / `FAILED`).
- **🔧 Undercut / Overcut Pit Window Radar:** Live causal `ΔT (±0.5s)` threat cards (`UNDERCUT ON` / `MARGINAL` / `OVERCUT ON`), empirical pit loss auto-loaded for all 24 circuits (`models/circuit_pit_loss.json`), automatic ~50% SC/VSC pit-loss discount, and per-driver projected rejoin (`Pit→P8 · CLEAR / TRAFFIC`).
- **⚡ Energy & Clipping Radar (2023–2026):** Qualitative 3.7 Hz speed-trace classifier (`DEPLOYING` / `SUPERCLIP` / `CLIP` / `HARVESTING` / `DERATING`), **Driver 1 vs Driver 2** dashed comparison overlay, 60fps playhead synced with the circuit map, Clip Zones highlighted directly on track, `AUTO LAP`, and on-demand telemetry for **all 20 drivers × any lap** via OpenF1 CORS.
- **🎧 Synced Team Radio:** Real F1 driver/engineer MP3 clips from OpenF1 synced to the race clock, plus `🎧` badges directly on Battle Alerts when radio occurs within ±60s.
- **🔥 Tyre Cliff & Degradation Radar:** Fuel-corrected lap degradation (`s/L`) per stint in the driver sidebar with automatic `🔥 CLIFF` detection (`≥0.55s/lap` drop over 2 consecutive laps on tyres `≥10L` old).
- **Animated Circuit Radar & All Overtakes:** Real OpenF1 GPS circuit outline with 60fps team-colored car dots, pulsing red battle rings, complete on-track overtake log (`RADAR ✓` / `LIVE` / `LAP 1`), `LAP SEEK` slider, `⏸ PAUSE`, and `↺ RESET`.
- **📺 OBS Broadcast Overlay (`?overlay=1`):** Transparent-background HUD showing only Top 2 Battle Cards + Mini Circuit Radar, ready for OBS Studio Browser Source.

---

## How It Works (Architecture & Logic)

```
OpenF1 (Live, Cached JSON, or Direct Browser CORS)
        │
        ▼
┌───────────────────────────────────────────────────────────┐
│  Single Causal Rust StreamEngine (src/engine.rs)          │
│  • Zero future leakage (verified by automated tests)      │
│  • 19 causal features per adjacent car pair               │
│  • Pure-Rust 2-head GBDT + Platt calibration (JSON)       │
│  • 90s per-pair cooldown + causal outcome resolution      │
│  • Qualitative 3.7Hz Energy/Clipping detector (energy.rs) │
└──────────────┬─────────────────────────┬──────────────────┘
               │                         │
    ┌──────────▼──────────┐   ┌──────────▼──────────┐
    │ Live / Replay SSE   │   │ Offline Training    │
    │ (axum /events + UI) │   │ (data/dataset.csv)  │
    │ or docs/ Static     │   │  → ml/train.py      │
    └─────────────────────┘   │  → battle + pass    │
                              └─────────────────────┘
```

### 1. 19 Causal Features (Zero Training-Serving Skew)
Computed once in Rust for offline training export, historical replay, and live streaming:
- **Gap & Closing Dynamics:** current `gap_s`, rolling closing rates over `5s / 15s / 30s / 60s`, plus 30s `min` and `std-dev` (filters corner accordion noise).
- **Pace & Traffic:** previous-lap pace delta (causal `LapStart` timestamps only) and the defender's gap to the car ahead (DRS train / traffic detection).
- **Tyres (Causal Stints):** current compound (`S/M/H`), compound delta, and tyre age delta — revealed strictly when `lap == lap_start` (`lap_end` is never read).
- **Guardrails:** Excludes Lap 1 (for ML alerts), Safety Car / Red Flag, lapped cars, and 45s pit windows; enforces 90s per-pair cooldown and automated future-leakage tests.

### 2. Undercut / Overcut Causal Equation
Full design spec: [`undercut-overcut-design-fa.md`](./undercut-overcut-design-fa.md)
```text
ΔT = gap_now − new_tyre_gain + traffic_cost_after_pit + warmup_cost + pace_diff
```
Evaluated **≥ 1 full lap before the chaser pits**, with a `±0.5s` uncertainty band (`MARGINAL`) and empirical per-circuit pit losses.

---

## Benchmarks

### Battle & Pass Models (897,700 rows · 61 train / 20 val / 8 untouched 2026 holdout races)

| Model | Horizon | Precision | Recall | Med Lead (s) | Min Race Prec | Brier | Calib (60–80%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **ML Battle (`gbdt-v0.3-stints`)** | **60s** | **58.8%** | 25.3% | 18.5 | 38.2% | **0.249** | **58.9%** |
| **ML Battle (`gbdt-v0.3-stints`)** | **90s** | **66.9%** | 28.8% | 21.0 | **44.9%** | **0.228** | **69.5%** |
| Rule Baseline (`gap≤1.2s & closing`) | 90s | 38.5% | 19.9% | 34.1 | 26.5% | 0.310 | 39.2% |
| Gap-Only Baseline (`gap≤1.2s`) | 90s | 33.0% | 66.6% | 44.3 | 25.9% | 0.323 | 33.0% |

- **Pass-only head (`gbdt-pass-v0.1`, `y_pass_90`):** Calibrated Validation Brier = **`0.0386`** (`55.6%` precision at `thr=0.45`, `65.1%` at `thr=0.75`).
- **Undercut Baseline (`ml/undercut_eval.py`, 59 dry 2023–2025 races, 252 pit duels):** Precision **`62.4%`**, Recall **`58.2%`**, **`0.54` FP/race**, Brier **`0.193`** vs always-no `0.361`.

---

## Deploy on GitHub Pages (No Backend Required)

The `docs/` directory contains a pre-built static bundle (`~98 MB`, 89 races across 2023–2026). `docs/index.html` automatically runs in static mode off localhost and uses OpenF1 CORS directly for on-demand Team Radio and all-20-driver Energy telemetry.

1. Push to GitHub and open **Settings → Pages**.
2. Set **Source** to `Deploy from a branch`, **Branch** to `main`, and **Folder** to `/docs`.
3. Optional custom domain: set `docs/CNAME` (currently `f1predict.vafa.one`).

To regenerate the static bundle:
```bash
cargo build --release
./target/release/f1predict export-static <session_keys...>
./target/release/f1predict energy-demo
```

---

## Run Locally (Full Rust SSE + Live Mode)

```bash
# Build single binary (embeds web/index.html)
cargo build --release

# Start SSE server + UI (all 93 races 2023-2026 in Year → Circuit dropdowns)
./target/release/f1predict serve --port 3000

# Replay a specific race at 15x speed
./target/release/f1predict serve --replay 9472 --speed 15 --port 3000

# Live mode (configure OpenF1 Bearer token in UI ⚙ SETTINGS)
./target/release/f1predict serve --live <session_key> --port 3000
```

---

## Retraining & Verification

```bash
# 1. One-time Python environment
python3 -m venv .venv
.venv/bin/pip install numpy scikit-learn

# 2. Export causal features + labels (y_30, y_60, y_90, y_pass_90) -> data/dataset.csv
./target/release/f1predict export-dataset

# 3. Train & Platt-calibrate both heads -> models/battle_model.json & models/pass_model.json
.venv/bin/python ml/train.py

# 4. Evaluate on untouched 8-race holdout + reproducibility & leakage check
./target/release/f1predict eval-holdout

# 5. Evaluate Undercut/Overcut baseline + refresh empirical circuit pit losses
python3 ml/undercut_eval.py

# 6. Run Rust unit tests
cargo test
```

---

## Project Structure

- `src/openf1.rs` — OpenF1 client, local cache, track outline loader, lap `car_data` fetcher, Bearer auth
- `src/engine.rs` — Causal `StreamEngine` (19 features, 2-head ML inference, overtakes, outcomes, stints)
- `src/energy.rs` — Qualitative 3.7 Hz Energy & Clipping detector (`DEPLOYING / SUPERCLIP / CLIP / HARVESTING`)
- `src/model.rs` — Zero-dependency Rust GBDT + Platt calibration evaluator
- `src/eval.rs` — Ground-truth battle & overtake labeler + holdout evaluator
- `src/server.rs` — `axum` + `tokio` SSE server, replay/live/seek/pause/energy/settings APIs, `export-static`
- `ml/train.py` — Race-level 2-head GBDT trainer & JSON exporter
- `ml/undercut_eval.py` — Empirical per-circuit pit-loss extractor & Undercut/Overcut baseline evaluator
- `models/` — `battle_model.json`, `pass_model.json`, `circuit_pit_loss.json`
- `web/index.html` & `docs/` — Embedded F1 UI & static GitHub Pages bundle
- `design-and-test-criteria-fa.md` & `undercut-overcut-design-fa.md` — Design & test specifications

---

## Support & Contact

- **Support / Feedback:** [f1predict@vafa.one](mailto:f1predict@vafa.one)
- **Support the project:** [Buy Me a Coffee](https://buymeacoffee.com/vafaone)

---

## Data & License Notice

Telemetry, timing, and team radio data is sourced from [OpenF1](https://openf1.org/) (unofficial, independent of Formula 1). OpenF1 is intended for educational, personal, and non-commercial research use; commercial deployment requires explicit data licensing. This project is not affiliated with Formula 1, FIA, or any F1 team.
