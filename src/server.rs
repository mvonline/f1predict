use crate::energy::{self, LapEnergyAnalysis};
use crate::engine::{AlertFeatures, OvertakeEvent, Prediction, StintSummary, StreamEngine};
use crate::model::BattleModel;
use crate::openf1::{self, DriverInfo, EventKind, SessionMeta, TrackPoint};
use axum::extract::{Path as AxumPath, Query, State};
use axum::http::StatusCode;
use axum::response::sse::{Event as SseEvent, KeepAlive, Sse};
use axum::response::{Html, Json};
use axum::routing::{get, post};
use axum::Router;
use chrono::Utc;
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::convert::Infallible;
use std::fs;
use std::net::SocketAddr;
use std::path::Path;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};
use tokio::sync::broadcast;
use tokio::task::JoinHandle;
use tokio_stream::wrappers::BroadcastStream;
use tokio_stream::StreamExt;

const INDEX_HTML: &str = include_str!("../web/index.html");

#[derive(Debug, Clone)]
enum WireMsg {
    Status(String),
    Alert(String),
    Outcome(String),
    Overtake(String),
    Reset(String),
}

#[derive(Serialize)]
struct CarDot {
    driver: u16,
    code: String,
    colour: Option<String>,
    pos: u8,
    frac: f64,
}

#[derive(Serialize)]
struct StandingRow {
    driver: u16,
    code: String,
    colour: Option<String>,
    pos: u8,
    interval_s: Option<f64>,
    gap_to_leader_s: Option<f64>,
    compound: &'static str,
    tyre_age: Option<u16>,
    last_lap_s: Option<f64>,
    stints: Vec<StintSummary>,
}

#[derive(Serialize)]
struct OvertakePayload {
    id: u64,
    ts_ms: i64,
    lap: u16,
    new_pos: u8,
    passer: u16,
    passed: u16,
    passer_code: String,
    passed_code: String,
    passer_colour: Option<String>,
    passed_colour: Option<String>,
    was_predicted: bool,
}

#[derive(Serialize)]
struct StatusPayload<'a> {
    mode: &'a str,
    session_key: u32,
    lap: u16,
    total_laps: Option<u16>,
    paused: bool,
    flag: &'a str,
    race_ts_ms: i64,
    source_delay_ms: Option<i64>,
    engine_ms: u64,
    model_version: &'a str,
    cars: Vec<CarDot>,
    standings: Vec<StandingRow>,
}

#[derive(Serialize)]
struct AlertPayload {
    id: u64,
    ts_ms: i64,
    lap: u16,
    horizon_s: u16,
    model_version: String,
    chaser: u16,
    ahead: u16,
    chaser_code: String,
    ahead_code: String,
    chaser_colour: Option<String>,
    ahead_colour: Option<String>,
    chaser_pos: u8,
    probability: f64,
    pass_probability: Option<f64>,
    reason: String,
    features: AlertFeatures,
}

#[derive(Serialize)]
struct SessionOption {
    session_key: u32,
    year: u16,
    circuit: String,
    country: String,
    cached: bool,
}

#[derive(Serialize)]
struct SessionsResponse {
    current_session: u32,
    current_speed: f64,
    is_live: bool,
    sessions: Vec<SessionOption>,
}

#[derive(Deserialize)]
struct ReplayQuery {
    session: u32,
    speed: Option<f64>,
    start_lap: Option<u16>,
}

