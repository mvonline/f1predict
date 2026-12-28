use chrono::DateTime;
use serde::{Deserialize, Serialize};
use std::fs;
use std::path::{Path, PathBuf};

use std::thread;
use std::time::Duration;

const BASE_URL: &str = "https://api.openf1.org/v1";
const ENDPOINTS: &[&str] = &[
    "intervals",
    "position",
    "race_control",
    "pit",
    "laps",
    "stints",
    "drivers",
];

#[derive(Debug, Clone, Deserialize, Serialize)]
pub struct SessionMeta {
    pub session_key: u32,
    pub year: u16,
    pub circuit_short_name: String,
    pub country_name: String,
    #[serde(default)]
    pub is_cancelled: bool,
}

fn http_get_with_retry_auth(url: &str, token: Option<&str>) -> Result<String, String> {
    let mut backoff_ms = 500u64;
    for attempt in 0..5 {
        let mut req = ureq::get(url);
        if let Some(tok) = token.filter(|t| !t.trim().is_empty()) {
            req = req.set("Authorization", &format!("Bearer {}", tok.trim()));
        }
        match req.call() {
            Ok(resp) => {
                return resp
                    .into_string()
                    .map_err(|e| format!("read {url} body failed: {e}"));
            }
            Err(ureq::Error::Status(code, _)) if code == 429 || code >= 500 => {
                if attempt == 4 {
                    return Err(format!("GET {url} failed after retries: HTTP {code}"));
                }
                thread::sleep(Duration::from_millis(backoff_ms));
                backoff_ms *= 2;
            }
            Err(e) => return Err(format!("GET {url} failed: {e}")),
        }
    }
    Err(format!("GET {url} exhausted retries"))
}

fn http_get_with_retry(url: &str) -> Result<String, String> {
    http_get_with_retry_auth(url, None)
}

pub fn list_race_sessions(years: &[u16]) -> Result<Vec<SessionMeta>, String> {
    let mut all = Vec::new();
    for &y in years {
        let url = format!("{BASE_URL}/sessions?year={y}&session_name=Race");
        let body = match http_get_with_retry(&url) {
            Ok(b) => b,
            Err(e) if e.contains("404") => continue,
            Err(e) => return Err(e),
        };
        let sessions: Vec<SessionMeta> =
            serde_json::from_str(&body).map_err(|e| format!("parse sessions {y}: {e}"))?;
        all.extend(sessions.into_iter().filter(|s| !s.is_cancelled));
        thread::sleep(Duration::from_millis(200));
    }
    Ok(all)
}

#[derive(Debug, Clone, Deserialize)]
#[serde(untagged)]
enum GapField {
    Seconds(f64),
    Text(String),
}

impl GapField {
    fn as_seconds(&self) -> Option<f64> {
        match self {
            GapField::Seconds(v) if v.is_finite() => Some(*v),
            _ => None,
        }
    }

    fn is_lapped(&self) -> bool {
        match self {
            GapField::Text(s) => s.to_ascii_uppercase().contains("LAP"),
            _ => false,
        }
    }
}

#[derive(Debug, Deserialize)]
struct RawInterval {
    date: Option<String>,
    driver_number: u16,
    interval: Option<GapField>,
    gap_to_leader: Option<GapField>,
}

#[derive(Debug, Deserialize)]
struct RawPosition {
    date: Option<String>,
    driver_number: u16,
    position: u8,
}

#[derive(Debug, Deserialize)]
struct RawRaceControl {
    date: Option<String>,
    lap_number: Option<u16>,
    category: Option<String>,
    flag: Option<String>,
    message: Option<String>,
}

#[derive(Debug, Deserialize)]
struct RawPit {
    date: Option<String>,
    driver_number: u16,
    lap_number: Option<u16>,
    pit_duration: Option<f64>,
}

#[derive(Debug, Deserialize)]
struct RawLap {
    date_start: Option<String>,
    driver_number: u16,
    lap_number: u16,
    #[serde(default)]
    is_pit_out_lap: bool,
}

