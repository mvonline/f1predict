mod energy;
mod engine;
mod eval;
mod model;
mod openf1;
mod server;

use std::collections::HashMap;
use std::env;
use std::fs::{self, File};
use std::io::{BufWriter, Write};
use std::path::Path;
use std::process;

fn cached_session_keys() -> Vec<u32> {
    let mut keys = Vec::new();
    let Ok(entries) = fs::read_dir(Path::new("data")) else {
        return keys;
    };
    for entry in entries.flatten() {
        let name = entry.file_name();
        let Some(s) = name.to_str() else { continue };
        if let Some(rest) = s.strip_prefix("session_") {
            if let Ok(k) = rest.parse::<u32>() {
                keys.push(k);
            }
        }
    }
    keys.sort_unstable();
    keys
}

fn print_eval_table(label: &str, scores: &[(u16, eval::HorizonScore)], num_races: usize) {
    println!("\n=== {label} ({num_races} races) ===");
    println!(
        "{:<8} {:>9} {:>8} {:>10} {:>10} {:>9} {:>8} {:>14}",
        "Horizon", "Precision", "Recall", "MedLead(s)", "FP/race", "MinPrec", "Brier", "Calib(60-80%)"
    );
    for (h, s) in scores {
        let cal = if s.calib_60_80_n > 0 {
            format!(
                "{:.1}% (n={})",
                100.0 * s.calib_60_80_hits as f64 / s.calib_60_80_n as f64,
                s.calib_60_80_n
            )
        } else {
            "n/a".into()
        };
        let min_p = if s.min_race_precision().is_finite() {
            format!("{:.1}%", 100.0 * s.min_race_precision())
        } else {
            "n/a".into()
        };
        println!(
            "{:<8} {:>8.1}% {:>7.1}% {:>10.1} {:>10.1} {:>9} {:>8.3} {:>14}",
            format!("{h}s"),
            100.0 * s.precision(),
            100.0 * s.recall(),
            s.median_lead_s(),
            s.avg_fp_per_race(num_races),
            min_p,
            s.brier(),
            cal
        );
    }
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 2 {
        eprintln!(
            "Usage:\n  f1predict fetch <session_key> [--force]\n  f1predict fetch-races <count>\n  f1predict replay <session_key>\n  f1predict export-dataset [out.csv]\n  f1predict export-static <session_key...>\n  f1predict eval [limit]\n  f1predict eval-holdout [model.json]\n  f1predict serve --replay <session_key> [--speed 15] [--port 3000]\n  f1predict serve --live <session_key> [--port 3000]"
        );
        process::exit(1);
    }

    match args[1].as_str() {
        "fetch" => {
            let key: u32 = args
                .get(2)
                .and_then(|s| s.parse().ok())
                .unwrap_or_else(|| {
                    eprintln!("Usage: f1predict fetch <session_key> [--force]");
                    process::exit(1);
                });
            let force = args.iter().any(|a| a == "--force");
            match openf1::fetch_session(key, force) {
                Ok(dir) => println!("Cached session {key} in {}", dir.display()),
                Err(e) => {
                    eprintln!("Error: {e}");
                    process::exit(1);
                }
            }
        }
        "fetch-races" => {
            let count: usize = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(30);
            let sessions = openf1::list_race_sessions(&[2023, 2024, 2025]).unwrap_or_else(|e| {
                eprintln!("Error listing sessions: {e}");
                process::exit(1);
            });
            // Evenly sample across 2023-2025 for circuit diversity.
            let step = (sessions.len() / count.max(1)).max(1);
            let selected: Vec<_> = sessions.into_iter().step_by(step).take(count).collect();
            println!("Fetching {} race sessions (2023-2025)...", selected.len());
            for (i, s) in selected.iter().enumerate() {
                print!(
                    "[{:>2}/{}] {} {} ({}) ... ",
                    i + 1,
                    selected.len(),
                    s.year,
                    s.circuit_short_name,
                    s.session_key
                );
                match openf1::fetch_session(s.session_key, false) {
                    Ok(_) => println!("ok"),
                    Err(e) => println!("FAILED: {e}"),
                }
            }
        }
        "replay" => {
            let key: u32 = args
                .get(2)
                .and_then(|s| s.parse().ok())
                .unwrap_or_else(|| {
                    eprintln!("Usage: f1predict replay <session_key>");
                    process::exit(1);
                });
            let (drivers, events, stats) = openf1::load_session(key).unwrap_or_else(|e| {
                eprintln!("Error: {e}");
                process::exit(1);
            });
            let names: HashMap<u16, &str> = drivers
                .iter()
                .map(|d| (d.driver_number, d.name_acronym.as_str()))
                .collect();

            let (feat_count, preds1) = engine::replay(&events);
            let (_, preds2) = engine::replay(&events);
            assert_eq!(preds1, preds2, "GATE FAIL: replay is not reproducible");

            let mid_ts = events[events.len() / 2].ts_ms;
            if let Err(e) = engine::verify_no_future_leakage(&events, mid_ts) {
                eprintln!("GATE FAIL: {e}");
                process::exit(1);
            }

            let battles = eval::extract_battles(&events);
            println!("Session {key} replay OK:");
            println!("  Events loaded:       {}", stats.total_events);
            println!("  Dropped invalid ts:  {}", stats.dropped_invalid_ts);
            println!("  Pair feature rows:   {feat_count}");
            println!("  Ground-truth battles:{}", battles.len());
            println!("  Baseline alerts:     {}", preds1.len());
            println!("  Reproducibility:     PASS");
            println!("  Future-leakage test: PASS (cutoff={mid_ts})");
            println!("\nSample alerts (first 10):");
            for p in preds1.iter().take(10) {
                let c = names.get(&p.chaser).copied().unwrap_or("???");
                let a = names.get(&p.ahead).copied().unwrap_or("???");
                println!(
                    "  ts={} P{:>2} {} -> {} | prob={:.2} | {}",
                    p.ts_ms, p.chaser_pos, c, a, p.probability, p.reason
                );
            }
        }
        "eval" => {
            let limit: usize = args
                .get(2)
                .and_then(|s| s.parse().ok())
                .unwrap_or(usize::MAX);
            let keys: Vec<u32> = cached_session_keys().into_iter().take(limit).collect();
            if keys.is_empty() {
                eprintln!("No cached sessions in data/. Run `fetch-races 30` first.");
                process::exit(1);
            }

            let horizons = [30u16, 60, 90];
            let mut base_scores: Vec<(u16, eval::HorizonScore)> =
                horizons.iter().map(|&h| (h, Default::default())).collect();
            let mut gap_scores: Vec<(u16, eval::HorizonScore)> =
                horizons.iter().map(|&h| (h, Default::default())).collect();
            let mut total_battles = 0usize;
            let mut total_alerts = 0usize;
            let mut loaded_races = 0usize;

            for key in keys {
                let Ok((_, events, _)) = openf1::load_session(key) else {
                    eprintln!("Skipping unreadable session {key}");
                    continue;
                };
                if events.is_empty() {
                    continue;
                }
                let battles = eval::extract_battles(&events);
                let (_, base_preds) = engine::replay(&events);
                let gap_preds = eval::replay_gap_only(&events);

                total_battles += battles.len();
                total_alerts += base_preds.len();
                loaded_races += 1;

                for (h, s) in &mut base_scores {
                    s.add_race(&battles, &base_preds, *h);
                }
                for (h, s) in &mut gap_scores {
                    s.add_race(&battles, &gap_preds, *h);
                }
            }

            println!(
                "Evaluated {loaded_races} races | total battles: {total_battles} ({:.1}/race) | baseline alerts: {total_alerts} ({:.1}/race)",
                total_battles as f64 / loaded_races.max(1) as f64,
                total_alerts as f64 / loaded_races.max(1) as f64
            );
            print_eval_table("Rule Baseline (Section 6.4)", &base_scores, loaded_races);
            print_eval_table("Gap-Only Baseline (Section 8.5)", &gap_scores, loaded_races);
        }
        "export-dataset" => {
            let out_path = args
                .get(2)
                .map(String::as_str)
                .unwrap_or("data/dataset.csv");
            let keys = cached_session_keys();
            if keys.is_empty() {
                eprintln!("No cached sessions in data/.");
                process::exit(1);
            }
            let file = File::create(out_path).unwrap_or_else(|e| {
                eprintln!("Cannot create {out_path}: {e}");
                process::exit(1);
            });
            let mut w = BufWriter::new(file);
            writeln!(
                w,
                "session_key,ts_ms,chaser,ahead,{},y_30,y_60,y_90,y_pass_90",
                model::FEATURE_NAMES.join(",")
            )
            .unwrap();

            let mut total_rows = 0usize;
            for key in &keys {
                let Ok((_, events, _)) = openf1::load_session(*key) else {
                    continue;
                };
                if events.is_empty() {
                    continue;
                }
                let battles = eval::extract_battles(&events);
                let overtakes = eval::extract_overtakes(&events);
                // Index battle timestamps per unordered pair and overtake timestamps per directed (chaser, ahead).
                let mut battle_map: HashMap<(u16, u16), Vec<i64>> = HashMap::new();
                for b in &battles {
                    battle_map.entry(b.pair).or_default().push(b.ts_ms);
                }
                let mut pass_map: HashMap<(u16, u16), Vec<i64>> = HashMap::new();
                for o in &overtakes {
                    pass_map.entry(o.pair).or_default().push(o.ts_ms);
                }

                let mut eng = engine::StreamEngine::new();
                for ev in &events {
                    let (feat, _) = eng.step(ev);
                    let Some(f) = feat else { continue };
                    // Only export eligible upcoming-battle candidates (same domain as eval_ml).
                    if f.lap < 2 || f.safety_car || f.red_flag || f.gap_s < 0.5 || f.gap_s > 2.5 {
                        continue;
                    }
                    let pair = if f.chaser < f.ahead {
                        (f.chaser, f.ahead)
                    } else {
                        (f.ahead, f.chaser)
                    };
                    let has_battle = |horizon_ms: i64| -> u8 {
                        battle_map.get(&pair).map_or(0, |ts| {
                            if ts
                                .iter()
                                .any(|&bt| bt > f.ts_ms && bt <= f.ts_ms + horizon_ms)
                            {
                                1
                            } else {
                                0
                            }
                        })
                    };
                    let has_pass_90: u8 = pass_map.get(&(f.chaser, f.ahead)).map_or(0, |ts| {
                        if ts.iter().any(|&ot| ot > f.ts_ms && ot <= f.ts_ms + 90_000) {
                            1
                        } else {
                            0
                        }
                    });
                    let arr = model::features_to_array(&f);
                    write!(w, "{},{},{},{}", key, f.ts_ms, f.chaser, f.ahead).unwrap();
                    for v in arr {
                        write!(w, ",{v:.5}").unwrap();
                    }
                    writeln!(
                        w,
                        ",{},{},{},{}",
                        has_battle(30_000),
                        has_battle(60_000),
                        has_battle(90_000),
                        has_pass_90
                    )
                    .unwrap();
                    total_rows += 1;
                }
            }
            w.flush().unwrap();
            println!(
                "Exported {total_rows} candidate rows across {} races to {out_path}",
                keys.len()
            );
        }
        "eval-holdout" => {
            let model_path = args
                .get(2)
                .map(String::as_str)
                .unwrap_or("models/battle_model.json");
            let loaded_model = model::BattleModel::load(Path::new(model_path)).unwrap_or_else(|e| {
                eprintln!("Error loading model: {e}");
                process::exit(1);
            });
            let keys = cached_session_keys();
            if keys.len() < 8 {
                eprintln!("Need at least 8 cached races for holdout evaluation.");
                process::exit(1);
            }
            // Untouched last 8 races (matching ml/train.py split).
            let holdout_keys = &keys[keys.len() - 8..];

            let horizons = [30u16, 60, 90];
            let mut ml_scores: Vec<(u16, eval::HorizonScore)> =
                horizons.iter().map(|&h| (h, Default::default())).collect();
            let mut base_scores: Vec<(u16, eval::HorizonScore)> =
                horizons.iter().map(|&h| (h, Default::default())).collect();
            let mut gap_scores: Vec<(u16, eval::HorizonScore)> =
                horizons.iter().map(|&h| (h, Default::default())).collect();

            let mut total_battles = 0usize;
            let mut ml_alerts = 0usize;
            let mut base_alerts = 0usize;

            for &key in holdout_keys {
                let (_, events, _) = openf1::load_session(key).unwrap();
                let battles = eval::extract_battles(&events);
                let (_, ml_preds) = engine::replay_with_model(&events, Some(&loaded_model));
                let (_, base_preds) = engine::replay(&events);
                let gap_preds = eval::replay_gap_only(&events);

                // Reproducibility check with ML model on every holdout race.
                let (_, ml_preds_2) = engine::replay_with_model(&events, Some(&loaded_model));
                assert_eq!(ml_preds, ml_preds_2, "GATE FAIL: ML replay not reproducible");

                total_battles += battles.len();
                ml_alerts += ml_preds.len();
                base_alerts += base_preds.len();

                for (h, s) in &mut ml_scores {
                    s.add_race(&battles, &ml_preds, *h);
                }
                for (h, s) in &mut base_scores {
                    s.add_race(&battles, &base_preds, *h);
                }
                for (h, s) in &mut gap_scores {
                    s.add_race(&battles, &gap_preds, *h);
                }
            }

            // Automated future-leakage test WITH the ML model on first holdout race.
            let (_, sample_events, _) = openf1::load_session(holdout_keys[0]).unwrap();
            let mid_ts = sample_events[sample_events.len() / 2].ts_ms;
            let (_, full_ml) = engine::replay_with_model(&sample_events, Some(&loaded_model));
            let prefix_ml: Vec<_> = full_ml.into_iter().filter(|p| p.ts_ms <= mid_ts).collect();
            let trunc_ev: Vec<_> = sample_events
                .into_iter()
                .filter(|e| e.ts_ms <= mid_ts)
                .collect();
            let (_, trunc_ml) = engine::replay_with_model(&trunc_ev, Some(&loaded_model));
            assert_eq!(prefix_ml, trunc_ml, "GATE FAIL: ML future leakage detected!");

            println!(
                "Holdout ({} untouched races: {:?}) | battles={} ({:.1}/race) | ML alerts={} ({:.1}/race) | Baseline alerts={} ({:.1}/race)",
                holdout_keys.len(),
                holdout_keys,
                total_battles,
                total_battles as f64 / holdout_keys.len() as f64,
                ml_alerts,
                ml_alerts as f64 / holdout_keys.len() as f64,
                base_alerts,
                base_alerts as f64 / holdout_keys.len() as f64
            );
            println!("ML Reproducibility & Future-Leakage Test: PASS");
            print_eval_table(
                &format!("ML Model ({}, thr={:.2})", loaded_model.version, loaded_model.threshold),
                &ml_scores,
                holdout_keys.len(),
            );
            print_eval_table("Rule Baseline (Section 6.4)", &base_scores, holdout_keys.len());
            print_eval_table("Gap-Only Baseline (Section 8.5)", &gap_scores, holdout_keys.len());
        }
        "export-static" => {
            let keys: Vec<u32> = args[2..]
                .iter()
                .filter_map(|s| s.parse::<u32>().ok())
                .collect();
            let keys = if keys.is_empty() {
                vec![7779, 9472, 9558, 10006, 9896, 11436]
            } else {
                keys
            };
            let model_path = Path::new("models/battle_model.json");
            let loaded_model = if model_path.exists() {
                Some(model::BattleModel::load(model_path).unwrap_or_else(|e| {
                    eprintln!("Error loading model: {e}");
                    process::exit(1);
                }))
            } else {
                None
            };
            let pass_model_path = Path::new("models/pass_model.json");
            let loaded_pass_model = if pass_model_path.exists() {
                model::BattleModel::load(pass_model_path).ok()
            } else {
                None
            };
            if let Err(e) =
                server::export_static_site(&keys, loaded_model.as_ref(), loaded_pass_model.as_ref())
            {
                eprintln!("Static export error: {e}");
                process::exit(1);
            }
        }
        "energy-demo" => {
            // Export 1 clean Lap 5 energy/clipping trace for EVERY exported race (2023-2026)
            // so GitHub Pages has Energy & Clipping Radar for all 89 races (~500KB total).
            let demos_dir = Path::new("docs/demos");
            let _ = fs::create_dir_all(demos_dir);
            let sessions_txt = fs::read_to_string(demos_dir.join("sessions.json")).unwrap_or_default();
            let sessions_val: serde_json::Value =
                serde_json::from_str(&sessions_txt).unwrap_or_default();
            let list = sessions_val
                .get("sessions")
                .and_then(|v| v.as_array())
                .cloned()
                .unwrap_or_default();

            let mut exported = Vec::new();
            for (i, item) in list.iter().enumerate() {
                let Some(sk) = item.get("session_key").and_then(|v| v.as_u64()).map(|v| v as u32) else {
                    continue;
                };
                let year = item.get("year").and_then(|v| v.as_u64()).unwrap_or(0);
                let circuit = item.get("circuit").and_then(|v| v.as_str()).unwrap_or("");
                let dir = openf1::session_dir(sk);
                let Ok(d_txt) = fs::read_to_string(dir.join("drivers.json")) else {
                    continue;
                };
                let drivers: Vec<openf1::DriverInfo> =
                    serde_json::from_str(&d_txt).unwrap_or_default();
                let lap = 5u16;
                // Export up to 3 drivers per flagship race (or 1st driver for others) so Driver 1 vs Driver 2 comparison works across 2023-2026.
                let flagship = matches!(
                    sk,
                    7953 | 7779 | 9070 | 9126 | 9141 | 9472 | 9558 | 9598 | 9662 | 9693 | 10014 | 9912 | 9839 | 11234 | 11280 | 11326 | 11361 | 11377 | 11436
                );
                let take_n = if flagship { 3 } else { 1 };
                for d_info in drivers.iter().take(take_n) {
                    let drv = d_info.driver_number;
                    let code = d_info.name_acronym.clone();
                    let colour = d_info.team_colour.clone();

                    let out_file = demos_dir.join(format!("energy_{sk}_{drv}_{lap}.json"));
                    if out_file.exists() {
                        exported.push(serde_json::json!({
                            "session_key": sk, "year": year, "circuit": circuit,
                            "driver": drv, "code": code, "lap": lap
                        }));
                        continue;
                    }
                    match openf1::load_or_fetch_lap_car_data(sk, drv, lap, None) {
                        Ok((s_ms, e_ms, samples)) if samples.len() >= 20 => {
                            let analysis = energy::analyze_lap(
                                sk, drv, code.clone(), colour, lap, s_ms, e_ms, &samples,
                            );
                            println!(
                                "[{:>2}/{}] {} {} {} L{}: max={} km/h | clip={:.1}% | clips={}",
                                i + 1,
                                list.len(),
                                year,
                                circuit,
                                code,
                                lap,
                                analysis.max_speed,
                                analysis.clip_pct,
                                analysis.clips.len()
                            );
                            if let Ok(j) = serde_json::to_string(&analysis) {
                                let _ = fs::write(&out_file, j);
                                exported.push(serde_json::json!({
                                    "session_key": sk, "year": year, "circuit": circuit,
                                    "driver": drv, "code": code, "lap": lap
                                }));
                            }
                        }
                        Ok(_) => eprintln!("[{:>2}/{}] {year} {circuit} {code}: too few samples", i + 1, list.len()),
                        Err(e) => eprintln!("[{:>2}/{}] {year} {circuit} {code}: SKIP ({e})", i + 1, list.len()),
                    }
                    std::thread::sleep(std::time::Duration::from_millis(350));
                }
            }
            if let Ok(j) = serde_json::to_string_pretty(&exported) {
                let _ = fs::write(demos_dir.join("energy_index.json"), j);
            }
            println!("Exported {} static energy traces (2023-2026)", exported.len());
        }
        "serve" => {
            let mut replay_key: Option<u32> = None;
            let mut live_key: Option<u32> = None;
            let mut speed = 15.0f64;
            let mut port = 3000u16;
            let mut model_path = "models/battle_model.json".to_string();

            let mut i = 2;
            while i < args.len() {
                match args[i].as_str() {
                    "--replay" => {
                        i += 1;
                        replay_key = args.get(i).and_then(|s| s.parse().ok());
                    }
                    "--live" => {
                        i += 1;
                        live_key = args.get(i).and_then(|s| s.parse().ok());
                    }
                    "--speed" => {
                        i += 1;
                        if let Some(v) = args.get(i).and_then(|s| s.parse().ok()) {
                            speed = v;
                        }
                    }
                    "--port" => {
                        i += 1;
                        if let Some(v) = args.get(i).and_then(|s| s.parse().ok()) {
                            port = v;
                        }
                    }
                    "--model" => {
                        i += 1;
                        if let Some(v) = args.get(i) {
                            model_path = v.clone();
                        }
                    }
                    _ => {}
                }
                i += 1;
            }

            let mode = match (replay_key, live_key) {
                (Some(k), None) => server::ServeMode::Replay {
                    session_key: k,
                    speed,
                },
                (None, Some(k)) => server::ServeMode::Live { session_key: k },
                (None, None) => {
                    let keys = cached_session_keys();
                    let Some(&first) = keys.first() else {
                        eprintln!("No cached sessions in data/. Specify --live <session_key> or fetch races first.");
                        process::exit(1);
                    };
                    server::ServeMode::Replay {
                        session_key: first,
                        speed,
                    }
                }
                _ => {
                    eprintln!("Specify either --replay <session_key> or --live <session_key>");
                    process::exit(1);
                }
            };
            if let Err(e) = server::run_server(mode, Path::new(&model_path), port) {
                eprintln!("Server error: {e}");
                process::exit(1);
            }
        }
        other => {
            eprintln!("Unknown command: {other}");
            process::exit(1);
        }
    }
}
