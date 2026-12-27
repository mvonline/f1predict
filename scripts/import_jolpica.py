#!/usr/bin/env python3
"""Import historical F1 seasons (e.g. 2018-2022) from the public Jolpica/Ergast API
(https://api.jolpi.ca/ergast/f1/) into our OpenF1 cache format under data/session_<key>/
and register them in data/sessions_index.json.

No login or API key required. Reuses real GPS track.json outlines from existing 2023-2026
sessions whenever the circuit matches.
"""
import argparse
import glob
import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

BASE = "https://api.jolpi.ca/ergast/f1"

CONSTRUCTOR_COLOR = {
    "red_bull": "3671C6",
    "ferrari": "E80020",
    "mercedes": "27F4D2",
    "mclaren": "FF8000",
    "aston_martin": "229971",
    "racing_point": "F596C8",
    "force_india": "F596C8",
    "alpine": "0093CC",
    "renault": "FFF500",
    "alphatauri": "5E8FAA",
    "toro_rosso": "469BFF",
    "rb": "6692FF",
    "williams": "64C4FF",
    "haas": "B6BABD",
    "alfa": "C92D4B",
    "sauber": "52E252",
}

# Map Jolpica circuitId -> substring matching our cached 2023-2026 circuit_short_name
CIRCUIT_TRACK_ALIAS = {
    "bahrain": "sakhir",
    "jeddah": "jeddah",
    "albert_park": "melbourne",
    "imola": "imola",
    "miami": "miami",
    "catalunya": "catalunya",
    "monaco": "monte carlo",
    "baku": "baku",
    "villeneuve": "montreal",
    "silverstone": "silverstone",
    "red_bull_ring": "spielberg",
    "hungaroring": "hungaroring",
    "spa": "spa-francorchamps",
    "zandvoort": "zandvoort",
    "monza": "monza",
    "marina_bay": "singapore",
    "suzuka": "suzuka",
    "americas": "austin",
    "rodriguez": "mexico city",
    "interlagos": "interlagos",
    "yas_marina": "yas marina",
    "losail": "lusail",
    "shanghai": "shanghai",
    "vegas": "las vegas",
}