#[derive(Deserialize)]
struct LiveQuery {
    session: u32,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
struct UserSettings {
    #[serde(default)]
    openf1_token: String,
}

#[derive(Serialize)]
struct SettingsView {
    has_token: bool,
    token_preview: String,
}

struct ActiveStream {
    generation: u64,
    session_key: u32,
    speed: f64,
    is_live: bool,
    paused: Arc<AtomicBool>,
    handle: Option<JoinHandle<()>>,
}

struct AppState {
    tx: broadcast::Sender<WireMsg>,
    model: Option<BattleModel>,
    pass_model: Option<BattleModel>,
    active: Mutex<ActiveStream>,
    settings: Mutex<UserSettings>,
    sessions_list: Vec<SessionMeta>,
}

const SETTINGS_PATH: &str = "data/settings.json";

fn load_settings() -> UserSettings {
    fs::read_to_string(SETTINGS_PATH)
        .ok()
        .and_then(|s| serde_json::from_str(&s).ok())
        .unwrap_or_default()
}

fn save_settings(s: &UserSettings) -> Result<(), String> {
    let _ = fs::create_dir_all("data");
    let json = serde_json::to_string_pretty(s).map_err(|e| e.to_string())?;
    fs::write(SETTINGS_PATH, json).map_err(|e| format!("write settings: {e}"))
}

fn load_sessions_index() -> Vec<SessionMeta> {
    let idx_path = Path::new("data/sessions_index.json");
    if let Ok(text) = fs::read_to_string(idx_path) {
        if let Ok(list) = serde_json::from_str::<Vec<SessionMeta>>(&text) {
            // Re-fetch if 2026 hasn't been checked yet or list is empty.
            if !list.is_empty() {
                return list;
            }
        }
    }
    if let Ok(list) = openf1::list_race_sessions(&[2023, 2024, 2025, 2026]) {
        let _ = fs::create_dir_all("data");
        if let Ok(json) = serde_json::to_string(&list) {
            let _ = fs::write(idx_path, json);
        }
        return list;
    }
    Vec::new()
}

fn list_cached_keys() -> Vec<u32> {
    let mut keys = Vec::new();
    let Ok(entries) = fs::read_dir(Path::new("data")) else {
        return keys;
    };
    for entry in entries.flatten() {
        if let Some(rest) = entry.file_name().to_str().and_then(|s| s.strip_prefix("session_")) {
            if let Ok(k) = rest.parse::<u32>() {
                keys.push(k);
            }
        }
    }
    keys.sort_unstable();
    keys
}

fn build_car_dots(
    engine: &StreamEngine,
    race_ts_ms: i64,
    drivers: &HashMap<u16, DriverInfo>,
) -> Vec<CarDot> {
    engine
        .car_track_positions(race_ts_ms)
        .into_iter()
        .map(|(drv, pos, frac)| {
            let info = drivers.get(&drv);
            CarDot {
                driver: drv,
                code: info
                    .map(|d| d.name_acronym.clone())
                    .unwrap_or_else(|| format!("#{drv}")),
                colour: info.and_then(|d| d.team_colour.clone()),
                pos,
                frac,
            }
        })
        .collect()
}

fn build_standings(
    engine: &StreamEngine,
    race_ts_ms: i64,
    drivers: &HashMap<u16, DriverInfo>,
) -> Vec<StandingRow> {
    engine
        .driver_standings(race_ts_ms)
        .into_iter()
        .map(|s| {
            let info = drivers.get(&s.driver);
            StandingRow {
                driver: s.driver,
                code: info
                    .map(|d| d.name_acronym.clone())
                    .unwrap_or_else(|| format!("#{}", s.driver)),
                colour: info.and_then(|d| d.team_colour.clone()),
                pos: s.pos,
                interval_s: s.interval_s,
                gap_to_leader_s: s.gap_to_leader_s,
                compound: s.compound,
                tyre_age: s.tyre_age,
                last_lap_s: s.last_lap_s,
                stints: s.stints,
            }
        })
        .collect()
}

fn enrich_alert(p: &Prediction, lap: u16, drivers: &HashMap<u16, DriverInfo>) -> String {
    let chaser_d = drivers.get(&p.chaser);
    let ahead_d = drivers.get(&p.ahead);
    let payload = AlertPayload {
        id: p.id,
        ts_ms: p.ts_ms,
        lap,
        horizon_s: p.horizon_s,
        model_version: p.model_version.clone(),
        chaser: p.chaser,
        ahead: p.ahead,
        chaser_code: chaser_d
            .map(|d| d.name_acronym.clone())
            .unwrap_or_else(|| format!("#{}", p.chaser)),
        ahead_code: ahead_d
            .map(|d| d.name_acronym.clone())
            .unwrap_or_else(|| format!("#{}", p.ahead)),
        chaser_colour: chaser_d.and_then(|d| d.team_colour.clone()),
        ahead_colour: ahead_d.and_then(|d| d.team_colour.clone()),
        chaser_pos: p.chaser_pos,
        probability: p.probability,
        pass_probability: p.pass_probability,
        reason: p.reason.clone(),
        features: p.features.clone(),
    };
    serde_json::to_string(&payload).unwrap_or_default()
}

fn enrich_overtake(o: &OvertakeEvent, drivers: &HashMap<u16, DriverInfo>) -> String {
    let passer_d = drivers.get(&o.passer);
    let passed_d = drivers.get(&o.passed);
    let payload = OvertakePayload {
        id: o.id,
        ts_ms: o.ts_ms,
        lap: o.lap,
        new_pos: o.new_pos,
        passer: o.passer,
        passed: o.passed,
        passer_code: passer_d
            .map(|d| d.name_acronym.clone())
            .unwrap_or_else(|| format!("#{}", o.passer)),
        passed_code: passed_d
            .map(|d| d.name_acronym.clone())
            .unwrap_or_else(|| format!("#{}", o.passed)),
        passer_colour: passer_d.and_then(|d| d.team_colour.clone()),
        passed_colour: passed_d.and_then(|d| d.team_colour.clone()),
        was_predicted: o.was_predicted,
    };
    serde_json::to_string(&payload).unwrap_or_default()
}

fn spawn_replay_task(
    session_key: u32,
    speed: f64,
    start_lap: u16,
    model: Option<BattleModel>,
    pass_model: Option<BattleModel>,
    paused: Arc<AtomicBool>,
    tx: broadcast::Sender<WireMsg>,
) -> Result<JoinHandle<()>, String> {
    let (driver_list, events, _) = openf1::load_session(session_key)?;
    let total_laps = events
        .iter()
        .filter_map(|e| match e.kind {
            EventKind::LapStart { lap, .. } => Some(lap),
            _ => None,
        })
        .max();
    let drivers: HashMap<u16, DriverInfo> = driver_list
        .into_iter()
        .map(|d| (d.driver_number, d))
        .collect();
    let model_ver = model
        .as_ref()
        .map(|m| m.version.clone())
        .unwrap_or_else(|| "baseline-v0.1".into());
    let speed = speed.clamp(0.5, 120.0);

    let handle = tokio::spawn(async move {
        let _ = tx.send(WireMsg::Reset(
            serde_json::json!({
                "session_key": session_key,
                "speed": speed,
                "total_laps": total_laps,
                "start_lap": start_lap
            })
            .to_string(),
        ));
        let mut engine = StreamEngine::with_models(model, pass_model);
        let mut prev_ts: Option<i64> = None;
        let mut last_status_sent = Instant::now() - Duration::from_secs(10);
        let mut fast_forwarding = start_lap > 1;

        for ev in &events {
            if !fast_forwarding {
                // Respect pause toggle cleanly without losing position in the stream.
                while paused.load(Ordering::Relaxed) {
                    tokio::time::sleep(Duration::from_millis(120)).await;
                }
                if let Some(p_ts) = prev_ts {
                    let delta_ms = (ev.ts_ms - p_ts).max(0);
                    // Cap pre-race/long idle gaps so replay starts briskly.
                    let capped_ms = delta_ms.min(10_000);
                    if capped_ms > 0 {
                        let sleep_ms = ((capped_ms as f64) / speed) as u64;
                        if sleep_ms > 0 {
                            tokio::time::sleep(Duration::from_millis(sleep_ms)).await;
                        }
                    }
                }
            }
            prev_ts = Some(ev.ts_ms);

            let t0 = Instant::now();
            let (_, pred) = engine.step(ev);
            let outcomes = engine.resolve_outcomes(ev.ts_ms);
            let overtakes = engine.drain_overtakes();
            let engine_ms = t0.elapsed().as_millis() as u64;
            let (lap, flag) = engine.track_status();

            if let Some(p) = pred {
                let _ = tx.send(WireMsg::Alert(enrich_alert(&p, lap, &drivers)));
            }
            for o in outcomes {
                if let Ok(j) = serde_json::to_string(&o) {
                    let _ = tx.send(WireMsg::Outcome(j));
                }
            }
            for ov in overtakes {
                let _ = tx.send(WireMsg::Overtake(enrich_overtake(&ov, &drivers)));
            }

            if fast_forwarding && lap >= start_lap {
                fast_forwarding = false;
                last_status_sent = Instant::now() - Duration::from_secs(10);
            }

            if !fast_forwarding && last_status_sent.elapsed() >= Duration::from_millis(250) {
                last_status_sent = Instant::now();
                let mode_label = format!("REPLAY {speed:.0}x (#{session_key})");
                let st = StatusPayload {
                    mode: &mode_label,
                    session_key,
                    lap,
                    total_laps,
                    paused: paused.load(Ordering::Relaxed),
                    flag,
                    race_ts_ms: ev.ts_ms,
                    source_delay_ms: None,
                    engine_ms,
                    model_version: &model_ver,
                    cars: build_car_dots(&engine, ev.ts_ms, &drivers),
                    standings: build_standings(&engine, ev.ts_ms, &drivers),
                };
                if let Ok(j) = serde_json::to_string(&st) {
                    let _ = tx.send(WireMsg::Status(j));
                }
            }
        }
    });
    Ok(handle)
}

/// Overlapping-window deduplicator for live polling across independently fetched OpenF1 feeds.
/// Allows late-arriving events within `overlap_ms` of the latest seen timestamp without replaying
/// events that were already processed.
struct LiveEventDeduplicator {
    overlap_ms: i64,
    retain_ms: i64,
    max_ts_ms: i64,
    seen: std::collections::HashSet<(i64, String)>,
}

impl LiveEventDeduplicator {
    fn new(overlap_ms: i64, retain_ms: i64) -> Self {
        Self {
            overlap_ms,
            retain_ms,
            max_ts_ms: 0,
            seen: std::collections::HashSet::new(),
        }
    }

