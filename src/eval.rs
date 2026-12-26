use crate::engine::Prediction;
use crate::openf1::{Event, EventKind};
use std::collections::{BTreeMap, HashMap};

const BATTLE_GAP_THRESHOLD_S: f64 = 0.5;
const BATTLE_MIN_CONSECUTIVE: u8 = 2;
const BATTLE_COOLDOWN_MS: i64 = 90_000;
const PIT_SUPPRESS_MS: i64 = 45_000;

#[derive(Debug, Clone)]
pub struct BattleEvent {
    pub ts_ms: i64,
    pub pair: (u16, u16), // unordered (min, max)
}

fn unordered_pair(a: u16, b: u16) -> (u16, u16) {
    if a < b { (a, b) } else { (b, a) }
}

#[derive(Default)]
struct LabelDriver {
    position: Option<u8>,
    prev_position: Option<u8>,
    pos_updated_ms: i64,
    lap: u16,
    is_lapped: bool,
    last_pit_ms: Option<i64>,
    last_ahead: Option<u16>,
    consec_under_half: u8,
}

/// Extract ground-truth battle episodes per Section 6.1 & 6.2.
/// Excludes Lap 1, Safety Car, Red Flag, Pit window (±45s around pit event), and lapped cars.
pub fn extract_battles(events: &[Event]) -> Vec<BattleEvent> {
    // Pre-collect pit timestamps per driver (offline ground-truth only, never used causally).
    // Include both Pit events and LapStart(is_pit_out_lap=true) to cover 2023 races without /pit.
    let mut pit_times: HashMap<u16, Vec<i64>> = HashMap::new();
    for ev in events {
        match &ev.kind {
            EventKind::Pit { driver, .. } => {
                pit_times.entry(*driver).or_default().push(ev.ts_ms);
            }
            EventKind::LapStart {
                driver,
                is_pit_out_lap: true,
                ..
            } => {
                pit_times.entry(*driver).or_default().push(ev.ts_ms);
            }
            _ => {}
        }
    }
    let near_pit = |driver: u16, ts_ms: i64| -> bool {
        pit_times.get(&driver).is_some_and(|ts| {
            ts.iter()
                .any(|&p| (ts_ms - p).abs() <= PIT_SUPPRESS_MS)
        })
    };

    let mut drivers: BTreeMap<u16, LabelDriver> = BTreeMap::new();
    let mut safety_car = false;
    let mut red_flag = false;
    let mut max_lap = 0u16;
    let mut last_battle_ms: HashMap<(u16, u16), i64> = HashMap::new();
    let mut battles = Vec::new();

    let mut record_battle = |ts_ms: i64, a: u16, b: u16| {
        let pair = unordered_pair(a, b);
        if let Some(&prev) = last_battle_ms.get(&pair) {
            if ts_ms - prev < BATTLE_COOLDOWN_MS {
                return;
            }
        }
        last_battle_ms.insert(pair, ts_ms);
        battles.push(BattleEvent { ts_ms, pair });
    };

    for ev in events {
        match &ev.kind {
            EventKind::RaceControl {
                lap,
                category,
                flag,
                message,
            } => {
                if let Some(l) = lap {
                    max_lap = max_lap.max(*l);
                }
                let msg = message.to_ascii_uppercase();
                let cat = category.to_ascii_uppercase();
                let flg = flag.to_ascii_uppercase();
                if flg == "RED" {
                    red_flag = true;
                } else if flg == "GREEN" || flg == "CLEAR" {
                    red_flag = false;
                    safety_car = false;
                }
                if cat == "SAFETYCAR" {
                    if msg.contains("DEPLOYED") {
                        safety_car = true;
                    } else if msg.contains("ENDING")
                        || msg.contains("IN THIS LAP")
                        || msg.contains("WITHDRAWN")
                    {
                        safety_car = false;
                    }
                }
            }
            EventKind::LapStart { driver, lap, .. } => {
                drivers.entry(*driver).or_default().lap = *lap;
                max_lap = max_lap.max(*lap);
            }
            EventKind::Pit { driver, lap, .. } => {
                let d = drivers.entry(*driver).or_default();
                d.last_pit_ms = Some(ev.ts_ms);
                d.consec_under_half = 0;
                if let Some(l) = lap {
                    d.lap = d.lap.max(*l);
                    max_lap = max_lap.max(*l);
                }
            }
            EventKind::Position { driver, position } => {
                let prev_pos = drivers.get(driver).and_then(|d| d.position);
                if let Some(old_p) = prev_pos {
                    if *position < old_p && max_lap >= 2 && !safety_car && !red_flag {
                        let d_ok = drivers
                            .get(driver)
                            .is_some_and(|d| !d.is_lapped && !near_pit(*driver, ev.ts_ms));
                        if d_ok {
                            let passed_list: Vec<u16> = drivers
                                .iter()
                                .filter(|(num, st)| {
                                    if **num == *driver || st.is_lapped || near_pit(**num, ev.ts_ms) {
                                        return false;
                                    }
                                    let still_in_range = st
                                        .position
                                        .is_some_and(|p| p >= *position && p < old_p);
                                    let just_dropped = st
                                        .prev_position
                                        .is_some_and(|pp| pp >= *position && pp < old_p)
                                        && st.position.is_some_and(|p| p > *position)
                                        && ev.ts_ms - st.pos_updated_ms <= 5_000;
                                    still_in_range || just_dropped
                                })
                                .map(|(&num, _)| num)
                                .collect();
                            for other in passed_list {
                                record_battle(ev.ts_ms, *driver, other);
                            }
                        }
                    }
                }
                let d = drivers.entry(*driver).or_default();
                if d.position != Some(*position) {
                    d.prev_position = d.position;
                    d.pos_updated_ms = ev.ts_ms;
                    d.position = Some(*position);
                }
            }
            EventKind::Interval {
                driver,
                interval_s,
                is_lapped,
                ..
            } => {
                let pos = drivers.get(driver).and_then(|d| d.position);
                let ahead = pos
                    .filter(|&p| p > 1)
                    .and_then(|p| {
                        drivers
                            .iter()
                            .find(|(_, st)| st.position == Some(p - 1))
                            .map(|(&num, _)| num)
                    });

                let ahead_ok = ahead
                    .and_then(|a| drivers.get(&a).map(|st| (a, st)))
                    .is_some_and(|(a, st)| !st.is_lapped && !near_pit(a, ev.ts_ms));

                let d = drivers.entry(*driver).or_default();
                d.is_lapped = *is_lapped;
                if d.last_ahead != ahead {
                    d.consec_under_half = 0;
                    d.last_ahead = ahead;
                }

                let valid = max_lap >= 2
                    && !safety_car
                    && !red_flag
                    && !d.is_lapped
                    && !near_pit(*driver, ev.ts_ms)
                    && ahead_ok;

                if valid {
                    if let (Some(gap), Some(a)) = (*interval_s, ahead) {
                        if gap > 0.0 && gap < BATTLE_GAP_THRESHOLD_S {
                            d.consec_under_half = d.consec_under_half.saturating_add(1);
                            if d.consec_under_half >= BATTLE_MIN_CONSECUTIVE {
                                record_battle(ev.ts_ms, *driver, a);
                            }
                        } else {
                            d.consec_under_half = 0;
                        }
                    }
                } else {
                    d.consec_under_half = 0;
                }
            }
        }
    }

    battles
}

