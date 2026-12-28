use crate::model::BattleModel;
use crate::openf1::{Event, EventKind};
use serde::Serialize;
use std::collections::{BTreeMap, HashMap, VecDeque};

const WINDOW_HISTORY_MS: i64 = 65_000;
const COOLDOWN_MS: i64 = 90_000;
const PIT_SUPPRESS_MS: i64 = 45_000;
const BASELINE_MIN_GAP_S: f64 = 0.5;
const BASELINE_MAX_GAP_S: f64 = 1.2;
const BASELINE_MIN_CLOSING_RATE_SPS: f64 = 0.02;

#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct StintSummary {
    pub compound: &'static str, // "S", "M", "H", "W", "?"
    pub start_lap: u16,
    pub laps: u16,
    pub duration_s: u32,
}

#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct DriverStanding {
    pub driver: u16,
    pub pos: u8,
    pub interval_s: Option<f64>,
    pub gap_to_leader_s: Option<f64>,
    pub compound: &'static str,
    pub tyre_age: Option<u16>,
    pub last_lap_s: Option<f64>,
    pub stints: Vec<StintSummary>,
}

#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct AlertOutcome {
    pub alert_id: u64,
    pub status: &'static str, // "OVERTAKE" | "DEFENDED" | "FAILED"
    pub resolved_ts_ms: i64,
    pub resolved_lap: u16,
    pub elapsed_s: f64,
}

#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct OvertakeEvent {
    pub id: u64,
    pub ts_ms: i64,
    pub lap: u16,
    pub new_pos: u8,
    pub passer: u16,
    pub passed: u16,
    pub was_predicted: bool,
}

#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct AlertFeatures {
    pub gap_s: f64,
    pub closing_5s: Option<f64>,
    pub closing_15s: Option<f64>,
    pub closing_30s: Option<f64>,
    pub closing_60s: Option<f64>,
    pub lap_pace_delta_s: Option<f64>,
    pub tyre_age_delta: Option<f64>,
    pub ahead_gap_s: Option<f64>,
    pub chaser_compound: &'static str,
    pub ahead_compound: &'static str,
    pub threshold: f64,
}

fn compound_code(rank: i8) -> &'static str {
    match rank {
        3 => "S",
        2 => "M",
        1 => "H",
        _ => "?",
    }
}

#[derive(Debug, Clone)]
struct PendingAlert {
    id: u64,
    ts_ms: i64,
    chaser: u16,
    ahead: u16,
    saw_close_battle: bool,
}

#[derive(Debug, Clone, Default)]
struct DriverState {
    position: Option<u8>,
    prev_position: Option<u8>,
    pos_updated_ms: i64,
    lap: u16,
    interval_s: Option<f64>,
    gap_to_leader_s: Option<f64>,
    is_lapped: bool,
    last_pit_ms: Option<i64>,
    last_ahead: Option<u16>,
    last_lap_start_ms: Option<i64>,
    last_lap_s: Option<f64>,
    stint_lap_start: Option<u16>,
    stint_start_ts_ms: Option<i64>,
    stint_age_at_start: u16,
    compound_rank: i8,
    stint_history: Vec<StintSummary>,
    // (ts_ms, interval_s) bounded to last WINDOW_HISTORY_MS
    interval_hist: VecDeque<(i64, f64)>,
}

impl DriverState {
    fn tyre_age(&self) -> Option<u16> {
        let start = self.stint_lap_start?;
        Some(self.stint_age_at_start + self.lap.saturating_sub(start))
    }
    fn push_interval(&mut self, ts_ms: i64, gap_s: f64) {
        self.interval_s = Some(gap_s);
        self.interval_hist.push_back((ts_ms, gap_s));
        while let Some(&(old_ts, _)) = self.interval_hist.front() {
            if ts_ms - old_ts > WINDOW_HISTORY_MS {
                self.interval_hist.pop_front();
            } else {
                break;
            }
        }
    }

    // Positive rate = chasing car is closing (seconds gained per second).
    fn closing_rate(&self, now_ms: i64, window_ms: i64) -> Option<f64> {
        let &(latest_ts, latest_gap) = self.interval_hist.back()?;
        let target_ts = now_ms - window_ms;
        // Find oldest sample within [target_ts - 5s, now_ms - window_ms/2]
        let &(past_ts, past_gap) = self
            .interval_hist
            .iter()
            .find(|&&(t, _)| t >= target_ts - 5_000 && latest_ts - t >= window_ms / 2)?;
        let dt_s = (latest_ts - past_ts) as f64 / 1000.0;
        if dt_s <= 0.0 {
            return None;
        }
        Some((past_gap - latest_gap) / dt_s)
    }