    fn event_key(ev: &crate::openf1::Event) -> (i64, String) {
        (ev.ts_ms, format!("{:?}", ev.kind))
    }

    fn accept<'a>(&mut self, events: &'a [crate::openf1::Event]) -> Vec<&'a crate::openf1::Event> {
        let floor_ts = if self.max_ts_ms > 0 {
            self.max_ts_ms.saturating_sub(self.overlap_ms)
        } else {
            i64::MIN
        };
        let mut fresh = Vec::new();
        for ev in events {
            if ev.ts_ms < floor_ts {
                continue;
            }
            let key = Self::event_key(ev);
            if self.seen.insert(key) {
                if ev.ts_ms > self.max_ts_ms {
                    self.max_ts_ms = ev.ts_ms;
                }
                fresh.push(ev);
            }
        }
        // Bounded reordering within the newly arrived batch.
        fresh.sort_by_key(|e| (e.ts_ms, e.seq));
        let prune_before = self.max_ts_ms.saturating_sub(self.retain_ms);
        if self.seen.len() > 20_000 {
            self.seen.retain(|(ts, _)| *ts >= prune_before);
        }
        fresh
    }
}

fn spawn_live_task(
    session_key: u32,
    model: Option<BattleModel>,
    pass_model: Option<BattleModel>,
    token: Option<String>,
    tx: broadcast::Sender<WireMsg>,
) -> JoinHandle<()> {
    // shortcut: live mode polls cached/refreshed OpenF1 session every 4s;
    // upgrade to incremental `date>` streaming when OpenF1 live token is configured.
    let model_ver = model
        .as_ref()
        .map(|m| m.version.clone())
        .unwrap_or_else(|| "baseline-v0.1".into());
    tokio::spawn(async move {
        let _ = tx.send(WireMsg::Reset(
            serde_json::json!({ "session_key": session_key, "speed": 1.0, "total_laps": null }).to_string(),
        ));
        let mut engine = StreamEngine::with_models(model, pass_model);
        let mut dedup = LiveEventDeduplicator::new(30_000, 120_000);
        let mut last_ok = Instant::now();

        loop {
            let tok = token.clone();
            let poll_res = tokio::task::spawn_blocking(move || {
                openf1::fetch_session_with_token(session_key, true, tok.as_deref())?;
                openf1::load_session(session_key)
            })
            .await;

            let now_ms = Utc::now().timestamp_millis();
            match poll_res {
                Ok(Ok((driver_list, events, _))) => {
                    last_ok = Instant::now();
                    let drivers: HashMap<u16, DriverInfo> = driver_list
                        .into_iter()
                        .map(|d| (d.driver_number, d))
                        .collect();
                    let t0 = Instant::now();
                    for ev in dedup.accept(&events) {
                        let (_, pred) = engine.step(ev);
                        let outcomes = engine.resolve_outcomes(ev.ts_ms);
                        let overtakes = engine.drain_overtakes();
                        let (lap, _) = engine.track_status();
                        if let Some(p) = pred {
                            let _ = tx.send(WireMsg::Alert(enrich_alert(&p, lap, &drivers)));
                        }
                        for o in outcomes {
                            if let Ok(j) = serde_json::to_string(&o) {
                                let _ = tx.send(WireMsg::Outcome(j));
                            }
                        }
                        for ov in overtakes {
                            let _ = tx.send(WireMsg::Overtake(enrich_overtake(&ov, &drivers)));
                        }
                    }
                    let last_seen_ts = dedup.max_ts_ms;
                    let engine_ms = t0.elapsed().as_millis() as u64;
                    let (lap, flag) = engine.track_status();
                    let delay = if last_seen_ts > 0 {
                        Some((now_ms - last_seen_ts).max(0))
                    } else {
                        None
                    };
                    let st = StatusPayload {
                        mode: "LIVE",
                        session_key,
                        lap,
                        total_laps: None,
                        paused: false,
                        flag,
                        race_ts_ms: dedup.max_ts_ms,
                        source_delay_ms: delay,
                        engine_ms,
                        model_version: &model_ver,
                        cars: build_car_dots(&engine, last_seen_ts, &drivers),
                        standings: build_standings(&engine, last_seen_ts, &drivers),
                    };
                    if let Ok(j) = serde_json::to_string(&st) {
                        let _ = tx.send(WireMsg::Status(j));
                    }
                }
                _ => {
                    let flag = if last_ok.elapsed() > Duration::from_secs(20) {
                        "UNKNOWN"
                    } else {
                        "SC"
                    };
                    let (lap, _) = engine.track_status();
                    let st = StatusPayload {
                        mode: "LIVE (DEGRADED)",
                        session_key,
                        lap,
                        total_laps: None,
                        paused: false,
                        flag,
                        race_ts_ms: dedup.max_ts_ms,
                        source_delay_ms: None,
                        engine_ms: 0,
                        model_version: &model_ver,
                        cars: Vec::new(),
                        standings: Vec::new(),
                    };
                    if let Ok(j) = serde_json::to_string(&st) {
                        let _ = tx.send(WireMsg::Status(j));
                    }
                }
            }
            tokio::time::sleep(Duration::from_secs(4)).await;
        }
    })
}