/// Extract ground-truth pure on-track OVERTAKE episodes (position swaps only, no `<0.5s` defended battles).
pub fn extract_overtakes(events: &[Event]) -> Vec<BattleEvent> {
    let mut pit_times: HashMap<u16, Vec<i64>> = HashMap::new();
    for ev in events {
        match &ev.kind {
            EventKind::Pit { driver, .. } => {
                pit_times.entry(*driver).or_default().push(ev.ts_ms);
            }
            EventKind::LapStart {
                driver,
                is_pit_out_lap: true,
                ..
            } => {
                pit_times.entry(*driver).or_default().push(ev.ts_ms);
            }
            _ => {}
        }
    }
    let near_pit = |driver: u16, ts_ms: i64| -> bool {
        pit_times.get(&driver).is_some_and(|ts| {
            ts.iter()
                .any(|&p| (ts_ms - p).abs() <= PIT_SUPPRESS_MS)
        })
    };

    let mut drivers: BTreeMap<u16, LabelDriver> = BTreeMap::new();
    let mut safety_car = false;
    let mut red_flag = false;
    let mut max_lap = 0u16;
    let mut last_ov_ms: HashMap<(u16, u16), i64> = HashMap::new();
    let mut overtakes = Vec::new();

    for ev in events {
        match &ev.kind {
            EventKind::RaceControl { lap, category, flag, message } => {
                if let Some(l) = lap { max_lap = max_lap.max(*l); }
                let msg = message.to_ascii_uppercase();
                let cat = category.to_ascii_uppercase();
                let flg = flag.to_ascii_uppercase();
                if flg == "RED" { red_flag = true; }
                else if flg == "GREEN" || flg == "CLEAR" { red_flag = false; safety_car = false; }
                if cat == "SAFETYCAR" {
                    if msg.contains("DEPLOYED") { safety_car = true; }
                    else if msg.contains("ENDING") || msg.contains("IN THIS LAP") || msg.contains("WITHDRAWN") { safety_car = false; }
                }
            }
            EventKind::LapStart { driver, lap, .. } => {
                drivers.entry(*driver).or_default().lap = *lap;
                max_lap = max_lap.max(*lap);
            }
            EventKind::Pit { driver, lap, .. } => {
                let d = drivers.entry(*driver).or_default();
                d.last_pit_ms = Some(ev.ts_ms);
                if let Some(l) = lap { d.lap = d.lap.max(*l); max_lap = max_lap.max(*l); }
            }
            EventKind::Interval { driver, is_lapped, .. } => {
                drivers.entry(*driver).or_default().is_lapped = *is_lapped;
            }
            EventKind::Position { driver, position } => {
                let prev_pos = drivers.get(driver).and_then(|d| d.position);
                if let Some(old_p) = prev_pos {
                    if *position < old_p && max_lap >= 2 && !safety_car && !red_flag {
                        let d_ok = drivers.get(driver).is_some_and(|d| !d.is_lapped && !near_pit(*driver, ev.ts_ms));
                        if d_ok {
                            let passed_list: Vec<u16> = drivers
                                .iter()
                                .filter(|(num, st)| {
                                    if **num == *driver || st.is_lapped || near_pit(**num, ev.ts_ms) {
                                        return false;
                                    }
                                    let still_in_range = st.position.is_some_and(|p| p >= *position && p < old_p);
                                    let just_dropped = st.prev_position.is_some_and(|pp| pp >= *position && pp < old_p)
                                        && st.position.is_some_and(|p| p > *position)
                                        && ev.ts_ms - st.pos_updated_ms <= 5_000;
                                    still_in_range || just_dropped
                                })
                                .map(|(&num, _)| num)
                                .collect();
                            for other in passed_list {
                                // Directed pair (passer, passed) so y_pass_90 measures chaser passing ahead.
                                let pair = (*driver, other);
                                if last_ov_ms.get(&pair).is_none_or(|&prev| ev.ts_ms - prev >= BATTLE_COOLDOWN_MS) {
                                    last_ov_ms.insert(pair, ev.ts_ms);
                                    overtakes.push(BattleEvent { ts_ms: ev.ts_ms, pair });
                                }
                            }
                        }
                    }
                }
                let d = drivers.entry(*driver).or_default();
                if d.position != Some(*position) {
                    d.prev_position = d.position;
                    d.pos_updated_ms = ev.ts_ms;
                    d.position = Some(*position);
                }
            }
        }
    }
    overtakes
}