    fn gap_stats(&self, now_ms: i64, window_ms: i64) -> (Option<f64>, Option<f64>) {
        let mut min_v = f64::INFINITY;
        let mut sum = 0.0;
        let mut sum_sq = 0.0;
        let mut n = 0usize;
        for &(t, g) in &self.interval_hist {
            if now_ms - t <= window_ms {
                if g < min_v {
                    min_v = g;
                }
                sum += g;
                sum_sq += g * g;
                n += 1;
            }
        }
        if n == 0 {
            return (None, None);
        }
        let mean = sum / n as f64;
        let var = (sum_sq / n as f64 - mean * mean).max(0.0);
        (Some(min_v), Some(var.sqrt()))
    }

    fn in_pit_window(&self, now_ms: i64) -> bool {
        self.last_pit_ms
            .is_some_and(|p| now_ms >= p && now_ms - p <= PIT_SUPPRESS_MS)
    }
}

#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct PairFeatures {
    pub ts_ms: i64,
    pub lap: u16,
    pub chaser: u16,
    pub ahead: u16,
    pub chaser_pos: u8,
    pub gap_s: f64,
    pub closing_5s: Option<f64>,
    pub closing_15s: Option<f64>,
    pub closing_30s: Option<f64>,
    pub closing_60s: Option<f64>,
    pub gap_min_30s: Option<f64>,
    pub gap_std_30s: Option<f64>,
    pub ahead_gap_s: Option<f64>,
    pub lap_pace_delta_s: Option<f64>,
    pub tyre_age_delta: Option<f64>,
    pub chaser_compound: i8,
    pub compound_delta: i8,
    pub safety_car: bool,
    pub red_flag: bool,
}

#[derive(Debug, Clone, PartialEq, Serialize)]
pub struct Prediction {
    pub id: u64,
    pub ts_ms: i64,
    pub horizon_s: u16,
    pub model_version: String,
    pub chaser: u16,
    pub ahead: u16,
    pub chaser_pos: u8,
    pub gap_s: f64,
    pub closing_15s: f64,
    pub probability: f64,
    pub pass_probability: Option<f64>,
    pub reason: String,
    pub features: AlertFeatures,
}

#[derive(Default)]
pub struct StreamEngine {
    // BTreeMap keeps iteration order deterministic.
    drivers: BTreeMap<u16, DriverState>,
    safety_car: bool,
    red_flag: bool,
    race_started: bool,
    max_lap: u16,
    last_alert_ms: HashMap<(u16, u16), i64>,
    last_overtake_ms: HashMap<(u16, u16), i64>,
    next_alert_id: u64,
    next_overtake_id: u64,
    pending_alerts: Vec<PendingAlert>,
    recent_overtakes: Vec<OvertakeEvent>,
    model: Option<BattleModel>,
    pass_model: Option<BattleModel>,
}

impl StreamEngine {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn with_model(model: BattleModel) -> Self {
        Self {
            model: Some(model),
            ..Self::default()
        }
    }

    pub fn with_models(model: Option<BattleModel>, pass_model: Option<BattleModel>) -> Self {
        Self {
            model,
            pass_model,
            ..Self::default()
        }
    }

    pub fn track_status(&self) -> (u16, &'static str) {
        let flag = if self.red_flag {
            "RED"
        } else if self.safety_car {
            "SC"
        } else {
            "GREEN"
        };
        (self.max_lap, flag)
    }

    /// Estimate each car's fractional lap progress [0.0, 1.0) along the track outline
    /// from the leader's lap clock minus each car's gap_to_leader.
    /// shortcut: interpolated from gap_to_leader rather than 3.7Hz raw /location (~50MB/race);
    /// upgrade to raw /location stream if sub-second corner accuracy is needed.
    pub fn car_track_positions(&self, now_ms: i64) -> Vec<(u16, u8, f64)> {
        let leader = self.drivers.values().find(|d| d.position == Some(1));
        let lap_s = leader
            .and_then(|l| l.last_lap_s)
            .unwrap_or(92.0)
            .clamp(60.0, 140.0);
        let p1_frac = leader
            .and_then(|l| l.last_lap_start_ms)
            .map(|start| (((now_ms - start) as f64 / 1000.0) / lap_s).rem_euclid(1.0))
            .unwrap_or_else(|| ((now_ms as f64 / 1000.0) / lap_s).rem_euclid(1.0));

        let mut out = Vec::with_capacity(self.drivers.len());
        for (&drv, st) in &self.drivers {
            let Some(pos) = st.position else { continue };
            let gap = if pos == 1 {
                0.0
            } else {
                st.gap_to_leader_s.unwrap_or((pos as f64 - 1.0) * 1.5)
            };
            let frac = (p1_frac - gap / lap_s).rem_euclid(1.0);
            out.push((drv, pos, frac));
        }
        out.sort_by_key(|x| x.1);
        out
    }