async fn index() -> Html<&'static str> {
    Html(INDEX_HTML)
}

async fn get_sessions(State(state): State<Arc<AppState>>) -> Json<SessionsResponse> {
    let active = state.active.lock().unwrap();
    let cached_set: std::collections::HashSet<u32> = list_cached_keys().into_iter().collect();
    let mut sessions: Vec<SessionOption> = state
        .sessions_list
        .iter()
        .map(|m| SessionOption {
            session_key: m.session_key,
            year: m.year,
            circuit: m.circuit_short_name.clone(),
            country: m.country_name.clone(),
            cached: cached_set.contains(&m.session_key),
        })
        .collect();
    // Ensure any locally cached session not in index is still selectable.
    for &k in &cached_set {
        if !sessions.iter().any(|s| s.session_key == k) {
            sessions.push(SessionOption {
                session_key: k,
                year: 0,
                circuit: format!("Session #{k}"),
                country: String::new(),
                cached: true,
            });
        }
    }
    Json(SessionsResponse {
        current_session: active.session_key,
        current_speed: active.speed,
        is_live: active.is_live,
        sessions,
    })
}

async fn get_track(AxumPath(session_key): AxumPath<u32>) -> Json<Vec<TrackPoint>> {
    let pts = tokio::task::spawn_blocking(move || openf1::load_or_fetch_track(session_key))
        .await
        .ok()
        .and_then(Result::ok)
        .unwrap_or_default();
    Json(pts)
}