/// Gap-only comparison baseline (Section 8.5): fires when gap in [0.5, 1.2]s
/// without checking closing rate, using the same 90s cooldown and exclusions.
pub fn replay_gap_only(events: &[Event]) -> Vec<Prediction> {
    let mut engine = crate::engine::StreamEngine::new();
    let mut last_alert: HashMap<(u16, u16), i64> = HashMap::new();
    let mut preds = Vec::new();
    for ev in events {
        let (feat, _) = engine.step(ev);
        if let Some(f) = feat {
            if f.lap < 2 || f.safety_car || f.red_flag {
                continue;
            }
            if f.gap_s < 0.5 || f.gap_s > 1.2 {
                continue;
            }
            let pair = (f.chaser, f.ahead);
            if last_alert
                .get(&pair)
                .is_some_and(|&t| f.ts_ms - t < BATTLE_COOLDOWN_MS)
            {
                continue;
            }
            last_alert.insert(pair, f.ts_ms);
            preds.push(Prediction {
                id: 0,
                ts_ms: f.ts_ms,
                horizon_s: 60,
                model_version: "gap-only-v0.1".to_string(),
                chaser: f.chaser,
                ahead: f.ahead,
                chaser_pos: f.chaser_pos,
                gap_s: f.gap_s,
                closing_15s: f.closing_15s.unwrap_or(0.0),
                probability: 0.65,
                pass_probability: None,
                reason: format!("gap {:.2}s (gap-only)", f.gap_s),
                features: crate::engine::AlertFeatures {
                    gap_s: f.gap_s,
                    closing_5s: f.closing_5s,
                    closing_15s: f.closing_15s,
                    closing_30s: f.closing_30s,
                    closing_60s: f.closing_60s,
                    lap_pace_delta_s: f.lap_pace_delta_s,
                    tyre_age_delta: f.tyre_age_delta,
                    ahead_gap_s: f.ahead_gap_s,
                    chaser_compound: "?",
                    ahead_compound: "?",
                    threshold: 0.65,
                },
            });
        }
    }
    preds
}