    pub fn driver_standings(&self, now_ms: i64) -> Vec<DriverStanding> {
        let mut rows = Vec::with_capacity(self.drivers.len());
        for (&drv, st) in &self.drivers {
            let Some(pos) = st.position else { continue };
            let mut stints = st.stint_history.clone();
            if let Some(start_lap) = st.stint_lap_start {
                let dur_s = st
                    .stint_start_ts_ms
                    .map(|t0| ((now_ms - t0).max(0) / 1000) as u32)
                    .unwrap_or(0);
                stints.push(StintSummary {
                    compound: compound_code(st.compound_rank),
                    start_lap,
                    laps: st.lap.saturating_sub(start_lap) + 1,
                    duration_s: dur_s,
                });
            }
            rows.push(DriverStanding {
                driver: drv,
                pos,
                interval_s: st.interval_s,
                gap_to_leader_s: st.gap_to_leader_s,
                compound: compound_code(st.compound_rank),
                tyre_age: st.tyre_age(),
                last_lap_s: st.last_lap_s,
                stints,
            });
        }
        rows.sort_by_key(|r| r.pos);
        rows
    }

    pub fn drain_overtakes(&mut self) -> Vec<OvertakeEvent> {
        std::mem::take(&mut self.recent_overtakes)
    }

    /// Resolve any pending battle alerts causally as new events arrive.
    pub fn resolve_outcomes(&mut self, now_ms: i64) -> Vec<AlertOutcome> {
        let mut resolved = Vec::new();
        let mut remaining = Vec::with_capacity(self.pending_alerts.len());

        for mut pa in self.pending_alerts.drain(..) {
            let elapsed_ms = now_ms - pa.ts_ms;
            let chaser_st = self.drivers.get(&pa.chaser);
            let ahead_st = self.drivers.get(&pa.ahead);

            // Invalidate pending alerts if either driver pitted at or after the alert timestamp.
            // This prevents a pit-induced position swap from being awarded as an on-track overtake
            // once the 45-second pit suppression window expires inside the 90-second alert horizon.
            let pitted_since_alert = chaser_st
                .and_then(|c| c.last_pit_ms)
                .is_some_and(|p| p >= pa.ts_ms && p <= now_ms)
                || ahead_st
                    .and_then(|a| a.last_pit_ms)
                    .is_some_and(|p| p >= pa.ts_ms && p <= now_ms);
            if pitted_since_alert {
                resolved.push(AlertOutcome {
                    alert_id: pa.id,
                    status: "CANCELLED",
                    resolved_ts_ms: now_ms,
                    resolved_lap: self.max_lap,
                    elapsed_s: (elapsed_ms.max(0) as f64) / 1000.0,
                });
                continue;
            }

            // Enforce the 90-second horizon before awarding an overtake so late events
            // arriving after the deadline cannot retroactively score a pass.
            if elapsed_ms > 90_000 {
                resolved.push(AlertOutcome {
                    alert_id: pa.id,
                    status: if pa.saw_close_battle {
                        "DEFENDED"
                    } else {
                        "FAILED"
                    },
                    resolved_ts_ms: now_ms,
                    resolved_lap: self.max_lap,
                    elapsed_s: (elapsed_ms.max(0) as f64) / 1000.0,
                });
                continue;
            }

            if let (Some(c), Some(a)) = (chaser_st, ahead_st) {
                if !c.in_pit_window(now_ms) && !a.in_pit_window(now_ms) {
                    if let (Some(cp), Some(ap)) = (c.position, a.position) {
                        if cp < ap {
                            resolved.push(AlertOutcome {
                                alert_id: pa.id,
                                status: "OVERTAKE",
                                resolved_ts_ms: now_ms,
                                resolved_lap: self.max_lap,
                                elapsed_s: (elapsed_ms.max(0) as f64) / 1000.0,
                            });
                            continue;
                        }
                    }
                    if c.interval_s.is_some_and(|g| g > 0.0 && g < 0.5) && c.last_ahead == Some(pa.ahead) {
                        pa.saw_close_battle = true;
                    }
                }
            }

            if elapsed_ms >= 90_000 {
                resolved.push(AlertOutcome {
                    alert_id: pa.id,
                    status: if pa.saw_close_battle {
                        "DEFENDED"
                    } else {
                        "FAILED"
                    },
                    resolved_ts_ms: now_ms,
                    resolved_lap: self.max_lap,
                    elapsed_s: (elapsed_ms.max(0) as f64) / 1000.0,
                });
            } else {
                remaining.push(pa);
            }
        }
        self.pending_alerts = remaining;
        resolved
    }