async fn get_energy(
    State(state): State<Arc<AppState>>,
    AxumPath((session_key, driver, lap)): AxumPath<(u32, u16, u16)>,
) -> Result<Json<LapEnergyAnalysis>, (StatusCode, String)> {
    let tok = state.settings.lock().unwrap().openf1_token.clone();
    let tok_opt = if tok.trim().is_empty() { None } else { Some(tok) };
    let res = tokio::task::spawn_blocking(move || -> Result<LapEnergyAnalysis, String> {
        let dir = openf1::session_dir(session_key);
        let drivers_text = fs::read_to_string(dir.join("drivers.json"))
            .map_err(|e| format!("read drivers: {e}"))?;
        let drivers: Vec<DriverInfo> =
            serde_json::from_str(&drivers_text).map_err(|e| e.to_string())?;
        let d_info = drivers.into_iter().find(|d| d.driver_number == driver);
        let code = d_info
            .as_ref()
            .map(|d| d.name_acronym.clone())
            .unwrap_or_else(|| format!("#{driver}"));
        let colour = d_info.and_then(|d| d.team_colour);

        let (start_ms, end_ms, samples) =
            openf1::load_or_fetch_lap_car_data(session_key, driver, lap, tok_opt.as_deref())?;
        Ok(energy::analyze_lap(
            session_key,
            driver,
            code,
            colour,
            lap,
            start_ms,
            end_ms,
            &samples,
        ))
    })
    .await
    .map_err(|e| (StatusCode::INTERNAL_SERVER_ERROR, e.to_string()))?
    .map_err(|e| (StatusCode::BAD_REQUEST, e))?;

    Ok(Json(res))
}

async fn post_replay(
    State(state): State<Arc<AppState>>,
    Query(q): Query<ReplayQuery>,
) -> Result<Json<serde_json::Value>, (StatusCode, String)> {
    let speed = q.speed.unwrap_or(15.0).clamp(0.5, 120.0);
    let start_lap = q.start_lap.unwrap_or(1).max(1);
    let session_key = q.session;

    // Immediately claim a new request generation and stop any previous stream so no stale events leak.
    let my_gen = {
        let mut active = state.active.lock().unwrap();
        active.generation = active.generation.wrapping_add(1);
        if let Some(old) = active.handle.take() {
            old.abort();
        }
        active.generation
    };

    // Fetch on-demand if the user picked a race that is not completely cached locally yet.
    if !openf1::is_session_cached(session_key) {
        let tok = state.settings.lock().unwrap().openf1_token.clone();
        let tok_opt = if tok.trim().is_empty() { None } else { Some(tok) };
        tokio::task::spawn_blocking(move || {
            openf1::fetch_session_with_token(session_key, false, tok_opt.as_deref())
        })
        .await
        .map_err(|e| (StatusCode::INTERNAL_SERVER_ERROR, e.to_string()))?
        .map_err(|e| (StatusCode::BAD_GATEWAY, e))?;
    }

    // Discard superseded replay switch requests before spawning playback.
    {
        let active = state.active.lock().unwrap();
        if active.generation != my_gen {
            return Ok(Json(serde_json::json!({
                "ok": false,
                "superseded": true,
                "session_key": session_key
            })));
        }
    }

    let paused = Arc::new(AtomicBool::new(false));
    let new_handle = spawn_replay_task(
        session_key,
        speed,
        start_lap,
        state.model.clone(),
        state.pass_model.clone(),
        paused.clone(),
        state.tx.clone(),
    )
    .map_err(|e| (StatusCode::BAD_REQUEST, e))?;

    let mut active = state.active.lock().unwrap();
    if active.generation != my_gen {
        new_handle.abort();
        return Ok(Json(serde_json::json!({
            "ok": false,
            "superseded": true,
            "session_key": session_key
        })));
    }
    if let Some(old) = active.handle.take() {
        old.abort();
    }
    active.session_key = session_key;
    active.speed = speed;
    active.is_live = false;
    active.paused = paused;
    active.handle = Some(new_handle);

    Ok(Json(serde_json::json!({
        "ok": true,
        "session_key": session_key,
        "speed": speed,
        "start_lap": start_lap,
        "paused": false
    })))
}

