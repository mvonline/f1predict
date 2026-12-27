#!/usr/bin/env python3
"""Fetch and cache complete 1950-2026 Formula 1 circuits, race winners,
pole positions, and fastest laps from the public Jolpica/Ergast F1 API
into data/circuits_raw.json.
"""
import json
import os
import time
import urllib.error
import urllib.request

BASE = "https://api.jolpi.ca/ergast/f1"
OUT_PATH = "data/circuits_raw.json"


def fetch_json(url: str, retries: int = 5) -> dict:
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": "f1predict-circuits/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            wait = 2.0 * (attempt + 1)
            if e.code == 429:
                wait = 4.0 * (attempt + 1)
            print(f"  HTTP {e.code} on {url}, retrying in {wait:.1f}s...")
            time.sleep(wait)
        except Exception as e:
            wait = 2.0 * (attempt + 1)
            print(f"  Error {e} on {url}, retrying in {wait:.1f}s...")
            time.sleep(wait)
    raise RuntimeError(f"Failed to fetch {url}")


def fetch_paginated_races(endpoint: str, label: str) -> list:
    races = []
    offset = 0
    limit = 100
    total = None
    while total is None or offset < total:
        url = f"{BASE}/{endpoint}?limit={limit}&offset={offset}"
        data = fetch_json(url)["MRData"]
        total = int(data["total"])
        batch = data["RaceTable"]["Races"]
        races.extend(batch)
        offset += limit
        print(f"  [{label}] fetched {min(offset, total)}/{total} records ({len(races)} races)")
        if offset < total:
            time.sleep(0.35)
    return races


def main():
    os.makedirs("data", exist_ok=True)
    print("Fetching all F1 circuits...")
    circuits = fetch_json(f"{BASE}/circuits.json?limit=100")["MRData"]["CircuitTable"]["Circuits"]
    print(f"  Found {len(circuits)} circuits.")

    print("Fetching all F1 race winners (1950-present)...")
    winners_races = fetch_paginated_races("results/1.json", "winners")

    print("Fetching all F1 pole positions (grid/1)...")
    poles_races = fetch_paginated_races("grid/1/results.json", "poles")

    print("Fetching all F1 fastest laps (fastest/1)...")
    fastest_races = fetch_paginated_races("fastest/1/results.json", "fastest")

    # Index poles & fastest laps by (season, round)
    pole_by_race = {}
    for r in poles_races:
        key = (r["season"], r["round"])
        res = (r.get("Results") or [None])[0]
        if res:
            drv = res["Driver"]
            pole_by_race[key] = {
                "driver": f"{drv['givenName']} {drv['familyName']}",
                "code": drv.get("code") or "",
                "constructor": res["Constructor"]["name"],
            }

    fl_by_race = {}
    for r in fastest_races:
        key = (r["season"], r["round"])
        res = (r.get("Results") or [None])[0]
        if res and res.get("FastestLap"):
            drv = res["Driver"]
            fl = res["FastestLap"]
            fl_by_race[key] = {
                "driver": f"{drv['givenName']} {drv['familyName']}",
                "code": drv.get("code") or "",
                "constructor": res["Constructor"]["name"],
                "time": (fl.get("Time") or {}).get("time") or "",
                "lap": fl.get("lap") or "",
                "avg_speed_kph": (fl.get("AverageSpeed") or {}).get("speed") or "",
            }

    # Group races by circuitId
    races_by_circuit = {}
    for r in winners_races:
        cid = r["Circuit"]["circuitId"]
        key = (r["season"], r["round"])
        res_list = r.get("Results") or []
        if not res_list:
            continue
        # Handle shared drives in 1950s (multiple P1 results in same race)
        winners = []
        for res in res_list:
            drv = res["Driver"]
            winners.append(f"{drv['givenName']} {drv['familyName']}")
        first = res_list[0]
        race_entry = {
            "year": int(r["season"]),
            "round": int(r["round"]),
            "date": r.get("date") or "",
            "raceName": r.get("raceName") or "",
            "winner": " / ".join(dict.fromkeys(winners)),
            "winner_code": first["Driver"].get("code") or "",
            "constructor": first["Constructor"]["name"],
            "grid": first.get("grid") or "",
            "laps": first.get("laps") or "",
            "time": (first.get("Time") or {}).get("time") or first.get("status") or "",
            "pole": pole_by_race.get(key),
            "fastest_lap": fl_by_race.get(key),
        }
        races_by_circuit.setdefault(cid, []).append(race_entry)

    # Sort races newest-first per circuit
    for cid in races_by_circuit:
        races_by_circuit[cid].sort(key=lambda x: (x["year"], x["round"]), reverse=True)

    payload = {
        "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "circuits": circuits,
        "races_by_circuit": races_by_circuit,
    }
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"Saved {OUT_PATH} ({len(circuits)} circuits, {len(winners_races)} GP winners).")


if __name__ == "__main__":
    main()