#[derive(Debug, Default)]
pub struct HorizonScore {
    pub tp: usize,
    pub fp: usize,
    pub total_battles: usize,
    pub recalled_battles: usize,
    pub lead_times_s: Vec<f64>,
    pub brier_sum: f64,
    pub race_precisions: Vec<f64>,
    pub calib_60_80_n: usize,
    pub calib_60_80_hits: usize,
}

impl HorizonScore {
    pub fn add_race(&mut self, battles: &[BattleEvent], preds: &[Prediction], horizon_s: u16) {
        let horizon_ms = horizon_s as i64 * 1000;
        let mut race_tp = 0usize;
        let mut race_fp = 0usize;

        for p in preds {
            let pair = unordered_pair(p.chaser, p.ahead);
            let hit = battles.iter().find(|b| {
                b.pair == pair && b.ts_ms > p.ts_ms && b.ts_ms <= p.ts_ms + horizon_ms
            });
            let y = if let Some(b) = hit {
                race_tp += 1;
                self.lead_times_s
                    .push((b.ts_ms - p.ts_ms) as f64 / 1000.0);
                1.0
            } else {
                race_fp += 1;
                0.0
            };
            self.brier_sum += (p.probability - y).powi(2);
            if (0.60..=0.80).contains(&p.probability) {
                self.calib_60_80_n += 1;
                if y > 0.5 {
                    self.calib_60_80_hits += 1;
                }
            }
        }

        self.tp += race_tp;
        self.fp += race_fp;
        if race_tp + race_fp > 0 {
            self.race_precisions
                .push(race_tp as f64 / (race_tp + race_fp) as f64);
        }

        self.total_battles += battles.len();
        for b in battles {
            let caught = preds.iter().any(|p| {
                unordered_pair(p.chaser, p.ahead) == b.pair
                    && p.ts_ms < b.ts_ms
                    && b.ts_ms - p.ts_ms <= horizon_ms
            });
            if caught {
                self.recalled_battles += 1;
            }
        }
    }

    pub fn precision(&self) -> f64 {
        if self.tp + self.fp == 0 {
            0.0
        } else {
            self.tp as f64 / (self.tp + self.fp) as f64
        }
    }

    pub fn recall(&self) -> f64 {
        if self.total_battles == 0 {
            0.0
        } else {
            self.recalled_battles as f64 / self.total_battles as f64
        }
    }

    pub fn median_lead_s(&self) -> f64 {
        if self.lead_times_s.is_empty() {
            return 0.0;
        }
        let mut v = self.lead_times_s.clone();
        v.sort_by(|a, b| a.total_cmp(b));
        v[v.len() / 2]
    }

    pub fn brier(&self) -> f64 {
        let n = self.tp + self.fp;
        if n == 0 {
            0.0
        } else {
            self.brier_sum / n as f64
        }
    }

    pub fn min_race_precision(&self) -> f64 {
        self.race_precisions
            .iter()
            .copied()
            .fold(f64::INFINITY, f64::min)
    }

    pub fn avg_fp_per_race(&self, num_races: usize) -> f64 {
        if num_races == 0 {
            0.0
        } else {
            self.fp as f64 / num_races as f64
        }
    }
}