    /// Process a single event causally. Exact same entry point for replay and live.
    pub fn step(&mut self, event: &Event) -> (Option<PairFeatures>, Option<Prediction>) {
        match &event.kind {
            EventKind::RaceControl {
                lap,
                category,
                flag,
                message,
            } => {
                if let Some(l) = lap {
                    self.max_lap = self.max_lap.max(*l);
                }
                let msg = message.to_ascii_uppercase();
                let cat = category.to_ascii_uppercase();
                let flg = flag.to_ascii_uppercase();

                if flg == "RED" {
                    self.red_flag = true;
                } else if flg == "GREEN" || flg == "CLEAR" {
                    self.red_flag = false;
                    self.safety_car = false;
                }
                if cat == "SAFETYCAR" {
                    if msg.contains("DEPLOYED") {
                        self.safety_car = true;
                    } else if msg.contains("ENDING")
                        || msg.contains("IN THIS LAP")
                        || msg.contains("WITHDRAWN")
                    {
                        self.safety_car = false;
                    }
                }
                (None, None)
            }
            EventKind::Position { driver, position } => {
                let prev_pos = self.drivers.get(driver).and_then(|d| d.position);
                if let Some(old_p) = prev_pos {
                    if *position < old_p
                        && self.race_started
                        && self.max_lap >= 1
                        && !self.safety_car
                        && !self.red_flag
                    {
                        let d_ok = self
                            .drivers
                            .get(driver)
                            .is_some_and(|d| !d.is_lapped && !d.in_pit_window(event.ts_ms));
                        if d_ok {
                            // Match cars currently at [new_p..old_p) OR cars that just dropped out
                            // of [new_p..old_p) within the same 5s position-update batch (handles
                            // OpenF1 emitting the overtaken car's new position before the passer's).
                            let passed_list: Vec<u16> = self
                                .drivers
                                .iter()
                                .filter(|(num, st)| {
                                    if **num == *driver || st.is_lapped || st.in_pit_window(event.ts_ms) {
                                        return false;
                                    }
                                    let still_in_range = st
                                        .position
                                        .is_some_and(|p| p >= *position && p < old_p);
                                    let just_dropped = st
                                        .prev_position
                                        .is_some_and(|pp| pp >= *position && pp < old_p)
                                        && st.position.is_some_and(|p| p > *position)
                                        && event.ts_ms - st.pos_updated_ms <= 5_000;
                                    still_in_range || just_dropped
                                })
                                .map(|(&num, _)| num)
                                .collect();

                            for other in passed_list {
                                let pair = (*driver, other);
                                let is_dup = self
                                    .last_overtake_ms
                                    .get(&pair)
                                    .is_some_and(|&t| event.ts_ms - t < 20_000);
                                if !is_dup {
                                    self.last_overtake_ms.insert(pair, event.ts_ms);
                                    let was_predicted = self
                                        .last_alert_ms
                                        .get(&pair)
                                        .is_some_and(|&t| event.ts_ms >= t && event.ts_ms - t <= 90_000);
                                    self.next_overtake_id += 1;
                                    self.recent_overtakes.push(OvertakeEvent {
                                        id: self.next_overtake_id,
                                        ts_ms: event.ts_ms,
                                        lap: self.max_lap,
                                        new_pos: *position,
                                        passer: *driver,
                                        passed: other,
                                        was_predicted,
                                    });
                                }
                            }
                        }
                    }
                }
                let d = self.drivers.entry(*driver).or_default();
                if d.position != Some(*position) {
                    d.prev_position = d.position;
                    d.pos_updated_ms = event.ts_ms;
                    d.position = Some(*position);
                }
                (None, None)
            }
            EventKind::LapStart {
                driver,
                lap,
                is_pit_out_lap,
                stint,
            } => {
                let d = self.drivers.entry(*driver).or_default();
                if let Some(prev_ms) = d.last_lap_start_ms {
                    let lap_s = (event.ts_ms - prev_ms) as f64 / 1000.0;
                    if !*is_pit_out_lap && (55.0..=150.0).contains(&lap_s) {
                        d.last_lap_s = Some(lap_s);
                    }
                }
                d.last_lap_start_ms = Some(event.ts_ms);
                d.lap = *lap;
                self.race_started = true;
                if let Some(s) = stint {
                    // Close previous stint into history before starting the new one.
                    if let Some(prev_start_lap) = d.stint_lap_start {
                        if *lap > prev_start_lap {
                            let dur_s = d
                                .stint_start_ts_ms
                                .map(|t0| ((event.ts_ms - t0).max(0) / 1000) as u32)
                                .unwrap_or(0);
                            d.stint_history.push(StintSummary {
                                compound: compound_code(d.compound_rank),
                                start_lap: prev_start_lap,
                                laps: lap.saturating_sub(prev_start_lap),
                                duration_s: dur_s,
                            });
                        }
                    }
                    d.stint_lap_start = Some(*lap);
                    d.stint_start_ts_ms = Some(event.ts_ms);
                    d.stint_age_at_start = s.tyre_age_at_start;
                    d.compound_rank = s.compound_rank;
                }
                if *is_pit_out_lap {
                    d.last_pit_ms = Some(event.ts_ms);
                    d.interval_hist.clear();
                }
                self.max_lap = self.max_lap.max(*lap);
                (None, None)
            }
            EventKind::Pit { driver, lap, .. } => {
                let d = self.drivers.entry(*driver).or_default();
                d.last_pit_ms = Some(event.ts_ms);
                if let Some(l) = lap {
                    d.lap = d.lap.max(*l);
                    self.max_lap = self.max_lap.max(*l);
                }
                (None, None)
            }
            EventKind::Interval {
                driver,
                interval_s,
                gap_to_leader_s,
                is_lapped,
            } => {
                // Reset interval history when the car ahead changed (e.g. post-overtake),
                // so stale gaps from the previous pair don't leak into the new pair.
                let current_ahead = self
                    .drivers
                    .get(driver)
                    .and_then(|s| s.position)
                    .filter(|&p| p > 1)
                    .and_then(|p| self.driver_at_position(p - 1));

                let d = self.drivers.entry(*driver).or_default();
                d.is_lapped = *is_lapped;
                if let Some(gtl) = *gap_to_leader_s {
                    if gtl >= 0.0 {
                        d.gap_to_leader_s = Some(gtl);
                    }
                }
                if d.last_ahead != current_ahead {
                    d.interval_hist.clear();
                    d.interval_s = None;
                    d.last_ahead = current_ahead;
                }
                if let Some(gap) = *interval_s {
                    if gap > 0.0 {
                        d.push_interval(event.ts_ms, gap);
                    } else {
                        d.interval_s = None;
                    }
                } else {
                    // Require a fresh valid gap measurement rather than reusing a stale gap.
                    d.interval_s = None;
                }
                let features = self.compute_pair_features(event.ts_ms, *driver);
                let prediction = features.as_ref().and_then(|f| self.eval_prediction(f));
                (features, prediction)
            }
        }
    }

