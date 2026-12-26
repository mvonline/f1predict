# F1 Battle Radar

Real-time Formula 1 **Next Battle Radar** built with a single causal **Rust** stream engine (`tokio` + `axum` SSE), a calibrated **GBDT** model (`gbdt-v0.3-stints`, zero ONNX/C++ runtime), and an embedded F1-themed web UI.

Design & test gates: [`design-and-test-criteria-fa.md`](./design-and-test-criteria-fa.md)

---

## 1. Quick Start (Run Locally)

### Prerequisites
- Rust toolchain (`rustc` / `cargo`)
- Python 3 + `venv` (only needed for retraining the ML model)

### Build & Run
```bash
# Build optimized single binary (embeds web/index.html)
cargo build --release

# Start the SSE server + UI (defaults to first cached race)
./target/release/f1predict serve --port 3000
```
Open **`http://127.0.0.1:3000`** in your browser.

### CLI Modes
```bash
# Replay a specific race at 15x speed
./target/release/f1predict serve --replay 9472 --speed 15 --port 3000

# Live mode (polls OpenF1 every 4s; configure Bearer token in UI ⚙ SETTINGS)
./target/release/f1predict serve --live <session_key> --port 3000

# Fetch & cache a single race from OpenF1
./target/release/f1predict fetch 9472

# Fetch 30 diverse races across 2023-2025
./target/release/f1predict fetch-races 30
```

### UI Controls
- **Year → Circuit dropdowns:** All 2023–2026 races (`●` = cached locally, `↓` = downloads on-demand from OpenF1).
- **Speed / `⏸ PAUSE` / `↺ RESET` / `LAP SEEK` slider:** Control replay speed, pause, restart, or jump causally to any lap.
- **`⚙ SETTINGS`:** Save your OpenF1 Live API Bearer token locally in `data/settings.json` (gitignored) and switch to Live mode.
- **Click any Alert:** Inspect the exact 19 causal ML features, probability, threshold, and live outcome (`OVERTAKE` / `DEFENDED` / `FAILED`).

---

## 2. How to Retrain the Model

The Rust engine exports the exact causal features it computes at runtime, so there is **zero training-serving skew**.

```bash
# 1. One-time Python ML environment setup
python3 -m venv .venv
.venv/bin/pip install numpy scikit-learn

# 2. (Optional) Fetch more historical races into data/session_<key>/
./target/release/f1predict fetch-races 30

# 3. Export causal features + ground-truth labels from Rust -> data/dataset.csv
./target/release/f1predict export-dataset

# 4. Train GBDT + Platt calibration on race-level split (last 8 races untouched)
#    Writes pure JSON model to models/battle_model.json
.venv/bin/python ml/train.py

# 5. Evaluate on the untouched 8-race holdout set + verify reproducibility & no future leakage
./target/release/f1predict eval-holdout
```

Restart `./target/release/f1predict serve --port 3000` to serve the newly trained `models/battle_model.json`.

### Tests & Verification
```bash
# Run unit tests (baseline, cooldown, safety car suppression, overtake ordering, leakage)
cargo test

# Verify reproducibility + automated future-leakage test on a specific race
./target/release/f1predict replay 9472
```

---

## 3. Deploying on GitHub Pages

> **Important:** GitHub Pages serves **static files only** (HTML/CSS/JS) — it **cannot** execute the Rust backend or SSE stream (`/events`, `/api/*`).

You have two ways to publish the UI on GitHub Pages:

### Option A — UI on GitHub Pages + Rust SSE Backend Hosted Separately (Recommended for full features)
1. **Host the Rust binary** on any container/VPS host with SSE support (e.g., **Fly.io**, **Railway**, **Render**, or your own VPS):
   ```bash
   cargo build --release
   ./target/release/f1predict serve --port 8080
   ```
   *(Enable CORS in `src/server.rs` using `tower-http` `CorsLayer` if the frontend and backend are on different origins, and bind `0.0.0.0:8080`.)*
2. **Publish `web/index.html` to GitHub Pages:**
   - Copy `web/index.html` to `docs/index.html` (or a `gh-pages` branch).
   - Point `fetch(...)` and `new EventSource(...)` in `docs/index.html` to your hosted backend URL (e.g., `https://f1predict.fly.dev/events`).
   - In GitHub repo **Settings → Pages**, set Source to `Deploy from a branch` → `main` → `/docs`.

### Option B — 100% Static Replay Demo on GitHub Pages (No Backend)
If you want zero server hosting (replay-only demo, no live OpenF1 mode):
- Pre-export a few sample races' SSE event streams (`status`, `alert`, `outcome`, `overtake`, `track`) as static JSON files under `docs/demos/`.
- Have `docs/index.html` read those static JSON files in the browser on a timer instead of `EventSource("/events")`.
- Enable GitHub Pages on `/docs` — runs completely free with no backend, though Live mode and on-demand OpenF1 downloads will not be available.

---

## Project Layout
- `src/openf1.rs` — OpenF1 fetcher, local cache, track outline loader, Bearer auth
- `src/engine.rs` — Single causal `StreamEngine` (features, baseline, ML inference, overtakes, outcomes, stints)
- `src/model.rs` — Zero-dependency Rust GBDT + Platt calibration evaluator
- `src/eval.rs` — Ground-truth battle labeler & Section 9.2 evaluator
- `src/server.rs` — `axum` + `tokio` SSE server, session/track/pause/settings APIs
- `ml/train.py` — Race-level GBDT trainer & JSON exporter
- `web/index.html` — Embedded F1-themed UI (Track Radar, Top 3 Battles, Recent Alerts, All Overtakes, Driver Tyre & Stint History)
- `models/battle_model.json` — Exported trained model
