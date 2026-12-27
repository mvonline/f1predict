#!/usr/bin/env python3
"""Import historical F1 seasons (2018-2022) via FastF1 into our OpenF1 cache format
under data/session_<key>/ and register them in data/sessions_index.json.

Once imported, `./target/release/f1predict export-static --all` exports them identically
to 2023-2026 races (same causal ML Battle Radar, Undercut Radar, Track Radar, etc.).
"""
import argparse
import json
import math
import os
import sys
from datetime import datetime, timedelta, timezone

import fastf1
import fastf1.api
import pandas as pd


def iso_utc(dt: datetime) -> str:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%S.%f+00:00")


def parse_gap_val(v):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return None
    s = str(v).strip()
    if not s or s.upper().endswith("L") or "LAP" in s.upper():
        return s if s else None
    s = s.lstrip("+")
    try:
        return round(float(s), 3)
    except ValueError:
        return None


def import_race(year: int, rnd: int, event_name: str, country: str, location: str, force: bool = False):
    sk = year * 100 + rnd
    out_dir = f"data/session_{sk}"
    if not force and os.path.exists(f"{out_dir}/intervals.json") and os.path.exists(f"{out_dir}/track.json"):
        print(f"  [skip] {year} R{rnd:02d} {location} (sk={sk}) already cached")
        return sk, location, country

    print(f"  [load] {year} R{rnd:02d} {location} ({country}) -> sk={sk} ...", flush=True)
    sess = fastf1.get_session(year, rnd, "R")
    sess.load(laps=True, telemetry=True, weather=False, messages=True)

    # Determine session zero timestamp (UTC)
    t0_dt = sess.t0_date
    if pd.isna(t0_dt):
        t0_dt = sess.date
    if isinstance(t0_dt, pd.Timestamp):
        t0_dt = t0_dt.to_pydatetime()
    if t0_dt.tzinfo is None:
        t0_dt = t0_dt.replace(tzinfo=timezone.utc)

    def td_to_iso(td) -> str | None:
        if pd.isna(td):
            return None
        if isinstance(td, pd.Timedelta):
            sec = td.total_seconds()
        elif isinstance(td, timedelta):
            sec = td.total_seconds()
        else:
            return None
        return iso_utc(t0_dt + timedelta(seconds=sec))

    os.makedirs(out_dir, exist_ok=True)

    # 1. drivers.json
    drivers = []
    if sess.results is not None and not sess.results.empty:
        for _, row in sess.results.iterrows():
            try:
                num = int(row["DriverNumber"])
            except Exception:
                continue
            code = str(row.get("Abbreviation") or f"D{num}")
            col = str(row.get("TeamColor") or "888888").replace("#", "").strip()
            if not col or col.lower() == "nan":
                col = "888888"
            drivers.append({
                "session_key": sk,
                "driver_number": num,
                "name_acronym": code,
                "full_name": str(row.get("FullName") or code),
                "team_name": str(row.get("TeamName") or ""),
                "team_colour": col,
            })
    with open(f"{out_dir}/drivers.json", "w") as f:
        json.dump(drivers, f)

    # 2. laps.json & stints.json & position.json (from laps)
    laps_out = []
    pos_out = []
    stint_groups = {}  # (drv, stint_num) -> {lap_start, lap_end, compound, age_start}

    laps_df = sess.laps
    if laps_df is not None and not laps_df.empty:
        # Initial grid positions right before Lap 1 start
        first_ts = None
        for _, lr in laps_df.iterrows():
            ts = td_to_iso(lr.get("LapStartTime"))
            if ts and (first_ts is None or ts < first_ts):
                first_ts = ts
        if first_ts and sess.results is not None and not sess.results.empty:
            for _, row in sess.results.iterrows():
                try:
                    num = int(row["DriverNumber"])
                    gp = int(row["GridPosition"])
                except Exception:
                    continue
                if 1 <= gp <= 22:
                    pos_out.append({"date": first_ts, "session_key": sk, "driver_number": num, "position": gp})

        for _, lr in laps_df.iterrows():
            try:
                num = int(lr["DriverNumber"])
                lnum = int(lr["LapNumber"])
            except Exception:
                continue
            date_start = td_to_iso(lr.get("LapStartTime"))
            lt = lr.get("LapTime")
            lap_dur = round(lt.total_seconds(), 3) if pd.notna(lt) else None
            is_pit_out = bool(pd.notna(lr.get("PitOutTime")))
            laps_out.append({
                "session_key": sk,
                "driver_number": num,
                "lap_number": lnum,
                "date_start": date_start,
                "lap_duration": lap_dur,
                "is_pit_out_lap": is_pit_out,
            })
            # Position at lap completion
            comp_ts = td_to_iso(lr.get("Time"))
            pos_val = lr.get("Position")
            if comp_ts and pd.notna(pos_val):
                try:
                    p_int = int(pos_val)
                    if 1 <= p_int <= 22:
                        pos_out.append({"date": comp_ts, "session_key": sk, "driver_number": num, "position": p_int})
                except Exception:
                    pass
            # Stints
            st_num = lr.get("Stint")
            comp = str(lr.get("Compound") or "UNKNOWN").upper()
            if comp == "NAN" or not comp:
                comp = "UNKNOWN"
            if pd.notna(st_num):
                st_i = int(st_num)
                key = (num, st_i)
                tyre_life = int(lr["TyreLife"]) if pd.notna(lr.get("TyreLife")) else 1
                if key not in stint_groups:
                    stint_groups[key] = {
                        "session_key": sk,
                        "stint_number": st_i,
                        "driver_number": num,
                        "lap_start": lnum,
                        "lap_end": lnum,
                        "compound": comp,
                        "tyre_age_at_start": max(0, tyre_life - 1),
                    }
                else:
                    g = stint_groups[key]
                    if lnum < g["lap_start"]:
                        g["lap_start"] = lnum
                        g["tyre_age_at_start"] = max(0, tyre_life - 1)
                    if lnum > g["lap_end"]:
                        g["lap_end"] = lnum
                    if g["compound"] == "UNKNOWN" and comp != "UNKNOWN":
                        g["compound"] = comp

    pos_out.sort(key=lambda x: x["date"])
    with open(f"{out_dir}/laps.json", "w") as f:
        json.dump(laps_out, f)
    with open(f"{out_dir}/stints.json", "w") as f:
        json.dump(list(stint_groups.values()), f)
    with open(f"{out_dir}/pit.json", "w") as f:
        json.dump([], f)

    # 3. race_control.json
    rc_out = []
    rcm = sess.race_control_messages
    if rcm is not None and not rcm.empty:
        for _, r in rcm.iterrows():
            dt = r.get("Time")
            if pd.isna(dt):
                continue
            if isinstance(dt, pd.Timestamp):
                ts = iso_utc(dt.to_pydatetime())
            else:
                ts = td_to_iso(dt)
            if not ts:
                continue
            rc_out.append({
                "session_key": sk,
                "date": ts,
                "category": str(r.get("Category") or "Other"),
                "flag": None if pd.isna(r.get("Flag")) else str(r.get("Flag")),
                "scope": None if pd.isna(r.get("Scope")) else str(r.get("Scope")),
                "message": str(r.get("Message") or ""),
            })
    with open(f"{out_dir}/race_control.json", "w") as f:
        json.dump(rc_out, f)

    # 4. intervals.json + finer position updates from F1 Live Timing stream_data
    intervals_out = []
    try:
        _, stream_df = fastf1.api.timing_data(sess.api_path)
        if stream_df is not None and not stream_df.empty:
            for _, sr in stream_df.iterrows():
                ts = td_to_iso(sr.get("Time"))
                if not ts:
                    continue
                try:
                    num = int(sr["Driver"])
                except Exception:
                    continue
                gap = parse_gap_val(sr.get("GapToLeader"))
                itv = parse_gap_val(sr.get("IntervalToPositionAhead"))
                pos_s = sr.get("Position")
                if pd.notna(pos_s):
                    try:
                        p_i = int(pos_s)
                        if 1 <= p_i <= 22:
                            pos_out.append({"date": ts, "session_key": sk, "driver_number": num, "position": p_i})
                    except Exception:
                        pass
                if gap is not None or itv is not None:
                    intervals_out.append({
                        "date": ts,
                        "session_key": sk,
                        "driver_number": num,
                        "gap_to_leader": gap,
                        "interval": itv,
                    })
    except Exception as e:
        print(f"    [warn] timing_data fallback for sk={sk}: {e}")

    pos_out.sort(key=lambda x: x["date"])
    intervals_out.sort(key=lambda x: x["date"])
    with open(f"{out_dir}/position.json", "w") as f:
        json.dump(pos_out, f)
    with open(f"{out_dir}/intervals.json", "w") as f:
        json.dump(intervals_out, f)

    # 5. track.json (normalized 0..1 1-lap GPS outline from fastest lap)
    track_pts = []
    try:
        fl = sess.laps.pick_fastest()
        pos_df = fl.get_pos_data() if fl is not None else None
        if pos_df is not None and not pos_df.empty:
            xs = pos_df["X"].astype(float).tolist()
            ys = pos_df["Y"].astype(float).tolist()
            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)
            span = max(max_x - min_x, max_y - min_y, 1.0)
            stride = max(1, len(xs) // 320)
            for i in range(0, len(xs), stride):
                track_pts.append({
                    "x": round((xs[i] - min_x) / span, 5),
                    "y": round(1.0 - (ys[i] - min_y) / span, 5),
                })
    except Exception as e:
        print(f"    [warn] track.json failed for sk={sk}: {e}")
    with open(f"{out_dir}/track.json", "w") as f:
        json.dump(track_pts, f)

    print(
        f"    [ok] sk={sk}: {len(drivers)} drv, {len(laps_out)} laps, {len(intervals_out)} itv, "
        f"{len(pos_out)} pos, {len(track_pts)} track pts",
        flush=True,
    )
    return sk, location, country


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--years", nargs="+", type=int, default=[2021, 2022])
    ap.add_argument("--rounds", nargs="+", type=int, default=None, help="Optional subset of round numbers")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    os.makedirs("data/fastf1_cache", exist_ok=True)
    fastf1.Cache.enable_cache("data/fastf1_cache")

    idx_path = "data/sessions_index.json"
    with open(idx_path) as f:
        index = json.load(f)
    by_sk = {s["session_key"]: s for s in index}

    imported = 0
    for yr in args.years:
        sched = fastf1.get_event_schedule(yr)
        for _, ev in sched.iterrows():
            rnd = int(ev.get("RoundNumber") or 0)
            if rnd <= 0:
                continue
            if args.rounds and rnd not in args.rounds:
                continue
            loc = str(ev.get("Location") or ev.get("EventName") or f"Round {rnd}")
            country = str(ev.get("Country") or "")
            ev_name = str(ev.get("EventName") or loc)
            try:
                sk, circuit, ctry = import_race(yr, rnd, ev_name, country, loc, force=args.force)
                by_sk[sk] = {
                    "session_key": sk,
                    "year": yr,
                    "circuit_short_name": circuit,
                    "country_name": ctry,
                    "is_cancelled": False,
                }
                imported += 1
            except Exception as e:
                print(f"  [err] {yr} R{rnd:02d} {loc}: {e}", flush=True)

    merged = sorted(by_sk.values(), key=lambda x: (x["year"], x["session_key"]))
    with open(idx_path, "w") as f:
        json.dump(merged, f)
    print(f"Done! Imported/verified {imported} races. sessions_index.json now has {len(merged)} entries.")


if __name__ == "__main__":
    main()
