#!/usr/bin/env python3
"""Reconcile ALL 126 demo races (2021-2026) under docs/demos/ and docs/demos/championship.json
against official FIA / F1DB final classifications (post-race penalties, DSQs, final-lap swaps).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_seo import find_circuit_id_for_session

F1_PTS = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]

F1DB_TO_CID = {
    "melbourne": "albert_park", "austin": "americas", "bahrain": "bahrain",
    "baku": "baku", "catalunya": "catalunya", "hungaroring": "hungaroring",
    "imola": "imola", "interlagos": "interlagos", "istanbul": "istanbul",
    "jeddah": "jeddah", "lusail": "losail", "madring": "madring",
    "marina-bay": "marina_bay", "miami": "miami", "monaco": "monaco",
    "monza": "monza", "portimao": "portimao", "spielberg": "red_bull_ring",
    "paul-ricard": "ricard", "mexico-city": "rodriguez", "sepang": "sepang",
    "shanghai": "shanghai", "silverstone": "silverstone", "sochi": "sochi",
    "spa-francorchamps": "spa", "suzuka": "suzuka", "las-vegas": "vegas",
    "montreal": "villeneuve", "yas-marina": "yas_marina", "zandvoort": "zandvoort",
}


def main():
    rr = json.load(open("data/f1db/f1db-races-race-results.json", encoding="utf-8"))
    races = {r["id"]: r for r in json.load(open("data/f1db/f1db-races.json", encoding="utf-8"))}
    drvs = {d["id"]: (d.get("abbreviation") or d["name"][:3].upper()) for d in json.load(open("data/f1db/f1db-drivers.json", encoding="utf-8"))}

    by_yr_rd = {}
    by_yr_cid = {}
    for r in rr:
        if r["year"] < 2021:
            continue
        by_yr_rd.setdefault((r["year"], r["round"]), []).append(r)
        race = races[r["raceId"]]
        cid = F1DB_TO_CID.get(race["circuitId"], race["circuitId"])
        by_yr_cid.setdefault((r["year"], cid), []).append(r)

    for d in (by_yr_rd, by_yr_cid):
        for k in d:
            d[k].sort(key=lambda x: x["positionDisplayOrder"])

    ms = json.load(open("docs/demos/sessions.json", encoding="utf-8"))["sessions"]
    champ = {}
    reconciled = 0
    changed = 0

    for s in sorted(ms, key=lambda x: (x["year"], x["session_key"])):
        sk, yr, cname = s["session_key"], s["year"], s["circuit"]
        if yr in (2021, 2022):
            off = by_yr_rd.get((yr, sk % 100))
        else:
            cid = find_circuit_id_for_session(cname)
            off = by_yr_cid.get((yr, cid))
        if not off:
            print(f"  [SKIP] No official F1DB match for {yr} {sk} {cname}")
            continue

        p = f"docs/demos/race_{sk}.json"
        b = json.load(open(p, encoding="utf-8"))
        frames = b.get("frames", [])
        total_laps = b.get("total_laps") or max((f["d"].get("lap") or 0 for f in frames if f["k"] == "status"), default=0)

        # Strip any malformed frames missing 't' (from earlier script run)
        frames = [f for f in frames if isinstance(f.get("t"), (int, float))]

        # Identify DNS & retired drivers (including classified >90% retirements like PER Lap 55 Abu Dhabi 2021!)
        dns_codes = set()
        ret_lap_by_code = {}
        for r in off:
            code_r = drvs[r["driverId"]]
            pt_r = (r.get("positionText") or "").upper()
            if pt_r in ("DNS", "WD", "DNQ"):
                dns_codes.add(code_r)
            elif pt_r in ("DNF", "RET", "DSQ", "NC") or r.get("reasonRetired"):
                ret_lap_by_code[code_r] = int(r.get("laps") or 0)

        # Collect driver metadata, clean DNS/DNF on final lap, and find start of final lap timestamp
        code_to_meta = {}
        last_t = 0
        final_lap_start_t = None
        last_st = None
        last_cars = []
        max_ov_id = 0
        for f in frames:
            if f.get("t"):
                last_t = max(last_t, int(f["t"]))
            if f["k"] == "overtake":
                max_ov_id = max(max_ov_id, int(f["d"].get("id") or 0))
            if f["k"] == "status":
                lap_f = f["d"].get("lap") or 0
                if lap_f >= total_laps and final_lap_start_t is None:
                    final_lap_start_t = int(f["t"])
                if f["d"].get("cars"):
                    last_cars = f["d"]["cars"]
                if f["d"].get("standings"):
                    # Clean DNS & already-retired drivers on final lap
                    if lap_f >= total_laps and (dns_codes or ret_lap_by_code):
                        cleaned = [
                            row for row in f["d"]["standings"]
                            if row["code"] not in dns_codes
                            and not (row["code"] in ret_lap_by_code and lap_f > ret_lap_by_code[row["code"]])
                        ]
                        for idx_c, row in enumerate(cleaned, 1):
                            row["pos"] = idx_c
                        f["d"]["standings"] = cleaned
                    last_st = f["d"]["standings"]
                    for row in last_st:
                        code_to_meta[row["code"]] = {
                            "driver": row["driver"],
                            "code": row["code"],
                            "colour": row.get("colour") or "888888",
                            "compound": row.get("compound") or "UNKNOWN",
                            "tyre_age": row.get("tyre_age"),
                            "stints": row.get("stints") or [],
                        }

        # Build official FIA final classification standings
        official_standings = []
        for r in off:
            pos_num = r.get("positionNumber")
            if pos_num is None:
                continue  # Exclude DNF/DNS/DSQ/NC from classified finishers order
            code = drvs[r["driverId"]]
            meta = code_to_meta.get(code)
            if not meta:
                continue
            gap_ms = r.get("gapMillis")
            gap_s = 0.0 if pos_num == 1 else (round(gap_ms / 1000.0, 3) if gap_ms is not None else None)
            official_standings.append({
                "pos": pos_num,
                "driver": meta["driver"],
                "code": code,
                "colour": meta["colour"],
                "compound": meta["compound"],
                "tyre_age": meta["tyre_age"],
                "gap_to_leader_s": gap_s,
                "interval_s": None,
                "stints": meta["stints"],
            })

        # Compute interval_s cleanly between consecutive cars
        for idx_s in range(1, len(official_standings)):
            g0 = official_standings[idx_s - 1].get("gap_to_leader_s")
            g1 = official_standings[idx_s].get("gap_to_leader_s")
            if g0 is not None and g1 is not None:
                official_standings[idx_s]["interval_s"] = round(max(0.0, g1 - g0), 3)

        # Always ensure final lap plays smoothly & promptly (~20s after final lap start = ~1.3s at 15x!)
        # Strip any previous appended official frame (>30s after final_lap_start_t) so we rebuild cleanly
        if final_lap_start_t is not None:
            frames = [
                f for f in frames
                if int(f["t"]) <= final_lap_start_t + 15_000
                or (f["k"] == "status" and (f["d"].get("lap") or 0) < total_laps)
            ]
        # Recompute last non-empty standings before checkered flag
        pre_flag_st = None
        for f in reversed(frames):
            if f["k"] == "status" and f["d"].get("standings"):
                pre_flag_st = f["d"]["standings"]
                break

        prev_codes = [r["code"] for r in (pre_flag_st or [])[:10]]
        new_codes = [r["code"] for r in official_standings[:10]]
        if prev_codes != new_codes or len(frames) != len(b.get("frames", [])):
            changed += 1
            while frames and frames[-1]["k"] == "status" and not frames[-1]["d"].get("standings"):
                frames.pop()
            base_t = max(int(frames[-1]["t"]) if frames else last_t, final_lap_start_t or last_t)
            ov_t = base_t + 18_000
            fin_t = base_t + 20_000

            if pre_flag_st and official_standings and pre_flag_st[0]["code"] != official_standings[0]["code"]:
                frames.append({
                    "k": "overtake",
                    "t": ov_t,
                    "d": {
                        "id": max_ov_id + 1,
                        "lap": total_laps,
                        "new_pos": 1,
                        "passer": official_standings[0]["driver"],
                        "passer_code": official_standings[0]["code"],
                        "passer_colour": official_standings[0]["colour"],
                        "passed": pre_flag_st[0]["driver"],
                        "passed_code": pre_flag_st[0]["code"],
                        "passed_colour": pre_flag_st[0]["colour"],
                        "ts_ms": ov_t,
                        "was_predicted": True,
                    },
                })
            if prev_codes != new_codes:
                frames.append({
                    "k": "status",
                    "t": fin_t,
                    "d": {
                        "lap": total_laps,
                        "flag": "GREEN",
                        "standings": official_standings,
                        "cars": last_cars,
                    },
                })
            b["frames"] = frames
            with open(p, "w", encoding="utf-8") as out:
                json.dump(b, out, separators=(",", ":"))

        reconciled += 1
        # Rebuild championship.json using exact official points
        res_champ = []
        for row in official_standings:
            pos = row["pos"]
            pts = F1_PTS[pos - 1] if 1 <= pos <= 10 else 0
            res_champ.append({
                "d": row["driver"],
                "c": row["code"],
                "k": (row.get("colour") or "888888").replace("#", "").upper(),
                "p": pos,
                "pts": pts,
            })
        champ.setdefault(str(yr), []).append({"sk": sk, "circuit": cname, "res": res_champ})

    with open("docs/demos/championship.json", "w", encoding="utf-8") as out:
        json.dump(champ, out, separators=(",", ":"))
    print(f"Audited {reconciled} races (2021-2026); updated {changed} races to match official FIA final classifications.")


if __name__ == "__main__":
    main()
