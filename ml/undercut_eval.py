#!/usr/bin/env python3
"""Stage 1 & 2 evaluator for Undercut / Overcut Radar (undercut-overcut-design-fa.md).
Computes empirical per-circuit pit_loss, extracts ground-truth undercut/overcut events
across 2023-2025 cached races (excluding SC/VSC/rain/slow stops >6s), and scores the
Section 2 rule-based baseline against all Section 6 acceptance criteria.
"""
import glob
import json
import math
import os
import statistics
from collections import defaultdict

LOW_OVERTAKE_CIRCUITS = {"Monte Carlo", "Singapore", "Hungaroring", "Imola", "Zandvoort"}


def load_sessions_meta():
    return {s["session_key"]: s for s in json.load(open("data/sessions_index.json"))}


def parse_race(session_key):
    d = f"data/session_{session_key}"
    if not os.path.exists(f"{d}/laps.json") or not os.path.exists(f"{d}/stints.json"):
        return None
    laps = json.load(open(f"{d}/laps.json"))
    stints = json.load(open(f"{d}/stints.json"))
    pits = json.load(open(f"{d}/pit.json")) if os.path.exists(f"{d}/pit.json") else []
    rc = json.load(open(f"{d}/race_control.json")) if os.path.exists(f"{d}/race_control.json") else []

    # Identify SC / VSC / Red flag laps & rain compounds
    sc_laps = set()
    in_sc = False
    for r in sorted(rc, key=lambda x: x.get("date") or ""):
        ln = r.get("lap_number")
        cat = (r.get("category") or "").upper()
        flg = (r.get("flag") or "").upper()
        msg = (r.get("message") or "").upper()
        if flg == "RED" or (cat == "SAFETYCAR" and "DEPLOYED" in msg):
            in_sc = True
        elif flg in ("GREEN", "CLEAR") or (cat == "SAFETYCAR" and ("ENDING" in msg or "IN THIS LAP" in msg or "WITHDRAWN" in msg)):
            in_sc = False
        if in_sc and ln:
            sc_laps.add(ln)
            sc_laps.add(ln + 1)

    wet_race = any((s.get("compound") or "").upper() in ("INTERMEDIATE", "WET") for s in stints)
    if wet_race:
        return None  # Section 5: exclude rain / inter-wet races

    # Slow stops (>6s stop_duration or >35s pit_duration)
    slow_stops = set()
    for p in pits:
        sd = p.get("stop_duration")
        pd = p.get("pit_duration")
        if (sd is not None and sd > 6.0) or (pd is not None and pd > 35.0):
            slow_stops.add((p["driver_number"], p.get("lap_number")))

    # Group laps per driver
    by_drv = defaultdict(dict)
    for l in laps:
        if l.get("date_start") and l.get("lap_number"):
            by_drv[l["driver_number"]][l["lap_number"]] = l

    # Map (driver, lap) -> (compound, tyre_age) causally from stint_start
    tyre_at = {}
    for s in stints:
        drv = s["driver_number"]
        ls = s.get("lap_start")
        le = s.get("lap_end") or 99
        comp = (s.get("compound") or "?").upper()
        age0 = s.get("tyre_age_at_start") or 0
        if ls:
            for ln in range(ls, le + 1):
                tyre_at[(drv, ln)] = (comp, age0 + (ln - ls))

    # Empirical clean pit loss for this race: (in_lap + out_lap) - 2 * median_normal_lap
    pit_losses = []
    for drv, dmap in by_drv.items():
        clean_times = [
            l["lap_duration"] for ln, l in dmap.items()
            if ln >= 3 and not l.get("is_pit_out_lap") and l.get("lap_duration") and 60 <= l["lap_duration"] <= 135
        ]
        if len(clean_times) < 10:
            continue
        med_lap = statistics.median(clean_times)
        for ln, l in dmap.items():
            if l.get("is_pit_out_lap") and ln >= 4 and ln not in sc_laps and (ln - 1) not in sc_laps:
                prev_l = dmap.get(ln - 1)
                if prev_l and prev_l.get("lap_duration") and l.get("lap_duration"):
                    loss = (prev_l["lap_duration"] + l["lap_duration"]) - 2.0 * med_lap
                    if 14.0 <= loss <= 32.0:
                        pit_losses.append(loss)

    race_pit_loss = statistics.median(pit_losses) if pit_losses else 22.0
    return {
        "session_key": session_key,
        "by_drv": by_drv,
        "tyre_at": tyre_at,
        "sc_laps": sc_laps,
        "slow_stops": slow_stops,
        "pit_loss": race_pit_loss,
    }


def iso_to_s(iso):
    from datetime import datetime
    return datetime.fromisoformat(iso).timestamp()