    fn driver_at_position(&self, pos: u8) -> Option<u16> {
        self.drivers
            .iter()
            .find(|(_, st)| st.position == Some(pos))
            .map(|(&num, _)| num)
    }

    fn compute_pair_features(&self, ts_ms: i64, chaser: u16) -> Option<PairFeatures> {
        let st = self.drivers.get(&chaser)?;
        let pos = st.position?;
        if pos <= 1 || st.is_lapped {
            return None;
        }
        let gap_s = st.interval_s?;
        let ahead = self.driver_at_position(pos - 1)?;
        let ahead_st = self.drivers.get(&ahead)?;
        if ahead_st.is_lapped || st.in_pit_window(ts_ms) || ahead_st.in_pit_window(ts_ms) {
            return None;
        }

        let (gap_min_30s, gap_std_30s) = st.gap_stats(ts_ms, 30_000);
        let ahead_gap_s = if ahead_st.position == Some(1) {
            None
        } else {
            ahead_st.interval_s
        };
        let lap_pace_delta_s = match (ahead_st.last_lap_s, st.last_lap_s) {
            (Some(a), Some(c)) => Some((a - c).clamp(-5.0, 5.0)),
            _ => None,
        };
        let tyre_age_delta = match (ahead_st.tyre_age(), st.tyre_age()) {
            (Some(a), Some(c)) => Some(a as f64 - c as f64),
            _ => None,
        };
        let compound_delta = if st.compound_rank > 0 && ahead_st.compound_rank > 0 {
            st.compound_rank - ahead_st.compound_rank
        } else {
            0
        };

        Some(PairFeatures {
            ts_ms,
            lap: st.lap.max(self.max_lap),
            chaser,
            ahead,
            chaser_pos: pos,
            gap_s,
            closing_5s: st.closing_rate(ts_ms, 5_000),
            closing_15s: st.closing_rate(ts_ms, 15_000),
            closing_30s: st.closing_rate(ts_ms, 30_000),
            closing_60s: st.closing_rate(ts_ms, 60_000),
            gap_min_30s,
            gap_std_30s,
            ahead_gap_s,
            lap_pace_delta_s,
            tyre_age_delta,
            chaser_compound: st.compound_rank,
            compound_delta,
            safety_car: self.safety_car,
            red_flag: self.red_flag,
        })
    }

    fn eval_prediction(&mut self, f: &PairFeatures) -> Option<Prediction> {
        if self.model.is_some() {
            self.eval_ml(f)
        } else {
            self.eval_baseline(f)
        }
    }

    fn eval_ml(&mut self, f: &PairFeatures) -> Option<Prediction> {
        if f.lap < 2 || f.safety_car || f.red_flag || f.gap_s < BASELINE_MIN_GAP_S || f.gap_s > 2.5 {
            return None;
        }
        let m = self.model.as_ref()?;
        let prob = m.predict_proba(f);
        if prob < m.threshold {
            return None;
        }
        let pair = (f.chaser, f.ahead);
        if let Some(&last_ts) = self.last_alert_ms.get(&pair) {
            if f.ts_ms - last_ts < COOLDOWN_MS {
                return None;
            }
        }
        self.last_alert_ms.insert(pair, f.ts_ms);

        let c15 = f.closing_15s.unwrap_or(0.0);
        let pace = f.lap_pace_delta_s.unwrap_or(0.0);
        let ahead_rank = self
            .drivers
            .get(&f.ahead)
            .map(|d| d.compound_rank)
            .unwrap_or(0);
        self.next_alert_id += 1;
        let id = self.next_alert_id;
        let threshold = m.threshold;
        let horizon_s = m.horizon_s;
        let version = m.version.clone();
        self.pending_alerts.push(PendingAlert {
            id,
            ts_ms: f.ts_ms,
            chaser: f.chaser,
            ahead: f.ahead,
            saw_close_battle: false,
        });

        let pass_probability = self.pass_model.as_ref().map(|pm| pm.predict_proba(f));

        Some(Prediction {
            id,
            ts_ms: f.ts_ms,
            horizon_s,
            model_version: version,
            chaser: f.chaser,
            ahead: f.ahead,
            chaser_pos: f.chaser_pos,
            gap_s: f.gap_s,
            closing_15s: c15,
            probability: prob,
            pass_probability,
            reason: format!(
                "gap {:.2}s, pace {:+.2}s/lap, closing {:.2}s/15s",
                f.gap_s,
                pace,
                c15 * 15.0
            ),
            features: AlertFeatures {
                gap_s: f.gap_s,
                closing_5s: f.closing_5s,
                closing_15s: f.closing_15s,
                closing_30s: f.closing_30s,
                closing_60s: f.closing_60s,
                lap_pace_delta_s: f.lap_pace_delta_s,
                tyre_age_delta: f.tyre_age_delta,
                ahead_gap_s: f.ahead_gap_s,
                chaser_compound: compound_code(f.chaser_compound),
                ahead_compound: compound_code(ahead_rank),
                threshold,
            },
        })
    }

