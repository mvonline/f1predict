use crate::engine::PairFeatures;
use serde::Deserialize;
use std::fs;
use std::path::Path;

pub const FEATURE_NAMES: &[&str] = &[
    "gap_s",
    "closing_5s",
    "closing_15s",
    "closing_30s",
    "closing_60s",
    "gap_min_30s",
    "gap_std_30s",
    "ahead_gap_s",
    "lap_pace_delta_s",
    "tyre_age_delta",
    "chaser_compound",
    "compound_delta",
    "lap",
    "chaser_pos",
    "has_closing_30s",
    "has_closing_60s",
    "has_ahead_gap",
    "has_pace_delta",
    "has_tyre_age",
];

pub fn features_to_array(f: &PairFeatures) -> [f64; 19] {
    [
        f.gap_s,
        f.closing_5s.unwrap_or(0.0),
        f.closing_15s.unwrap_or(0.0),
        f.closing_30s.unwrap_or(0.0),
        f.closing_60s.unwrap_or(0.0),
        f.gap_min_30s.unwrap_or(f.gap_s),
        f.gap_std_30s.unwrap_or(0.0),
        f.ahead_gap_s.unwrap_or(10.0).min(10.0),
        f.lap_pace_delta_s.unwrap_or(0.0),
        f.tyre_age_delta.unwrap_or(0.0),
        f.chaser_compound as f64,
        f.compound_delta as f64,
        f.lap as f64,
        f.chaser_pos as f64,
        if f.closing_30s.is_some() { 1.0 } else { 0.0 },
        if f.closing_60s.is_some() { 1.0 } else { 0.0 },
        if f.ahead_gap_s.is_some() { 1.0 } else { 0.0 },
        if f.lap_pace_delta_s.is_some() { 1.0 } else { 0.0 },
        if f.tyre_age_delta.is_some() { 1.0 } else { 0.0 },
    ]
}

#[derive(Debug, Clone, Deserialize)]
struct TreeNode {
    feature: i32, // -1 for leaf
    threshold: f64,
    left: usize,
    right: usize,
    value: f64,
}

#[derive(Debug, Clone, Deserialize)]
pub struct BattleModel {
    pub version: String,
    pub horizon_s: u16,
    pub threshold: f64,
    pub init_score: f64,
    pub learning_rate: f64,
    pub platt_a: f64,
    pub platt_b: f64,
    trees: Vec<Vec<TreeNode>>,
}

impl BattleModel {
    pub fn load(path: &Path) -> Result<Self, String> {
        let text = fs::read_to_string(path).map_err(|e| format!("read {}: {e}", path.display()))?;
        serde_json::from_str(&text).map_err(|e| format!("parse {}: {e}", path.display()))
    }

    pub fn predict_proba(&self, f: &PairFeatures) -> f64 {
        let x = features_to_array(f);
        let mut raw = self.init_score;
        for tree in &self.trees {
            let mut idx = 0usize;
            loop {
                let node = &tree[idx];
                if node.feature < 0 {
                    raw += self.learning_rate * node.value;
                    break;
                }
                idx = if x[node.feature as usize] <= node.threshold {
                    node.left
                } else {
                    node.right
                };
            }
        }
        // Platt calibration on raw log-odds: sigmoid(a * raw + b)
        let z = (self.platt_a * raw + self.platt_b).clamp(-30.0, 30.0);
        1.0 / (1.0 + (-z).exp())
    }
}