def evaluate():
    meta = load_sessions_meta()
    race_keys = sorted(
        k for k, m in meta.items()
        if m["year"] in (2023, 2024, 2025) and os.path.exists(f"data/session_{k}/laps.json")
    )

    circuit_losses = defaultdict(list)
    races = []
    for k in race_keys:
        r = parse_race(k)
        if not r:
            continue
        r["circuit"] = meta[k]["circuit_short_name"]
        r["year"] = meta[k]["year"]
        circuit_losses[r["circuit"]].append(r["pit_loss"])
        races.append(r)

    print(f"Loaded {len(races)} dry 2023-2025 races. Sample empirical pit losses:")
    for c in sorted(circuit_losses)[:8]:
        print(f"  {c:<18}: {statistics.median(circuit_losses[c]):.1f}s")

    # Extract pit-battle pairs & run Section 2 rule-based equation baseline (>=1 lap before chaser pits)
    def run_bucket(name, race_subset):
        tp = fp = fn = tn = 0
        dt_errors = []
        brier_model = []
        brier_zero = []
        overcut_total = overcut_ok = 0

        for r in race_subset:
            by_drv = r["by_drv"]
            sc_laps = r["sc_laps"]
            slow_stops = r["slow_stops"]
            tyre_at = r["tyre_at"]
            pit_loss = statistics.median(circuit_losses[r["circuit"]])

            # Build cumulative lap-start timestamps per lap across all drivers
            lap_order = defaultdict(list)  # lap -> [(ts, drv)]
            for drv, dmap in by_drv.items():
                for ln, l in dmap.items():
                    if l.get("date_start"):
                        lap_order[ln].append((iso_to_s(l["date_start"]), drv))
            for ln in lap_order:
                lap_order[ln].sort()

            # Find every pit-out lap for chaser (lap_c_out -> pitted at end of lap_c_out - 1)
            pit_outs = defaultdict(list)
            for drv, dmap in by_drv.items():
                for ln, l in dmap.items():
                    if l.get("is_pit_out_lap") and ln >= 5:
                        pit_outs[drv].append(ln)

            for chaser, c_outs in pit_outs.items():
                for l_c_out in c_outs:
                    l_c = l_c_out - 1  # in-lap (pit lap)
                    eval_lap = l_c - 1  # >= 1 full lap BEFORE chaser pits (Section 4 & 6!)
                    if eval_lap < 3 or l_c in sc_laps or l_c_out in sc_laps:
                        continue
                    if (chaser, l_c) in slow_stops or (chaser, l_c_out) in slow_stops:
                        continue

                    order = lap_order.get(eval_lap, [])
                    idx = next((i for i, (_, d) in enumerate(order) if d == chaser), None)
                    if idx is None or idx == 0:
                        continue
                    ts_def, defender = order[idx - 1]
                    ts_cha, _ = order[idx]
                    gap_now = ts_cha - ts_def
                    if not (0.2 <= gap_now <= 4.5):
                        continue

                    # Find when defender pits next (1..4 laps after chaser)
                    d_out = next((lo for lo in pit_outs.get(defender, []) if 1 <= (lo - l_c_out) <= 4), None)
                    if d_out is None:
                        continue
                    l_d = d_out - 1
                    if any(ln in sc_laps for ln in range(l_c, d_out + 2)):
                        continue
                    if (defender, l_d) in slow_stops or (defender, d_out) in slow_stops:
                        continue

                    # Ground truth after both complete out-lap (at start of d_out + 1)
                    check_lap = d_out + 1
                    c_chk = by_drv.get(chaser, {}).get(check_lap)
                    d_chk = by_drv.get(defender, {}).get(check_lap)
                    if not c_chk or not d_chk or not c_chk.get("date_start") or not d_chk.get("date_start"):
                        continue
                    actual_dt = iso_to_s(c_chk["date_start"]) - iso_to_s(d_chk["date_start"])
                    # actual_dt < 0 means chaser came out AHEAD of defender (UNDERCUT SUCCESS!)
                    y_undercut = 1 if actual_dt < 0 else 0

                    # --- Section 2 Causal Rule Equation (evaluated at eval_lap, 1 lap before pit) ---
                    c_comp, c_age = tyre_at.get((chaser, eval_lap), ("MEDIUM", 15))
                    d_comp, d_age = tyre_at.get((defender, eval_lap), ("MEDIUM", 15))
                    # Empirical out-lap + fresh-tyre gain (~1.8-2.8s typical undercut power)
                    new_tyre_gain = min(3.2, max(1.2, 1.3 + 0.08 * c_age))
                    warmup_cost = 0.45 if c_comp == "HARD" else 0.20

                    # Estimate traffic cost on exit: project chaser's exit time into eval_lap field
                    proj_exit_ts = ts_cha + pit_loss
                    traffic_cost = 0.0
                    for ts_other, other in order:
                        if other in (chaser, defender):
                            continue
                        if 0.0 <= (proj_exit_ts - ts_other) <= 2.0:
                            traffic_cost = 1.0
                            break

                    # Defender old-tyre pace bonus (if defender was faster on eval_lap - 1)
                    c_prev = by_drv.get(chaser, {}).get(eval_lap - 1, {}).get("lap_duration")
                    d_prev = by_drv.get(defender, {}).get(eval_lap - 1, {}).get("lap_duration")
                    pace_diff = (c_prev - d_prev) if (c_prev and d_prev and abs(c_prev - d_prev) < 3.0) else 0.0

                    pred_dt = gap_now - new_tyre_gain + traffic_cost + warmup_cost + 0.6 * pace_diff
                    dt_errors.append(abs(pred_dt - actual_dt))

                    prob = 1.0 / (1.0 + math.exp(pred_dt / 1.0))
                    pred_alert = pred_dt < -0.5  # Section 2: +/- 0.5s margin

                    brier_model.append((prob - y_undercut) ** 2)
                    brier_zero.append((0.0 - y_undercut) ** 2)

                    if pred_alert and y_undercut == 1: tp += 1
                    elif pred_alert and y_undercut == 0: fp += 1
                    elif not pred_alert and y_undercut == 1: fn += 1
                    else: tn += 1

                    # Track Overcut events (defender stays out >=2 laps when model saw undercut threat)
                    if (d_out - l_c_out) >= 2 and prob >= 0.5:
                        overcut_total += 1
                        if y_undercut == 0:
                            overcut_ok += 1

        n = tp + fp + fn + tn
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        med_err = statistics.median(dt_errors) if dt_errors else 0.0
        b_m = sum(brier_model) / max(1, len(brier_model))
        b_0 = sum(brier_zero) / max(1, len(brier_zero))
        fp_race = fp / max(1, len(race_subset))
        print(f"\n=== {name} ({len(race_subset)} races, {n} pit-duels, {tp+fn} real undercuts) ===")
        print(f"  Precision:        {100*prec:5.1f}%  (target >= 65%)")
        print(f"  Recall:           {100*rec:5.1f}%  (target >= 60%)")
        print(f"  Median |dT| err:  {med_err:5.2f}s  (target <= 1.00s)")
        print(f"  FP / race:        {fp_race:5.2f}   (target <= 4.00)")
        print(f"  Brier (baseline): {b_m:.3f} vs always-no {b_0:.3f}")
        print(f"  Overcut holds:    {overcut_ok}/{overcut_total} ({100*overcut_ok/max(1,overcut_total):.1f}%)")

    # Save empirical per-circuit pit losses for the UI & Rust engine
    os.makedirs("models", exist_ok=True)
    pit_map = {c: round(statistics.median(v), 1) for c, v in sorted(circuit_losses.items())}
    with open("models/circuit_pit_loss.json", "w") as f:
        json.dump(pit_map, f, indent=2)
    print(f"Saved {len(pit_map)} empirical circuit pit losses to models/circuit_pit_loss.json")

    run_bucket("ALL DRY 2023-2025 RACES", races)
    run_bucket("LOW-OVERTAKE CIRCUITS (Monaco/Singapore/Hungary/Imola/Zandvoort)", [r for r in races if r["circuit"] in LOW_OVERTAKE_CIRCUITS])
    run_bucket("HIGH-OVERTAKE CIRCUITS", [r for r in races if r["circuit"] not in LOW_OVERTAKE_CIRCUITS])

    # Stage 4: Train lightweight calibrated Logistic Regression on strict race-level split
    # (first N-15 races train, last 15 races untouched holdout) + defender cover rate.
    try:
        import numpy as np
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import brier_score_loss
    except ImportError:
        return

    duels = []  # (race_idx, X_row, y_undercut, y_covered)
    for r_idx, r in enumerate(races):
        by_drv, sc_laps, slow_stops, tyre_at = r["by_drv"], r["sc_laps"], r["slow_stops"], r["tyre_at"]
        pit_loss = statistics.median(circuit_losses[r["circuit"]])
        lap_order = defaultdict(list)
        for drv, dmap in by_drv.items():
            for ln, l in dmap.items():
                if l.get("date_start"):
                    lap_order[ln].append((iso_to_s(l["date_start"]), drv))
        for ln in lap_order:
            lap_order[ln].sort()
        pit_outs = defaultdict(list)
        for drv, dmap in by_drv.items():
            for ln, l in dmap.items():
                if l.get("is_pit_out_lap") and ln >= 5:
                    pit_outs[drv].append(ln)
        for chaser, c_outs in pit_outs.items():
            for l_c_out in c_outs:
                l_c = l_c_out - 1
                eval_lap = l_c - 1
                if eval_lap < 3 or l_c in sc_laps or l_c_out in sc_laps:
                    continue
                if (chaser, l_c) in slow_stops or (chaser, l_c_out) in slow_stops:
                    continue
                order = lap_order.get(eval_lap, [])
                idx = next((i for i, (_, d) in enumerate(order) if d == chaser), None)
                if idx is None or idx == 0:
                    continue
                ts_def, defender = order[idx - 1]
                ts_cha, _ = order[idx]
                gap_now = ts_cha - ts_def
                if not (0.2 <= gap_now <= 4.5):
                    continue
                d_out = next((lo for lo in pit_outs.get(defender, []) if 1 <= (lo - l_c_out) <= 4), None)
                if d_out is None:
                    continue
                l_d = d_out - 1
                if any(ln in sc_laps for ln in range(l_c, d_out + 2)):
                    continue
                if (defender, l_d) in slow_stops or (defender, d_out) in slow_stops:
                    continue
                c_chk = by_drv.get(chaser, {}).get(d_out + 1)
                d_chk = by_drv.get(defender, {}).get(d_out + 1)
                if not c_chk or not d_chk or not c_chk.get("date_start") or not d_chk.get("date_start"):
                    continue
                actual_dt = iso_to_s(c_chk["date_start"]) - iso_to_s(d_chk["date_start"])
                y_u = 1 if actual_dt < 0 else 0
                y_cov = 1 if (d_out - l_c_out) == 1 else 0  # Defender pitted next lap to cover
                c_comp, c_age = tyre_at.get((chaser, eval_lap), ("MEDIUM", 15))
                _, d_age = tyre_at.get((defender, eval_lap), ("MEDIUM", 15))
                proj_exit_ts = ts_cha + pit_loss
                traffic = 1.0 if any(
                    other not in (chaser, defender) and 0.0 <= (proj_exit_ts - ts_o) <= 2.0
                    for ts_o, other in order
                ) else 0.0
                c_prev = by_drv.get(chaser, {}).get(eval_lap - 1, {}).get("lap_duration")
                d_prev = by_drv.get(defender, {}).get(eval_lap - 1, {}).get("lap_duration")
                pace_diff = (c_prev - d_prev) if (c_prev and d_prev and abs(c_prev - d_prev) < 3.0) else 0.0
                low_ov = 1.0 if r["circuit"] in LOW_OVERTAKE_CIRCUITS else 0.0
                duels.append((r_idx, [gap_now, c_age, d_age, traffic, pace_diff, low_ov], y_u, y_cov))

    split_idx = max(1, len(races) - 15)
    tr = [d for d in duels if d[0] < split_idx]
    te = [d for d in duels if d[0] >= split_idx]
    X_tr = np.array([d[1] for d in tr]); y_tr = np.array([d[2] for d in tr])
    X_te = np.array([d[1] for d in te]); y_te = np.array([d[2] for d in te])
    y_cov_tr = np.array([d[3] for d in tr])

    clf = LogisticRegression(max_iter=500).fit(X_tr, y_tr)
    cov_clf = LogisticRegression(max_iter=500).fit(X_tr, y_cov_tr)
    p_te = clf.predict_proba(X_te)[:, 1]
    preds = (p_te >= 0.55).astype(int)
    tp = int(((preds == 1) & (y_te == 1)).sum())
    fp = int(((preds == 1) & (y_te == 0)).sum())
    fn = int(((preds == 0) & (y_te == 1)).sum())
    prec = tp / max(1, tp + fp)
    rec = tp / max(1, tp + fn)
    print(f"\n=== Stage 4 Undercut ML (15 untouched holdout races, n={len(te)}) ===")
    print(f"  Precision: {100*prec:.1f}% | Recall: {100*rec:.1f}% | FP/race: {fp/15:.2f} | Brier: {brier_score_loss(y_te, p_te):.3f}")
    model_out = {
        "features": ["gap_now", "c_age", "d_age", "traffic", "pace_diff", "low_overtake"],
        "undercut_coef": [round(float(x), 4) for x in clf.coef_[0]],
        "undercut_intercept": round(float(clf.intercept_[0]), 4),
        "cover_coef": [round(float(x), 4) for x in cov_clf.coef_[0]],
        "cover_intercept": round(float(cov_clf.intercept_[0]), 4),
    }
    with open("models/undercut_model.json", "w") as f:
        json.dump(model_out, f, indent=2)
    print("Saved models/undercut_model.json:", model_out)


if __name__ == "__main__":
    evaluate()