    // Section 6.4 rule baseline + Section 6.1 90s per-pair cooldown.
    // Predicts *upcoming* battles (gap in [0.5s, 1.2s] and closing).
    fn eval_baseline(&mut self, f: &PairFeatures) -> Option<Prediction> {
        if f.lap < 2 || f.safety_car || f.red_flag {
            return None;
        }
        if f.gap_s < BASELINE_MIN_GAP_S || f.gap_s > BASELINE_MAX_GAP_S {
            return None;
        }
        let c15 = f.closing_15s?;
        if c15 < BASELINE_MIN_CLOSING_RATE_SPS {
            return None;
        }

        // Enforce 90s cooldown per (chaser, ahead) pair.
        let pair = (f.chaser, f.ahead);
        if let Some(&last_ts) = self.last_alert_ms.get(&pair) {
            if f.ts_ms - last_ts < COOLDOWN_MS {
                return None;
            }
        }
        self.last_alert_ms.insert(pair, f.ts_ms);

        // Simple monotonic score in [0.55, 0.85] for baseline ranking.
        let gap_score = ((BASELINE_MAX_GAP_S - f.gap_s) / (BASELINE_MAX_GAP_S - BASELINE_MIN_GAP_S))
            .clamp(0.0, 1.0);
        let rate_score = (c15 / 0.15).clamp(0.0, 1.0);
        let probability = (0.55 + 0.15 * gap_score + 0.15 * rate_score).clamp(0.55, 0.85);

        self.next_alert_id += 1;
        let id = self.next_alert_id;
        let ahead_rank = self
            .drivers
            .get(&f.ahead)
            .map(|d| d.compound_rank)
            .unwrap_or(0);
        self.pending_alerts.push(PendingAlert {
            id,
            ts_ms: f.ts_ms,
            chaser: f.chaser,
            ahead: f.ahead,
            saw_close_battle: false,
        });

        Some(Prediction {
            id,
            ts_ms: f.ts_ms,
            horizon_s: 60,
            model_version: "baseline-v0.1".to_string(),
            chaser: f.chaser,
            ahead: f.ahead,
            chaser_pos: f.chaser_pos,
            gap_s: f.gap_s,
            closing_15s: c15,
            probability,
            pass_probability: None,
            reason: format!("gap {:.2}s, closing {:.2}s/15s", f.gap_s, c15 * 15.0),
            features: AlertFeatures {
                gap_s: f.gap_s,
                closing_5s: f.closing_5s,
                closing_15s: f.closing_15s,
                closing_30s: f.closing_30s,
                closing_60s: f.closing_60s,
                lap_pace_delta_s: f.lap_pace_delta_s,
                tyre_age_delta: f.tyre_age_delta,
                ahead_gap_s: f.ahead_gap_s,
                chaser_compound: compound_code(f.chaser_compound),
                ahead_compound: compound_code(ahead_rank),
                threshold: 0.55,
            },
        })
    }
}

pub fn replay_with_model(events: &[Event], model: Option<&BattleModel>) -> (usize, Vec<Prediction>) {
    let mut engine = match model {
        Some(m) => StreamEngine::with_model(m.clone()),
        None => StreamEngine::new(),
    };
    let mut feature_count = 0usize;
    let mut predictions = Vec::new();
    for ev in events {
        let (feat, pred) = engine.step(ev);
        if feat.is_some() {
            feature_count += 1;
        }
        if let Some(p) = pred {
            predictions.push(p);
        }
    }
    (feature_count, predictions)
}

pub fn replay(events: &[Event]) -> (usize, Vec<Prediction>) {
    replay_with_model(events, None)
}