async fn post_live(
    State(state): State<Arc<AppState>>,
    Query(q): Query<LiveQuery>,
) -> Json<serde_json::Value> {
    let tok = state.settings.lock().unwrap().openf1_token.clone();
    let tok_opt = if tok.trim().is_empty() { None } else { Some(tok) };
    let new_handle = spawn_live_task(
        q.session,
        state.model.clone(),
        state.pass_model.clone(),
        tok_opt,
        state.tx.clone(),
    );

    let mut active = state.active.lock().unwrap();
    active.generation = active.generation.wrapping_add(1);
    if let Some(old) = active.handle.take() {
        old.abort();
    }
    active.session_key = q.session;
    active.speed = 1.0;
    active.is_live = true;
    active.paused = Arc::new(AtomicBool::new(false));
    active.handle = Some(new_handle);

    Json(serde_json::json!({ "ok": true, "mode": "live", "session_key": q.session }))
}

fn mask_token(tok: &str) -> SettingsView {
    let t = tok.trim();
    let preview = if t.len() >= 8 {
        format!("{}…{}", &t[..4], &t[t.len() - 4..])
    } else if !t.is_empty() {
        "••••".into()
    } else {
        String::new()
    };
    SettingsView {
        has_token: !t.is_empty(),
        token_preview: preview,
    }
}

async fn get_settings(State(state): State<Arc<AppState>>) -> Json<SettingsView> {
    let s = state.settings.lock().unwrap();
    Json(mask_token(&s.openf1_token))
}

async fn post_settings(
    State(state): State<Arc<AppState>>,
    Json(body): Json<UserSettings>,
) -> Result<Json<SettingsView>, (StatusCode, String)> {
    save_settings(&body).map_err(|e| (StatusCode::INTERNAL_SERVER_ERROR, e))?;
    let mut s = state.settings.lock().unwrap();
    *s = body;
    Ok(Json(mask_token(&s.openf1_token)))
}

async fn post_pause(State(state): State<Arc<AppState>>) -> Json<serde_json::Value> {
    let active = state.active.lock().unwrap();
    let prev = active.paused.load(Ordering::Relaxed);
    let next = !prev;
    active.paused.store(next, Ordering::Relaxed);
    Json(serde_json::json!({ "paused": next }))
}

async fn sse_handler(
    State(state): State<Arc<AppState>>,
) -> Sse<impl tokio_stream::Stream<Item = Result<SseEvent, Infallible>>> {
    let rx = state.tx.subscribe();
    let stream = BroadcastStream::new(rx).filter_map(|msg| match msg {
        Ok(WireMsg::Status(data)) => Some(Ok(SseEvent::default().event("status").data(data))),
        Ok(WireMsg::Alert(data)) => Some(Ok(SseEvent::default().event("alert").data(data))),
        Ok(WireMsg::Outcome(data)) => Some(Ok(SseEvent::default().event("outcome").data(data))),
        Ok(WireMsg::Overtake(data)) => Some(Ok(SseEvent::default().event("overtake").data(data))),
        Ok(WireMsg::Reset(data)) => Some(Ok(SseEvent::default().event("reset").data(data))),
        Err(_) => None,
    });
    Sse::new(stream).keep_alive(KeepAlive::new().interval(Duration::from_secs(10)))
}

pub enum ServeMode {
    Replay { session_key: u32, speed: f64 },
    Live { session_key: u32 },
}

