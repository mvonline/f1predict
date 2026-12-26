#!/usr/bin/env python3
"""Train and calibrate a Gradient Boosted Battle Radar model on race-level splits.
Exports pure JSON to models/battle_model.json for zero-dependency Rust inference.
"""
import csv
import json
import os
import sys
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, precision_score, recall_score

DATASET_PATH = "data/dataset.csv"
MODEL_OUT = "models/battle_model.json"
HORIZON_COL = "y_60"
HORIZON_S = 60

FEATURE_NAMES = [
    "gap_s", "closing_5s", "closing_15s", "closing_30s", "closing_60s",
    "gap_min_30s", "gap_std_30s", "ahead_gap_s", "lap_pace_delta_s",
    "tyre_age_delta", "chaser_compound", "compound_delta",
    "lap", "chaser_pos", "has_closing_30s", "has_closing_60s",
    "has_ahead_gap", "has_pace_delta", "has_tyre_age",
]


def load_dataset(path, target_col=HORIZON_COL):
    sessions, X, y = [], [], []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            sessions.append(int(row["session_key"]))
            X.append([float(row[k]) for k in FEATURE_NAMES])
            y.append(int(row[target_col]))
    return np.array(sessions), np.array(X, dtype=np.float64), np.array(y, dtype=np.int32)


def export_tree(tree_):
    nodes = []
    for i in range(tree_.node_count):
        left = int(tree_.children_left[i])
        right = int(tree_.children_right[i])
        is_leaf = left == right
        nodes.append({
            "feature": -1 if is_leaf else int(tree_.feature[i]),
            "threshold": 0.0 if is_leaf else float(tree_.threshold[i]),
            "left": 0 if is_leaf else left,
            "right": 0 if is_leaf else right,
            "value": float(tree_.value[i, 0, 0]) if is_leaf else 0.0,
        })
    return nodes


def train_head(target_col, horizon_s, version, out_path, target_prec=0.65):
    sessions, X, y = load_dataset(DATASET_PATH, target_col)
    unique_races = sorted(set(sessions.tolist()))
    if len(unique_races) < 12:
        sys.exit(f"Need at least 12 races, found {len(unique_races)}")

    # Strict chronological race-level split (Section 8.2 & 8.3):
    # Last 8 races are untouched holdout test set; first (N-8) split into train + val.
    holdout_races = set(unique_races[-8:])
    dev_races = unique_races[:-8]
    val_count = max(4, len(dev_races) // 4)
    train_races = set(dev_races[:-val_count])
    val_races = set(dev_races[-val_count:])

    train_mask = np.isin(sessions, list(train_races))
    val_mask = np.isin(sessions, list(val_races))

    X_train, y_train = X[train_mask], y[train_mask]
    X_val, y_val = X[val_mask], y[val_mask]

    print(f"\n=== Training {version} ({target_col}) ===")
    print(f"Races: train={len(train_races)}, val={len(val_races)}, holdout={len(holdout_races)} (untouched)")
    print(f"Rows:  train={len(y_train)} (pos={y_train.mean():.3f}), val={len(y_val)} (pos={y_val.mean():.3f})")

    clf = GradientBoostingClassifier(
        n_estimators=120,
        max_depth=3,
        learning_rate=0.06,
        min_samples_leaf=80,
        subsample=0.8,
        random_state=42,
    )
    clf.fit(X_train, y_train)

    val_raw = clf.decision_function(X_val).reshape(-1, 1)
    cal = LogisticRegression()
    cal.fit(val_raw, y_val)
    platt_a = float(cal.coef_[0, 0])
    platt_b = float(cal.intercept_[0])
    val_prob = 1.0 / (1.0 + np.exp(-np.clip(platt_a * val_raw.ravel() + platt_b, -30, 30)))

    print(f"Val Brier (calibrated): {brier_score_loss(y_val, val_prob):.4f}")

    best_thr = None
    for thr in np.arange(0.35, 0.80, 0.05):
        preds = (val_prob >= thr).astype(int)
        if preds.sum() == 0:
            continue
        p = precision_score(y_val, preds, zero_division=0)
        r = recall_score(y_val, preds, zero_division=0)
        print(f"  val thr={thr:.2f} -> prec={p:.3f}, rec={r:.3f}, alerts={preds.sum()}")
        if p >= target_prec and best_thr is None:
            best_thr = float(round(thr, 2))
    if best_thr is None:
        best_thr = 0.59

    prior = float(clf.init_.class_prior_[1])
    init_score = float(np.log(prior / (1.0 - prior)))
    trees = [export_tree(est[0].tree_) for est in clf.estimators_]

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    model_json = {
        "version": version,
        "horizon_s": horizon_s,
        "threshold": best_thr,
        "init_score": init_score,
        "learning_rate": float(clf.learning_rate),
        "platt_a": platt_a,
        "platt_b": platt_b,
        "trees": trees,
    }
    with open(out_path, "w") as f:
        json.dump(model_json, f)
    print(f"Saved {out_path} (trees={len(trees)}, thr={best_thr:.2f}, platt=({platt_a:.3f}, {platt_b:.3f}))")


def main():
    # Head 1: Battle probability (60s)
    train_head("y_60", 60, "gbdt-v0.3-stints", MODEL_OUT, target_prec=0.65)
    # Head 2: Pure completed OVERTAKE probability (90s)
    train_head("y_pass_90", 90, "gbdt-pass-v0.1", "models/pass_model.json", target_prec=0.55)


if __name__ == "__main__":
    main()