def fetch_json(url: str, sleep_s: float = 0.35):
    for attempt in range(6):
        time.sleep(sleep_s)
        req = urllib.request.Request(url, headers={"User-Agent": "f1predict-open-telemetry/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = min(30, 3 * (attempt + 1))
                print(f"    [429] rate limited, waiting {wait}s...", flush=True)
                time.sleep(wait)
                continue
            raise
        except Exception:
            if attempt == 5:
                raise
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}")


def parse_lap_time_s(t_str: str) -> float | None:
    if not t_str:
        return None
    parts = t_str.strip().split(":")
    try:
        if len(parts) == 2:
            return int(parts[0]) * 60.0 + float(parts[1])
        return float(parts[0])
    except ValueError:
        return None


def iso_utc(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f+00:00")


def build_track_lookup() -> dict[str, str]:
    """Map lowercase circuit_short_name -> path to cached track.json."""
    lookup = {}
    if not os.path.exists("data/sessions_index.json"):
        return lookup
    with open("data/sessions_index.json") as f:
        idx = json.load(f)
    for s in idx:
        sk = s["session_key"]
        tp = f"data/session_{sk}/track.json"
        if os.path.exists(tp) and os.path.getsize(tp) > 50:
            name = (s.get("circuit_short_name") or "").lower()
            if name and name not in lookup:
                lookup[name] = tp
    return lookup


def find_track_path(circuit_id: str, circuit_name: str, lookup: dict[str, str]) -> str | None:
    alias = CIRCUIT_TRACK_ALIAS.get(circuit_id.lower())
    if alias:
        if alias in lookup:
            return lookup[alias]
        for k, p in lookup.items():
            if alias in k or k in alias:
                return p
    cn = circuit_name.lower()
    for k, p in lookup.items():
        if k in cn or cn in k:
            return p
    return None


def import_race(year: int, rnd: int, track_lookup: dict[str, str], force: bool = False):
    sk = year * 100 + rnd
    out_dir = f"data/session_{sk}"
    if not force and os.path.exists(f"{out_dir}/intervals.json") and os.path.exists(f"{out_dir}/drivers.json"):
        return sk, None, None, True

    # 1. Results (drivers, grid, date, circuit)
    res_data = fetch_json(f"{BASE}/{year}/{rnd}/results.json?limit=50")
    races = res_data["MRData"]["RaceTable"]["Races"]
    if not races:
        return None
    race = races[0]
    circuit = race["Circuit"]
    circuit_id = circuit.get("circuitId", "")
    loc = circuit.get("Location", {})
    circuit_short = loc.get("locality") or circuit.get("circuitName") or f"Round {rnd}"
    country = loc.get("country") or ""
    date_str = race.get("date", f"{year}-06-01")
    time_str = (race.get("time") or "14:00:00Z").replace("Z", "+00:00")
    try:
        t0 = datetime.fromisoformat(f"{date_str}T{time_str}")
    except ValueError:
        t0 = datetime(year, 6, 1, 14, 0, 0, tzinfo=timezone.utc)

    print(f"  [load] {year} R{rnd:02d} {circuit_short} ({country}) -> sk={sk} ...", flush=True)

    drv_id_to_num = {}
    drivers_out = []
    grid_pos = {}
    max_laps_completed = 0
    for r in race.get("Results", []):
        num = int(r["number"])
        drv = r["Driver"]
        cons = r["Constructor"]
        did = drv["driverId"]
        drv_id_to_num[did] = num
        code = drv.get("code") or drv.get("familyName", "DRV")[:3].upper()
        col = CONSTRUCTOR_COLOR.get(cons.get("constructorId", ""), "888888")
        drivers_out.append({
            "session_key": sk,
            "driver_number": num,
            "name_acronym": code,
            "full_name": f"{drv.get('givenName', '')} {drv.get('familyName', '')}".strip(),
            "team_name": cons.get("name", ""),
            "team_colour": col,
        })
        g = int(r.get("grid") or 0)
        if 1 <= g <= 22:
            grid_pos[num] = g
        max_laps_completed = max(max_laps_completed, int(r.get("laps") or 0))

    # 2. Pit stops
    pit_laps_by_drv: dict[int, list[int]] = {}
    try:
        pit_data = fetch_json(f"{BASE}/{year}/{rnd}/pitstops.json?limit=100")
        praces = pit_data["MRData"]["RaceTable"]["Races"]
        if praces:
            for ps in praces[0].get("PitStops", []):
                num = drv_id_to_num.get(ps["driverId"])
                if num is not None:
                    pit_laps_by_drv.setdefault(num, []).append(int(ps["lap"]))
    except Exception as e:
        print(f"    [warn] pitstops unavailable: {e}")

    # 3. All laps (paginated by 100 timings)
    laps_by_num: dict[int, list[dict]] = {}
    offset = 0
    total = 1
    while offset < total:
        ld = fetch_json(f"{BASE}/{year}/{rnd}/laps.json?limit=100&offset={offset}")
        mr = ld["MRData"]
        total = int(mr.get("total") or 0)
        lraces = mr["RaceTable"]["Races"]
        if not lraces:
            break
        for lp in lraces[0].get("Laps", []):
            lnum = int(lp["number"])
            laps_by_num.setdefault(lnum, []).extend(lp.get("Timings", []))
        offset += 100

    # Build causal laps.json, position.json, intervals.json from cumulative lap times
    laps_out = []
    pos_out = []
    intervals_out = []

    # Initial grid positions at t0
    t0_iso = iso_utc(t0)
    for num, g in grid_pos.items():
        pos_out.append({"date": t0_iso, "session_key": sk, "driver_number": num, "position": g})

    cum_s: dict[int, float] = {}
    last_lap_by_drv: dict[int, int] = {}
    prev_state_by_drv: dict[int, tuple[float, float, float]] = {}  # drv -> (end_s, gap, itv)

    for lnum in sorted(laps_by_num.keys()):
        timings = laps_by_num[lnum]
        # Compute cumulative crossing time for every driver on this lap
        lap_entries = []
        for t in timings:
            num = drv_id_to_num.get(t["driverId"])
            if num is None:
                continue
            dur = parse_lap_time_s(t.get("time"))
            if dur is None or dur <= 0:
                continue
            start_s = cum_s.get(num, 0.0)
            end_s = start_s + dur
            cum_s[num] = end_s
            last_lap_by_drv[num] = lnum
            pos = int(t["position"])
            pit_laps = pit_laps_by_drv.get(num, [])
            is_pit_out = (lnum - 1) in pit_laps
            laps_out.append({
                "session_key": sk,
                "driver_number": num,
                "lap_number": lnum,
                "date_start": iso_utc(t0 + timedelta(seconds=start_s)),
                "lap_duration": round(dur, 3),
                "is_pit_out_lap": is_pit_out,
            })
            lap_entries.append((pos, num, end_s))

        lap_entries.sort(key=lambda x: x[0])
        if not lap_entries:
            continue
        leader_end = lap_entries[0][2]
        prev_end = leader_end
        for pos, num, end_s in lap_entries:
            ts = iso_utc(t0 + timedelta(seconds=end_s))
            pos_out.append({"date": ts, "session_key": sk, "driver_number": num, "position": pos})
            gap = round(max(0.0, end_s - leader_end), 3)
            itv = 0.0 if pos == 1 else round(max(0.0, end_s - prev_end), 3)
            prev_end = end_s
            # Emit 4 intermediate interpolated interval ticks per lap so 15s/30s/60s closing rates work smoothly
            if num in prev_state_by_drv:
                p_end, p_gap, p_itv = prev_state_by_drv[num]
                dt = end_s - p_end
                if 20.0 <= dt <= 240.0:
                    for k in (1, 2, 3, 4):
                        frac = k / 5.0
                        intervals_out.append({
                            "date": iso_utc(t0 + timedelta(seconds=p_end + dt * frac)),
                            "session_key": sk,
                            "driver_number": num,
                            "gap_to_leader": round(p_gap + (gap - p_gap) * frac, 3),
                            "interval": round(p_itv + (itv - p_itv) * frac, 3),
                        })
            prev_state_by_drv[num] = (end_s, gap, itv)
            intervals_out.append({
                "date": ts,
                "session_key": sk,
                "driver_number": num,
                "gap_to_leader": gap,
                "interval": itv,
            })

    # 4. Stints derived from pit stops (compound UNKNOWN since Ergast/Jolpica has no compound)
    stints_out = []
    for d in drivers_out:
        num = d["driver_number"]
        end_l = last_lap_by_drv.get(num, max_laps_completed)
        if end_l <= 0:
            continue
        pits = sorted(set(l for l in pit_laps_by_drv.get(num, []) if 1 <= l < end_l))
        cur_start = 1
        st_num = 1
        for pl in pits:
            stints_out.append({
                "session_key": sk, "stint_number": st_num, "driver_number": num,
                "lap_start": cur_start, "lap_end": pl, "compound": "UNKNOWN", "tyre_age_at_start": 0,
            })
            cur_start = pl + 1
            st_num += 1
        stints_out.append({
            "session_key": sk, "stint_number": st_num, "driver_number": num,
            "lap_start": cur_start, "lap_end": end_l, "compound": "UNKNOWN", "tyre_age_at_start": 0,
        })

    pos_out.sort(key=lambda x: x["date"])
    intervals_out.sort(key=lambda x: x["date"])

    os.makedirs(out_dir, exist_ok=True)
    with open(f"{out_dir}/drivers.json", "w") as f:
        json.dump(drivers_out, f)
    with open(f"{out_dir}/laps.json", "w") as f:
        json.dump(laps_out, f)
    with open(f"{out_dir}/position.json", "w") as f:
        json.dump(pos_out, f)
    with open(f"{out_dir}/intervals.json", "w") as f:
        json.dump(intervals_out, f)
    with open(f"{out_dir}/stints.json", "w") as f:
        json.dump(stints_out, f)
    with open(f"{out_dir}/pit.json", "w") as f:
        json.dump([], f)
    with open(f"{out_dir}/race_control.json", "w") as f:
        json.dump([], f)

    # Reuse real GPS track outline if available
    tp = find_track_path(circuit_id, circuit_short, track_lookup)
    if tp:
        with open(tp) as src, open(f"{out_dir}/track.json", "w") as dst:
            dst.write(src.read())
    else:
        with open(f"{out_dir}/track.json", "w") as dst:
            json.dump([], dst)

    print(
        f"    [ok] sk={sk}: {len(drivers_out)} drv, {len(laps_out)} laps, "
        f"{len(intervals_out)} itv, track={'YES' if tp else 'no'}",
        flush=True,
    )
    return sk, circuit_short, country, False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--years", nargs="+", type=int, default=[2021, 2022])
    ap.add_argument("--rounds", nargs="+", type=int, default=None)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    track_lookup = build_track_lookup()
    idx_path = "data/sessions_index.json"
    with open(idx_path) as f:
        index = json.load(f)
    by_sk = {s["session_key"]: s for s in index}

    imported = 0
    for yr in args.years:
        sched = fetch_json(f"{BASE}/{yr}.json?limit=50")
        races = sched["MRData"]["RaceTable"]["Races"]
        for r in races:
            rnd = int(r["round"])
            if args.rounds and rnd not in args.rounds:
                continue
            try:
                res = import_race(yr, rnd, track_lookup, force=args.force)
                if not res:
                    continue
                sk, circuit_short, country, skipped = res
                if not skipped and circuit_short:
                    by_sk[sk] = {
                        "session_key": sk,
                        "year": yr,
                        "circuit_short_name": circuit_short,
                        "country_name": country,
                        "is_cancelled": False,
                    }
                    # Persist index after every race so progress is never lost
                    merged = sorted(by_sk.values(), key=lambda x: (x["year"], x["session_key"]))
                    with open(idx_path, "w") as f:
                        json.dump(merged, f)
                imported += 1
            except Exception as e:
                print(f"  [err] {yr} R{rnd:02d}: {e}", flush=True)

    print(f"Done! Imported/verified {imported} races. sessions_index.json now has {len(by_sk)} entries.")


if __name__ == "__main__":
    main()