pub fn run_server(mode: ServeMode, model_path: &Path, port: u16) -> Result<(), String> {
    let model = if model_path.exists() {
        Some(BattleModel::load(model_path)?)
    } else {
        eprintln!(
            "Model {} not found; falling back to rule baseline",
            model_path.display()
        );
        None
    };
    let pass_path = Path::new("models/pass_model.json");
    let pass_model = if pass_path.exists() {
        BattleModel::load(pass_path).ok()
    } else {
        None
    };
    let sessions_list = load_sessions_index();
    let settings = load_settings();

    let rt = tokio::runtime::Builder::new_multi_thread()
        .enable_all()
        .build()
        .map_err(|e| format!("tokio runtime: {e}"))?;

    rt.block_on(async move {
        let (tx, _) = broadcast::channel::<WireMsg>(256);

        let active_stream = match mode {
            ServeMode::Replay { session_key, speed } => {
                let paused = Arc::new(AtomicBool::new(false));
                let handle = spawn_replay_task(
                    session_key,
                    speed,
                    1,
                    model.clone(),
                    pass_model.clone(),
                    paused.clone(),
                    tx.clone(),
                )?;
                ActiveStream {
                    generation: 0,
                    session_key,
                    speed,
                    is_live: false,
                    paused,
                    handle: Some(handle),
                }
            }
            ServeMode::Live { session_key } => {
                let tok = if settings.openf1_token.trim().is_empty() {
                    None
                } else {
                    Some(settings.openf1_token.clone())
                };
                let handle =
                    spawn_live_task(session_key, model.clone(), pass_model.clone(), tok, tx.clone());
                ActiveStream {
                    generation: 0,
                    session_key,
                    speed: 1.0,
                    is_live: true,
                    paused: Arc::new(AtomicBool::new(false)),
                    handle: Some(handle),
                }
            }
        };

        let state = Arc::new(AppState {
            tx,
            model,
            pass_model,
            active: Mutex::new(active_stream),
            settings: Mutex::new(settings),
            sessions_list,
        });

        let app = Router::new()
            .route("/", get(index))
            .route("/events", get(sse_handler))
            .route("/api/sessions", get(get_sessions))
            .route("/api/track/{session_key}", get(get_track))
            .route("/api/energy/{session_key}/{driver}/{lap}", get(get_energy))
            .route("/api/replay", post(post_replay))
            .route("/api/live", post(post_live))
            .route("/api/pause", post(post_pause))
            .route("/api/settings", get(get_settings).post(post_settings))
            .with_state(state);

        let addr = SocketAddr::from(([127, 0, 0, 1], port));
        let listener = tokio::net::TcpListener::bind(addr)
            .await
            .map_err(|e| format!("bind {addr}: {e}"))?;
        println!("F1 Battle Radar SSE server listening on http://{addr}");
        axum::serve(listener, app)
            .await
            .map_err(|e| format!("serve error: {e}"))
    })
}