/// Section 8.1 automated future-leakage test: truncating events after `cutoff_ts`
/// must produce identical predictions up to `cutoff_ts`.
pub fn verify_no_future_leakage(events: &[Event], cutoff_ts: i64) -> Result<(), String> {
    let (_, full_preds) = replay(events);
    let full_prefix: Vec<Prediction> = full_preds
        .into_iter()
        .filter(|p| p.ts_ms <= cutoff_ts)
        .collect();

    let truncated: Vec<Event> = events
        .iter()
        .filter(|e| e.ts_ms <= cutoff_ts)
        .cloned()
        .collect();
    let (_, trunc_preds) = replay(&truncated);

    if full_prefix != trunc_preds {
        return Err(format!(
            "future leakage detected at cutoff {cutoff_ts}: full={} vs truncated={}",
            full_prefix.len(),
            trunc_preds.len()
        ));
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    fn synthetic_events() -> Vec<Event> {
        vec![
            Event { ts_ms: 1_000, seq: 0, kind: EventKind::Position { driver: 1, position: 1 } },
            Event { ts_ms: 1_000, seq: 1, kind: EventKind::Position { driver: 16, position: 2 } },
            Event { ts_ms: 2_000, seq: 2, kind: EventKind::LapStart { driver: 16, lap: 2, is_pit_out_lap: false, stint: None } },
            Event { ts_ms: 10_000, seq: 3, kind: EventKind::Interval { driver: 16, interval_s: Some(1.6), gap_to_leader_s: Some(1.6), is_lapped: false } },
            Event { ts_ms: 25_000, seq: 4, kind: EventKind::Interval { driver: 16, interval_s: Some(1.0), gap_to_leader_s: Some(1.0), is_lapped: false } },
            // Within 90s cooldown -> must NOT emit second alert
            Event { ts_ms: 40_000, seq: 5, kind: EventKind::Interval { driver: 16, interval_s: Some(0.6), gap_to_leader_s: Some(0.6), is_lapped: false } },
            // After 90s cooldown -> can emit again
            Event { ts_ms: 120_000, seq: 6, kind: EventKind::Interval { driver: 16, interval_s: Some(1.1), gap_to_leader_s: Some(1.1), is_lapped: false } },
            Event { ts_ms: 135_000, seq: 7, kind: EventKind::Interval { driver: 16, interval_s: Some(0.6), gap_to_leader_s: Some(0.6), is_lapped: false } },
        ]
    }

    #[test]
    fn baseline_triggers_and_respects_cooldown() {
        let events = synthetic_events();
        let (_, preds) = replay(&events);
        assert_eq!(preds.len(), 2);
        assert_eq!(preds[0].ts_ms, 25_000);
        assert_eq!(preds[1].ts_ms, 135_000);
    }

    #[test]
    fn no_future_leakage_and_reproducible() {
        let events = synthetic_events();
        let (_, r1) = replay(&events);
        let (_, r2) = replay(&events);
        assert_eq!(r1, r2);
        verify_no_future_leakage(&events, 40_000).unwrap();
    }

    #[test]
    fn detects_overtake_regardless_of_position_event_order() {
        let mut eng = StreamEngine::new();
        let events = vec![
            Event { ts_ms: 1_000, seq: 0, kind: EventKind::Position { driver: 81, position: 14 } },
            Event { ts_ms: 1_000, seq: 1, kind: EventKind::Position { driver: 24, position: 15 } },
            Event { ts_ms: 2_000, seq: 2, kind: EventKind::LapStart { driver: 24, lap: 6, is_pit_out_lap: false, stint: None } },
            // Overtaken car (PIA #81) updates to P15 BEFORE overtaker (ZHO #24) updates to P14
            Event { ts_ms: 20_000, seq: 3, kind: EventKind::Position { driver: 81, position: 15 } },
            Event { ts_ms: 20_000, seq: 4, kind: EventKind::Position { driver: 24, position: 14 } },
        ];
        let mut overtakes = Vec::new();
        for ev in &events {
            eng.step(ev);
            overtakes.extend(eng.drain_overtakes());
        }
        assert_eq!(overtakes.len(), 1);
        assert_eq!(overtakes[0].passer, 24);
        assert_eq!(overtakes[0].passed, 81);
        assert_eq!(overtakes[0].new_pos, 14);
    }

    #[test]
    fn suppresses_during_safety_car() {
        let mut events = synthetic_events();
        events.insert(
            3,
            Event {
                ts_ms: 5_000,
                seq: 99,
                kind: EventKind::RaceControl {
                    lap: Some(2),
                    category: "SafetyCar".into(),
                    flag: "".into(),
                    message: "SAFETY CAR DEPLOYED".into(),
                },
            },
        );
        events.sort_by_key(|e| (e.ts_ms, e.seq));
        let (_, preds) = replay(&events);
        assert!(preds.is_empty());
    }

    #[test]
    fn pit_stop_invalidates_pending_alert_even_after_45s_suppression() {
        let mut eng = StreamEngine::new();
        let setup = vec![
            Event { ts_ms: 1_000, seq: 0, kind: EventKind::Position { driver: 1, position: 1 } },
            Event { ts_ms: 1_000, seq: 1, kind: EventKind::Position { driver: 16, position: 2 } },
            Event { ts_ms: 2_000, seq: 2, kind: EventKind::LapStart { driver: 16, lap: 5, is_pit_out_lap: false, stint: None } },
            Event { ts_ms: 10_000, seq: 3, kind: EventKind::Interval { driver: 16, interval_s: Some(1.6), gap_to_leader_s: Some(1.6), is_lapped: false } },
            Event { ts_ms: 25_000, seq: 4, kind: EventKind::Interval { driver: 16, interval_s: Some(1.0), gap_to_leader_s: Some(1.0), is_lapped: false } },
        ];
        let mut alert_id = None;
        for ev in &setup {
            if let (_, Some(p)) = eng.step(ev) {
                alert_id = Some(p.id);
            }
            eng.resolve_outcomes(ev.ts_ms);
        }
        assert!(alert_id.is_some(), "expected battle alert at 25s");

        // Car ahead pits at 30s, then after 45s pit window expires (at 80s, still < 90s from 25s alert)
        // chaser is now ahead on track. Must NOT be awarded OVERTAKE.
        eng.step(&Event { ts_ms: 30_000, seq: 5, kind: EventKind::Pit { driver: 1, lap: Some(5), duration_s: Some(22.0) } });
        let outcomes_on_pit = eng.resolve_outcomes(30_000);
        assert_eq!(outcomes_on_pit.len(), 1);
        assert_eq!(outcomes_on_pit[0].status, "CANCELLED");

        eng.step(&Event { ts_ms: 80_000, seq: 6, kind: EventKind::Position { driver: 16, position: 1 } });
        eng.step(&Event { ts_ms: 80_000, seq: 7, kind: EventKind::Position { driver: 1, position: 10 } });
        let later_outcomes = eng.resolve_outcomes(80_000);
        assert!(later_outcomes.is_empty(), "cancelled alert must not resolve as overtake later");
    }

    #[test]
    fn missing_interval_clears_stale_gap_and_prevents_prediction() {
        let mut eng = StreamEngine::new();
        let events = vec![
            Event { ts_ms: 1_000, seq: 0, kind: EventKind::Position { driver: 1, position: 1 } },
            Event { ts_ms: 1_000, seq: 1, kind: EventKind::Position { driver: 16, position: 2 } },
            Event { ts_ms: 2_000, seq: 2, kind: EventKind::LapStart { driver: 16, lap: 3, is_pit_out_lap: false, stint: None } },
            Event { ts_ms: 10_000, seq: 3, kind: EventKind::Interval { driver: 16, interval_s: Some(1.6), gap_to_leader_s: Some(1.6), is_lapped: false } },
            Event { ts_ms: 25_000, seq: 4, kind: EventKind::Interval { driver: 16, interval_s: Some(1.0), gap_to_leader_s: Some(1.0), is_lapped: false } },
        ];
        for ev in &events[..4] {
            eng.step(ev);
        }
        // Missing interval measurement at 25s must clear stale gap and NOT emit a prediction.
        let (feats, pred) = eng.step(&Event {
            ts_ms: 25_000,
            seq: 4,
            kind: EventKind::Interval {
                driver: 16,
                interval_s: None,
                gap_to_leader_s: Some(1.0),
                is_lapped: false,
            },
        });
        assert!(feats.is_none());
        assert!(pred.is_none());
    }

    #[test]
    fn overtake_after_90s_deadline_is_not_awarded() {
        let mut eng = StreamEngine::new();
        let setup = vec![
            Event { ts_ms: 1_000, seq: 0, kind: EventKind::Position { driver: 1, position: 1 } },
            Event { ts_ms: 1_000, seq: 1, kind: EventKind::Position { driver: 16, position: 2 } },
            Event { ts_ms: 2_000, seq: 2, kind: EventKind::LapStart { driver: 16, lap: 4, is_pit_out_lap: false, stint: None } },
            Event { ts_ms: 10_000, seq: 3, kind: EventKind::Interval { driver: 16, interval_s: Some(1.6), gap_to_leader_s: Some(1.6), is_lapped: false } },
            Event { ts_ms: 25_000, seq: 4, kind: EventKind::Interval { driver: 16, interval_s: Some(1.0), gap_to_leader_s: Some(1.0), is_lapped: false } },
        ];
        for ev in &setup {
            eng.step(ev);
            eng.resolve_outcomes(ev.ts_ms);
        }
        // Pass happens at 120_000ms (95s after the 25_000ms alert -> past 90s deadline).
        eng.step(&Event { ts_ms: 120_000, seq: 5, kind: EventKind::Position { driver: 16, position: 1 } });
        eng.step(&Event { ts_ms: 120_000, seq: 6, kind: EventKind::Position { driver: 1, position: 2 } });
        let outcomes = eng.resolve_outcomes(120_000);
        assert_eq!(outcomes.len(), 1);
        assert_ne!(outcomes[0].status, "OVERTAKE");
    }
}
