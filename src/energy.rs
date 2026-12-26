use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Deserialize)]
pub struct CarSample {
    pub ts_ms: i64,
    pub speed: i32,
    pub throttle: i32,
    pub brake: i32,
}

#[derive(Debug, Clone, Serialize)]
pub struct TracePoint {
    pub frac: f64,
    pub speed: i32,
    pub throttle: i32,
    pub brake: i32,
    pub state: &'static str, // "DEPLOYING" | "DERATING" | "SUPERCLIP" | "CLIP" | "HARVESTING" | "NEUTRAL" | "UNKNOWN"
}

#[derive(Debug, Clone, Serialize)]
pub struct ClipEvent {
    pub start_frac: f64,
    pub end_frac: f64,
    pub peak_speed: i32,
    pub min_speed: i32,
    pub speed_drop: i32,
    pub duration_s: f64,
    pub kind: &'static str, // "SUPERCLIP" | "CLIP"
    pub confidence: &'static str,
}

#[derive(Debug, Clone, Serialize)]
pub struct LapEnergyAnalysis {
    pub session_key: u32,
    pub driver: u16,
    pub driver_code: String,
    pub driver_colour: Option<String>,
    pub lap: u16,
    pub max_speed: i32,
    pub full_throttle_pct: f64,
    pub deploy_pct: f64,
    pub clip_pct: f64,
    pub harvest_pct: f64,
    pub clips: Vec<ClipEvent>,
    pub trace: Vec<TracePoint>,
}