/// Export a 100% static GitHub Pages bundle under `docs/`:
/// - `docs/index.html` (same UI as embedded web/index.html)
/// - `docs/demos/sessions.json`
/// - `docs/demos/track_<key>.json`
/// - `docs/demos/race_<key>.json` (pre-computed causal status/alert/outcome/overtake frames)
pub fn export_static_site(
    session_keys: &[u32],
    model: Option<&BattleModel>,
    pass_model: Option<&BattleModel>,
) -> Result<(), String> {
    let demos_dir = Path::new("docs/demos");
    fs::create_dir_all(demos_dir).map_err(|e| format!("create docs/demos: {e}"))?;
    fs::write("docs/index.html", INDEX_HTML).map_err(|e| format!("write docs/index.html: {e}"))?;

    let meta_map: HashMap<u32, SessionMeta> = load_sessions_index()
        .into_iter()
        .map(|s| (s.session_key, s))
        .collect();
    let model_ver = model
        .map(|m| m.version.clone())
        .unwrap_or_else(|| "baseline-v0.1".into());

    let mut session_options = Vec::new();
    for &key in session_keys {
        let Ok((driver_list, events, _)) = openf1::load_session(key) else {
            eprintln!("Skipping uncached session {key}");
            continue;
        };
        let total_laps = events
            .iter()
            .filter_map(|e| match e.kind {
                EventKind::LapStart { lap, .. } => Some(lap),
                _ => None,
            })
            .max();
        let drivers: HashMap<u16, DriverInfo> = driver_list
            .into_iter()
            .map(|d| (d.driver_number, d))
            .collect();

        // Export track outline (fetch & cache if missing).
        let track = openf1::load_or_fetch_track(key).unwrap_or_default();
        let track_json = serde_json::to_string(&track).map_err(|e| e.to_string())?;
        fs::write(demos_dir.join(format!("track_{key}.json")), track_json)
            .map_err(|e| format!("write track_{key}: {e}"))?;

        let mut engine = StreamEngine::with_models(model.cloned(), pass_model.cloned());
        let mut frames: Vec<serde_json::Value> = Vec::new();
        let mut last_status_ts: i64 = 0;
        let mut last_standings_lap: u16 = 0;

        for ev in &events {
            let (_, pred) = engine.step(ev);
            let outcomes = engine.resolve_outcomes(ev.ts_ms);
            let overtakes = engine.drain_overtakes();
            let (lap, flag) = engine.track_status();

            if let Some(p) = pred {
                if let Ok(v) = serde_json::from_str::<serde_json::Value>(&enrich_alert(&p, lap, &drivers)) {
                    frames.push(serde_json::json!({ "t": ev.ts_ms, "k": "alert", "d": v }));
                }
            }
            for o in outcomes {
                frames.push(serde_json::json!({ "t": ev.ts_ms, "k": "outcome", "d": o }));
            }
            for ov in overtakes {
                if let Ok(v) = serde_json::from_str::<serde_json::Value>(&enrich_overtake(&ov, &drivers)) {
                    frames.push(serde_json::json!({ "t": ev.ts_ms, "k": "overtake", "d": v }));
                }
            }

            // Sample car positions every 15s; include full tyre/stint standings once per lap
            // (UI preserves standings when empty) to keep the static GitHub Pages bundle compact.
            if lap >= 1 && (last_status_ts == 0 || ev.ts_ms - last_status_ts >= 15_000) {
                last_status_ts = ev.ts_ms;
                let standings = if lap != last_standings_lap {
                    last_standings_lap = lap;
                    build_standings(&engine, ev.ts_ms, &drivers)
                } else {
                    Vec::new()
                };
                let st = StatusPayload {
                    mode: "STATIC DEMO",
                    session_key: key,
                    lap,
                    total_laps,
                    paused: false,
                    flag,
                    race_ts_ms: ev.ts_ms,
                    source_delay_ms: None,
                    engine_ms: 0,
                    model_version: &model_ver,
                    cars: build_car_dots(&engine, ev.ts_ms, &drivers),
                    standings,
                };
                frames.push(serde_json::json!({ "t": ev.ts_ms, "k": "status", "d": st }));
            }
        }

        let race_bundle = serde_json::json!({
            "session_key": key,
            "total_laps": total_laps,
            "frames": frames,
        });
        let race_json = serde_json::to_string(&race_bundle).map_err(|e| e.to_string())?;
        let race_path = demos_dir.join(format!("race_{key}.json"));
        let kb = race_json.len() / 1024;
        fs::write(&race_path, race_json).map_err(|e| format!("write {}: {e}", race_path.display()))?;

        let (year, circuit, country) = meta_map
            .get(&key)
            .map(|m| (m.year, m.circuit_short_name.clone(), m.country_name.clone()))
            .unwrap_or((0, format!("Session #{key}"), String::new()));
        println!("Exported {year} {circuit} ({key}): {} frames ({kb} KB)", frames.len());
        session_options.push(SessionOption {
            session_key: key,
            year,
            circuit,
            country,
            cached: true,
        });
    }

    let first_key = session_options.first().map(|s| s.session_key).unwrap_or(0);
    let sessions_resp = SessionsResponse {
        current_session: first_key,
        current_speed: 15.0,
        is_live: false,
        sessions: session_options,
    };
    let s_json = serde_json::to_string_pretty(&sessions_resp).map_err(|e| e.to_string())?;
    fs::write(demos_dir.join("sessions.json"), s_json)
        .map_err(|e| format!("write sessions.json: {e}"))?;
    println!("Static GitHub Pages bundle ready in docs/ (publish branch main, folder /docs)");
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::openf1::{Event, EventKind};

    #[test]
    fn live_dedup_accepts_late_events_within_overlap_without_replaying_seen() {
        let mut dedup = LiveEventDeduplicator::new(30_000, 120_000);
        let poll1 = vec![
            Event { ts_ms: 100_000, seq: 0, kind: EventKind::Position { driver: 1, position: 1 } },
            Event { ts_ms: 110_000, seq: 1, kind: EventKind::Interval { driver: 16, interval_s: Some(1.2), gap_to_leader_s: Some(1.2), is_lapped: false } },
        ];
        let fresh1 = dedup.accept(&poll1);
        assert_eq!(fresh1.len(), 2);

        // Second poll contains the same events PLUS a late pit event at 105_000ms (older than 110_000ms)
        // and a new interval at 115_000ms.
        let mut poll2 = poll1.clone();
        poll2.push(Event { ts_ms: 105_000, seq: 2, kind: EventKind::Pit { driver: 1, lap: Some(12), duration_s: Some(21.5) } });
        poll2.push(Event { ts_ms: 115_000, seq: 3, kind: EventKind::Interval { driver: 16, interval_s: Some(0.9), gap_to_leader_s: Some(0.9), is_lapped: false } });
        poll2.sort_by_key(|e| (e.ts_ms, e.seq));

        let fresh2 = dedup.accept(&poll2);
        assert_eq!(fresh2.len(), 2, "must accept late pit event + new interval, skipping 2 seen events");
        assert_eq!(fresh2[0].ts_ms, 105_000);
        assert_eq!(fresh2[1].ts_ms, 115_000);
    }
}