#[derive(Debug, Deserialize)]
struct RawStint {
    driver_number: u16,
    lap_start: Option<u16>,
    compound: Option<String>,
    tyre_age_at_start: Option<u16>,
    // Intentionally omit `lap_end` to prevent any future leakage!
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct StintStart {
    pub compound_rank: i8, // SOFT=3, MEDIUM=2, HARD=1, OTHER=0
    pub tyre_age_at_start: u16,
}

fn parse_compound_rank(raw: Option<&str>) -> i8 {
    match raw.unwrap_or("").to_ascii_uppercase().as_str() {
        "SOFT" => 3,
        "MEDIUM" => 2,
        "HARD" => 1,
        _ => 0,
    }
}
#[derive(Debug, Clone, Deserialize, Serialize)]
pub struct DriverInfo {
    pub driver_number: u16,
    pub name_acronym: String,
    pub team_name: Option<String>,
    pub team_colour: Option<String>,
}

#[derive(Debug, Clone, PartialEq)]
pub enum EventKind {
    Interval {
        driver: u16,
        interval_s: Option<f64>,
        gap_to_leader_s: Option<f64>,
        is_lapped: bool,
    },
    Position {
        driver: u16,
        position: u8,
    },
    RaceControl {
        lap: Option<u16>,
        category: String,
        flag: String,
        message: String,
    },
    Pit {
        driver: u16,
        lap: Option<u16>,
        duration_s: Option<f64>,
    },
    LapStart {
        driver: u16,
        lap: u16,
        is_pit_out_lap: bool,
        stint: Option<StintStart>,
    },
}

#[derive(Debug, Clone, PartialEq)]
pub struct Event {
    pub ts_ms: i64,
    pub seq: usize,
    pub kind: EventKind,
}

#[derive(Debug, Default)]
pub struct LoadStats {
    pub total_events: usize,
    pub dropped_invalid_ts: usize,
}

pub const COMPLETE_MARKER: &str = ".complete";

pub fn session_dir(session_key: u32) -> PathBuf {
    PathBuf::from(format!("data/session_{session_key}"))
}

/// Returns true only when all required endpoint files exist (or the atomic completion marker is present).
pub fn is_session_cached_in(dir: &Path) -> bool {
    if dir.join(COMPLETE_MARKER).exists() {
        return ENDPOINTS
            .iter()
            .all(|ep| dir.join(format!("{ep}.json")).exists());
    }
    ENDPOINTS.iter().all(|ep| {
        dir.join(format!("{ep}.json"))
            .metadata()
            .is_ok_and(|m| m.len() > 0)
    })
}

pub fn is_session_cached(session_key: u32) -> bool {
    is_session_cached_in(&session_dir(session_key))
}

pub fn fetch_session(session_key: u32, force: bool) -> Result<PathBuf, String> {
    fetch_session_with_token(session_key, force, None)
}

pub fn fetch_session_with_token(
    session_key: u32,
    force: bool,
    token: Option<&str>,
) -> Result<PathBuf, String> {
    let dir = session_dir(session_key);
    fs::create_dir_all(&dir).map_err(|e| format!("create dir {}: {e}", dir.display()))?;
    let marker = dir.join(COMPLETE_MARKER);
    if force {
        let _ = fs::remove_file(&marker);
    }

    for ep in ENDPOINTS {
        let out = dir.join(format!("{ep}.json"));
        if out.exists() && !force {
            continue;
        }
        let url = format!("{BASE_URL}/{ep}?session_key={session_key}");
        let body = match http_get_with_retry_auth(&url, token) {
            Ok(b) => b,
            // Some older 2023 sessions return 404 when an optional table (e.g. pit/stints) has no data.
            Err(e) if (*ep == "pit" || *ep == "stints") && e.contains("404") => "[]".to_string(),
            Err(e) => return Err(e),
        };
        let tmp = dir.join(format!("{ep}.json.tmp"));
        fs::write(&tmp, body).map_err(|e| format!("write {}: {e}", tmp.display()))?;
        fs::rename(&tmp, &out).map_err(|e| format!("rename {} -> {}: {e}", tmp.display(), out.display()))?;
        thread::sleep(Duration::from_millis(250));
    }
    let marker_tmp = dir.join(".complete.tmp");
    fs::write(&marker_tmp, b"ok\n").map_err(|e| format!("write {}: {e}", marker_tmp.display()))?;
    fs::rename(&marker_tmp, &marker)
        .map_err(|e| format!("rename {} -> {}: {e}", marker_tmp.display(), marker.display()))?;
    Ok(dir)
}

#[derive(Debug, Deserialize)]
struct RawCarData {
    date: Option<String>,
    speed: Option<i32>,
    throttle: Option<i32>,
    brake: Option<i32>,
}

/// Fetch and cache a single driver's single-lap 3.7Hz car_data (~400 rows, ~30KB).
pub fn load_or_fetch_lap_car_data(
    session_key: u32,
    driver: u16,
    lap: u16,
    token: Option<&str>,
) -> Result<(i64, i64, Vec<crate::energy::CarSample>), String> {
    let dir = session_dir(session_key);
    let laps: Vec<RawLap> = read_json(&dir.join("laps.json"))?;
    let mut lap_start_iso: Option<(i64, String)> = None;
    let mut lap_end_iso: Option<(i64, String)> = None;
    for l in laps {
        if l.driver_number != driver {
            continue;
        }
        if let Some(ds) = l.date_start {
            if let Some(ms) = parse_ts_ms(Some(&ds)) {
                if l.lap_number == lap {
                    lap_start_iso = Some((ms, ds));
                } else if l.lap_number == lap + 1 {
                    lap_end_iso = Some((ms, ds));
                }
            }
        }
    }
    let (start_ms, start_iso) = lap_start_iso
        .ok_or_else(|| format!("lap {lap} not found for driver #{driver} in session {session_key}"))?;
    let (end_ms, end_iso) = lap_end_iso.unwrap_or_else(|| {
        // Last lap fallback: +110s
        let end = DateTime::from_timestamp_millis(start_ms + 110_000)
            .map(|dt| dt.to_rfc3339())
            .unwrap_or_else(|| start_iso.clone());
        (start_ms + 110_000, end)
    });

    let cache = dir.join(format!("car_d{driver}_l{lap}.json"));
    let body = if cache.exists() {
        fs::read_to_string(&cache).map_err(|e| format!("read {}: {e}", cache.display()))?
    } else {
        let s_q = start_iso.split('+').next().unwrap_or(&start_iso);
        let e_q = end_iso.split('+').next().unwrap_or(&end_iso);
        let url = format!(
            "{BASE_URL}/car_data?session_key={session_key}&driver_number={driver}&date>={s_q}&date<={e_q}"
        );
        let b = http_get_with_retry_auth(&url, token)?;
        let _ = fs::write(&cache, &b);
        b
    };

    let raw: Vec<RawCarData> =
        serde_json::from_str(&body).map_err(|e| format!("parse car_data: {e}"))?;
    let mut samples: Vec<crate::energy::CarSample> = raw
        .into_iter()
        .filter_map(|r| {
            let ts_ms = parse_ts_ms(r.date.as_deref())?;
            Some(crate::energy::CarSample {
                ts_ms,
                speed: r.speed.unwrap_or(0),
                throttle: r.throttle.unwrap_or(0),
                brake: r.brake.unwrap_or(0),
            })
        })
        .collect();
    samples.sort_by_key(|s| s.ts_ms);
    Ok((start_ms, end_ms, samples))
}

#[derive(Debug, Deserialize)]
struct RawLocation {
    x: f64,
    y: f64,
}

#[derive(Debug, Clone, Deserialize, Serialize)]
pub struct TrackPoint {
    pub x: f64,
    pub y: f64,
}

/// Fetch and cache a single clean lap's (x, y) outline for a session (~300 pts, ~15KB).
/// Normalized to [0.0, 1.0] preserving aspect ratio so the browser can draw any circuit cleanly.
pub fn load_or_fetch_track(session_key: u32) -> Result<Vec<TrackPoint>, String> {
    let dir = session_dir(session_key);
    let cache = dir.join("track.json");
    if cache.exists() {
        return read_json(&cache);
    }

    // Pick a clean non-pit lap (lap 2..5) from laps.json to query ~100s of /location for 1 driver.
    let laps: Vec<RawLap> = read_json(&dir.join("laps.json"))?;
    let mut by_driver: std::collections::HashMap<u16, Vec<(u16, i64, String)>> =
        std::collections::HashMap::new();
    for l in laps {
        if let Some(ds) = l.date_start {
            if let Some(ms) = parse_ts_ms(Some(&ds)) {
                by_driver
                    .entry(l.driver_number)
                    .or_default()
                    .push((l.lap_number, ms, ds));
            }
        }
    }

    let mut chosen: Option<(u16, String, String)> = None;
    for (drv, mut list) in by_driver {
        list.sort_by_key(|x| x.0);
        for w in list.windows(2) {
            let dt_s = (w[1].1 - w[0].1) / 1000;
            if w[0].0 >= 2 && w[0].0 <= 8 && (60..=140).contains(&dt_s) {
                chosen = Some((drv, w[0].2.clone(), w[1].2.clone()));
                break;
            }
        }
        if chosen.is_some() {
            break;
        }
    }

    let Some((drv, start_iso, end_iso)) = chosen else {
        return Ok(Vec::new());
    };
    let start_q = start_iso.split('+').next().unwrap_or(&start_iso);
    let end_q = end_iso.split('+').next().unwrap_or(&end_iso);
    let url = format!(
        "{BASE_URL}/location?session_key={session_key}&driver_number={drv}&date>={start_q}&date<={end_q}"
    );
    let body = http_get_with_retry(&url)?;
    let raw: Vec<RawLocation> =
        serde_json::from_str(&body).map_err(|e| format!("parse location: {e}"))?;
    if raw.len() < 20 {
        return Ok(Vec::new());
    }

    // Filter out (0,0) GPS glitches and normalize to [0, 1] preserving aspect ratio.
    let valid: Vec<&RawLocation> = raw
        .iter()
        .filter(|p| p.x.abs() > 1.0 || p.y.abs() > 1.0)
        .collect();
    if valid.len() < 20 {
        return Ok(Vec::new());
    }
    let (mut min_x, mut max_x) = (f64::INFINITY, f64::NEG_INFINITY);
    let (mut min_y, mut max_y) = (f64::INFINITY, f64::NEG_INFINITY);
    for p in &valid {
        min_x = min_x.min(p.x);
        max_x = max_x.max(p.x);
        min_y = min_y.min(p.y);
        max_y = max_y.max(p.y);
    }
    let span = (max_x - min_x).max(max_y - min_y).max(1.0);
    let pad_x = (span - (max_x - min_x)) * 0.5;
    let pad_y = (span - (max_y - min_y)) * 0.5;

    // Downsample to ~200 points for crisp, lightweight SVG/Canvas rendering.
    let stride = (valid.len() / 200).max(1);
    let pts: Vec<TrackPoint> = valid
        .into_iter()
        .step_by(stride)
        .map(|p| TrackPoint {
            x: (p.x - min_x + pad_x) / span,
            y: 1.0 - (p.y - min_y + pad_y) / span, // flip Y for screen coords
        })
        .collect();

    if let Ok(json) = serde_json::to_string(&pts) {
        let _ = fs::write(&cache, json);
    }
    Ok(pts)
}
fn parse_ts_ms(raw: Option<&str>) -> Option<i64> {
    DateTime::parse_from_rfc3339(raw?).ok().map(|dt| dt.timestamp_millis())
}

fn read_json<T: for<'de> Deserialize<'de>>(path: &Path) -> Result<Vec<T>, String> {
    let text = fs::read_to_string(path).map_err(|e| format!("read {}: {e}", path.display()))?;
    serde_json::from_str(&text).map_err(|e| format!("parse {}: {e}", path.display()))
}

pub fn load_session(session_key: u32) -> Result<(Vec<DriverInfo>, Vec<Event>, LoadStats), String> {
    let dir = session_dir(session_key);
    if !dir.exists() {
        return Err(format!(
            "session {session_key} not cached in {}; run `fetch {session_key}` first",
            dir.display()
        ));
    }

    let drivers: Vec<DriverInfo> = read_json(&dir.join("drivers.json"))?;
    let mut events = Vec::new();
    let mut stats = LoadStats::default();
    let mut seq = 0usize;

    let mut push = |ts: Option<i64>, kind: EventKind| match ts {
        Some(ts_ms) => {
            events.push(Event { ts_ms, seq, kind });
            seq += 1;
        }
        None => stats.dropped_invalid_ts += 1,
    };

    for r in read_json::<RawRaceControl>(&dir.join("race_control.json"))? {
        push(
            parse_ts_ms(r.date.as_deref()),
            EventKind::RaceControl {
                lap: r.lap_number,
                category: r.category.unwrap_or_default(),
                flag: r.flag.unwrap_or_default(),
                message: r.message.unwrap_or_default(),
            },
        );
    }
    for r in read_json::<RawPosition>(&dir.join("position.json"))? {
        push(
            parse_ts_ms(r.date.as_deref()),
            EventKind::Position {
                driver: r.driver_number,
                position: r.position,
            },
        );
    }
    // Index stints by (driver_number, lap_start) so tire info is revealed ONLY
    // causally when that driver starts `lap_start` (zero future leakage).
    let mut stint_map = std::collections::HashMap::<(u16, u16), StintStart>::new();
    let stints_path = dir.join("stints.json");
    if stints_path.exists() {
        for s in read_json::<RawStint>(&stints_path)? {
            if let Some(ls) = s.lap_start {
                stint_map.insert(
                    (s.driver_number, ls),
                    StintStart {
                        compound_rank: parse_compound_rank(s.compound.as_deref()),
                        tyre_age_at_start: s.tyre_age_at_start.unwrap_or(0),
                    },
                );
            }
        }
    }

    for r in read_json::<RawLap>(&dir.join("laps.json"))? {
        let stint = stint_map.get(&(r.driver_number, r.lap_number)).copied();
        push(
            parse_ts_ms(r.date_start.as_deref()),
            EventKind::LapStart {
                driver: r.driver_number,
                lap: r.lap_number,
                is_pit_out_lap: r.is_pit_out_lap,
                stint,
            },
        );
    }
    for r in read_json::<RawPit>(&dir.join("pit.json"))? {
        push(
            parse_ts_ms(r.date.as_deref()),
            EventKind::Pit {
                driver: r.driver_number,
                lap: r.lap_number,
                duration_s: r.pit_duration,
            },
        );
    }
    for r in read_json::<RawInterval>(&dir.join("intervals.json"))? {
        let is_lapped = r.interval.as_ref().is_some_and(GapField::is_lapped)
            || r.gap_to_leader.as_ref().is_some_and(GapField::is_lapped);
        push(
            parse_ts_ms(r.date.as_deref()),
            EventKind::Interval {
                driver: r.driver_number,
                interval_s: r.interval.as_ref().and_then(GapField::as_seconds),
                gap_to_leader_s: r.gap_to_leader.as_ref().and_then(GapField::as_seconds),
                is_lapped,
            },
        );
    }

    // Deterministic order: timestamp first, then insertion sequence.
    events.sort_by_key(|e| (e.ts_ms, e.seq));
    stats.total_events = events.len();
    Ok((drivers, events, stats))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cache_completeness_requires_all_endpoints_not_just_intervals() {
        let dir = std::env::temp_dir().join(format!(
            "f1predict_cache_test_{}",
            std::process::id()
        ));
        let _ = fs::remove_dir_all(&dir);
        fs::create_dir_all(&dir).unwrap();

        // Only intervals.json present (simulating interrupted download) -> NOT cached
        fs::write(dir.join("intervals.json"), "[]").unwrap();
        assert!(!is_session_cached_in(&dir));

        // All endpoints present + marker -> cached
        for ep in ENDPOINTS {
            fs::write(dir.join(format!("{ep}.json")), "[]").unwrap();
        }
        fs::write(dir.join(COMPLETE_MARKER), "ok\n").unwrap();
        assert!(is_session_cached_in(&dir));

        let _ = fs::remove_dir_all(&dir);
    }
}