/// Analyze a single lap's 3.7Hz car_data causally to detect 2026 MGU-K deployment,
/// derating, superclipping, forced clipping, and braking harvest (Section 7.2 & 7.3).
/// Purely qualitative states — never claims an absolute battery % (avoids SoC drift).
pub fn analyze_lap(
    session_key: u32,
    driver: u16,
    driver_code: String,
    driver_colour: Option<String>,
    lap: u16,
    lap_start_ms: i64,
    lap_end_ms: i64,
    samples: &[CarSample],
) -> LapEnergyAnalysis {
    let lap_dur_ms = (lap_end_ms - lap_start_ms).max(1) as f64;
    let mut max_speed = 0i32;
    let mut full_thr_n = 0usize;
    let mut deploy_n = 0usize;
    let mut clip_n = 0usize;
    let mut harvest_n = 0usize;

    let mut trace = Vec::with_capacity(samples.len());
    let mut clips: Vec<ClipEvent> = Vec::new();

    // Track current full-throttle high-speed straight segment
    let mut straight_peak = 0i32;
    let mut active_clip: Option<(f64, i64, i32, i32)> = None; // (start_frac, start_ms, peak, min)

    for (i, s) in samples.iter().enumerate() {
        max_speed = max_speed.max(s.speed);
        let frac = ((s.ts_ms - lap_start_ms) as f64 / lap_dur_ms).clamp(0.0, 1.0);
        let full_thr = s.throttle >= 98 && s.brake == 0;
        if full_thr {
            full_thr_n += 1;
        }

        // Look back ~1.2s (3-5 samples at 3.7Hz) for smoothed speed delta
        let past = samples[..i]
            .iter()
            .rev()
            .find(|p| s.ts_ms - p.ts_ms >= 1_000);
        let dv = past.map(|p| s.speed - p.speed).unwrap_or(0);
        let dt_s = past
            .map(|p| (s.ts_ms - p.ts_ms) as f64 / 1000.0)
            .unwrap_or(1.0)
            .max(0.2);
        let rate_kmh_s = dv as f64 / dt_s;

        let state = if s.brake > 0 || (s.throttle < 50 && s.speed > 100) {
            straight_peak = 0;
            harvest_n += 1;
            "HARVESTING"
        } else if full_thr && s.speed >= 240 {
            if s.speed > straight_peak {
                straight_peak = s.speed;
            }
            let drop_from_peak = straight_peak - s.speed;
            if drop_from_peak >= 4 {
                clip_n += 1;
                if rate_kmh_s <= -3.5 {
                    "CLIP"
                } else {
                    "SUPERCLIP"
                }
            } else if rate_kmh_s >= 2.5 {
                deploy_n += 1;
                "DEPLOYING"
            } else if s.speed >= 260 && rate_kmh_s.abs() <= 1.2 {
                "DERATING"
            } else {
                "NEUTRAL"
            }
        } else if full_thr {
            straight_peak = straight_peak.max(s.speed);
            if rate_kmh_s >= 4.0 {
                deploy_n += 1;
                "DEPLOYING"
            } else {
                "NEUTRAL"
            }
        } else {
            straight_peak = 0;
            "NEUTRAL"
        };

        // Group contiguous CLIP / SUPERCLIP samples into ClipEvents
        if state == "CLIP" || state == "SUPERCLIP" {
            match &mut active_clip {
                Some((_, _, pk, mn)) => {
                    *pk = (*pk).max(straight_peak);
                    *mn = (*mn).min(s.speed);
                }
                None => {
                    active_clip = Some((frac, s.ts_ms, straight_peak, s.speed));
                }
            }
        } else if let Some((st_frac, st_ms, pk, mn)) = active_clip.take() {
            let dur = (s.ts_ms - st_ms) as f64 / 1000.0;
            let drop = pk - mn;
            if dur >= 0.8 && drop >= 4 {
                let kind = if (drop as f64 / dur) >= 3.5 {
                    "CLIP"
                } else {
                    "SUPERCLIP"
                };
                let confidence = if dur >= 2.0 && drop >= 7 {
                    "HIGH"
                } else {
                    "MEDIUM"
                };
                clips.push(ClipEvent {
                    start_frac: st_frac,
                    end_frac: frac,
                    peak_speed: pk,
                    min_speed: mn,
                    speed_drop: drop,
                    duration_s: (dur * 10.0).round() / 10.0,
                    kind,
                    confidence,
                });
            }
        }

        trace.push(TracePoint {
            frac,
            speed: s.speed,
            throttle: s.throttle,
            brake: s.brake,
            state,
        });
    }

    // Close any clip still open at lap boundary
    if let Some((st_frac, st_ms, pk, mn)) = active_clip.take() {
        let last_ts = samples.last().map(|s| s.ts_ms).unwrap_or(st_ms);
        let dur = (last_ts - st_ms) as f64 / 1000.0;
        let drop = pk - mn;
        if dur >= 0.8 && drop >= 4 {
            clips.push(ClipEvent {
                start_frac: st_frac,
                end_frac: 1.0,
                peak_speed: pk,
                min_speed: mn,
                speed_drop: drop,
                duration_s: (dur * 10.0).round() / 10.0,
                kind: if (drop as f64 / dur) >= 3.5 { "CLIP" } else { "SUPERCLIP" },
                confidence: if dur >= 2.0 && drop >= 7 { "HIGH" } else { "MEDIUM" },
            });
        }
    }

    // Downsample trace to ~180 points for crisp, lightweight browser canvas rendering
    let stride = (trace.len() / 180).max(1);
    let compact_trace: Vec<TracePoint> = trace.into_iter().step_by(stride).collect();
    let total = samples.len().max(1) as f64;

    LapEnergyAnalysis {
        session_key,
        driver,
        driver_code,
        driver_colour,
        lap,
        max_speed,
        full_throttle_pct: (1000.0 * full_thr_n as f64 / total).round() / 10.0,
        deploy_pct: (1000.0 * deploy_n as f64 / total).round() / 10.0,
        clip_pct: (1000.0 * clip_n as f64 / total).round() / 10.0,
        harvest_pct: (1000.0 * harvest_n as f64 / total).round() / 10.0,
        clips,
        trace: compact_trace,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn detects_2026_superclipping_on_full_throttle_straight() {
        // Synthetic Baku-like straight: accelerates 290->324 then drops 324->310 over ~8s at 100% throttle
        let mut samples = Vec::new();
        let speeds = [290, 300, 310, 318, 324, 324, 322, 320, 318, 316, 314, 312, 310, 310];
        for (i, &spd) in speeds.iter().enumerate() {
            samples.push(CarSample {
                ts_ms: 1000 + (i as i64) * 1000,
                speed: spd,
                throttle: 100,
                brake: 0,
            });
        }
        let res = analyze_lap(
            11377,
            63,
            "RUS".into(),
            Some("27F4D2".into()),
            5,
            0,
            90_000,
            &samples,
        );
        assert_eq!(res.max_speed, 324);
        assert_eq!(res.clips.len(), 1);
        assert_eq!(res.clips[0].peak_speed, 324);
        assert_eq!(res.clips[0].min_speed, 310);
        assert_eq!(res.clips[0].speed_drop, 14);
        assert_eq!(res.clips[0].kind, "SUPERCLIP");
    }
}
