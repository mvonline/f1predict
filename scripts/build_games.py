#!/usr/bin/env python3
"""Generate the F1 Battle Radar Games Arcade under docs/games/:
- docs/games/games_data.json (Real 1950-2026 F1DB drivers, constructor paths, teammates,
  world champions, chassis/engines, GP winners, and real GPS circuit outlines)
- docs/games/index.html (10 interactive F1 mini-games, full-width responsive 1640px)
"""
import html
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import THEME_HEAD, CF_BEACON, GAME_COUNT, nav_bar as shared_nav_bar
from pit_scenarios_data import PIT_SCENARIOS
from extra_games_data import RADIO_QUOTES, STEWARD_CASES, SOUND_QUIZ_CLIPS, CONNECTIONS_BOARDS, CORNER_QUIZ, TYRE_QUIZ, LIVERY_QUIZ, FANTASY_2026

BASE_URL = "https://f1predict.vafa.one"
F1DB = "data/f1db"

# CF_BEACON imported from site_layout

CIRCUIT_SESSION_MATCH = {
    "albert-park": ["melbourne"], "americas": ["austin"], "bahrain": ["sakhir"],
    "baku": ["baku"], "catalunya": ["catalunya", "barcelona"], "hungaroring": ["hungaroring", "budapest"],
    "imola": ["imola"], "interlagos": ["interlagos", "são paulo", "sao paulo"], "istanbul": ["istanbul"],
    "jeddah": ["jeddah"], "losail": ["lusail", "losail"], "madring": ["madring"],
    "marina-bay": ["singapore", "marina bay"], "miami": ["miami"],
    "monaco": ["monte carlo", "monaco"], "monza": ["monza"],
    "portimao": ["portimao", "portimão", "algarve"],
    "red-bull-ring": ["spielberg", "red bull ring"],
    "ricard": ["paul ricard", "le castellet"], "rodriguez": ["mexico city"],
    "sepang": ["kuala lumpur", "sepang"], "shanghai": ["shanghai"],
    "silverstone": ["silverstone"], "sochi": ["sochi"],
    "spa": ["spa-francorchamps", "spa"], "suzuka": ["suzuka"],
    "vegas": ["las vegas"], "villeneuve": ["montreal"],
    "yas-marina": ["yas marina", "abu dhabi"], "zandvoort": ["zandvoort"],
}


def alpha2_to_flag(code: str) -> str:
    if not code or len(code) != 2 or not code.isalpha():
        return "🏁"
    return "".join(chr(0x1F1E6 + ord(ch.upper()) - ord("A")) for ch in code)


def build_games_dataset() -> dict:
    drivers = json.load(open(f"{F1DB}/f1db-drivers.json", encoding="utf-8"))
    countries = {c["id"]: c for c in json.load(open(f"{F1DB}/f1db-countries.json", encoding="utf-8"))}
    constructors = {c["id"]: c["name"] for c in json.load(open(f"{F1DB}/f1db-constructors.json", encoding="utf-8"))}
    races = {r["id"]: r for r in json.load(open(f"{F1DB}/f1db-races.json", encoding="utf-8"))}
    circuits_f1db = {c["id"]: c for c in json.load(open(f"{F1DB}/f1db-circuits.json", encoding="utf-8"))}
    results = json.load(open(f"{F1DB}/f1db-races-race-results.json", encoding="utf-8"))
    wdc_standings = json.load(open(f"{F1DB}/f1db-seasons-driver-standings.json", encoding="utf-8"))
    wcc_standings = json.load(open(f"{F1DB}/f1db-seasons-constructor-standings.json", encoding="utf-8"))
    chassis_map = {c["id"]: c["name"] for c in json.load(open(f"{F1DB}/f1db-chassis.json", encoding="utf-8"))}
    engines_map = {e["id"]: e for e in json.load(open(f"{F1DB}/f1db-engines.json", encoding="utf-8"))}
    ent_chassis = json.load(open(f"{F1DB}/f1db-seasons-entrants-chassis.json", encoding="utf-8"))
    ent_engines = json.load(open(f"{F1DB}/f1db-seasons-entrants-engines.json", encoding="utf-8"))

    res_by_drv = defaultdict(list)
    res_by_race = defaultdict(list)
    # Track teammates: (constructorId, year) -> set of driverIds
    team_year_drvs = defaultdict(set)
    for r in results:
        res_by_drv[r["driverId"]].append(r)
        res_by_race[r["raceId"]].append(r)
        team_year_drvs[(r["constructorId"], r["year"])].add(r["driverId"])

    drv_name_map = {d["id"]: d["name"] for d in drivers}
    game_drivers = []
    notable_ids = set()
    for d in drivers:
        did = d["id"]
        starts = d.get("totalRaceStarts") or 0
        wins = d.get("totalRaceWins") or 0
        pods = d.get("totalPodiums") or 0
        if starts < 15 and wins == 0 and pods == 0:
            continue
        d_res = sorted(res_by_drv.get(did, []), key=lambda x: (x["year"], x["round"]))
        if not d_res:
            continue
        notable_ids.add(did)
        path = []
        for r in d_res:
            cid_t = r["constructorId"]
            tname = constructors.get(cid_t, cid_t)
            yr = r["year"]
            if path and path[-1][0] == tname:
                path[-1][2] = yr
            else:
                path.append([tname, yr, yr, cid_t])
        nat_obj = countries.get(d.get("nationalityCountryId") or "", {})
        cob_obj = countries.get(d.get("countryOfBirthCountryId") or "", {})
        flag = alpha2_to_flag(nat_obj.get("alpha2Code") or "")
        pob = ", ".join(x for x in (d.get("placeOfBirth") or "", cob_obj.get("name") or "") if x) or nat_obj.get("name") or ""
        game_drivers.append({
            "id": did, "name": d["name"], "flag": flag, "nat": nat_obj.get("name") or "",
            "dob": (d.get("dateOfBirth") or "")[:4], "pob": pob,
            "era": [d_res[0]["year"], d_res[-1]["year"]],
            "wdc": d.get("totalChampionshipWins") or 0, "wins": wins, "pods": pods,
            "poles": d.get("totalPolePositions") or 0, "fls": d.get("totalFastestLaps") or 0,
            "starts": starts, "path": path,
        })

    # Teammate pairs (notable drivers who actually shared a team in the same year)
    pair_info = {}
    for (cid_t, yr), dset in team_year_drvs.items():
        if yr < 1975:
            continue
        lst = sorted(x for x in dset if x in notable_ids)
        for i in range(len(lst)):
            for j in range(i + 1, len(lst)):
                k = (lst[i], lst[j])
                if k not in pair_info:
                    pair_info[k] = [constructors.get(cid_t, cid_t), cid_t, yr, yr]
                else:
                    pair_info[k][2] = min(pair_info[k][2], yr)
                    pair_info[k][3] = max(pair_info[k][3], yr)
    teammates = [
        [a, b, info[0], info[1], info[2], info[3]]
        for (a, b), info in pair_info.items()
    ]

    # World Champions by year (1950-2026) with runner-up distractors
    wcc_by_yr = {}
    for w in wcc_standings:
        if w.get("championshipWon"):
            wcc_by_yr[w["year"]] = (constructors.get(w["constructorId"], w["constructorId"]), w["constructorId"])
    wdc_by_yr = defaultdict(list)
    for s in wdc_standings:
        if s.get("positionNumber") in (1, 2, 3, 4):
            wdc_by_yr[s["year"]].append((s["positionNumber"], s["driverId"], drv_name_map.get(s["driverId"], s["driverId"]), s.get("points") or 0))
    champions = []
    for yr in sorted(wdc_by_yr.keys()):
        arr = sorted(wdc_by_yr[yr], key=lambda x: x[0])
        if len(arr) >= 3 and arr[0][0] == 1:
            wcc_n, wcc_id = wcc_by_yr.get(yr, ("—", ""))
            champions.append({
                "yr": yr, "cid": arr[0][1], "name": arr[0][2], "pts": arr[0][3],
                "wcc": wcc_n, "wcc_id": wcc_id,
                "alts": [[x[1], x[2]] for x in arr[1:4]],
            })

    # Iconic F1 Cars (Chassis + Engine -> Guess Constructor)
    eng_by_cy = {}
    for ee in ent_engines:
        eobj = engines_map.get(ee["engineId"])
        if eobj:
            cap = f"{eobj['capacity']}L " if eobj.get("capacity") else ""
            asp = (eobj.get("aspiration") or "").replace("_", " ").title()
            eng_by_cy[(ee["constructorId"], ee["year"])] = f"{cap}{eobj.get('configuration') or ''} {asp}".strip()

    top_teams = {"ferrari", "mclaren", "mercedes", "red-bull", "williams", "aston-martin", "alpine", "haas",
                 "racing-bulls", "sauber", "lotus", "renault", "benetton", "brawn", "jordan", "brabham", "tyrrell",
                 "toro-rosso", "alphatauri", "force-india", "alfa-romeo", "bmw-sauber", "toyota", "honda", "minardi"}
    cars_quiz = []
    seen_cars = set()
    for ec in ent_chassis:
        cid_t, yr = ec["constructorId"], ec["year"]
        if cid_t not in top_teams or yr < 1975:
            continue
        ch_code = chassis_map.get(ec["chassisId"], "")
        if not ch_code or (cid_t, ch_code) in seen_cars:
            continue
        # Skip chassis names that literally contain the constructor name
        cname = constructors.get(cid_t, cid_t)
        if cname.lower() in ch_code.lower():
            continue
        seen_cars.add((cid_t, ch_code))
        cars_quiz.append({
            "ch": ch_code, "yr": yr, "cid": cid_t, "team": cname,
            "eng": eng_by_cy.get((cid_t, yr), "Formula 1 Power Unit"),
        })

    # Circuits with real GPS track outlines
    ms = json.load(open("docs/demos/sessions.json", encoding="utf-8"))["sessions"]
    raw_circs = {c["circuitId"].replace("_", "-"): c for c in json.load(open("data/circuits_raw.json", encoding="utf-8"))["circuits"]}
    seen_c = set()
    game_circuits = []
    for s in sorted(ms, key=lambda x: x["year"], reverse=True):
        cn = (s.get("circuit") or "").lower()
        cslug = next((k for k, pats in CIRCUIT_SESSION_MATCH.items() if any(p in cn for p in pats)), "")
        if not cslug or cslug in seen_c:
            continue
        tf = f"docs/demos/track_{s['session_key']}.json"
        if not os.path.exists(tf):
            continue
        pts = json.load(open(tf))
        if len(pts) < 15:
            continue
        seen_c.add(cslug)
        step = max(1, len(pts) // 85)
        cinfo = raw_circs.get(cslug, {})
        game_circuits.append({
            "slug": cslug, "name": cinfo.get("circuitName") or s["circuit"],
            "country": (cinfo.get("Location") or {}).get("country") or s.get("country") or "",
            "city": (cinfo.get("Location") or {}).get("locality") or s["circuit"],
            "pts": [[round(p["x"], 3), round(p["y"], 3)] for p in pts[::step]],
        })

    # Races dataset (1980-2026)
    game_races = []
    for rid, race in races.items():
        yr = race["year"]
        if yr < 1980:
            continue
        rlist = sorted(res_by_race.get(rid, []), key=lambda x: x["positionDisplayOrder"])
        top = [r for r in rlist if r.get("positionNumber") is not None][:6]
        if len(top) < 3:
            continue
        w_id = top[0]["driverId"]
        w_name = drv_name_map.get(w_id, w_id)
        w_cid = top[0]["constructorId"]
        pole_r = next((r for r in rlist if r.get("polePosition")), None)
        pole_id = pole_r["driverId"] if pole_r else ""
        pole_name = drv_name_map.get(pole_id, "") if pole_id else ""
        distractors = []
        for r in top[1:]:
            dn = drv_name_map.get(r["driverId"], r["driverId"])
            if dn != w_name and dn not in distractors:
                distractors.append(dn)
        if len(distractors) < 2:
            continue
        gp_title = race.get("grandPrixId", "").replace("-", " ").title() + " GP"
        cname = (circuits_f1db.get(race["circuitId"]) or {}).get("name") or race["circuitId"]
        game_races.append({
            "yr": yr, "rd": race["round"], "gp": gp_title, "circuit": cname,
            "winner": w_name, "winner_id": w_id, "team": constructors.get(w_cid, w_cid), "team_id": w_cid,
            "pole": pole_name, "pole_id": pole_id, "alts": distractors[:4],
        })

    # Permanent + iconic F1 driver numbers (100+ real numbers from 1974-2026)
    num_quiz = []
    seen_num_drv = set()
    num_counts_by_drv = defaultdict(lambda: defaultdict(int))
    for r in results:
        if r.get("year", 0) >= 1974 and r.get("driverNumber") and str(r["driverNumber"]).isdigit():
            num_counts_by_drv[r["driverId"]][int(r["driverNumber"])] += 1
    for d in sorted(drivers, key=lambda x: (-(x.get("totalRaceWins") or 0), -(x.get("totalPodiums") or 0), -(x.get("totalRaceStarts") or 0))):
        pn = d.get("permanentNumber")
        num_val = None
        if pn and str(pn).isdigit():
            num_val = int(pn)
        elif ((d.get("totalRaceWins") or 0) >= 1 or (d.get("totalPodiums") or 0) >= 3) and num_counts_by_drv.get(d["id"]):
            num_val = max(num_counts_by_drv[d["id"]].items(), key=lambda kv: kv[1])[0]
        if num_val is not None and d["id"] not in seen_num_drv:
            seen_num_drv.add(d["id"])
            num_quiz.append({"num": num_val, "id": d["id"], "name": d["name"]})

    # Circuit showdown stats (length km, turns) from F1DB circuits
    c_stats = []
    for cid_c, cobj in circuits_f1db.items():
        ln = cobj.get("length")
        tn = cobj.get("turns")
        if ln and tn:
            c_stats.append({
                "id": cid_c,
                "name": cobj.get("name") or cid_c,
                "len": round(float(ln), 3),
                "turns": int(tn),
            })

    # Qualifying Pole-to-P2 gaps (2006-2026)
    qgaps = []
    q_path = f"{F1DB}/f1db-races-qualifying-results.json"
    if os.path.exists(q_path):
        q_by_r = defaultdict(list)
        for q in json.load(open(q_path, encoding="utf-8")):
            if q.get("year", 0) >= 2010 and q.get("positionNumber") in (1, 2):
                q_by_r[q["raceId"]].append(q)
        for rid, ql in q_by_r.items():
            if len(ql) == 2:
                ql.sort(key=lambda x: x["positionNumber"])
                g_ms = ql[1].get("gapMillis")
                rc = races.get(rid)
                if rc and g_ms is not None and 0 <= g_ms <= 2000:
                    qgaps.append({
                        "yr": rc["year"], "rd": rc["round"],
                        "gp": rc.get("grandPrixId", "").replace("-", " ").title() + " GP",
                        "p1": drv_name_map.get(ql[0]["driverId"], ql[0]["driverId"]),
                        "p2": drv_name_map.get(ql[1]["driverId"], ql[1]["driverId"]),
                        "gap_ms": int(g_ms),
                    })

    return {
        "drivers": game_drivers,
        "circuits": game_circuits,
        "races": game_races,
        "teammates": teammates,
        "champions": champions,
        "cars": cars_quiz,
        "numbers": num_quiz,
        "cstats": c_stats,
        "qgaps": qgaps,
    }


def main():
    os.makedirs("docs/games", exist_ok=True)
    data = build_games_dataset()
    data["pit_scenarios"] = PIT_SCENARIOS
    data["radio_quotes"] = RADIO_QUOTES
    data["steward_cases"] = STEWARD_CASES
    data["sound_quiz"] = SOUND_QUIZ_CLIPS
    data["connections"] = CONNECTIONS_BOARDS
    data["corner_quiz"] = CORNER_QUIZ
    data["tyre_quiz"] = TYRE_QUIZ
    data["livery_quiz"] = LIVERY_QUIZ
    data["fantasy_2026"] = FANTASY_2026
    with open("docs/games/games_data.json", "w", encoding="utf-8") as out:
        json.dump(data, out, separators=(",", ":"), ensure_ascii=False)

    title = f"F1 Paddock Games Arcade · {GAME_COUNT} Interactive Formula 1 Games · F1 Battle Radar"
    desc = (
        f"Play {GAME_COUNT} iconic Formula 1 Paddock games powered by real 1950–2026 F1 data: 3×3 F1 Paddock Grid, "
        "F1 Wordle (Stewordle), F1 Connections 4×4, Famous Team Radio Quiz, Guess That Real F1 Engine, "
        "FIA Steward Verdict, Perfect Braking Point, DRS Overtake Timing, Pit Strategy Boss (105 scenarios) & more!"
    )

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/games/">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{BASE_URL}/games/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"WebApplication","name":f"F1 Paddock Games Arcade ({GAME_COUNT} Games)","url":f"{BASE_URL}/games/","applicationCategory":"GameApplication","operatingSystem":"Web","description":desc}, separators=(",", ":"))}</script>
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;background:#0e0e14;color:#f1f1f5;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.55}}
    .wrap{{width:100%;max-width:1640px;margin:0 auto;padding:16px 18px 48px}}
    a{{color:#00d2be;text-decoration:none}} a:hover{{text-decoration:underline}}
    .top-nav{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;padding:12px 0 14px;border-bottom:2px solid #e10600;margin-bottom:20px}}
    .brand{{display:flex;align-items:center;gap:9px;color:#fff;font-weight:900;letter-spacing:1px;font-size:15px;text-decoration:none}}
    .brand-dot{{width:9px;height:22px;background:#e10600;transform:skewX(-16deg);display:inline-block}}
    .nav-links{{display:flex;flex-wrap:wrap;gap:6px}}
    .nav-link{{background:#181824;border:1px solid #2b2b3f;color:#d2d2e4;padding:6px 11px;border-radius:5px;font-size:12.5px;font-weight:600;text-decoration:none}}
    .nav-link:hover,.nav-link.active{{border-color:#e10600;color:#fff;text-decoration:none}}
    .nav-link.active{{background:rgba(225,6,0,.16)}}
    h1{{margin:0 0 4px;font-size:26px}}
    .lead{{color:#9a9ab4;margin:0 0 14px;font-size:13.5px}}
    /* Scalable 20+ Game Arcade Shell: Sticky Left Catalog + Focused Play Stage */
    .arcade-shell{{display:grid;grid-template-columns:310px minmax(0,1fr);gap:16px;align-items:start}}
    .arcade-sidebar{{background:#161622;border:1px solid #28283c;border-radius:10px;padding:12px;position:sticky;top:14px;display:flex;flex-direction:column;gap:10px}}
    .sb-head{{display:flex;align-items:center;justify-content:space-between;gap:8px}}
    .sb-title{{font-size:12px;font-weight:900;letter-spacing:.8px;text-transform:uppercase;color:#fff;font-family:ui-monospace,monospace}}
    .sb-search{{width:100%;background:#0e0e16;color:#fff;border:1px solid #303048;border-radius:6px;padding:7px 10px;font-size:12.5px;outline:none}}
    .sb-search:focus{{border-color:#00d2be}}
    .cat-pills{{display:flex;flex-wrap:wrap;gap:5px}}
    .cat-pill{{background:#11111a;border:1px solid #2b2b42;color:#b8b8d0;padding:4px 8px;border-radius:99px;font-size:11px;font-weight:700;cursor:pointer;transition:border-color .14s,background .14s,color .14s}}
    .cat-pill:hover{{border-color:#00d2be;color:#fff}}
    .cat-pill.on{{background:#e10600;border-color:#e10600;color:#fff}}
    .game-list{{display:flex;flex-direction:column;gap:5px;max-height:calc(100vh - 235px);overflow-y:auto;padding-right:3px}}
    .g-tab{{display:flex;align-items:center;gap:10px;background:#12121d;border:1px solid #252538;border-left:3px solid transparent;border-radius:7px;padding:8px 10px;color:#d2d2e4;cursor:pointer;text-align:left;transition:border-color .14s,background .14s,color .14s;width:100%}}
    .g-tab:hover{{border-color:#3a3a58;background:#1a1a2a;color:#fff}}
    .g-tab.on{{border-color:#2f2f48;border-left-color:#e10600;background:rgba(225,6,0,.15);color:#fff}}
    .g-tab.hidden{{display:none}}
    .gt-ico{{font-size:18px;width:28px;height:28px;border-radius:6px;background:#1b1b2b;display:inline-flex;align-items:center;justify-content:center;flex-shrink:0}}
    .g-tab.on .gt-ico{{background:rgba(225,6,0,.25)}}
    .gt-body{{min-width:0;flex:1}}
    .gt-top{{display:flex;align-items:center;justify-content:space-between;gap:6px}}
    .g-tab .gt-title{{font-weight:800;font-size:12.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
    .g-tab .gt-tag{{font-size:9.5px;font-weight:800;text-transform:uppercase;padding:1px 5px;border-radius:3px;font-family:ui-monospace,monospace;flex-shrink:0}}
    .gt-tag.paddock{{background:rgba(255,214,0,.15);color:#ffd600}}
    .gt-tag.reflex{{background:rgba(0,210,190,.15);color:#00d2be}}
    .gt-tag.trivia{{background:rgba(154,154,176,.16);color:#b8b8d0}}
    .g-tab .gt-sub{{font-size:11px;color:#8e8ea8;display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin-top:1px}}
    .arcade-stage{{min-width:0;display:flex;flex-direction:column;gap:12px}}
    .mob-toggle{{display:none;background:#e10600;color:#fff;border:none;padding:7px 12px;border-radius:6px;font-size:12px;font-weight:800;cursor:pointer}}
    @media(max-width:1024px){{
      .arcade-shell{{grid-template-columns:1fr}}
      .arcade-sidebar{{position:static;display:none}}
      .arcade-sidebar.open{{display:flex}}
      .game-list{{max-height:360px}}
      .mob-toggle{{display:inline-flex;align-items:center;gap:5px}}
    }}
    .score-bar{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;background:#161622;border:1px solid #28283c;border-radius:8px;padding:10px 14px;font-family:ui-monospace,monospace;font-size:12px}}
    .sb-pills{{display:flex;flex-wrap:wrap;gap:8px;align-items:center}}
    .sb-pill{{background:#0e0e14;border:1px solid #2a2a40;padding:4px 9px;border-radius:5px}}
    .sb-pill b{{color:#00d2be}}
    .sb-pill.fire b{{color:#ff8700}}
    .sb-btn{{background:#1e1e30;color:#e0e0f0;border:1px solid #32324c;padding:6px 10px;border-radius:5px;cursor:pointer;font-size:11.5px;font-weight:700}}
    .sb-btn:hover{{border-color:#e10600;color:#fff}}
    .arena{{background:#161622;border:1px solid #28283c;border-radius:10px;padding:24px;min-height:460px}}
    .q-kicker{{font-size:11px;font-weight:800;letter-spacing:1px;text-transform:uppercase;color:#ff6b66;font-family:ui-monospace,monospace;margin-bottom:6px}}
    .q-prompt{{font-size:22px;font-weight:900;margin:0 0 16px}}
    .path-chain{{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:14px 0 22px;padding:16px;background:#101018;border:1px solid #252538;border-radius:8px}}
    .team-node{{background:#1b1b2b;border:1px solid #343450;border-left:4px solid #e10600;border-radius:6px;padding:8px 12px}}
    .team-node .tn{{font-weight:800;font-size:14px;color:#fff}}
    .team-node .ty{{font-size:11px;color:#9a9ab4;font-family:ui-monospace,monospace;margin-top:2px}}
    .path-arrow{{color:#e10600;font-weight:900;font-size:16px}}
    .opts{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:14px}}
    .opts.two{{grid-template-columns:repeat(2,minmax(0,1fr))}}
    @media(max-width:680px){{.opts,.opts.two{{grid-template-columns:1fr}}}}
    .opt-btn{{background:#1c1c2c;border:2px solid #2f2f46;border-radius:8px;padding:15px 14px;color:#fff;font-size:15px;font-weight:800;cursor:pointer;text-align:center;transition:border-color .14s,transform .1s,background .14s}}
    .opt-btn:hover:not(:disabled){{border-color:#00d2be;transform:translateY(-1px)}}
    .opt-btn:disabled{{cursor:default;opacity:.88}}
    .opt-btn.correct{{background:rgba(0,210,106,.18);border-color:#00e075;color:#00ff88}}
    .opt-btn.wrong{{background:rgba(225,6,0,.22);border-color:#e10600;color:#ff807c}}
    .track-stage{{background:#101018;border:1px solid #252538;border-radius:8px;padding:18px;text-align:center;margin:12px 0 18px}}
    .track-stage svg{{width:340px;max-width:100%;height:195px}}
    .clue-row{{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:10px;font-family:ui-monospace,monospace;font-size:12px;color:#b8b8cc}}
    .clue-chip{{background:#181826;border:1px solid #2b2b42;padding:5px 11px;border-radius:5px}}
    .duel-grid{{display:grid;grid-template-columns:1fr auto 1fr;gap:14px;align-items:center;margin:16px 0}}
    @media(max-width:680px){{.duel-grid{{grid-template-columns:1fr}}}}
    .duel-card{{background:#101018;border:1px solid #28283e;border-radius:9px;padding:18px;text-align:center}}
    .duel-name{{font-size:20px;font-weight:900;margin-bottom:4px}}
    .duel-meta{{font-size:12px;color:#9a9ab4;margin-bottom:12px}}
    .duel-val{{font-size:34px;font-weight:900;color:#00d2be;font-family:ui-monospace,monospace}}
    .duel-vs{{font-weight:900;color:#e10600;font-size:18px;text-align:center}}
    .hl-btns{{display:flex;gap:10px;justify-content:center;margin-top:10px}}
    .hl-btn{{flex:1;padding:12px;border-radius:7px;font-size:14px;font-weight:900;cursor:pointer;border:2px solid #32324c;background:#1c1c2c;color:#fff}}
    .hl-btn.hi:hover:not(:disabled){{border-color:#00e075;color:#00e075}}
    .hl-btn.lo:hover:not(:disabled){{border-color:#ff8700;color:#ff8700}}
    .trophy-box{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:9px;background:#101018;border:1px solid #252538;border-radius:8px;padding:14px;margin:12px 0 18px}}
    .tb-item{{background:#171724;border:1px solid #26263a;border-radius:6px;padding:10px;text-align:center}}
    .tb-item .tk{{font-size:10.5px;color:#8e8ea8;text-transform:uppercase}}
    .tb-item .tv{{font-size:20px;font-weight:900;margin-top:2px}}
    /* F1 Start Lights Game */
    .lights-gantry{{display:flex;justify-content:center;gap:16px;padding:24px 12px;background:#0a0a10;border:2px solid #262638;border-radius:10px;margin:14px 0 18px;cursor:pointer;user-select:none}}
    .light-pod{{background:#181822;border:2px solid #2c2c3e;border-radius:8px;padding:10px;display:flex;flex-direction:column;gap:8px}}
    .bulb{{width:34px;height:34px;border-radius:50%;background:#261418;border:2px solid #3a2024;transition:background .05s,box-shadow .05s}}
    .bulb.red{{background:#ff1800;border-color:#ff6b57;box-shadow:0 0 22px #ff1800,0 0 42px rgba(255,24,0,.6)}}
    .react-readout{{font-family:ui-monospace,monospace;font-size:36px;font-weight:900;text-align:center;margin:10px 0;color:#00d2be}}
    /* Paddock Games: 3x3 Grid, Wordle, Grill the Grid, Pit Stop, 10s Blind */
    .ig-grid{{display:grid;grid-template-columns:130px repeat(3,minmax(0,1fr));gap:8px;max-width:760px;margin:14px auto}}
    @media(max-width:640px){{.ig-grid{{grid-template-columns:86px repeat(3,minmax(0,1fr));gap:5px}}}}
    .ig-hdr{{background:#12121d;border:1px solid #2b2b42;border-radius:7px;padding:10px 6px;display:flex;align-items:center;justify-content:center;text-align:center;font-weight:800;font-size:12px;color:#e6e6f6}}
    .ig-cell{{background:#1a1a2a;border:2px solid #30304a;border-radius:8px;min-height:86px;padding:8px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;cursor:pointer;transition:border-color .14s,background .14s}}
    .ig-cell:hover:not(.locked){{border-color:#00d2be;background:#202034}}
    .ig-cell.sel{{border-color:#ffd600;box-shadow:0 0 0 2px rgba(255,214,0,.25)}}
    .ig-cell.ok{{background:rgba(0,210,106,.16);border-color:#00e075;cursor:default}}
    .ig-cell.rev{{background:rgba(225,6,0,.12);border-color:#e10600;cursor:default}}
    .ig-cell .cn{{font-weight:800;font-size:13px;color:#fff}}
    .ig-cell .cs{{font-size:10.5px;color:#9a9ab4;margin-top:2px}}
    .ac-box{{position:relative;max-width:460px;margin:12px auto}}
    .ac-box input{{width:100%;background:#0e0e16;color:#fff;border:2px solid #32324c;border-radius:7px;padding:10px 13px;font-size:14px;outline:none}}
    .ac-box input:focus{{border-color:#00d2be}}
    .ac-list{{position:absolute;left:0;right:0;top:100%;margin-top:4px;background:#161624;border:1px solid #353552;border-radius:7px;max-height:220px;overflow-y:auto;z-index:20}}
    .ac-item{{padding:8px 12px;cursor:pointer;font-size:13px;display:flex;justify-content:space-between;border-bottom:1px solid #232336}}
    .ac-item:hover{{background:#222236;color:#00d2be}}
    .wd-table{{width:100%;border-collapse:separate;border-spacing:6px;margin-top:14px}}
    .wd-table th{{font-size:10.5px;text-transform:uppercase;color:#9a9ab4;padding:4px;background:transparent}}
    .wd-cell{{padding:10px 8px;border-radius:6px;text-align:center;font-weight:800;font-size:12.5px;background:#1d1d2e;border:1px solid #2e2e46}}
    .wd-cell.g{{background:rgba(0,210,106,.22);border-color:#00e075;color:#00ff88}}
    .wd-cell.y{{background:rgba(255,214,0,.2);border-color:#ffd600;color:#ffe45c}}
    .wd-cell.r{{background:rgba(225,6,0,.18);border-color:#e10600;color:#ff8a86}}
    .blitz-top{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-bottom:12px}}
    .blitz-timer{{font-family:ui-monospace,monospace;font-size:32px;font-weight:900;color:#ffd600}}
    .blitz-chips{{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}}
    .b-chip{{background:#12121d;border:1px solid #2a2a40;border-radius:5px;padding:5px 9px;font-size:12px;color:#6e6e88}}
    .b-chip.hit{{background:rgba(0,210,106,.18);border-color:#00e075;color:#fff;font-weight:700}}
    .b-chip.miss{{background:rgba(225,6,0,.14);border-color:#e10600;color:#ff9e9b}}
    .pit-box{{max-width:480px;margin:14px auto;background:#101018;border:2px solid #28283e;border-radius:12px;padding:18px;text-align:center}}
    .pit-car-grid{{display:grid;grid-template-columns:1fr 120px 1fr;gap:12px;align-items:center;margin:14px 0}}
    .wheel-btn{{padding:18px 10px;border-radius:10px;border:2px solid #343450;background:#1c1c2c;color:#fff;font-weight:900;font-size:14px;cursor:pointer;transition:transform .08s,background .1s}}
    .wheel-btn.target{{border-color:#ffd600;background:rgba(255,214,0,.22);color:#ffd600;transform:scale(1.04);box-shadow:0 0 18px rgba(255,214,0,.35)}}
    .wheel-btn.done{{border-color:#00e075;background:rgba(0,210,106,.2);color:#00ff88;cursor:default}}
    .pit-chassis{{background:linear-gradient(180deg,#e10600,#8a0400);border:2px solid #ff5b57;border-radius:26px 26px 12px 12px;height:150px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:12px;letter-spacing:1px;color:#fff}}
    .blind-clock{{font-family:ui-monospace,monospace;font-size:56px;font-weight:900;text-align:center;padding:28px 14px;background:#0b0b12;border:2px solid #2a2a40;border-radius:12px;margin:14px auto;max-width:440px;color:#00d2be}}
    .feedback{{margin-top:18px;padding:14px 16px;border-radius:8px;display:none;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}}
    .feedback.show{{display:flex}}
    .feedback.ok{{background:rgba(0,210,106,.12);border:1px solid rgba(0,210,106,.45)}}
    .feedback.no{{background:rgba(225,6,0,.14);border:1px solid rgba(225,6,0,.45)}}
    .next-btn{{background:#e10600;color:#fff;border:none;padding:10px 18px;border-radius:6px;font-weight:800;font-size:13.5px;cursor:pointer}}
    .next-btn:hover{{filter:brightness(1.1)}}
    footer{{margin-top:36px;padding-top:16px;border-top:1px solid #242436;font-size:12px;color:#8e8ea8;display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("games")}

  <h1>🎮 F1 Paddock Games Arcade ({GAME_COUNT} Games)</h1>
  <p class="lead">{GAME_COUNT} real-data Formula 1 &amp; Paddock games built on 1950–2026 official F1 history, real engine audio, team radios, stewarding, GPS circuits, and driver reflexes.</p>

  <div class="arcade-shell">
    <aside class="arcade-sidebar" id="arcade-sidebar" aria-label="Game Catalog">
      <div class="sb-head">
        <span class="sb-title">🎮 Games (<span id="g-vis-cnt">{GAME_COUNT}</span>)</span>
        <button class="sb-btn" id="btn-rand-game" title="Pick a random F1 game">🎲 Random</button>
      </div>
      <input type="search" class="sb-search" id="g-search" placeholder="🔍 Search {GAME_COUNT} games..." autocomplete="off">
      <div class="cat-pills" id="cat-pills">
        <button class="cat-pill on" data-cat="all">All (20)</button>
        <button class="cat-pill" data-cat="paddock">🏟️ Paddock (5)</button>
        <button class="cat-pill" data-cat="reflex">⚡ Reflex (3)</button>
        <button class="cat-pill" data-cat="trivia">🧠 Trivia (12)</button>
      </div>
      <div class="game-list" id="game-tabs">
        <button class="g-tab on" data-game="grid" data-cat="paddock"><span class="gt-ico">🟦</span><span class="gt-body"><span class="gt-top"><span class="gt-title">F1 Paddock Grid (3×3)</span><span class="gt-tag paddock">Paddock</span></span><span class="gt-sub">Immaculate Grid: 9 team/stat cells</span></span></button>
        <button class="g-tab" data-game="wordle" data-cat="paddock"><span class="gt-ico">🟩</span><span class="gt-body"><span class="gt-top"><span class="gt-title">F1 Wordle (Stewordle)</span><span class="gt-tag paddock">Paddock</span></span><span class="gt-sub">Guess mystery driver in 6 clues</span></span></button>
        <button class="g-tab" data-game="grill" data-cat="paddock"><span class="gt-ico">🎙️</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Grill the Grid (60s)</span><span class="gt-tag paddock">Paddock</span></span><span class="gt-sub">Name F1 legends against the clock</span></span></button>
        <button class="g-tab" data-game="strategy" data-cat="paddock"><span class="gt-ico">🧠</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Pit Strategy Boss</span><span class="gt-tag paddock">Paddock</span></span><span class="gt-sub">105 random pit-wall scenarios!</span></span></button>
        <button class="g-tab" data-game="connections" data-cat="paddock"><span class="gt-ico">🧩</span><span class="gt-body"><span class="gt-top"><span class="gt-title">F1 Connections (4×4)</span><span class="gt-tag paddock">NEW</span></span><span class="gt-sub">Group 16 F1 clues into 4 categories</span></span></button>
        <button class="g-tab" data-game="radio" data-cat="paddock"><span class="gt-ico">📻</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Famous Team Radio</span><span class="gt-tag paddock">NEW</span></span><span class="gt-sub">Who said this iconic F1 radio?</span></span></button>
        <button class="g-tab" data-game="soundquiz" data-cat="paddock"><span class="gt-ico">🔊</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Guess That F1 Engine</span><span class="gt-tag paddock">NEW</span></span><span class="gt-sub">Identify real V8/V10/V12/Turbo audio</span></span></button>
        <button class="g-tab" data-game="steward" data-cat="paddock"><span class="gt-ico">⚖️</span><span class="gt-body"><span class="gt-top"><span class="gt-title">FIA Steward Verdict</span><span class="gt-tag paddock">NEW</span></span><span class="gt-sub">Judge 20 real F1 racing incidents</span></span></button>
        <button class="g-tab" data-game="qgap" data-cat="paddock"><span class="gt-ico">⏱️</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Qualifying Gap Guesser</span><span class="gt-tag paddock">Paddock</span></span><span class="gt-sub">Guess the real Pole-to-P2 gap</span></span></button>
        <button class="g-tab" data-game="brake" data-cat="reflex"><span class="gt-ico">🛑</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Perfect Braking Point</span><span class="gt-tag reflex">NEW</span></span><span class="gt-sub">Hit the 70m braking board at 340 km/h</span></span></button>
        <button class="g-tab" data-game="drs" data-cat="reflex"><span class="gt-ico">⚡</span><span class="gt-body"><span class="gt-top"><span class="gt-title">DRS Overtake Timing</span><span class="gt-tag reflex">NEW</span></span><span class="gt-sub">Trigger DRS inside the 1.000s zone!</span></span></button>
        <button class="g-tab" data-game="batons" data-cat="reflex"><span class="gt-ico">🥢</span><span class="gt-body"><span class="gt-top"><span class="gt-title">F1 Baton Drop Catch</span><span class="gt-tag reflex">NEW</span></span><span class="gt-sub">Catch 6 falling batons — driver reflex drill!</span></span></button>
        <button class="g-tab" data-game="batak" data-cat="reflex"><span class="gt-ico">💡</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Batak Reflex Wall (30s)</span><span class="gt-tag reflex">NEW</span></span><span class="gt-sub">F1 pre-season 12-pod LED reaction test</span></span></button>
        <button class="g-tab" data-game="gearshift" data-cat="reflex"><span class="gt-ico">🏎️</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Gear Shift Timing (0–300)</span><span class="gt-tag reflex">NEW</span></span><span class="gt-sub">Hit perfect blue-LED shifts 1st → 8th!</span></span></button>
        <button class="g-tab" data-game="radar" data-cat="paddock"><span class="gt-ico">🌧️</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Weather Radar Box-Call</span><span class="gt-tag paddock">NEW</span></span><span class="gt-sub">Time your Intermediates stop on live radar!</span></span></button>
        <button class="g-tab" data-game="fuel" data-cat="paddock"><span class="gt-ico">⛽</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Last-5-Laps Fuel Survival</span><span class="gt-tag paddock">NEW</span></span><span class="gt-sub">Manage fuel &amp; battery to win P1!</span></span></button>
        <button class="g-tab" data-game="fantasy" data-cat="paddock"><span class="gt-ico">💰</span><span class="gt-body"><span class="gt-top"><span class="gt-title">$100M Fantasy F1 Builder</span><span class="gt-tag paddock">NEW</span></span><span class="gt-sub">Build a 2026 dream team under $100M!</span></span></button>
        <button class="g-tab" data-game="livery" data-cat="trivia"><span class="gt-ico">🎨</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Guess the Iconic Livery</span><span class="gt-tag trivia">NEW</span></span><span class="gt-sub">Identify legendary F1 cars by color palette</span></span></button>
        <button class="g-tab" data-game="hangman" data-cat="trivia"><span class="gt-ico">🔤</span><span class="gt-body"><span class="gt-top"><span class="gt-title">F1 Hangman (4 Tyres)</span><span class="gt-tag trivia">NEW</span></span><span class="gt-sub">Guess F1 legends before 4 tyres blow!</span></span></button>
        <button class="g-tab" data-game="tyre" data-cat="paddock"><span class="gt-ico">🛞</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Tyre Compound Detective</span><span class="gt-tag paddock">NEW</span></span><span class="gt-sub">Pick the optimal Pirelli compound!</span></span></button>
        <button class="g-tab" data-game="corner" data-cat="trivia"><span class="gt-ico">🏁</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Name That F1 Corner</span><span class="gt-tag trivia">NEW</span></span><span class="gt-sub">Match 20 iconic corners to their circuit</span></span></button>
        <button class="g-tab" data-game="pitstop" data-cat="reflex"><span class="gt-ico">🔧</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Pit Stop Challenge</span><span class="gt-tag reflex">Reflex</span></span><span class="gt-sub">4 tyres &amp; release — beat 1.80s!</span></span></button>
        <button class="g-tab" data-game="blind10" data-cat="reflex"><span class="gt-ico">🎯</span><span class="gt-body"><span class="gt-top"><span class="gt-title">10-Second Blind Stop</span><span class="gt-tag reflex">Reflex</span></span><span class="gt-sub">Stop hidden timer at 10.000s</span></span></button>
        <button class="g-tab" data-game="lights" data-cat="reflex"><span class="gt-ico">🚦</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Lights-Out Start</span><span class="gt-tag reflex">Reflex</span></span><span class="gt-sub">5 Red Lights F1 reaction test (ms)</span></span></button>
        <button class="g-tab" data-game="number" data-cat="trivia"><span class="gt-ico">🔢</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Car Number Quiz</span><span class="gt-tag trivia">Trivia</span></span><span class="gt-sub">Match iconic F1 numbers to drivers</span></span></button>
        <button class="g-tab" data-game="timeline" data-cat="trivia"><span class="gt-ico">📅</span><span class="gt-body"><span class="gt-top"><span class="gt-title">F1 Timeline Order</span><span class="gt-tag trivia">Trivia</span></span><span class="gt-sub">Sort 4 F1 titles oldest → newest</span></span></button>
        <button class="g-tab" data-game="cduel" data-cat="trivia"><span class="gt-ico">🏟️</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Circuit Showdown</span><span class="gt-tag trivia">Trivia</span></span><span class="gt-sub">Which track is longer or has more turns?</span></span></button>
        <button class="g-tab" data-game="path" data-cat="trivia"><span class="gt-ico">🏎️</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Constructor Path</span><span class="gt-tag trivia">Trivia</span></span><span class="gt-sub">Guess driver from career teams</span></span></button>
        <button class="g-tab" data-game="track" data-cat="trivia"><span class="gt-ico">🗺️</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Track Silhouette</span><span class="gt-tag trivia">Trivia</span></span><span class="gt-sub">Guess circuit from GPS outline</span></span></button>
        <button class="g-tab" data-game="winner" data-cat="trivia"><span class="gt-ico">🏆</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Who Won This GP?</span><span class="gt-tag trivia">Trivia</span></span><span class="gt-sub">Pick winner from 1980–2026 GPs</span></span></button>
        <button class="g-tab" data-game="duel" data-cat="trivia"><span class="gt-ico">📊</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Higher or Lower</span><span class="gt-tag trivia">Trivia</span></span><span class="gt-sub">Head-to-head F1 stats showdown</span></span></button>
        <button class="g-tab" data-game="trophy" data-cat="trivia"><span class="gt-ico">🥇</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Trophy Cabinet</span><span class="gt-tag trivia">Trivia</span></span><span class="gt-sub">Guess driver from career honours</span></span></button>
        <button class="g-tab" data-game="mates" data-cat="trivia"><span class="gt-ico">🤝</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Teammates?</span><span class="gt-tag trivia">Trivia</span></span><span class="gt-sub">Were these 2 ever teammates?</span></span></button>
        <button class="g-tab" data-game="wdc" data-cat="trivia"><span class="gt-ico">👑</span><span class="gt-body"><span class="gt-top"><span class="gt-title">World Champion</span><span class="gt-tag trivia">Trivia</span></span><span class="gt-sub">Guess WDC winner (1950–2026)</span></span></button>
        <button class="g-tab" data-game="car" data-cat="trivia"><span class="gt-ico">🏭</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Who Built This Car?</span><span class="gt-tag trivia">Trivia</span></span><span class="gt-sub">Match chassis &amp; engine to team</span></span></button>
        <button class="g-tab" data-game="pole" data-cat="trivia"><span class="gt-ico">⚡</span><span class="gt-body"><span class="gt-top"><span class="gt-title">Pole-to-Win?</span><span class="gt-tag trivia">Trivia</span></span><span class="gt-sub">Did the pole sitter win the GP?</span></span></button>
      </div>
    </aside>

    <div class="arcade-stage">
      <section class="score-bar">
        <div class="sb-pills">
          <button class="mob-toggle" id="btn-mob-games">☰ Games (20)</button>
          <span class="sb-pill">SCORE: <b id="sc-val">0 / 0</b></span>
          <span class="sb-pill fire">STREAK: <b id="st-val">🔥 0</b></span>
          <span class="sb-pill">BEST: <b id="best-val">0</b></span>
          <span class="sb-pill">START: <b id="react-best">-- ms</b></span>
        </div>
        <div style="display:flex;gap:6px">
          <button class="sb-btn" id="btn-share-score">📋 Copy Score</button>
          <button class="sb-btn" id="btn-reset-score">↺ Reset</button>
        </div>
      </section>

      <main class="arena" id="arena"><p style="color:#9a9ab4">Loading F1 database...</p></main>
    </div>
  </div>

  <footer>
    <span>F1 Battle Radar · 15-Game F1 Paddock Arcade · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/drivers/">Drivers Wiki (921)</a> · <a href="{BASE_URL}/constructors/">Constructors (187)</a> · <a href="{BASE_URL}/circuits/">3D Circuits (78)</a></span>
  </footer>
</div>
<script>
(function(){{
  const BASE = "{BASE_URL}";
  const TEAM_COLORS = {{
    "Ferrari":"#E80020","Red Bull":"#3671C6","Mercedes":"#00D2BE","McLaren":"#FF8700",
    "Aston Martin":"#229971","Alpine":"#0093CC","Renault":"#FFF500","Williams":"#64C4FF",
    "Haas":"#B6BABD","Sauber":"#52E252","Alfa Romeo":"#C92D4B","AlphaTauri":"#5E8FAA",
    "Toro Rosso":"#469BFF","RB":"#6692FF","Racing Bulls":"#6692FF","Lotus":"#D4AF37",
    "Benetton":"#00A8E8","Jordan":"#FFD600","Brawn":"#B8FF00","Force India":"#F596C8",
    "Racing Point":"#F596C8","Minardi":"#8888A0","Tyrrell":"#2B59C3","Brabham":"#E0E0F0",
  }};
  function teamCol(name) {{
    for (const [k, v] of Object.entries(TEAM_COLORS)) if (name.includes(k)) return v;
    return "#E10600";
  }}
  function esc(s) {{ return String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c])); }}
  function pick(arr) {{ return arr[Math.floor(Math.random() * arr.length)]; }}
  function shuffle(arr) {{
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) {{
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }}
    return a;
  }}

  let DATA = null, DRV_BY_ID = {{}}, game = 'grid', correctCnt = 0, totalCnt = 0, streak = 0;
  let best = Number(localStorage.getItem('f1games_best') || 0);
  let bestReact = Number(localStorage.getItem('f1games_react_ms') || 0);
  let bestPit = Number(localStorage.getItem('f1games_pit_ms') || 0);
  let lightsTimers = [];
  let activeIntervals = [];
  function clearAllTimers() {{
    clearLights();
    activeIntervals.forEach(id => clearInterval(id));
    activeIntervals = [];
    window.__f1BlindTrigger = null;
  }}
  const arena = document.getElementById('arena');

  function clearLights() {{ lightsTimers.forEach(clearTimeout); lightsTimers = []; }}

  function updateScore() {{
    document.getElementById('sc-val').textContent = `${{correctCnt}} / ${{totalCnt}}`;
    document.getElementById('st-val').textContent = `🔥 ${{streak}}`;
    if (streak > best) {{ best = streak; localStorage.setItem('f1games_best', String(best)); }}
    document.getElementById('best-val').textContent = String(best);
    document.getElementById('react-best').textContent = bestReact ? `${{bestReact}} ms` : '-- ms';
  }}

  function recordResult(ok) {{
    totalCnt++;
    if (ok) {{ correctCnt++; streak++; }} else {{ streak = 0; }}
    updateScore();
  }}

  function showFeedback(ok, msgHtml, extraLinks = []) {{
    recordResult(ok);
    const fb = document.getElementById('fb');
    const linksHtml = extraLinks.map(([u, l]) => `<a href="${{u}}" target="_blank" style="margin-left:8px;font-weight:700">${{l}} ↗</a>`).join('');
    fb.className = 'feedback show ' + (ok ? 'ok' : 'no');
    fb.innerHTML = `<div><strong>${{ok ? '✅ Correct!' : '❌ Not quite!'}}</strong> ${{msgHtml}}${{linksHtml}}</div><button class="next-btn" id="btn-next">Next Question →</button>`;
    document.getElementById('btn-next').onclick = nextQuestion;
  }}

  // 1. Constructor Path
  function renderPathGame() {{
    const pool = DATA.drivers.filter(d => d.path.length >= 2 && (d.wins > 0 || d.pods > 0 || d.starts >= 50));
    const target = pick(pool);
    const sameEra = pool.filter(d => d.id !== target.id && Math.abs(d.era[1] - target.era[1]) <= 12);
    const distractors = shuffle(sameEra.length >= 2 ? sameEra : pool.filter(d => d.id !== target.id)).slice(0, 2);
    const options = shuffle([target, ...distractors]);

    const chainHtml = target.path.map((st, idx) => {{
      const [tm, y0, y1] = st;
      return `<div class="team-node" style="border-left-color:${{teamCol(tm)}}"><div class="tn">${{esc(tm)}}</div><div class="ty">${{y0 === y1 ? y0 : `${{y0}}–${{y1}}`}}</div></div>` +
        (idx < target.path.length - 1 ? '<span class="path-arrow">→</span>' : '');
    }}).join('');

    arena.innerHTML = `<div class="q-kicker">GAME 1 · CONSTRUCTOR CAREER PATH</div>
      <h2 class="q-prompt">Which Formula 1 driver followed this constructor path?</h2>
      <div class="path-chain">${{chainHtml}}</div>
      <div class="opts">${{options.map(o => `<button class="opt-btn" data-id="${{o.id}}">${{o.flag}} ${{esc(o.name)}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;

    arena.querySelectorAll('.opt-btn').forEach(btn => btn.onclick = () => {{
      const ok = btn.dataset.id === target.id;
      arena.querySelectorAll('.opt-btn').forEach(b => {{
        b.disabled = true;
        if (b.dataset.id === target.id) b.classList.add('correct');
        else if (b === btn && !ok) b.classList.add('wrong');
      }});
      showFeedback(ok, `It was <a href="${{BASE}}/drivers/${{target.id}}/"><b>${{esc(target.name)}}</b></a> (${{target.wins}} wins, ${{target.starts}} starts).`, [[`${{BASE}}/drivers/${{target.id}}/`, 'Driver Wiki']]);
    }});
  }}

  // 2. Track Silhouette
  function renderTrackGame() {{
    const target = pick(DATA.circuits);
    const options = shuffle([target, ...shuffle(DATA.circuits.filter(c => c.slug !== target.slug)).slice(0, 2)]);
    const w = 340, h = 195, pad = 18;
    const xs = target.pts.map(p => p[0]), ys = target.pts.map(p => p[1]);
    const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys);
    const sc = Math.min((w - 2*pad)/Math.max(maxX-minX, 1e-6), (h - 2*pad)/Math.max(maxY-minY, 1e-6));
    const ox = (w - (maxX-minX)*sc)/2, oy = (h - (maxY-minY)*sc)/2;
    const poly = target.pts.map(p => `${{(ox+(p[0]-minX)*sc).toFixed(1)}},${{(oy+(p[1]-minY)*sc).toFixed(1)}}`).join(' ');
    const sx = (ox+(target.pts[0][0]-minX)*sc).toFixed(1), sy = (oy+(target.pts[0][1]-minY)*sc).toFixed(1);

    arena.innerHTML = `<div class="q-kicker">GAME 2 · GPS TRACK RADAR SILHOUETTE</div>
      <h2 class="q-prompt">Which Formula 1 circuit is shown on the radar?</h2>
      <div class="track-stage"><svg viewBox="0 0 ${{w}} ${{h}}"><polygon points="${{poly}}" fill="none" stroke="#2c2c44" stroke-width="11" stroke-linejoin="round" stroke-linecap="round"/><polygon points="${{poly}}" fill="none" stroke="#E10600" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/><circle cx="${{sx}}" cy="${{sy}}" r="5" fill="#00D2BE" stroke="#0e0e14" stroke-width="2"/></svg>
      <div class="clue-row"><span class="clue-chip">Cyan dot = Start/Finish</span></div></div>
      <div class="opts">${{options.map(o => `<button class="opt-btn" data-id="${{o.slug}}">${{esc(o.name)}}<div style="font-size:11.5px;color:#9a9ab4;font-weight:500;margin-top:3px">${{esc(o.country)}}</div></button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;

    arena.querySelectorAll('.opt-btn').forEach(btn => btn.onclick = () => {{
      const ok = btn.dataset.id === target.slug;
      arena.querySelectorAll('.opt-btn').forEach(b => {{
        b.disabled = true;
        if (b.dataset.id === target.slug) b.classList.add('correct');
        else if (b === btn && !ok) b.classList.add('wrong');
      }});
      showFeedback(ok, `That's <b>${{esc(target.name)}}</b> (${{esc(target.city)}}, ${{esc(target.country)}}).`, [[`${{BASE}}/circuits/${{target.slug}}/`, '3D Circuit Wiki']]);
    }});
  }}

  // 3. Who Won This GP?
  function renderWinnerGame() {{
    const target = pick(DATA.races);
    const options = shuffle([target.winner, ...shuffle(target.alts).slice(0, 2)]);
    arena.innerHTML = `<div class="q-kicker">GAME 3 · WHO WON THIS GRAND PRIX?</div>
      <h2 class="q-prompt">Who took the chequered flag at the ${{target.yr}} ${{esc(target.gp)}}?</h2>
      <div class="track-stage"><div style="font-size:24px;font-weight:900;color:#fff">🏁 ${{target.yr}} ${{esc(target.gp)}}</div>
      <div style="color:#00d2be;font-size:14px;margin-top:5px">${{esc(target.circuit)}} · Round ${{target.rd}}</div>
      <div class="clue-row">${{target.pole ? `<span class="clue-chip">⚡ Pole: ${{esc(target.pole)}}</span>` : ''}}<span class="clue-chip">🏭 Winning Team: ${{esc(target.team)}}</span></div></div>
      <div class="opts">${{options.map(o => `<button class="opt-btn" data-id="${{esc(o)}}">${{esc(o)}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;

    arena.querySelectorAll('.opt-btn').forEach(btn => btn.onclick = () => {{
      const ok = btn.dataset.id === target.winner;
      arena.querySelectorAll('.opt-btn').forEach(b => {{
        b.disabled = true;
        if (b.dataset.id === target.winner) b.classList.add('correct');
        else if (b === btn && !ok) b.classList.add('wrong');
      }});
      const gpUrl = `${{BASE}}/races/gp/${{target.yr}}-r${{String(target.rd).padStart(2,'0')}}/`;
      showFeedback(ok, `<a href="${{BASE}}/drivers/${{target.winner_id}}/"><b>${{esc(target.winner)}}</b></a> won for <a href="${{BASE}}/constructors/${{target.team_id}}/"><b>${{esc(target.team)}}</b></a>.`, [[gpUrl, 'Full Race Results']]);
    }});
  }}

  // 4. Higher or Lower
  function renderDuelGame() {{
    const m = pick([
      {{ key: 'wins', label: 'Grand Prix Wins 🥇' }}, {{ key: 'pods', label: 'Career Podiums 🏅' }},
      {{ key: 'poles', label: 'Pole Positions ⚡' }}, {{ key: 'fls', label: 'Fastest Laps 🟣' }},
      {{ key: 'starts', label: 'Grand Prix Starts 🏁' }},
    ]);
    const pool = DATA.drivers.filter(d => d[m.key] >= (m.key === 'starts' ? 40 : 3));
    const a = pick(pool), b = pick(pool.filter(d => d.id !== a.id && d[m.key] !== a[m.key]));
    arena.innerHTML = `<div class="q-kicker">GAME 4 · HIGHER OR LOWER STATS DUEL</div>
      <h2 class="q-prompt">Does ${{esc(b.name)}} have HIGHER or LOWER ${{m.label}} than ${{esc(a.name)}}?</h2>
      <div class="duel-grid">
        <div class="duel-card"><div class="duel-name">${{a.flag}} <a href="${{BASE}}/drivers/${{a.id}}/" target="_blank">${{esc(a.name)}}</a></div><div class="duel-meta">${{a.era[0]}}–${{a.era[1]}} · ${{esc(a.nat)}}</div><div class="duel-val">${{a[m.key]}}</div><div style="font-size:11.5px;color:#8e8ea8;margin-top:4px">${{m.label}}</div></div>
        <div class="duel-vs">VS</div>
        <div class="duel-card"><div class="duel-name">${{b.flag}} <a href="${{BASE}}/drivers/${{b.id}}/" target="_blank">${{esc(b.name)}}</a></div><div class="duel-meta">${{b.era[0]}}–${{b.era[1]}} · ${{esc(b.nat)}}</div><div class="duel-val" id="b-val">?</div><div class="hl-btns"><button class="hl-btn hi" data-ch="hi">▲ HIGHER</button><button class="hl-btn lo" data-ch="lo">▼ LOWER</button></div></div>
      </div><div class="feedback" id="fb"></div>`;

    arena.querySelectorAll('.hl-btn').forEach(btn => btn.onclick = () => {{
      const ok = (btn.dataset.ch === 'hi') === (b[m.key] > a[m.key]);
      document.getElementById('b-val').textContent = String(b[m.key]);
      document.getElementById('b-val').style.color = ok ? '#00e075' : '#ff6b66';
      arena.querySelectorAll('.hl-btn').forEach(x => x.disabled = true);
      showFeedback(ok, `<b>${{esc(b.name)}}</b> has <b>${{b[m.key]}}</b> vs ${{esc(a.name)}}'s <b>${{a[m.key]}}</b>.`, [[`${{BASE}}/drivers/${{b.id}}/`, 'Driver Wiki']]);
    }});
  }}

  // 5. Trophy Cabinet
  function renderTrophyGame() {{
    const pool = DATA.drivers.filter(d => d.wins >= 1 || d.pods >= 3);
    const draw = drawFromDeck('trophy', pool);
    const target = draw.item;
    const options = shuffle([target, ...shuffle(pool.filter(d => d.id !== target.id)).slice(0, 2)]);
    arena.innerHTML = `<div class="q-kicker">GAME 5 · TROPHY CABINET · #${{draw.num}} / ${{draw.total}}</div>
      <h2 class="q-prompt">Which Formula 1 legend owns this career trophy cabinet?</h2>
      <div class="trophy-box">
        <div class="tb-item"><div class="tk">🏁 GP Starts</div><div class="tv">${{target.starts}}</div><div style="font-size:11px;color:#9a9ab4">Era ${{target.era[0]}}–${{target.era[1]}}</div></div>
        <div class="tb-item"><div class="tk">🏆 World Titles</div><div class="tv" style="color:#ffd600">${{target.wdc}}</div></div>
        <div class="tb-item"><div class="tk">🥇 GP Wins</div><div class="tv" style="color:#e10600">${{target.wins}}</div></div>
        <div class="tb-item"><div class="tk">🏅 Podiums</div><div class="tv" style="color:#00d2be">${{target.pods}}</div></div>
        <div class="tb-item"><div class="tk">⚡ Poles</div><div class="tv">${{target.poles}}</div></div>
        <div class="tb-item"><div class="tk">🟣 Fastest Laps</div><div class="tv" style="color:#d29aff">${{target.fls}}</div></div>
      </div>
      <div class="opts">${{options.map(o => `<button class="opt-btn" data-id="${{o.id}}">${{esc(o.name)}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;

    arena.querySelectorAll('.opt-btn').forEach(btn => btn.onclick = () => {{
      const ok = btn.dataset.id === target.id;
      arena.querySelectorAll('.opt-btn').forEach(b => {{
        b.disabled = true;
        if (b.dataset.id === target.id) b.classList.add('correct');
        else if (b === btn && !ok) b.classList.add('wrong');
      }});
      showFeedback(ok, `That's <a href="${{BASE}}/drivers/${{target.id}}/"><b>${{esc(target.name)}}</b></a> (${{target.era[0]}}–${{target.era[1]}}).`);
    }});
  }}

  // 6. NEW: Teammates Challenge (Yes / No)
  function renderMatesGame() {{
    const isYes = Math.random() < 0.52;
    let a, b, tmName = '', tmId = '', y0 = 0, y1 = 0;
    const mateSet = new Set(DATA.teammates.map(t => `${{t[0]}}|${{t[1]}}`));
    if (isYes) {{
      const pair = pick(DATA.teammates);
      a = DRV_BY_ID[pair[0]]; b = DRV_BY_ID[pair[1]];
      tmName = pair[2]; tmId = pair[3]; y0 = pair[4]; y1 = pair[5];
    }} else {{
      const pool = DATA.drivers.filter(d => d.era[1] >= 1980 && d.starts >= 35);
      for (let tries = 0; tries < 40; tries++) {{
        const x = pick(pool);
        const near = pool.filter(y => y.id !== x.id && Math.abs(y.era[1] - x.era[1]) <= 10);
        const y = pick(near.length ? near : pool);
        const k1 = `${{x.id < y.id ? x.id : y.id}}|${{x.id < y.id ? y.id : x.id}}`;
        if (!mateSet.has(k1)) {{ a = x; b = y; break; }}
      }}
    }}
    arena.innerHTML = `<div class="q-kicker">GAME 6 · TEAMMATES CHALLENGE</div>
      <h2 class="q-prompt">Were these two drivers EVER Formula 1 teammates in the same season?</h2>
      <div class="duel-grid">
        <div class="duel-card"><div class="duel-name">${{a.flag}} ${{esc(a.name)}}</div><div class="duel-meta">${{a.era[0]}}–${{a.era[1]}} · ${{esc(a.nat)}}</div></div>
        <div class="duel-vs">🤝</div>
        <div class="duel-card"><div class="duel-name">${{b.flag}} ${{esc(b.name)}}</div><div class="duel-meta">${{b.era[0]}}–${{b.era[1]}} · ${{esc(b.nat)}}</div></div>
      </div>
      <div class="opts two"><button class="opt-btn" data-ans="yes">✅ YES — TEAMMATES</button><button class="opt-btn" data-ans="no">❌ NO — NEVER TEAMMATES</button></div>
      <div class="feedback" id="fb"></div>`;

    arena.querySelectorAll('.opt-btn').forEach(btn => btn.onclick = () => {{
      const ok = (btn.dataset.ans === 'yes') === isYes;
      arena.querySelectorAll('.opt-btn').forEach(x => {{
        x.disabled = true;
        if ((x.dataset.ans === 'yes') === isYes) x.classList.add('correct');
        else if (x === btn && !ok) x.classList.add('wrong');
      }});
      const msg = isYes
        ? `They were teammates at <a href="${{BASE}}/constructors/${{tmId}}/"><b>${{esc(tmName)}}</b></a> (${{y0 === y1 ? y0 : `${{y0}}–${{y1}}`}})!`
        : `<a href="${{BASE}}/drivers/${{a.id}}/"><b>${{esc(a.name)}}</b></a> and <a href="${{BASE}}/drivers/${{b.id}}/"><b>${{esc(b.name)}}</b></a> never raced as F1 teammates.`;
      showFeedback(ok, msg);
    }});
  }}

  // 7. NEW: Guess the World Champion by Year (1950-2026)
  function renderWdcGame() {{
    const target = pick(DATA.champions);
    const options = shuffle([[target.cid, target.name], ...shuffle(target.alts).slice(0, 2)]);
    arena.innerHTML = `<div class="q-kicker">GAME 7 · GUESS THE WORLD CHAMPION (1950–2026)</div>
      <h2 class="q-prompt">Who won the ${{target.yr}} Formula 1 Drivers' World Championship?</h2>
      <div class="track-stage">
        <div style="font-size:38px;font-weight:900;color:#ffd600">🏆 ${{target.yr}} F1 SEASON</div>
        <div class="clue-row">
          ${{target.wcc !== '—' ? `<span class="clue-chip">🏭 Constructors' Champion: ${{esc(target.wcc)}}</span>` : ''}}
          <span class="clue-chip">📊 Winning Points Total: ${{target.pts}} pts</span>
        </div>
      </div>
      <div class="opts">${{options.map(([id, n]) => `<button class="opt-btn" data-id="${{id}}">${{esc(n)}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;

    arena.querySelectorAll('.opt-btn').forEach(btn => btn.onclick = () => {{
      const ok = btn.dataset.id === target.cid;
      arena.querySelectorAll('.opt-btn').forEach(b => {{
        b.disabled = true;
        if (b.dataset.id === target.cid) b.classList.add('correct');
        else if (b === btn && !ok) b.classList.add('wrong');
      }});
      showFeedback(ok, `<a href="${{BASE}}/drivers/${{target.cid}}/"><b>${{esc(target.name)}}</b></a> won the ${{target.yr}} World Championship!`, [[`${{BASE}}/races/season/${{target.yr}}/`, `${{target.yr}} Season Archive`]]);
    }});
  }}

  // 8. NEW: Who Built This F1 Car?
  function renderCarGame() {{
    const target = pick(DATA.cars);
    const otherTeams = [];
    const seen = new Set([target.cid]);
    for (const c of shuffle(DATA.cars)) {{
      if (!seen.has(c.cid)) {{ seen.add(c.cid); otherTeams.push([c.cid, c.team]); }}
      if (otherTeams.length === 2) break;
    }}
    const options = shuffle([[target.cid, target.team], ...otherTeams]);
    arena.innerHTML = `<div class="q-kicker">GAME 8 · WHICH CONSTRUCTOR BUILT THIS CAR?</div>
      <h2 class="q-prompt">Which Formula 1 constructor built this iconic chassis?</h2>
      <div class="track-stage">
        <div style="font-size:34px;font-weight:900;color:#fff;font-family:ui-monospace,monospace">🏎️ ${{esc(target.ch)}}</div>
        <div class="clue-row">
          <span class="clue-chip">📅 Season: ${{target.yr}}</span>
          <span class="clue-chip">⚙️ Engine: ${{esc(target.eng)}}</span>
        </div>
      </div>
      <div class="opts">${{options.map(([id, t]) => `<button class="opt-btn" data-id="${{id}}">${{esc(t)}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;

    arena.querySelectorAll('.opt-btn').forEach(btn => btn.onclick = () => {{
      const ok = btn.dataset.id === target.cid;
      arena.querySelectorAll('.opt-btn').forEach(b => {{
        b.disabled = true;
        if (b.dataset.id === target.cid) b.classList.add('correct');
        else if (b === btn && !ok) b.classList.add('wrong');
      }});
      showFeedback(ok, `The <b>${{esc(target.ch)}}</b> (${{target.yr}}) was built by <a href="${{BASE}}/constructors/${{target.cid}}/"><b>${{esc(target.team)}}</b></a>.`, [[`${{BASE}}/constructors/${{target.cid}}/`, 'Constructor Wiki']]);
    }});
  }}

  // 9. NEW: Pole-to-Win?
  function renderPoleGame() {{
    const pool = DATA.races.filter(r => r.pole);
    const target = pick(pool);
    const converted = target.pole_id === target.winner_id;
    arena.innerHTML = `<div class="q-kicker">GAME 9 · POLE-TO-WIN CHALLENGE</div>
      <h2 class="q-prompt">Did ${{esc(target.pole)}} convert Pole Position into Victory?</h2>
      <div class="track-stage">
        <div style="font-size:24px;font-weight:900;color:#fff">⚡ ${{target.yr}} ${{esc(target.gp)}}</div>
        <div style="color:#00d2be;font-size:14px;margin-top:4px">${{esc(target.circuit)}}</div>
        <div class="clue-row"><span class="clue-chip">⚡ Pole Sitter: ${{esc(target.pole)}}</span></div>
      </div>
      <div class="opts two"><button class="opt-btn" data-ans="yes">✅ YES — WON FROM POLE</button><button class="opt-btn" data-ans="no">❌ NO — SOMEONE ELSE WON</button></div>
      <div class="feedback" id="fb"></div>`;

    arena.querySelectorAll('.opt-btn').forEach(btn => btn.onclick = () => {{
      const ok = (btn.dataset.ans === 'yes') === converted;
      arena.querySelectorAll('.opt-btn').forEach(x => {{
        x.disabled = true;
        if ((x.dataset.ans === 'yes') === converted) x.classList.add('correct');
        else if (x === btn && !ok) x.classList.add('wrong');
      }});
      const gpUrl = `${{BASE}}/races/gp/${{target.yr}}-r${{String(target.rd).padStart(2,'0')}}/`;
      const msg = converted
        ? `<a href="${{BASE}}/drivers/${{target.winner_id}}/"><b>${{esc(target.winner)}}</b></a> converted pole into victory!`
        : `<a href="${{BASE}}/drivers/${{target.winner_id}}/"><b>${{esc(target.winner)}}</b></a> (${{esc(target.team)}}) won instead of pole sitter ${{esc(target.pole)}}.`;
      showFeedback(ok, msg, [[gpUrl, 'Full Race Results']]);
    }});
  }}

  // 10. NEW: F1 Lights-Out Start Reaction Test
  function renderLightsGame() {{
    clearLights();
    let phase = 'idle'; // idle | seq | go | done
    let goTime = 0;

    arena.innerHTML = `<div class="q-kicker">GAME 10 · F1 LIGHTS-OUT REACTION TEST</div>
      <h2 class="q-prompt">Wait for all 5 Red Lights — then click or press SPACE the instant they go out!</h2>
      <div class="lights-gantry" id="gantry">
        ${{[0,1,2,3,4].map(i => `<div class="light-pod" data-pod="${{i}}"><div class="bulb"></div><div class="bulb"></div></div>`).join('')}}
      </div>
      <div class="react-readout" id="r-out">Click the lights gantry to start!</div>
      <p style="text-align:center;color:#9a9ab4;font-size:12.5px">Average F1 driver reaction time: <b>200–250 ms</b> · Under 200 ms = World Champion reflexes!</p>`;

    const gantry = document.getElementById('gantry');
    const out = document.getElementById('r-out');
    const pods = Array.from(gantry.querySelectorAll('.light-pod'));
    const setPod = (i, on) => pods[i].querySelectorAll('.bulb').forEach(b => b.classList.toggle('red', on));

    function startSeq() {{
      clearLights();
      pods.forEach((_, i) => setPod(i, false));
      phase = 'seq';
      out.style.color = '#ffd600';
      out.textContent = 'HOLD STEADY...';
      for (let i = 0; i < 5; i++) {{
        lightsTimers.push(setTimeout(() => setPod(i, true), (i + 1) * 700));
      }}
      const delay = 5 * 700 + 800 + Math.random() * 2400;
      lightsTimers.push(setTimeout(() => {{
        pods.forEach((_, i) => setPod(i, false));
        phase = 'go';
        goTime = performance.now();
        out.style.color = '#00e075';
        out.textContent = 'LIGHTS OUT!! GO!!';
      }}, delay));
    }}

    function trigger() {{
      if (phase === 'idle' || phase === 'done') {{ startSeq(); return; }}
      if (phase === 'seq') {{
        clearLights();
        phase = 'done';
        out.style.color = '#ff5b57';
        out.textContent = '🚨 JUMP START! (+5s Penalty) — Click to retry';
        return;
      }}
      if (phase === 'go') {{
        const ms = Math.round(performance.now() - goTime);
        phase = 'done';
        if (!bestReact || ms < bestReact) {{
          bestReact = ms;
          localStorage.setItem('f1games_react_ms', String(bestReact));
          updateScore();
        }}
        const rank = ms < 190 ? '🏆 SUPERHUMAN!' : ms < 240 ? '🏎️ F1 DRIVER LEVEL!' : ms < 310 ? '⚡ SOLID START!' : '🐢 WHEELSPIN!';
        out.style.color = '#00d2be';
        out.textContent = `${{ms}} ms · ${{rank}} (Click to retry)`;
      }}
    }}

    gantry.onclick = trigger;
    window.__f1LightsTrigger = trigger;
  }}

  /* 11. F1 PADDOCK GRID (3x3 Immaculate Grid) */
  function renderGridGame() {{
    const hasTeam = (d, k) => d.path.some(p => p[0].toLowerCase().includes(k));
    const CRITERIA = [
      {{ label: '🔴 Ferrari', fn: d => hasTeam(d, 'ferrari') }},
      {{ label: '🟠 McLaren', fn: d => hasTeam(d, 'mclaren') }},
      {{ label: '🔵 Williams', fn: d => hasTeam(d, 'williams') }},
      {{ label: '🔷 Red Bull', fn: d => hasTeam(d, 'red bull') }},
      {{ label: '🟢 Mercedes', fn: d => hasTeam(d, 'mercedes') }},
      {{ label: '🟡 Renault / Alpine', fn: d => hasTeam(d, 'renault') || hasTeam(d, 'alpine') }},
      {{ label: '⚪ Sauber / Alfa', fn: d => hasTeam(d, 'sauber') || hasTeam(d, 'alfa romeo') }},
      {{ label: '🏆 World Champion', fn: d => d.wdc > 0 }},
      {{ label: '🥇 5+ GP Wins', fn: d => d.wins >= 5 }},
      {{ label: '🇬🇧 British', fn: d => d.nat === 'United Kingdom' }},
      {{ label: '🇩🇪 German', fn: d => d.nat === 'Germany' }},
      {{ label: '🇫🇷 French', fn: d => d.nat === 'France' }},
      {{ label: '🇧🇷 Brazilian', fn: d => d.nat === 'Brazil' }},
      {{ label: '🏁 150+ Starts', fn: d => d.starts >= 150 }},
    ];
    let rows = [], cols = [], validMap = [];
    for (let attempt = 0; attempt < 80; attempt++) {{
      const sh = shuffle(CRITERIA);
      const rC = sh.slice(0, 3), cC = sh.slice(3, 6);
      const vm = [];
      let okAll = true;
      for (let r = 0; r < 3; r++) {{
        for (let c = 0; c < 3; c++) {{
          const matches = DATA.drivers.filter(d => rC[r].fn(d) && cC[c].fn(d));
          if (matches.length < 2) {{ okAll = false; break; }}
          vm.push(matches);
        }}
        if (!okAll) break;
      }}
      if (okAll) {{ rows = rC; cols = cC; validMap = vm; break; }}
    }}
    const state = Array(9).fill(null);
    const usedIds = new Set();
    let selCell = 0, solved = 0, lives = 12;

    function drawGrid() {{
      let htmlG = `<div class="q-kicker">PADDOCK GAME 1 · 3×3 F1 IMMACULATE GRID</div>
        <h2 class="q-prompt">Fill all 9 cells with 9 unique F1 drivers matching BOTH row &amp; column!</h2>
        <div style="text-align:center;font-size:12.5px;color:#9ea0bc;margin:-6px 0 10px">⚠️ <b>Rule:</b> Each driver can only be used <b>once</b> per grid (no duplicates). Click <b>✕</b> on a filled cell to free up a driver for another square.</div>
        <div style="display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-bottom:8px;font-family:ui-monospace,monospace;font-size:12.5px">
          <span class="sb-pill">SOLVED: <b>${{solved}} / 9</b></span>
          <span class="sb-pill">GUESSES LEFT: <b>${{lives}}</b></span>
          <button class="sb-btn" id="ig-reveal">👁 Reveal All</button>
          <button class="sb-btn" id="ig-new">🔀 New 3×3 Grid</button>
        </div>
        <div class="ig-grid">
          <div class="ig-hdr" style="color:#e10600">F1 GRID</div>
          ${{cols.map(c => `<div class="ig-hdr">${{c.label}}</div>`).join('')}}`;
      for (let r = 0; r < 3; r++) {{
        htmlG += `<div class="ig-hdr">${{rows[r].label}}</div>`;
        for (let c = 0; c < 3; c++) {{
          const idx = r * 3 + c;
          const st = state[idx];
          const cls = st ? (st.rev ? 'ig-cell rev locked' : 'ig-cell ok locked') : (selCell === idx ? 'ig-cell sel' : 'ig-cell');
          htmlG += `<div class="${{cls}}" data-cell="${{idx}}" style="position:relative">${{
            st ? `${{!st.rev ? `<button type="button" class="ig-rm" data-rm="${{idx}}" title="Remove driver &amp; reuse elsewhere" style="position:absolute;top:4px;right:4px;background:rgba(14,14,22,.82);border:1px solid #3c3e5a;color:#ff7874;border-radius:4px;font-size:11px;font-weight:900;padding:1px 5px;cursor:pointer;line-height:1.2">✕</button>` : ''}}<span class="cn">${{st.d.flag}} ${{esc(st.d.name)}}</span><span class="cs">${{st.rev ? 'Revealed' : '✅ Correct'}}</span>`
               : `<span class="cs">${{selCell === idx ? '👇 Type below' : 'Click to pick'}}</span>`
          }}</div>`;
        }}
      }}
      htmlG += `</div>
        <div class="ac-box">
          <input type="search" id="ig-in" placeholder="${{selCell >= 0 ? `Driver for ${{rows[Math.floor(selCell/3)].label}} × ${{cols[selCell%3].label}}...` : 'Grid complete!'}}" ${{selCell < 0 ? 'disabled' : ''}} autocomplete="off">
          <div class="ac-list" id="ig-ac" style="display:none"></div>
        </div>
        <div id="ig-msg" style="text-align:center;font-size:13px;color:#ffd600;min-height:20px"></div>`;
      arena.innerHTML = htmlG;

      arena.querySelectorAll('.ig-cell:not(.locked)').forEach(el => {{
        el.onclick = () => {{ selCell = Number(el.dataset.cell); drawGrid(); document.getElementById('ig-in')?.focus(); }};
      }});
      arena.querySelectorAll('.ig-rm').forEach(btn => {{
        btn.onclick = (ev) => {{
          ev.stopPropagation();
          const idx = Number(btn.dataset.rm);
          if (state[idx] && !state[idx].rev) {{
            usedIds.delete(state[idx].d.id);
            state[idx] = null;
            solved = Math.max(0, solved - 1);
            selCell = idx;
            drawGrid();
            document.getElementById('ig-in')?.focus();
          }}
        }};
      }});
      document.getElementById('ig-new').onclick = renderGridGame;
      document.getElementById('ig-reveal').onclick = () => {{
        for (let i = 0; i < 9; i++) {{
          if (!state[i]) {{
            const cand = validMap[i].find(d => !usedIds.has(d.id)) || validMap[i][0];
            state[i] = {{ d: cand, rev: true }};
          }}
        }}
        selCell = -1;
        drawGrid();
      }};

      const inp = document.getElementById('ig-in');
      const ac = document.getElementById('ig-ac');
      const msg = document.getElementById('ig-msg');
      if (inp && selCell >= 0) {{
        inp.oninput = () => {{
          const q = inp.value.trim().toLowerCase();
          if (q.length < 2) {{ ac.style.display = 'none'; msg.textContent = ''; return; }}
          const allMatches = DATA.drivers.filter(d => d.name.toLowerCase().includes(q));
          const hits = allMatches.filter(d => !usedIds.has(d.id)).slice(0, 8);
          if (!hits.length) {{
            ac.style.display = 'none';
            msg.textContent = allMatches.length ? '⚠️ Already used in another square — no duplicate drivers allowed! Click ✕ on that cell to free them.' : '';
            return;
          }}
          msg.textContent = '';
          ac.innerHTML = hits.map(d => `<div class="ac-item" data-did="${{d.id}}"><span>${{d.flag}} <b>${{esc(d.name)}}</b></span><span style="color:#9a9ab4">${{d.era[0]}}–${{d.era[1]}}</span></div>`).join('');
          ac.style.display = 'block';
          ac.querySelectorAll('.ac-item').forEach(it => it.onclick = () => {{
            const drv = DRV_BY_ID[it.dataset.did];
            const isValid = validMap[selCell].some(x => x.id === drv.id);
            lives--;
            if (isValid) {{
              state[selCell] = {{ d: drv, rev: false }};
              usedIds.add(drv.id);
              solved++;
              recordResult(true);
              selCell = state.findIndex(x => !x);
              drawGrid();
              if (selCell >= 0) document.getElementById('ig-in')?.focus();
            }} else {{
              recordResult(false);
              msg.textContent = `❌ ${{drv.name}} does not match ${{rows[Math.floor(selCell/3)].label}} × ${{cols[selCell%3].label}}! (${{lives}} guesses left)`;
              inp.value = '';
              ac.style.display = 'none';
              if (lives <= 0) document.getElementById('ig-reveal').click();
            }}
          }});
        }};
      }}
    }}
    drawGrid();
  }}

  const _decks = {{}};
  function drawFromDeck(key, pool) {{
    if (!pool || !pool.length) return null;
    if (!_decks[key] || !_decks[key].length) {{
      _decks[key] = shuffle(pool.map((_, i) => i));
      _decks[key + '_seen'] = 0;
    }}
    _decks[key + '_seen'] = (_decks[key + '_seen'] || 0) + 1;
    return {{ item: pool[_decks[key].pop()], num: _decks[key + '_seen'], total: pool.length }};
  }}

  /* 12. F1 WORDLE (Stewordle Mystery Driver — 240+ Drivers Non-Repeating Deck!) */
  function renderWordleGame() {{
    const pool = DATA.drivers.filter(d => d.wins >= 1 || d.pods >= 1 || d.starts >= 30);
    const draw = drawFromDeck('wordle', pool);
    const target = draw.item;
    const targetTeams = new Set(target.path.map(p => p[0]));
    const guesses = [];
    let won = false, over = false;

    function drawWordle() {{
      const rowsHtml = guesses.map(g => {{
        const natC = g.nat === target.nat ? 'g' : 'r';
        const dDiff = g.era[0] - target.era[0];
        const eraC = dDiff === 0 ? 'g' : Math.abs(dDiff) <= 3 ? 'y' : 'r';
        const eraArr = dDiff === 0 ? '' : (dDiff < 0 ? ' ⬆️' : ' ⬇️');
        const wDiff = g.wins - target.wins;
        const wC = wDiff === 0 ? 'g' : Math.abs(wDiff) <= 5 ? 'y' : 'r';
        const wArr = wDiff === 0 ? '' : (wDiff < 0 ? ' ⬆️' : ' ⬇️');
        const cDiff = g.wdc - target.wdc;
        const cC = cDiff === 0 ? 'g' : 'r';
        const cArr = cDiff === 0 ? '' : (cDiff < 0 ? ' ⬆️' : ' ⬇️');
        const shared = g.path.filter(p => targetTeams.has(p[0])).map(p => p[0]);
        const tC = g.id === target.id ? 'g' : (shared.length ? 'y' : 'r');
        const tTxt = shared.length ? shared.slice(0, 2).join(', ') : (g.path[g.path.length - 1][0]);
        return `<tr>
          <td class="wd-cell ${{g.id === target.id ? 'g' : ''}}">${{g.flag}} ${{esc(g.name)}}</td>
          <td class="wd-cell ${{natC}}">${{g.flag}} ${{esc(g.nat)}}</td>
          <td class="wd-cell ${{eraC}}">${{g.era[0]}}${{eraArr}}</td>
          <td class="wd-cell ${{wC}}">${{g.wins}}${{wArr}}</td>
          <td class="wd-cell ${{cC}}">${{g.wdc}}${{cArr}}</td>
          <td class="wd-cell ${{tC}}">${{esc(tTxt)}}</td>
        </tr>`;
      }}).join('');

      arena.innerHTML = `<div class="q-kicker">PADDOCK GAME 2 · F1 WORDLE · MYSTERY DRIVER #${{draw.num}} / ${{draw.total}}</div>
        <h2 class="q-prompt">Guess the Mystery F1 Driver in 6 tries! (🟩 Exact · 🟨 Close / Shared Team · ⬆️⬇️ Higher/Lower)</h2>
        <div class="ac-box">
          <input type="search" id="wd-in" placeholder="${{over ? 'Game over!' : `Guess ${{guesses.length + 1}} of 6 — type any F1 driver...`}}" ${{over ? 'disabled' : ''}} autocomplete="off">
          <div class="ac-list" id="wd-ac" style="display:none"></div>
        </div>
        ${{guesses.length ? `<div class="table-wrap" style="margin-top:12px"><table class="wd-table" data-no-enhance="1">
          <thead><tr><th>Driver</th><th>Nationality</th><th>Debut Yr</th><th>GP Wins</th><th>WDC</th><th>Team Match</th></tr></thead>
          <tbody>${{rowsHtml}}</tbody></table></div>` : ''}}
        <div class="feedback ${{over ? 'show ' + (won ? 'ok' : 'no') : ''}}" id="fb">
          <div>${{over ? (won ? `✅ Brilliant! You solved <b>${{target.flag}} ${{esc(target.name)}}</b> in ${{guesses.length}}/6 tries!` : `❌ Out of tries! The mystery driver was <a href="${{BASE}}/drivers/${{target.id}}/"><b>${{target.flag}} ${{esc(target.name)}}</b></a> (${{target.wins}}W, ${{target.wdc}} WDC, debut ${{target.era[0]}}).`) : ''}}</div>
          <button class="next-btn" id="wd-next">New Mystery Driver →</button>
        </div>`;

      const nxt = document.getElementById('wd-next');
      if (nxt) nxt.onclick = renderWordleGame;
      const inp = document.getElementById('wd-in');
      const ac = document.getElementById('wd-ac');
      if (inp && !over) {{
        inp.focus();
        inp.oninput = () => {{
          const q = inp.value.trim().toLowerCase();
          if (q.length < 2) {{ ac.style.display = 'none'; return; }}
          const used = new Set(guesses.map(x => x.id));
          const hits = DATA.drivers.filter(d => !used.has(d.id) && d.name.toLowerCase().includes(q)).slice(0, 8);
          if (!hits.length) {{ ac.style.display = 'none'; return; }}
          ac.innerHTML = hits.map(d => `<div class="ac-item" data-did="${{d.id}}"><span>${{d.flag}} <b>${{esc(d.name)}}</b></span><span style="color:#9a9ab4">${{d.era[0]}}–${{d.era[1]}}</span></div>`).join('');
          ac.style.display = 'block';
          ac.querySelectorAll('.ac-item').forEach(it => it.onclick = () => {{
            const g = DRV_BY_ID[it.dataset.did];
            guesses.push(g);
            if (g.id === target.id) {{ won = true; over = true; recordResult(true); }}
            else if (guesses.length >= 6) {{ over = true; recordResult(false); }}
            drawWordle();
          }});
        }};
      }}
    }}
    drawWordle();
  }}

  /* 13. GRILL THE GRID (60-Second Paddock Blitz) */
  function renderGrillGame() {{
    const CATS = [
      {{ id: 'wdc', label: '🏆 F1 World Champions (1950–2026)', list: () => DATA.drivers.filter(d => d.wdc > 0) }},
      {{ id: 'ferrari', label: '🔴 Ferrari Race Winners', list: () => DATA.drivers.filter(d => d.wins > 0 && d.path.some(p => p[0] === 'Ferrari')) }},
      {{ id: 'mclaren', label: '🟠 McLaren Race Winners', list: () => DATA.drivers.filter(d => d.wins > 0 && d.path.some(p => p[0] === 'McLaren')) }},
      {{ id: 'grid26', label: '🟢 2025/2026 Active F1 Drivers', list: () => DATA.drivers.filter(d => d.era[1] >= 2025) }},
      {{ id: 'uk', label: '🇬🇧 British F1 Race Winners', list: () => DATA.drivers.filter(d => d.nat === 'United Kingdom' && d.wins > 0) }},
    ];
    let catIdx = 0;

    function startCat(idx) {{
      clearAllTimers();
      catIdx = idx;
      const cat = CATS[catIdx];
      const targets = cat.list();
      const found = new Set();
      let left = 60, started = false, ended = false;

      function norm(s) {{ return s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]/g, ''); }}
      const lookup = targets.map(d => ({{
        d,
        full: norm(d.name),
        last: norm(d.name.split(' ').slice(-1)[0]),
      }}));

      arena.innerHTML = `<div class="q-kicker">PADDOCK GAME 3 · GRILL THE GRID (60s BLITZ)</div>
        <h2 class="q-prompt">${{cat.label}} — Type surnames as fast as you can!</h2>
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px">
          ${{CATS.map((c, i) => `<button class="sb-btn" style="${{i === catIdx ? 'border-color:#e10600;color:#fff' : ''}}" data-gcat="${{i}}">${{c.label}}</button>`).join('')}}
        </div>
        <div class="blitz-top">
          <div class="ac-box" style="margin:0;flex:1;min-width:220px"><input type="text" id="gr-in" placeholder="Start typing any driver surname (e.g. Verstappen, Senna, Prost)..." autocomplete="off"></div>
          <div class="blitz-timer" id="gr-t">60s</div>
          <span class="sb-pill">FOUND: <b id="gr-cnt">0 / ${{targets.length}}</b></span>
          <button class="sb-btn" id="gr-giveup">🏳️ Give Up</button>
        </div>
        <div class="blitz-chips" id="gr-chips">
          ${{targets.map(d => `<span class="b-chip" data-bid="${{d.id}}">??? (${{d.era[0]}}–${{d.era[1]}})</span>`).join('')}}
        </div>`;

      arena.querySelectorAll('[data-gcat]').forEach(b => b.onclick = () => startCat(Number(b.dataset.gcat)));
      const inp = document.getElementById('gr-in');
      const tEl = document.getElementById('gr-t');
      const cntEl = document.getElementById('gr-cnt');
      inp.focus();

      function finishBlitz() {{
        if (ended) return;
        ended = true;
        clearAllTimers();
        inp.disabled = true;
        targets.forEach(d => {{
          if (!found.has(d.id)) {{
            const ch = arena.querySelector(`[data-bid="${{d.id}}"]`);
            if (ch) {{ ch.classList.add('miss'); ch.textContent = `${{d.flag}} ${{d.name}}`; }}
          }}
        }});
        recordResult(found.size >= Math.ceil(targets.length * 0.5));
      }}

      document.getElementById('gr-giveup').onclick = finishBlitz;
      inp.oninput = () => {{
        if (ended) return;
        if (!started) {{
          started = true;
          const iv = setInterval(() => {{
            left--;
            tEl.textContent = `${{left}}s`;
            if (left <= 10) tEl.style.color = '#e10600';
            if (left <= 0) finishBlitz();
          }}, 1000);
          activeIntervals.push(iv);
        }}
        const q = norm(inp.value);
        if (q.length < 3) return;
        let hitAny = false;
        for (const item of lookup) {{
          if (!found.has(item.d.id) && (q === item.last || q === item.full)) {{
            found.add(item.d.id);
            const ch = arena.querySelector(`[data-bid="${{item.d.id}}"]`);
            if (ch) {{ ch.classList.add('hit'); ch.textContent = `✅ ${{item.d.flag}} ${{item.d.name}}`; }}
            hitAny = true;
          }}
        }}
        if (hitAny) {{
          inp.value = '';
          cntEl.textContent = `${{found.size}} / ${{targets.length}}`;
          if (found.size === targets.length) finishBlitz();
        }}
      }};
    }}
    startCat(0);
  }}

  /* 14. PIT STOP WHEEL-GUN CHALLENGE */
  function renderPitstopGame() {{
    let phase = 'idle', startT = 0, step = 0, order = [], rafId = null;

    arena.innerHTML = `<div class="q-kicker">PADDOCK GAME 4 · PIT STOP WHEEL-GUN CHALLENGE</div>
      <h2 class="q-prompt">Tap the highlighted tyre corners in order, then smash GREEN RELEASE! Beat Red Bull's 1.80s!</h2>
      <div class="pit-box">
        <div class="react-readout" id="pit-t" style="font-size:40px;margin:4px 0">0.00 s</div>
        <div style="font-size:12px;color:#9a9ab4;margin-bottom:10px" id="pit-sub">Best Pit Stop: <b>${{bestPit ? (bestPit/1000).toFixed(2) + 's' : '--'}}</b> · World Record: <b style="color:#ffd600">1.80s (Red Bull)</b></div>
        <div class="pit-car-grid">
          <button class="wheel-btn" id="w-fl">🛞 FL<br><span style="font-size:11px;font-weight:600">Front Left</span></button>
          <div class="pit-chassis">F1 PIT<br>BOX</div>
          <button class="wheel-btn" id="w-fr">🛞 FR<br><span style="font-size:11px;font-weight:600">Front Right</span></button>
          <button class="wheel-btn" id="w-rl">🛞 RL<br><span style="font-size:11px;font-weight:600">Rear Left</span></button>
          <div style="font-size:11px;color:#9a9ab4;font-family:ui-monospace,monospace">DIFFUSER</div>
          <button class="wheel-btn" id="w-rr">🛞 RR<br><span style="font-size:11px;font-weight:600">Rear Right</span></button>
        </div>
        <button class="next-btn" id="pit-go" style="width:100%;font-size:15px;padding:13px">🏁 BOX, BOX! START PIT STOP</button>
      </div>`;

    const tEl = document.getElementById('pit-t');
    const subEl = document.getElementById('pit-sub');
    const goBtn = document.getElementById('pit-go');
    const wIds = ['w-fl', 'w-fr', 'w-rl', 'w-rr'];

    function highlightNext() {{
      wIds.forEach(id => document.getElementById(id).classList.remove('target'));
      if (step < 4) {{
        document.getElementById(order[step]).classList.add('target');
      }} else {{
        phase = 'release';
        goBtn.style.background = '#00d26a';
        goBtn.style.color = '#0a0a10';
        goBtn.textContent = '🟢 GREEN LIGHT! RELEASE CAR NOW!';
      }}
    }}

    function startPit() {{
      clearAllTimers();
      phase = 'wheels';
      step = 0;
      order = shuffle(wIds);
      wIds.forEach(id => document.getElementById(id).classList.remove('done', 'target'));
      goBtn.style.background = '#2a2a40';
      goBtn.style.color = '#9a9ab4';
      goBtn.textContent = '🔧 CHANGE ALL 4 TYRES...';
      startT = performance.now();
      const iv = setInterval(() => {{
        if (phase === 'wheels' || phase === 'release') {{
          tEl.textContent = ((performance.now() - startT) / 1000).toFixed(2) + ' s';
        }}
      }}, 30);
      activeIntervals.push(iv);
      highlightNext();
    }}

    wIds.forEach(id => {{
      document.getElementById(id).onclick = () => {{
        if (phase !== 'wheels' || order[step] !== id) return;
        document.getElementById(id).classList.remove('target');
        document.getElementById(id).classList.add('done');
        step++;
        highlightNext();
      }};
    }});

    goBtn.onclick = () => {{
      if (phase === 'idle' || phase === 'done') {{ startPit(); return; }}
      if (phase === 'release') {{
        const ms = Math.round(performance.now() - startT);
        phase = 'done';
        clearAllTimers();
        const sec = (ms / 1000).toFixed(2);
        tEl.textContent = `${{sec}} s`;
        if (!bestPit || ms < bestPit) {{
          bestPit = ms;
          localStorage.setItem('f1games_pit_ms', String(bestPit));
        }}
        const rank = ms <= 1800 ? '🏆 NEW WORLD RECORD!! FASTER THAN RED BULL!' : ms <= 2300 ? '⚡ CHAMPIONSHIP PIT CREW!' : ms <= 3000 ? '👍 SOLID MIDFIELD STOP' : '🔧 STICKY WHEEL NUT! TRY AGAIN';
        subEl.innerHTML = `<b style="color:#00e075">${{rank}}</b> · Best: <b>${{(bestPit/1000).toFixed(2)}}s</b>`;
        goBtn.style.background = '#e10600';
        goBtn.style.color = '#fff';
        goBtn.textContent = '↺ BOX AGAIN (RETRY)';
      }}
    }};
  }}

  /* 15. 10-SECOND BLIND STOP (Famous F1 Driver Paddock Test) */
  function renderBlind10Game() {{
    let phase = 'idle', startT = 0;

    arena.innerHTML = `<div class="q-kicker">PADDOCK GAME 5 · THE 10-SECOND BLIND STOP CHALLENGE</div>
      <h2 class="q-prompt">Played by Verstappen, Leclerc &amp; Norris! Timer hides after 2.0s — stop it at EXACTLY 10.000s!</h2>
      <div class="blind-clock" id="bl-clk">0.000 s</div>
      <div style="text-align:center">
        <button class="next-btn" id="bl-btn" style="font-size:16px;padding:13px 32px">▶ START TIMER (or press SPACE)</button>
      </div>
      <p id="bl-res" style="text-align:center;margin-top:14px;font-size:14px;color:#9a9ab4">Click START or press SPACE. After 2 seconds the clock goes blind — count to 10 in your head!</p>`;

    const clk = document.getElementById('bl-clk');
    const btn = document.getElementById('bl-btn');
    const res = document.getElementById('bl-res');

    function toggle() {{
      if (phase === 'idle' || phase === 'done') {{
        clearAllTimers();
        phase = 'run';
        startT = performance.now();
        clk.style.color = '#00d2be';
        btn.style.background = '#e10600';
        btn.textContent = '⏹ STOP AT 10.000s (SPACE)';
        res.textContent = 'Counting... watch until 2.0s, then trust your internal F1 clock!';
        const iv = setInterval(() => {{
          const el = (performance.now() - startT) / 1000;
          if (el < 2.0) {{
            clk.textContent = el.toFixed(3) + ' s';
          }} else {{
            clk.style.color = '#ffd600';
            clk.textContent = '??.??? s';
          }}
        }}, 25);
        activeIntervals.push(iv);
      }} else if (phase === 'run') {{
        clearAllTimers();
        phase = 'done';
        const el = (performance.now() - startT) / 1000;
        const err = Math.abs(el - 10.0);
        clk.textContent = el.toFixed(3) + ' s';
        clk.style.color = err <= 0.15 ? '#00ff88' : err <= 0.45 ? '#00d2be' : '#ff6b66';
        const rank = err <= 0.08 ? '🏆 GODLIKE F1 TELEMETRY BRAIN!!' : err <= 0.2 ? '🏎️ VERSTAPPEN / ALONSO PRECISION!' : err <= 0.5 ? '⚡ SOLID PADDOCK REFLEXES!' : '😅 NEED MORE SIMULATOR LAPS!';
        res.innerHTML = `Error: <b style="color:#fff">±${{err.toFixed(3)}}s</b> (${{el > 10 ? 'late' : 'early'}}) · <b style="color:#ffd600">${{rank}}</b>`;
        btn.style.background = '#00d2be';
        btn.style.color = '#0a0a10';
        btn.textContent = '↺ TRY AGAIN (SPACE)';
      }}
    }}
    btn.onclick = toggle;
    window.__f1BlindTrigger = toggle;
  }}

  window.addEventListener('keydown', (e) => {{
    if (game === 'lights' && e.code === 'Space' && window.__f1LightsTrigger) {{
      e.preventDefault();
      window.__f1LightsTrigger();
    }} else if (game === 'blind10' && e.code === 'Space' && window.__f1BlindTrigger) {{
      e.preventDefault();
      window.__f1BlindTrigger();
    }}
  }});

  /* 16. CAR NUMBER QUIZ (100+ Real F1 Numbers!) */
  function renderNumberGame() {{
    const pool = DATA.numbers || [];
    if (pool.length < 3) return renderPathGame();
    const draw = drawFromDeck('number', pool);
    const target = draw.item;
    const dist = shuffle(pool.filter(x => x.id !== target.id)).slice(0, 2);
    const opts = shuffle([target, ...dist]);
    arena.innerHTML = `<div class="q-kicker">GAME 16 · F1 CAR NUMBER QUIZ</div>
      <h2 class="q-prompt">Which Formula 1 driver raced with permanent car number:</h2>
      <div style="text-align:center;font-family:ui-monospace,monospace;font-size:84px;font-weight:900;color:#e10600;background:#101018;border:2px solid #2b2b42;border-radius:12px;padding:18px;max-width:280px;margin:12px auto 20px">#${{target.num}}</div>
      <div class="opts">${{opts.map(o => `<button class="opt-btn" data-id="${{o.id}}">${{esc(o.name)}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;
    arena.querySelectorAll('.opt-btn').forEach(b => b.onclick = () => {{
      const ok = b.dataset.id === target.id;
      arena.querySelectorAll('.opt-btn').forEach(x => {{ x.disabled = true; if (x.dataset.id === target.id) x.classList.add('correct'); else if (x === b && !ok) x.classList.add('wrong'); }});
      showFeedback(ok, `Car <b>#${{target.num}}</b> belongs to <a href="${{BASE}}/drivers/${{target.id}}/"><b>${{esc(target.name)}}</b></a>.`);
    }});
  }}

  /* 17. PIT STRATEGY BOSS SIMULATOR */
  let stratDeck = [];
  let stratSeen = 0;
  function renderStrategyGame() {{
    const pool = (DATA && DATA.pit_scenarios && DATA.pit_scenarios.length) ? DATA.pit_scenarios : [];
    if (!pool.length) {{ arena.innerHTML = '<p>Loading scenarios...</p>'; return; }}
    if (!stratDeck.length) {{
      stratDeck = shuffle(pool.map((_, i) => i));
    }}
    const idx = stratDeck.pop();
    stratSeen++;
    const sc = pool[idx];
    // Shuffle the 3 options every time so the winning call is never in a predictable slot
    const shuffledOpts = shuffle(sc.opts.map((text, origIdx) => ({{ text, isBest: origIdx === 0 }})));
    const bestPos = shuffledOpts.findIndex(o => o.isBest);

    arena.innerHTML = `<div class="q-kicker">PADDOCK GAME 4 · PIT STRATEGY BOSS · ${{esc((sc.cat || 'STRATEGY').toUpperCase())}} · #${{((stratSeen - 1) % pool.length) + 1}} / ${{pool.length}}</div>
      <h2 class="q-prompt">${{esc(sc.title)}}</h2>
      <div class="path-chain" style="display:block;font-size:15px;color:#e6e6f6;line-height:1.6">📻 <b>Race Engineer:</b> ${{esc(sc.ctx)}}</div>
      <div class="opts">${{shuffledOpts.map((o, i) => `<button class="opt-btn" data-idx="${{i}}">${{esc(o.text)}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;
    arena.querySelectorAll('.opt-btn').forEach(b => b.onclick = () => {{
      const i = Number(b.dataset.idx);
      const ok = i === bestPos;
      arena.querySelectorAll('.opt-btn').forEach((x, xi) => {{
        x.disabled = true;
        if (xi === bestPos) x.classList.add('correct');
        else if (x === b && !ok) x.classList.add('wrong');
      }});
      showFeedback(ok, sc.why);
    }});
  }}

  /* 18. F1 TIMELINE CHRONOLOGY */
  function renderTimelineGame() {{
    const picked = shuffle(DATA.champions).slice(0, 4);
    const ordered = [...picked].sort((a, b) => a.yr - b.yr);
    let step = 0, failed = false;
    arena.innerHTML = `<div class="q-kicker">GAME 18 · F1 TIMELINE CHRONOLOGY</div>
      <h2 class="q-prompt">Click these 4 World Championships in chronological order (OLDEST → NEWEST)!</h2>
      <div class="opts two" id="tl-opts">${{picked.map((c, i) => `<button class="opt-btn" data-yr="${{c.yr}}" data-i="${{i}}">👑 ${{esc(c.name)}}<br><span style="font-size:12px;color:#9a9ab4">WCC: ${{esc(c.wcc)}} · ${{c.pts}} pts</span></button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;
    arena.querySelectorAll('.opt-btn').forEach(b => b.onclick = () => {{
      if (failed || b.disabled) return;
      const yr = Number(b.dataset.yr);
      if (yr === ordered[step].yr) {{
        b.disabled = true;
        b.classList.add('correct');
        b.innerHTML += `<br><span style="color:#ffd600;font-size:13px">#${{step+1}} · ${{yr}}</span>`;
        step++;
        if (step === 4) showFeedback(true, `Perfect chronology: ${{ordered.map(c => `<b>${{c.yr}}</b> ${{esc(c.name)}}`).join(' → ')}}`);
      }} else {{
        failed = true;
        b.classList.add('wrong');
        arena.querySelectorAll('.opt-btn').forEach(x => {{ x.disabled = true; x.innerHTML += `<br><span style="color:#ffd600;font-size:12px">${{x.dataset.yr}}</span>`; }});
        showFeedback(false, `Correct order: ${{ordered.map(c => `<b>${{c.yr}}</b> ${{esc(c.name)}}`).join(' → ')}}`);
      }}
    }});
  }}

  /* 19. CIRCUIT SHOWDOWN */
  function renderCircuitDuelGame() {{
    const pool = DATA.cstats || [];
    if (pool.length < 2) return renderTrackGame();
    const askTurns = Math.random() < 0.5;
    let a = pick(pool), b = pick(pool.filter(x => x.id !== a.id && (askTurns ? x.turns !== a.turns : x.len !== a.len)));
    if (!b) return renderTrackGame();
    const winnerId = (askTurns ? a.turns > b.turns : a.len > b.len) ? a.id : b.id;
    arena.innerHTML = `<div class="q-kicker">GAME 19 · CIRCUIT SHOWDOWN</div>
      <h2 class="q-prompt">Which Formula 1 circuit has ${{askTurns ? 'MORE CORNERS (TURNS)' : 'A LONGER LAP DISTANCE (KM)'}}?</h2>
      <div class="opts two">
        <button class="opt-btn" data-id="${{a.id}}">🏁 ${{esc(a.name)}}</button>
        <button class="opt-btn" data-id="${{b.id}}">🏁 ${{esc(b.name)}}</button>
      </div>
      <div class="feedback" id="fb"></div>`;
    arena.querySelectorAll('.opt-btn').forEach(btn => btn.onclick = () => {{
      const ok = btn.dataset.id === winnerId;
      arena.querySelectorAll('.opt-btn').forEach(x => {{ x.disabled = true; if (x.dataset.id === winnerId) x.classList.add('correct'); else if (x === btn && !ok) x.classList.add('wrong'); }});
      const va = askTurns ? `${{a.turns}} turns` : `${{a.len}} km`;
      const vb = askTurns ? `${{b.turns}} turns` : `${{b.len}} km`;
      showFeedback(ok, `<b>${{esc(a.name)}}</b>: ${{va}} · <b>${{esc(b.name)}}</b>: ${{vb}}`);
    }});
  }}

  /* 20. QUALIFYING GAP GUESSER */
  function renderQGapGame() {{
    const pool = DATA.qgaps || [];
    if (!pool.length) return renderPoleGame();
    const q = pick(pool);
    const ms = q.gap_ms;
    const brackets = [
      ['⚡ 0.000s – 0.075s (Razor Thin!)', ms <= 75],
      ['🔥 0.076s – 0.200s (Close Fight)', ms > 75 && ms <= 200],
      ['🏎️ 0.201s – 0.450s (Clear Margin)', ms > 200 && ms <= 450],
      ['🚀 0.451s+ (Dominant Pole)', ms > 450],
    ];
    const correctIdx = brackets.findIndex(x => x[1]);
    arena.innerHTML = `<div class="q-kicker">PADDOCK GAME 5 · QUALIFYING GAP GUESSER</div>
      <h2 class="q-prompt">How close was Pole Position in the ${{q.yr}} ${{esc(q.gp)}}?</h2>
      <div class="path-chain" style="justify-content:center;font-size:17px">
        <span>⚡ <b>P1: ${{esc(q.p1)}}</b></span>
        <span class="path-arrow">vs</span>
        <span>🥈 <b>P2: ${{esc(q.p2)}}</b></span>
      </div>
      <div class="opts two">${{brackets.map((br, i) => `<button class="opt-btn" data-i="${{i}}">${{br[0]}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;
    arena.querySelectorAll('.opt-btn').forEach(btn => btn.onclick = () => {{
      const ok = Number(btn.dataset.i) === correctIdx;
      arena.querySelectorAll('.opt-btn').forEach((x, xi) => {{ x.disabled = true; if (xi === correctIdx) x.classList.add('correct'); else if (x === btn && !ok) x.classList.add('wrong'); }});
      const gpUrl = `${{BASE}}/races/gp/${{q.yr}}-r${{String(q.rd).padStart(2,'0')}}/`;
      showFeedback(ok, `Actual Pole-to-P2 gap: <b>+${{(ms/1000).toFixed(3)}}s</b> (${{esc(q.p1)}} ahead of ${{esc(q.p2)}}).`, [[gpUrl, 'Full Q1/Q2/Q3 Timing']]);
    }});
  }}

  /* 21. FAMOUS TEAM RADIO QUIZ */
  let radioDeck = [];
  function renderRadioGame() {{
    const pool = DATA.radio_quotes || [];
    if (!radioDeck.length) radioDeck = shuffle(pool.map((_, i) => i));
    const q = pool[radioDeck.pop()];
    const opts = shuffle([...q.opts]);
    arena.innerHTML = `<div class="q-kicker">NEW PADDOCK GAME · FAMOUS TEAM RADIO</div>
      <h2 class="q-prompt">Who said this iconic Formula 1 team radio?</h2>
      <div class="path-chain" style="display:block;font-size:19px;font-weight:800;color:#ffd600;line-height:1.5;border-left:4px solid #e10600">📻 “${{esc(q.q)}}”</div>
      <div class="opts two">${{opts.map(o => `<button class="opt-btn" data-v="${{esc(o)}}">${{esc(o)}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;
    arena.querySelectorAll('.opt-btn').forEach(b => b.onclick = () => {{
      const ok = b.dataset.v === q.who;
      arena.querySelectorAll('.opt-btn').forEach(x => {{
        x.disabled = true;
        if (x.dataset.v === q.who) x.classList.add('correct');
        else if (x === b && !ok) x.classList.add('wrong');
      }});
      showFeedback(ok, `<b>${{esc(q.who)}}</b> — ${{esc(q.ctx)}}`);
    }});
  }}

  /* 22. GUESS THAT REAL F1 ENGINE (REAL AUDIO) */
  let sndDeck = [];
  let activeQuizAudio = null;
  function renderSoundQuizGame() {{
    if (activeQuizAudio) {{ try {{ activeQuizAudio.pause(); }} catch (e) {{}} activeQuizAudio = null; }}
    const pool = DATA.sound_quiz || [];
    if (!sndDeck.length) sndDeck = shuffle(pool.map((_, i) => i));
    const item = pool[sndDeck.pop()];
    const opts = shuffle([...item.opts]);
    arena.innerHTML = `<div class="q-kicker">NEW PADDOCK GAME · GUESS THAT REAL F1 ENGINE</div>
      <h2 class="q-prompt">Listen to this real track-recorded F1 audio — which engine is it?</h2>
      <div class="path-chain" style="display:flex;flex-wrap:wrap;align-items:center;gap:12px">
        <span style="font-size:14px;color:#4de8d8;font-weight:800">🎙️ Real F1 Recording:</span>
        <audio id="sq-audio" controls preload="auto" style="flex:1;min-width:220px;height:38px;filter:invert(.92) hue-rotate(180deg)"><source src="${{item.mp3}}" type="audio/mpeg"></audio>
      </div>
      <div class="opts two">${{opts.map(o => `<button class="opt-btn" data-v="${{esc(o)}}">🔊 ${{esc(o)}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;
    activeQuizAudio = document.getElementById('sq-audio');
    arena.querySelectorAll('.opt-btn').forEach(b => b.onclick = () => {{
      const ok = b.dataset.v === item.ans;
      arena.querySelectorAll('.opt-btn').forEach(x => {{
        x.disabled = true;
        if (x.dataset.v === item.ans) x.classList.add('correct');
        else if (x === b && !ok) x.classList.add('wrong');
      }});
      showFeedback(ok, `That real recording is the <b>${{esc(item.name)}}</b> — <b>${{esc(item.ans)}}</b>!`, [[`${{BASE}}/sounds/`, '🔊 Full Real Sound Archive']]);
    }});
  }}

  /* 23. FIA STEWARD VERDICT */
  let stwDeck = [];
  function renderStewardGame() {{
    const pool = DATA.steward_cases || [];
    if (!stwDeck.length) stwDeck = shuffle(pool.map((_, i) => i));
    const sc = pool[stwDeck.pop()];
    const shuffledOpts = shuffle(sc.opts.map((text, idx) => ({{ text, isBest: idx === 0 }})));
    const bestPos = shuffledOpts.findIndex(o => o.isBest);
    arena.innerHTML = `<div class="q-kicker">NEW PADDOCK GAME · FIA STEWARD VERDICT</div>
      <h2 class="q-prompt">⚖️ ${{esc(sc.title)}}</h2>
      <div class="path-chain" style="display:block;font-size:15px;color:#e6e6f6;line-height:1.6">📋 <b>Race Control Report:</b> ${{esc(sc.ctx)}}</div>
      <div class="opts">${{shuffledOpts.map((o, i) => `<button class="opt-btn" data-i="${{i}}">${{esc(o.text)}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;
    arena.querySelectorAll('.opt-btn').forEach(b => b.onclick = () => {{
      const ok = Number(b.dataset.i) === bestPos;
      arena.querySelectorAll('.opt-btn').forEach((x, xi) => {{
        x.disabled = true;
        if (xi === bestPos) x.classList.add('correct');
        else if (x === b && !ok) x.classList.add('wrong');
      }});
      showFeedback(ok, sc.why);
    }});
  }}

  /* 24. F1 CONNECTIONS (4x4 GROUPS — Curated + Dynamic Unlimited Boards!) */
  let connIdx = 0;
  function buildDynamicConnectionsBoard() {{
    const used = new Set();
    const pick4 = (arr) => {{
      const avail = shuffle(arr.filter(d => !used.has(d.name)));
      if (avail.length < 4) return null;
      const chosen = avail.slice(0, 4);
      chosen.forEach(d => used.add(d.name));
      return chosen.map(d => d.name);
    }};
    const pools = shuffle([
      {{ cat: "Ferrari Drivers", col: "#ffd600", arr: DATA.drivers.filter(d => d.path.some(p => p[0] === "Ferrari")) }},
      {{ cat: "McLaren Drivers", col: "#00d2be", arr: DATA.drivers.filter(d => d.path.some(p => p[0] === "McLaren")) }},
      {{ cat: "Williams Drivers", col: "#ff6b66", arr: DATA.drivers.filter(d => d.path.some(p => p[0] === "Williams")) }},
      {{ cat: "Red Bull Drivers", col: "#c084fc", arr: DATA.drivers.filter(d => d.path.some(p => p[0] === "Red Bull")) }},
      {{ cat: "Mercedes Drivers", col: "#00d2be", arr: DATA.drivers.filter(d => d.path.some(p => p[0] === "Mercedes")) }},
      {{ cat: "British F1 Drivers", col: "#ffd600", arr: DATA.drivers.filter(d => d.nat === "United Kingdom" && d.starts >= 40) }},
      {{ cat: "German F1 Drivers", col: "#ff6b66", arr: DATA.drivers.filter(d => d.nat === "Germany" && d.starts >= 30) }},
      {{ cat: "French F1 Drivers", col: "#c084fc", arr: DATA.drivers.filter(d => d.nat === "France" && d.starts >= 30) }},
      {{ cat: "Italian F1 Drivers", col: "#00d2be", arr: DATA.drivers.filter(d => d.nat === "Italy" && d.starts >= 30) }},
      {{ cat: "Brazilian F1 Drivers", col: "#ffd600", arr: DATA.drivers.filter(d => d.nat === "Brazil" && d.starts >= 30) }},
      {{ cat: "F1 World Champions", col: "#ffd600", arr: DATA.drivers.filter(d => d.wdc > 0) }},
      {{ cat: "150+ GP Start Veterans", col: "#c084fc", arr: DATA.drivers.filter(d => d.starts >= 150) }},
    ]);
    const colors = ["#ffd600", "#00d2be", "#ff6b66", "#c084fc"];
    const out = [];
    for (const p of pools) {{
      const items = pick4(p.arr);
      if (items) out.push({{ cat: p.cat, col: colors[out.length], items }});
      if (out.length === 4) break;
    }}
    return out.length === 4 ? out : null;
  }}
  function renderConnectionsGame() {{
    const boards = DATA.connections || [];
    const groups = (connIdx < boards.length) ? boards[connIdx] : (buildDynamicConnectionsBoard() || boards[connIdx % boards.length]);
    connIdx++;
    let remaining = shuffle(groups.flatMap((g, gi) => g.items.map(txt => ({{ txt, gi }}))));
    let solved = [];
    let selected = [];
    let mistakes = 4;

    function draw() {{
      let htmlOut = `<div class="q-kicker">NEW PADDOCK GAME · F1 CONNECTIONS (4×4) · MISTAKES LEFT: ${{'🔴'.repeat(mistakes) || '0'}}</div>
        <h2 class="q-prompt">Find 4 groups of 4 connected Formula 1 items!</h2>`;
      solved.forEach(g => {{
        htmlOut += `<div style="background:rgba(255,255,255,.04);border:1.5px solid ${{g.col}};border-radius:10px;padding:10px 14px;margin-bottom:8px;text-align:center">
          <div style="font-weight:900;color:${{g.col}};text-transform:uppercase;font-size:12.5px;letter-spacing:.6px">${{esc(g.cat)}}</div>
          <div style="font-size:13.5px;color:#fff;margin-top:3px">${{g.items.map(esc).join(' · ')}}</div>
        </div>`;
      }});
      if (remaining.length && mistakes > 0) {{
        htmlOut += `<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:10px 0 12px" id="conn-grid">` +
          remaining.map((it, idx) => {{
            const isSel = selected.includes(idx);
            return `<button type="button" class="opt-btn" data-ci="${{idx}}" style="text-align:center;padding:12px 6px;font-size:13px;font-weight:800;${{isSel ? 'border-color:#00d2be;background:rgba(0,210,190,.22);color:#fff' : ''}}">${{esc(it.txt)}}</button>`;
          }}).join('') + `</div>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            <button type="button" class="btn-next" id="conn-sub" style="margin:0;${{selected.length === 4 ? '' : 'opacity:.45'}}" ${{selected.length === 4 ? '' : 'disabled'}}>✅ Submit Group (${{selected.length}}/4)</button>
            <button type="button" class="opt-btn" id="conn-clr" style="width:auto;padding:8px 14px">Clear Selection</button>
          </div>`;
      }}
      htmlOut += `<div class="feedback" id="fb"></div>`;
      arena.innerHTML = htmlOut;

      arena.querySelectorAll('[data-ci]').forEach(b => b.onclick = () => {{
        const i = Number(b.dataset.ci);
        if (selected.includes(i)) selected = selected.filter(x => x !== i);
        else if (selected.length < 4) selected.push(i);
        draw();
      }});
      const clr = document.getElementById('conn-clr');
      if (clr) clr.onclick = () => {{ selected = []; draw(); }};
      const sub = document.getElementById('conn-sub');
      if (sub) sub.onclick = () => {{
        if (selected.length !== 4) return;
        const picked = selected.map(i => remaining[i]);
        const same = picked.every(x => x.gi === picked[0].gi);
        if (same) {{
          solved.push(groups[picked[0].gi]);
          const drop = new Set(selected);
          remaining = remaining.filter((_, i) => !drop.has(i));
          selected = [];
          draw();
          if (!remaining.length) showFeedback(true, '🏆 Clean sweep! You solved all 4 F1 Connections groups!');
        }} else {{
          mistakes--;
          const counts = {{}};
          picked.forEach(x => counts[x.gi] = (counts[x.gi] || 0) + 1);
          const oneAway = Object.values(counts).some(c => c === 3);
          selected = [];
          if (mistakes <= 0) {{
            solved = [...groups];
            remaining = [];
            draw();
            showFeedback(false, 'Out of mistakes! All 4 hidden F1 groups revealed above.');
          }} else {{
            draw();
            const fb = document.getElementById('fb');
            fb.className = 'feedback show bad';
            fb.innerHTML = oneAway ? '🔥 <b>One away!</b> 3 of your 4 picks belong together.' : '❌ Not a matching group — try again!';
          }}
        }}
      }};
    }}
    draw();
  }}

  /* 25. PERFECT BRAKING POINT (60FPS CANVAS REFLEX) */
  let animFrameId = null;
  let activeKeyHandler = null;
  function setKeyHandler(fn) {{
    if (activeKeyHandler) window.removeEventListener('keydown', activeKeyHandler);
    activeKeyHandler = fn;
    if (fn) window.addEventListener('keydown', fn);
  }}
  function renderBrakeGame() {{
    if (animFrameId) {{ cancelAnimationFrame(animFrameId); animFrameId = null; }}
    setKeyHandler(null);
    const tracks = [
      {{ name: "Monza · Turn 1 Chicane", topKph: 352, sweetMin: 64, sweetMax: 78 }},
      {{ name: "Bahrain · Turn 1 Hairpin", topKph: 328, sweetMin: 60, sweetMax: 74 }},
      {{ name: "Montreal · Turn 10 Hairpin", topKph: 334, sweetMin: 58, sweetMax: 72 }},
    ];
    const tr = pick(tracks);
    arena.innerHTML = `<div class="q-kicker">NEW REFLEX GAME · PERFECT BRAKING POINT</div>
      <h2 class="q-prompt">🛑 ${{tr.name}} (${{tr.topKph}} km/h) — Hit BRAKE in the green zone (${{tr.sweetMin}}–${{tr.sweetMax}}m)!</h2>
      <canvas id="brk-cv" width="800" height="210" style="width:100%;height:210px;background:#0b0c14;border:1px solid #2b2d46;border-radius:10px;display:block;margin-bottom:12px"></canvas>
      <div style="display:flex;gap:10px;flex-wrap:wrap">
        <button type="button" class="btn-next" id="brk-go" style="margin:0;flex:1;font-size:16px;padding:14px">🚦 Start Approach (340+ km/h)</button>
        <button type="button" class="opt-btn" id="brk-hit" style="flex:1;text-align:center;font-size:17px;font-weight:900;border-color:#e10600;background:rgba(225,6,0,.2);color:#fff" disabled>🛑 SLAM BRAKES! (Space)</button>
      </div>
      <div class="feedback" id="fb"></div>`;

    const cv = document.getElementById('brk-cv');
    const cx = cv.getContext('2d');
    const goBtn = document.getElementById('brk-go');
    const hitBtn = document.getElementById('brk-hit');
    let distM = 230, running = false, done = false, lastTs = 0;

    function drawRoad() {{
      const W = cv.width, H = cv.height;
      cx.fillStyle = '#0b0c14'; cx.fillRect(0, 0, W, H);
      // Asphalt strip
      cx.fillStyle = '#1b1d2b'; cx.fillRect(0, 75, W, 86);
      // Sweet spot zone on road (distM 230 -> left, 0 -> right at x=730)
      const mToX = m => 730 - (m / 230) * 670;
      const x1 = mToX(tr.sweetMax), x2 = mToX(tr.sweetMin);
      cx.fillStyle = 'rgba(0, 210, 190, 0.28)';
      cx.fillRect(x1, 75, x2 - x1, 86);
      // Kerbs & Apex wall at 0m
      cx.fillStyle = '#e10600'; cx.fillRect(730, 75, 16, 86);
      cx.fillStyle = '#fff'; cx.font = 'bold 12px ui-monospace,monospace';
      cx.fillText('APEX 0m', 715, 65);
      // Distance boards (200m, 150m, 100m, 50m)
      [200, 150, 100, 50].forEach(m => {{
        const bx = mToX(m);
        cx.strokeStyle = 'rgba(255,255,255,.22)'; cx.beginPath(); cx.moveTo(bx, 75); cx.lineTo(bx, 161); cx.stroke();
        cx.fillStyle = '#ffd600'; cx.fillText(m + 'm', bx - 14, 65);
      }});
      // F1 Car marker
      const carX = Math.min(765, Math.max(20, mToX(distM)));
      cx.fillStyle = '#e10600';
      cx.fillRect(carX - 24, 106, 48, 22);
      cx.fillStyle = '#fff';
      cx.fillRect(carX + 16, 110, 10, 14);
      cx.fillStyle = '#00d2be';
      cx.font = 'bold 16px ui-monospace,monospace';
      cx.fillText(`SPEED: ${{running ? tr.topKph : 0}} km/h   ·   DISTANCE TO APEX: ${{Math.max(0, distM).toFixed(1)}}m`, 18, 30);
    }}

    function triggerBrake() {{
      if (!running || done) return;
      running = false; done = true;
      hitBtn.disabled = true;
      if (animFrameId) {{ cancelAnimationFrame(animFrameId); animFrameId = null; }}
      drawRoad();
      const d = distM;
      const ok = d >= tr.sweetMin && d <= tr.sweetMax;
      if (ok) {{
        showFeedback(true, `🔥 <b>PERFECTION!</b> You braked at <b>${{d.toFixed(1)}}m</b> (sweet spot ${{tr.sweetMin}}–${{tr.sweetMax}}m) — nailed the apex!`);
      }} else if (d > tr.sweetMax) {{
        showFeedback(false, `🐢 Too early! You braked at <b>${{d.toFixed(1)}}m</b> — lost 0.45s and got dive-bombed into Turn 1!`);
      }} else {{
        showFeedback(false, `💥 Too late! You braked at <b>${{d.toFixed(1)}}m</b> — locked up both fronts straight into the gravel trap!`);
      }}
    }}

    goBtn.onclick = () => {{
      distM = 230; running = true; done = false; lastTs = performance.now();
      goBtn.disabled = true; hitBtn.disabled = false;
      function loop(ts) {{
        if (!running) return;
        const dt = Math.min(0.05, (ts - lastTs) / 1000);
        lastTs = ts;
        distM -= (tr.topKph / 3.6) * dt;
        drawRoad();
        if (distM <= 0) {{
          distM = 0;
          triggerBrake();
          return;
        }}
        animFrameId = requestAnimationFrame(loop);
      }}
      animFrameId = requestAnimationFrame(loop);
    }};
    hitBtn.onclick = triggerBrake;
    setKeyHandler(e => {{
      if (e.code === 'Space' && e.target.tagName !== 'INPUT' && e.target.tagName !== 'TEXTAREA') {{
        e.preventDefault();
        if (running && !done) triggerBrake();
        else if (!running && !done && !goBtn.disabled) goBtn.click();
      }}
    }});
    drawRoad();
  }}

  /* 26. DRS OVERTAKE TIMING (60FPS REFLEX) */
  function renderDrsGame() {{
    if (animFrameId) {{ cancelAnimationFrame(animFrameId); animFrameId = null; }}
    setKeyHandler(null);
    arena.innerHTML = `<div class="q-kicker">NEW REFLEX GAME · DRS OVERTAKE TIMING</div>
      <h2 class="q-prompt">⚡ Watch the gap drop — hit OPEN DRS inside the golden 0.150s–1.000s window!</h2>
      <div class="path-chain" style="display:flex;justify-content:space-around;align-items:center;padding:20px">
        <div style="text-align:center"><div style="font-size:11px;color:#8e90ae;text-transform:uppercase">Gap to Rival</div><div id="drs-gap" style="font-family:ui-monospace,monospace;font-size:42px;font-weight:900;color:#fff">1.850s</div></div>
        <div style="text-align:center"><div style="font-size:11px;color:#8e90ae;text-transform:uppercase">DRS Status</div><div id="drs-st" style="font-family:ui-monospace,monospace;font-size:20px;font-weight:900;color:#8e90ae">STANDBY</div></div>
      </div>
      <div style="display:flex;gap:10px;flex-wrap:wrap">
        <button type="button" class="btn-next" id="drs-go" style="margin:0;flex:1;font-size:16px;padding:14px">🏎️ Catch the Slipstream</button>
        <button type="button" class="opt-btn" id="drs-hit" style="flex:1;text-align:center;font-size:17px;font-weight:900;border-color:#00d2be;background:rgba(0,210,190,.18);color:#fff" disabled>⚡ OPEN DRS + PASS! (Space)</button>
      </div>
      <div class="feedback" id="fb"></div>`;

    const gapEl = document.getElementById('drs-gap');
    const stEl = document.getElementById('drs-st');
    const goBtn = document.getElementById('drs-go');
    const hitBtn = document.getElementById('drs-hit');
    let gap = 1.9 + Math.random() * 0.6;
    let speed = 0.62 + Math.random() * 0.45;
    let running = false, lastTs = 0;

    function fireDrs() {{
      if (!running) return;
      running = false; hitBtn.disabled = true;
      if (animFrameId) {{ cancelAnimationFrame(animFrameId); animFrameId = null; }}
      if (gap <= 1.0 && gap >= 0.15) {{
        stEl.textContent = 'DRS OPEN ✅'; stEl.style.color = '#00e676';
        showFeedback(true, `⚡ <b>MEGA OVERTAKE!</b> Triggered DRS at <b>+${{gap.toFixed(3)}}s</b> — flew past down the straight!`);
      }} else if (gap > 1.0) {{
        stEl.textContent = 'TOO FAR ❌'; stEl.style.color = '#ff5b57';
        showFeedback(false, `❌ Too early! Gap was <b>+${{gap.toFixed(3)}}s</b> (> 1.000s) — FIA denied DRS activation!`);
      }} else {{
        stEl.textContent = 'CRASH 💥'; stEl.style.color = '#ff5b57';
        showFeedback(false, `💥 Too late! Gap dropped to <b>+${{Math.max(0,gap).toFixed(3)}}s</b> — clipped the rival's rear wing!`);
      }}
    }}

    goBtn.onclick = () => {{
      gap = 1.9 + Math.random() * 0.6;
      speed = 0.68 + Math.random() * 0.48;
      running = true; lastTs = performance.now();
      goBtn.disabled = true; hitBtn.disabled = false;
      function loop(ts) {{
        if (!running) return;
        const dt = Math.min(0.05, (ts - lastTs) / 1000);
        lastTs = ts;
        gap -= speed * dt;
        gapEl.textContent = (Math.max(0, gap)).toFixed(3) + 's';
        if (gap <= 1.0 && gap >= 0.15) {{
          gapEl.style.color = '#00e676';
          stEl.textContent = 'DRS ENABLED!'; stEl.style.color = '#00e676';
        }} else if (gap < 0.15) {{
          gapEl.style.color = '#ff5b57';
          fireDrs(); return;
        }} else {{
          gapEl.style.color = '#fff';
          stEl.textContent = 'CLOSING...'; stEl.style.color = '#ffd600';
        }}
        animFrameId = requestAnimationFrame(loop);
      }}
      animFrameId = requestAnimationFrame(loop);
    }};
    hitBtn.onclick = fireDrs;
    setKeyHandler(e => {{
      if (e.code === 'Space' && e.target.tagName !== 'INPUT' && e.target.tagName !== 'TEXTAREA') {{
        e.preventDefault();
        if (running) fireDrs();
        else if (!goBtn.disabled) goBtn.click();
      }}
    }});
  }}

  /* 27. F1 BATON DROP CATCH (OFTADAN MILE — REAL F1 DRIVER REFLEX DRILL!) */
  function renderBatonsGame() {{
    if (animFrameId) {{ cancelAnimationFrame(animFrameId); animFrameId = null; }}
    setKeyHandler(null);
    arena.innerHTML = `<div class="q-kicker">NEW REFLEX GAME · F1 BATON DROP CATCH (DRIVER TRAINING)</div>
      <h2 class="q-prompt">🥢 6 batons hang above — catch each one BEFORE it hits the floor! (Click/Tap or Keys 1–6)</h2>
      <div style="display:flex;justify-content:center;gap:12px;margin-bottom:10px;font-family:ui-monospace,monospace;font-size:13px">
        <span class="sb-pill">CAUGHT: <b id="bt-cnt" style="color:#00e676">0 / 6</b></span>
        <span class="sb-pill">AVG REFLEX: <b id="bt-avg" style="color:#ffd600">—</b></span>
      </div>
      <div id="bt-rig" style="position:relative;height:270px;background:linear-gradient(180deg,#121320,#0a0b12);border:1px solid #2b2d46;border-radius:12px;overflow:hidden;margin-bottom:12px;display:grid;grid-template-columns:repeat(6,1fr);padding:10px 8px;gap:8px">
        <div style="position:absolute;left:0;right:0;top:14px;height:6px;background:#2f324d;z-index:1"></div>
        <div style="position:absolute;left:0;right:0;bottom:0;height:10px;background:repeating-linear-gradient(90deg,#e10600 0 18px,#fff 18px 36px);opacity:.65"></div>
        ${{[0,1,2,3,4,5].map(i => `<div class="bt-lane" data-li="${{i}}" style="position:relative;height:100%;cursor:pointer;z-index:2;display:flex;justify-content:center">
          <div id="bt-stick-${{i}}" style="position:absolute;top:14px;width:24px;height:78px;border-radius:12px;background:linear-gradient(180deg,#00d2be,#008c80);border:2px solid #80fff2;box-shadow:0 6px 18px rgba(0,210,190,.35);display:flex;align-items:center;justify-content:center;font-family:ui-monospace,monospace;font-weight:900;font-size:14px;color:#091016;user-select:none">${{i+1}}</div>
        </div>`).join('')}}
      </div>
      <button type="button" class="btn-next" id="bt-start" style="margin:0;width:100%;font-size:16px;padding:13px">🚦 Start Baton Drop Drill!</button>
      <div class="feedback" id="fb"></div>`;

    const states = [0,1,2,3,4,5].map(() => ({{ status: 'hang', y: 14, vy: 0, dropAt: 0 }}));
    let caught = 0, missed = 0, rts = [], running = false, order = [], nextDropTime = 0, lastTs = 0;
    const cntEl = document.getElementById('bt-cnt');
    const avgEl = document.getElementById('bt-avg');
    const startBtn = document.getElementById('bt-start');

    function finishDrill() {{
      running = false;
      if (animFrameId) {{ cancelAnimationFrame(animFrameId); animFrameId = null; }}
      const avg = rts.length ? Math.round(rts.reduce((a, b) => a + b, 0) / rts.length) : 0;
      const grade = caught === 6 && avg < 300 ? '🏆 F1 World Champion Reflexes!' : (caught >= 5 ? '⚡ F1 Grid-Ready Reflexes!' : '🔧 Keep Training in the Paddock!');
      showFeedback(caught >= 4, `Caught <b>${{caught}} / 6</b> batons${{avg ? ` · Avg reaction: <b>${{avg}} ms</b>` : ''}} — ${{grade}}`);
    }}

    function tryCatch(i) {{
      if (!running) return;
      const st = states[i];
      const el = document.getElementById(`bt-stick-${{i}}`);
      if (st.status === 'falling') {{
        const rt = Math.round(performance.now() - st.dropAt);
        st.status = 'caught';
        rts.push(rt);
        caught++;
        el.style.background = 'linear-gradient(180deg,#00e676,#009e52)';
        el.style.borderColor = '#b9f6ca';
        el.textContent = rt + '';
        el.style.fontSize = '10px';
        cntEl.textContent = `${{caught}} / 6`;
        avgEl.textContent = Math.round(rts.reduce((a, b) => a + b, 0) / rts.length) + ' ms';
        if (caught + missed >= 6) finishDrill();
      }}
    }}

    arena.querySelectorAll('.bt-lane').forEach(l => {{
      l.addEventListener('pointerdown', () => tryCatch(Number(l.dataset.li)));
    }});
    setKeyHandler(e => {{
      if (e.key >= '1' && e.key <= '6') {{ e.preventDefault(); tryCatch(Number(e.key) - 1); }}
      else if (e.code === 'Space' && !running && !startBtn.disabled) {{ e.preventDefault(); startBtn.click(); }}
    }});

    startBtn.onclick = () => {{
      startBtn.disabled = true;
      running = true; caught = 0; missed = 0; rts = [];
      order = shuffle([0,1,2,3,4,5]);
      lastTs = performance.now();
      nextDropTime = lastTs + 650 + Math.random() * 800;

      function loop(now) {{
        if (!running) return;
        const dt = Math.min(0.05, (now - lastTs) / 1000);
        lastTs = now;
        if (order.length && now >= nextDropTime) {{
          const idx = order.pop();
          states[idx].status = 'falling';
          states[idx].dropAt = now;
          states[idx].vy = 260;
          const el = document.getElementById(`bt-stick-${{idx}}`);
          el.style.background = 'linear-gradient(180deg,#ffd600,#ff8700)';
          el.style.borderColor = '#fff';
          nextDropTime = now + 700 + Math.random() * 900;
        }}
        for (let i = 0; i < 6; i++) {{
          const st = states[i];
          if (st.status !== 'falling') continue;
          st.vy += 980 * dt; // realistic gravity!
          st.y += st.vy * dt;
          const el = document.getElementById(`bt-stick-${{i}}`);
          if (st.y >= 182) {{
            st.y = 182;
            st.status = 'missed';
            missed++;
            el.style.background = '#e10600';
            el.style.borderColor = '#ff8a80';
            el.textContent = '✕';
            if (caught + missed >= 6) {{ el.style.top = st.y + 'px'; finishDrill(); return; }}
          }}
          el.style.top = st.y + 'px';
        }}
        animFrameId = requestAnimationFrame(loop);
      }}
      animFrameId = requestAnimationFrame(loop);
    }};
  }}

  /* 28. BATAK REFLEX WALL (30s F1 DRIVER LED DRILL) */
  function renderBatakGame() {{
    if (animFrameId) {{ cancelAnimationFrame(animFrameId); animFrameId = null; }}
    setKeyHandler(null);
    arena.innerHTML = `<div class="q-kicker">NEW REFLEX GAME · BATAK REFLEX WALL (30 SECONDS)</div>
      <h2 class="q-prompt">💡 Tap the glowing LED pod as fast as possible — beat 40 hits in 30s!</h2>
      <div style="display:flex;justify-content:center;gap:12px;margin-bottom:10px;font-family:ui-monospace,monospace;font-size:13px">
        <span class="sb-pill">TIME: <b id="bk-t" style="color:#ffd600">30.0s</b></span>
        <span class="sb-pill">HITS: <b id="bk-h" style="color:#00e676">0</b></span>
        <span class="sb-pill">AVG: <b id="bk-ms" style="color:#00d2be">—</b></span>
      </div>
      <div id="bk-wall" style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px;max-width:520px;margin:0 auto 14px">
        ${{Array.from({{length: 12}}, (_, i) => `<button type="button" class="bk-pod" data-pi="${{i}}" style="height:68px;border-radius:12px;background:#121320;border:2px solid #2b2d46;color:#4a4d6a;font-family:ui-monospace,monospace;font-weight:900;font-size:16px;cursor:pointer;transition:transform .06s">${{i+1}}</button>`).join('')}}
      </div>
      <button type="button" class="btn-next" id="bk-start" style="margin:0;width:100%;font-size:16px;padding:13px">🚦 Start 30-Second Batak Test</button>
      <div class="feedback" id="fb"></div>`;

    const pods = Array.from(document.querySelectorAll('.bk-pod'));
    const tEl = document.getElementById('bk-t');
    const hEl = document.getElementById('bk-h');
    const msEl = document.getElementById('bk-ms');
    const startBtn = document.getElementById('bk-start');
    let activePod = -1, hits = 0, running = false, endAt = 0, litAt = 0, rts = [];

    function lightRandom() {{
      if (activePod >= 0) {{
        pods[activePod].style.background = '#121320';
        pods[activePod].style.borderColor = '#2b2d46';
        pods[activePod].style.boxShadow = 'none';
        pods[activePod].style.color = '#4a4d6a';
      }}
      let next = Math.floor(Math.random() * 12);
      if (next === activePod) next = (next + 1) % 12;
      activePod = next;
      litAt = performance.now();
      pods[activePod].style.background = 'radial-gradient(circle,#ff4d47,#c80000)';
      pods[activePod].style.borderColor = '#ffd600';
      pods[activePod].style.boxShadow = '0 0 22px rgba(225,6,0,.75)';
      pods[activePod].style.color = '#fff';
    }}

    pods.forEach(p => p.addEventListener('pointerdown', () => {{
      if (!running) return;
      if (Number(p.dataset.pi) === activePod) {{
        hits++;
        rts.push(Math.round(performance.now() - litAt));
        hEl.textContent = String(hits);
        msEl.textContent = Math.round(rts.reduce((a, b) => a + b, 0) / rts.length) + ' ms';
        lightRandom();
      }}
    }}));

    startBtn.onclick = () => {{
      startBtn.disabled = true;
      hits = 0; rts = []; running = true;
      endAt = performance.now() + 30000;
      lightRandom();
      function loop(now) {{
        if (!running) return;
        const left = Math.max(0, (endAt - now) / 1000);
        tEl.textContent = left.toFixed(1) + 's';
        if (left <= 0) {{
          running = false;
          if (activePod >= 0) {{
            pods[activePod].style.background = '#121320';
            pods[activePod].style.boxShadow = 'none';
          }}
          const avg = rts.length ? Math.round(rts.reduce((a, b) => a + b, 0) / rts.length) : 0;
          showFeedback(hits >= 35, `<b>${{hits}} hits</b> in 30 seconds (avg <b>${{avg}} ms</b>/pod)! Real F1 drivers average 40–55 hits.`);
          return;
        }}
        animFrameId = requestAnimationFrame(loop);
      }}
      animFrameId = requestAnimationFrame(loop);
    }};
  }}

  /* 29. TYRE COMPOUND DETECTIVE */
  let tyreDeck = [];
  function renderTyreGame() {{
    const pool = DATA.tyre_quiz || [];
    if (!tyreDeck.length) tyreDeck = shuffle(pool.map((_, i) => i));
    const q = pool[tyreDeck.pop()];
    const opts = shuffle([...q.opts]);
    arena.innerHTML = `<div class="q-kicker">NEW PADDOCK GAME · TYRE COMPOUND DETECTIVE</div>
      <h2 class="q-prompt">🛞 ${{esc(q.track)}}</h2>
      <div class="path-chain" style="display:block;font-size:15px;color:#e6e6f6;line-height:1.6">🌡️ <b>Track Conditions:</b> ${{esc(q.clue)}}</div>
      <div class="opts two">${{opts.map(o => `<button class="opt-btn" data-v="${{esc(o)}}">${{esc(o)}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;
    arena.querySelectorAll('.opt-btn').forEach(b => b.onclick = () => {{
      const ok = b.dataset.v === q.ans;
      arena.querySelectorAll('.opt-btn').forEach(x => {{
        x.disabled = true;
        if (x.dataset.v === q.ans) x.classList.add('correct');
        else if (x === b && !ok) x.classList.add('wrong');
      }});
      showFeedback(ok, `Optimal Pirelli compound: <b>${{esc(q.ans)}}</b> for ${{esc(q.track)}}.`);
    }});
  }}

  /* 30. NAME THAT F1 CORNER */
  let corDeck = [];
  function renderCornerGame() {{
    const pool = DATA.corner_quiz || [];
    if (!corDeck.length) corDeck = shuffle(pool.map((_, i) => i));
    const q = pool[corDeck.pop()];
    const opts = shuffle([...q.opts]);
    arena.innerHTML = `<div class="q-kicker">NEW TRIVIA GAME · NAME THAT F1 CORNER</div>
      <h2 class="q-prompt">🏁 Which Formula 1 circuit features “${{esc(q.corner)}}”?</h2>
      <div class="path-chain" style="display:block;font-size:15px;color:#d8daf2;line-height:1.6">🧭 <b>Corner Profile:</b> ${{esc(q.clue)}}</div>
      <div class="opts two">${{opts.map(o => `<button class="opt-btn" data-v="${{esc(o)}}">🏟️ ${{esc(o)}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;
    arena.querySelectorAll('.opt-btn').forEach(b => b.onclick = () => {{
      const ok = b.dataset.v === q.ans;
      arena.querySelectorAll('.opt-btn').forEach(x => {{
        x.disabled = true;
        if (x.dataset.v === q.ans) x.classList.add('correct');
        else if (x === b && !ok) x.classList.add('wrong');
      }});
      showFeedback(ok, `<b>${{esc(q.corner)}}</b> is an iconic corner at <b>${{esc(q.ans)}}</b>!`, [[`${{BASE}}/circuits/`, '🗺️ Explore 3D Circuits']]);
    }});
  }}

  /* 31. GEAR SHIFT TIMING CHALLENGE (0 -> 300 KM/H) */
  function renderGearShiftGame() {{
    if (animFrameId) {{ cancelAnimationFrame(animFrameId); animFrameId = null; }}
    setKeyHandler(null);
    arena.innerHTML = `<div class="q-kicker">NEW REFLEX GAME · GEAR SHIFT TIMING (0 → 300 KM/H)</div>
      <h2 class="q-prompt">🏎️ Shift 1st → 8th right in the glowing BLUE LED zone (91%–98% RPM)!</h2>
      <div style="display:flex;justify-content:center;gap:10px;margin-bottom:10px;font-family:ui-monospace,monospace;font-size:13px">
        <span class="sb-pill">GEAR: <b id="gs-g" style="color:#ffd600">1</b> / 8</span>
        <span class="sb-pill">SPEED: <b id="gs-sp" style="color:#00d2be">0 km/h</b></span>
        <span class="sb-pill">TIME: <b id="gs-tm" style="color:#fff">0.000s</b></span>
      </div>
      <div style="background:#0b0c14;border:1px solid #2b2d46;border-radius:12px;padding:16px;margin-bottom:12px">
        <div id="gs-leds" style="display:flex;justify-content:center;gap:7px;margin-bottom:14px">${{Array.from({{length: 12}}, () => `<span style="width:18px;height:18px;border-radius:50%;background:#1e2030;border:1px solid #323452;display:inline-block"></span>`).join('')}}</div>
        <div style="position:relative;height:26px;background:#161826;border-radius:99px;overflow:hidden;border:1px solid #2e304c">
          <div style="position:absolute;left:90%;width:8%;top:0;bottom:0;background:rgba(41,121,255,.35);border-left:2px solid #2979ff;border-right:2px solid #2979ff"></div>
          <div id="gs-bar" style="height:100%;width:0%;background:linear-gradient(90deg,#00e676 0%,#ffd600 68%,#ff1744 88%,#2979ff 94%);transition:width .02s linear"></div>
        </div>
        <div id="gs-note" style="text-align:center;font-family:ui-monospace,monospace;font-size:12.5px;color:#9a9cb8;margin-top:8px">Press START, then hit Space / SHIFT UP when the bar hits the BLUE zone!</div>
      </div>
      <div style="display:flex;gap:10px;flex-wrap:wrap">
        <button type="button" class="btn-next" id="gs-go" style="margin:0;flex:1;font-size:16px;padding:14px">🚦 Launch From 0 km/h</button>
        <button type="button" class="opt-btn" id="gs-up" style="flex:1;text-align:center;font-size:17px;font-weight:900;border-color:#2979ff;background:rgba(41,121,255,.2);color:#fff" disabled>⬆️ SHIFT UP! (Space)</button>
      </div>
      <div class="feedback" id="fb"></div>`;

    const gEl = document.getElementById('gs-g'), spEl = document.getElementById('gs-sp'), tmEl = document.getElementById('gs-tm');
    const barEl = document.getElementById('gs-bar'), noteEl = document.getElementById('gs-note');
    const leds = Array.from(document.getElementById('gs-leds').children);
    const goBtn = document.getElementById('gs-go'), upBtn = document.getElementById('gs-up');
    let gear = 1, rpm = 0.25, speed = 0, elapsed = 0, running = false, perfects = 0, lastTs = 0;

    function doShift() {{
      if (!running) return;
      if (rpm >= 0.89 && rpm <= 0.99) {{
        perfects++;
        speed += 14;
        noteEl.textContent = `🔥 PERFECT SHIFT (${{gear}} → ${{gear+1}})! +Boost`;
        noteEl.style.color = '#00e676';
      }} else if (rpm < 0.89) {{
        elapsed += 0.28;
        noteEl.textContent = `🐢 Too early! Engine bogged (+0.28s)`;
        noteEl.style.color = '#ffd600';
      }} else {{
        elapsed += 0.35;
        noteEl.textContent = `💥 Hit rev limiter! (+0.35s)`;
        noteEl.style.color = '#ff5b57';
      }}
      gear++;
      rpm = 0.56;
      gEl.textContent = String(Math.min(8, gear));
    }}

    setKeyHandler(e => {{
      if (e.code === 'Space' && e.target.tagName !== 'INPUT') {{
        e.preventDefault();
        if (running) doShift();
        else if (!goBtn.disabled) goBtn.click();
      }}
    }});
    upBtn.onclick = doShift;

    goBtn.onclick = () => {{
      gear = 1; rpm = 0.22; speed = 0; elapsed = 0; perfects = 0; running = true;
      goBtn.disabled = true; upBtn.disabled = false;
      lastTs = performance.now();
      function loop(now) {{
        if (!running) return;
        const dt = Math.min(0.05, (now - lastTs) / 1000);
        lastTs = now;
        elapsed += dt;
        const rate = 0.92 / (0.45 + gear * 0.16);
        rpm = Math.min(1.02, rpm + rate * dt);
        const accelKph = (rpm >= 1.0 ? 8 : (48 - gear * 2.5));
        speed = Math.min(300, speed + accelKph * dt);
        barEl.style.width = Math.min(100, rpm * 100).toFixed(1) + '%';
        spEl.textContent = Math.round(speed) + ' km/h';
        tmEl.textContent = elapsed.toFixed(3) + 's';
        leds.forEach((l, i) => {{
          const thr = 0.42 + (i / 12) * 0.54;
          if (rpm >= thr) {{
            const c = i < 4 ? '#00e676' : (i < 8 ? '#ff1744' : '#2979ff');
            l.style.background = c; l.style.boxShadow = `0 0 10px ${{c}}`;
          }} else {{ l.style.background = '#1e2030'; l.style.boxShadow = 'none'; }}
        }});
        if (speed >= 300 || gear >= 8 && rpm >= 0.98) {{
          running = false; upBtn.disabled = true;
          const ok = elapsed <= 7.2 || perfects >= 4;
          showFeedback(ok, `0–300 km/h in <b>${{elapsed.toFixed(3)}}s</b> with <b>${{perfects}} / 7</b> perfect blue-LED shifts!`);
          return;
        }}
        animFrameId = requestAnimationFrame(loop);
      }}
      animFrameId = requestAnimationFrame(loop);
    }};
  }}

  /* 32. LIVE WEATHER RADAR BOX-CALL */
  function renderRadarGame() {{
    if (animFrameId) {{ cancelAnimationFrame(animFrameId); animFrameId = null; }}
    setKeyHandler(null);
    arena.innerHTML = `<div class="q-kicker">NEW STRATEGY GAME · LIVE WEATHER RADAR BOX-CALL</div>
      <h2 class="q-prompt">🌧️ Watch the storm front hit the circuit — hit BOX FOR INTERS in the golden 40%–75% wetness window!</h2>
      <div style="display:flex;justify-content:center;gap:10px;margin-bottom:10px;font-family:ui-monospace,monospace;font-size:13px">
        <span class="sb-pill">LAP: <b id="rd-lap">1 / 12</b></span>
        <span class="sb-pill">TRACK WETNESS: <b id="rd-wet" style="color:#00d2be">0%</b></span>
      </div>
      <canvas id="rd-cv" width="760" height="220" style="width:100%;height:220px;background:#090b14;border:1px solid #2b2d46;border-radius:10px;display:block;margin-bottom:12px"></canvas>
      <div style="display:flex;gap:10px;flex-wrap:wrap">
        <button type="button" class="btn-next" id="rd-go" style="margin:0;flex:1;font-size:16px;padding:14px">📡 Start Live Weather Radar</button>
        <button type="button" class="opt-btn" id="rd-box" style="flex:1;text-align:center;font-size:17px;font-weight:900;border-color:#00e676;background:rgba(0,230,118,.18);color:#fff" disabled>🟢 BOX FOR INTERS! (Space)</button>
      </div>
      <div class="feedback" id="fb"></div>`;

    const cv = document.getElementById('rd-cv'), cx = cv.getContext('2d');
    const lapEl = document.getElementById('rd-lap'), wetEl = document.getElementById('rd-wet');
    const goBtn = document.getElementById('rd-go'), boxBtn = document.getElementById('rd-box');
    let cloudX = -160, speed = 88 + Math.random() * 48, lap = 1, wet = 0, running = false, lastTs = 0;

    function drawRadar() {{
      const W = cv.width, H = cv.height;
      cx.fillStyle = '#090b14'; cx.fillRect(0, 0, W, H);
      // Radar grid
      cx.strokeStyle = 'rgba(0,210,190,.12)'; cx.lineWidth = 1;
      for (let x = 0; x < W; x += 60) {{ cx.beginPath(); cx.moveTo(x,0); cx.lineTo(x,H); cx.stroke(); }}
      for (let y = 0; y < H; y += 55) {{ cx.beginPath(); cx.moveTo(0,y); cx.lineTo(W,y); cx.stroke(); }}
      // Rain cloud front
      const g = cx.createRadialGradient(cloudX, H/2, 18, cloudX, H/2, 180);
      g.addColorStop(0, 'rgba(255,59,48,.75)');
      g.addColorStop(0.45, 'rgba(255,214,0,.55)');
      g.addColorStop(0.8, 'rgba(0,210,190,.35)');
      g.addColorStop(1, 'rgba(0,0,0,0)');
      cx.fillStyle = g;
      cx.beginPath(); cx.arc(cloudX, H/2, 180, 0, Math.PI * 2); cx.fill();
      // Circuit loop in center
      cx.strokeStyle = wet >= 40 ? '#00e676' : '#fff';
      cx.lineWidth = 5;
      cx.beginPath();
      cx.ellipse(W * 0.56, H * 0.52, 130, 56, -0.12, 0, Math.PI * 2);
      cx.stroke();
      cx.fillStyle = '#fff'; cx.font = 'bold 12px ui-monospace,monospace';
      cx.fillText('CIRCUIT TRACK', W * 0.56 - 48, H * 0.52 + 4);
    }}

    function callBox() {{
      if (!running) return;
      running = false; boxBtn.disabled = true;
      if (animFrameId) {{ cancelAnimationFrame(animFrameId); animFrameId = null; }}
      if (wet >= 40 && wet <= 76) {{
        showFeedback(true, `🏆 <b>MASTERSTROKE!</b> Boxed at <b>${{Math.round(wet)}}% wetness</b> — jumped the entire field onto Intermediates!`);
      }} else if (wet < 40) {{
        showFeedback(false, `🔥 Too early! Track was only <b>${{Math.round(wet)}}% wet</b> — your Intermediates shredded on dry tarmac!`);
      }} else {{
        showFeedback(false, `🌊 Too late! Track hit <b>${{Math.round(wet)}}% wetness</b> — aquaplaned off on slicks!`);
      }}
    }}

    setKeyHandler(e => {{
      if (e.code === 'Space' && e.target.tagName !== 'INPUT') {{
        e.preventDefault();
        if (running) callBox();
        else if (!goBtn.disabled) goBtn.click();
      }}
    }});
    boxBtn.onclick = callBox;

    goBtn.onclick = () => {{
      cloudX = -150; speed = 95 + Math.random() * 55; lap = 1; wet = 0; running = true;
      goBtn.disabled = true; boxBtn.disabled = false; lastTs = performance.now();
      function loop(now) {{
        if (!running) return;
        const dt = Math.min(0.05, (now - lastTs) / 1000);
        lastTs = now;
        cloudX += speed * dt;
        lap = Math.min(12, 1 + Math.floor((cloudX + 150) / 68));
        const dist = Math.abs(cloudX - cv.width * 0.56);
        if (dist < 185) wet = Math.min(100, wet + (1 - dist / 185) * 44 * dt);
        lapEl.textContent = `${{lap}} / 12`;
        wetEl.textContent = Math.round(wet) + '%';
        wetEl.style.color = (wet >= 40 && wet <= 76) ? '#00e676' : (wet > 76 ? '#ff5b57' : '#00d2be');
        drawRadar();
        if (wet >= 96 || cloudX > cv.width + 160) {{ callBox(); return; }}
        animFrameId = requestAnimationFrame(loop);
      }}
      animFrameId = requestAnimationFrame(loop);
    }};
    drawRadar();
  }}

  /* 33. LAST-5-LAPS FUEL & BATTERY SURVIVAL */
  function renderFuelGame() {{
    let lap = 1, gap = 2.4, fuel = -0.85, bat = 55;
    function draw() {{
      const done = lap > 5 || gap <= 0;
      const won = lap > 5 && gap > 0 && fuel >= 0;
      arena.innerHTML = `<div class="q-kicker">NEW MINI-SIM · LAST-5-LAPS FUEL &amp; BATTERY SURVIVAL</div>
        <h2 class="q-prompt">⛽ Finish Lap 5 in P1 (Gap &gt; 0s) with Fuel ≥ 0.00 kg!</h2>
        <div class="trophy-box">
          <div class="tb-item"><div class="tk">🏁 Lap</div><div class="tv">${{Math.min(5, lap)}} / 5</div></div>
          <div class="tb-item"><div class="tk">⏱️ Lead Over P2</div><div class="tv" style="color:${{gap > 0.6 ? '#00e676' : '#ff5b57'}}">+${{Math.max(0, gap).toFixed(2)}}s</div></div>
          <div class="tb-item"><div class="tk">⛽ Fuel Delta</div><div class="tv" style="color:${{fuel >= 0 ? '#00e676' : '#ffd600'}}">${{fuel >= 0 ? '+' : ''}}${{fuel.toFixed(2)}} kg</div></div>
          <div class="tb-item"><div class="tk">🔋 Battery</div><div class="tv" style="color:#00d2be">${{bat}}%</div></div>
        </div>
        ${{!done ? `<div class="opts">
          <button type="button" class="opt-btn" data-m="push" ${{bat < 25 ? 'disabled' : ''}}>🔥 Full Push + Battery Deploy (Gain +0.75s · -0.25kg Fuel · -25% Bat)</button>
          <button type="button" class="opt-btn" data-m="bal">⚖️ Balanced Pace (-0.20s Gap · +0.15kg Fuel · +10% Bat)</button>
          <button type="button" class="opt-btn" data-m="lico">⛽ Heavy Lift &amp; Coast (-0.75s Gap · +0.42kg Fuel · +25% Bat)</button>
        </div>` : ''}}
        <div class="feedback" id="fb"></div>`;
      if (done) {{
        if (won) showFeedback(true, `🏆 <b>P1 VICTORY!</b> Crossed the line +${{gap.toFixed(2)}}s ahead with +${{fuel.toFixed(2)}} kg fuel margin for FIA scrutineering!`);
        else if (gap <= 0) showFeedback(false, `❌ P2 overtook you on Lap ${{lap}}! You lifted too much without defending with battery.`);
        else showFeedback(false, `⬛ DSQ! Finished P1 on track, but fuel was <b>${{fuel.toFixed(2)}} kg</b> short of the mandatory FIA 1.0L sample!`);
        return;
      }}
      arena.querySelectorAll('[data-m]').forEach(b => b.onclick = () => {{
        const m = b.dataset.m;
        if (m === 'push') {{ gap += 0.75; fuel -= 0.25; bat = Math.max(0, bat - 25); }}
        else if (m === 'bal') {{ gap -= 0.20; fuel += 0.15; bat = Math.min(100, bat + 10); }}
        else {{ gap -= 0.75; fuel += 0.42; bat = Math.min(100, bat + 25); }}
        lap++;
        draw();
      }});
    }}
    draw();
  }}

  /* 34. $100M FANTASY F1 TEAM BUILDER (2026 REAL POINTS) */
  function renderFantasyGame() {{
    const F = DATA.fantasy_2026;
    if (!F) return;
    let selDrvs = [], selTeam = null;
    function draw() {{
      const spent = selDrvs.reduce((s, i) => s + F.drivers[i].cost, 0) + (selTeam !== null ? F.teams[selTeam].cost : 0);
      const left = F.budget - spent;
      const ready = selDrvs.length === 2 && selTeam !== null && left >= 0;
      arena.innerHTML = `<div class="q-kicker">NEW STRATEGY GAME · $100M FANTASY F1 BUILDER (2026 DATA)</div>
        <h2 class="q-prompt">💰 Pick 2 Drivers + 1 Constructor under $100M &amp; maximize real 2026 points!</h2>
        <div style="display:flex;justify-content:center;gap:10px;margin-bottom:12px;font-family:ui-monospace,monospace;font-size:13px">
          <span class="sb-pill">BUDGET LEFT: <b style="color:${{left >= 0 ? '#00e676' : '#ff5b57'}}">$${{left}}M</b></span>
          <span class="sb-pill">DRIVERS: <b>${{selDrvs.length}}/2</b></span>
          <span class="sb-pill">TEAM: <b>${{selTeam !== null ? F.teams[selTeam].name : '0/1'}}</b></span>
        </div>
        <div style="font-size:12px;font-weight:800;color:#9a9cb8;margin:6px 0">🏎️ SELECT 2 DRIVERS</div>
        <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(165px,1fr));gap:6px;margin-bottom:12px">
          ${{F.drivers.map((d, i) => `<button type="button" class="opt-btn" data-fd="${{i}}" style="padding:8px 10px;font-size:12.5px;${{selDrvs.includes(i) ? 'border-color:#00d2be;background:rgba(0,210,190,.2);color:#fff' : ''}}"><b>${{esc(d.name)}}</b><br><span style="color:#ffd600;font-size:11px">$${{d.cost}}M · ${{esc(d.team)}}</span></button>`).join('')}}
        </div>
        <div style="font-size:12px;font-weight:800;color:#9a9cb8;margin:6px 0">🏭 SELECT 1 CONSTRUCTOR</div>
        <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:6px;margin-bottom:12px">
          ${{F.teams.map((t, i) => `<button type="button" class="opt-btn" data-ft="${{i}}" style="padding:8px 10px;font-size:12.5px;${{selTeam === i ? 'border-color:#e10600;background:rgba(225,6,0,.22);color:#fff' : ''}}"><b>${{esc(t.name)}}</b> <span style="color:#ffd600">$${{t.cost}}M</span></button>`).join('')}}
        </div>
        <button type="button" class="btn-next" id="fn-sim" style="margin:0;width:100%;font-size:16px;padding:13px;${{ready ? '' : 'opacity:.45'}}" ${{ready ? '' : 'disabled'}}>🏁 Simulate Full 2026 Season!</button>
        <div class="feedback" id="fb"></div>`;

      arena.querySelectorAll('[data-fd]').forEach(b => b.onclick = () => {{
        const i = Number(b.dataset.fd);
        if (selDrvs.includes(i)) selDrvs = selDrvs.filter(x => x !== i);
        else if (selDrvs.length < 2) selDrvs.push(i);
        draw();
      }});
      arena.querySelectorAll('[data-ft]').forEach(b => b.onclick = () => {{
        const i = Number(b.dataset.ft);
        selTeam = selTeam === i ? null : i;
        draw();
      }});
      const sim = document.getElementById('fn-sim');
      if (sim) sim.onclick = () => {{
        const d1 = F.drivers[selDrvs[0]], d2 = F.drivers[selDrvs[1]], tm = F.teams[selTeam];
        const totalPts = d1.pts + d2.pts + tm.pts;
        const ok = totalPts >= 1150;
        showFeedback(ok, `🏆 Your 2026 Fantasy Squad (<b>${{esc(d1.name)}}</b> ${{d1.pts}} + <b>${{esc(d2.name)}}</b> ${{d2.pts}} + <b>${{esc(tm.name)}}</b> ${{tm.pts}}) scored <b>${{totalPts.toLocaleString()}} real points</b> for $${{spent}}M (${{(totalPts/spent).toFixed(1)}} pts/$M)!`);
      }};
    }}
    draw();
  }}

  /* 35. GUESS THE ICONIC LIVERY */
  function renderLiveryGame() {{
    const draw = drawFromDeck('livery', DATA.livery_quiz || []);
    if (!draw) return;
    const q = draw.item;
    const opts = shuffle([...q.opts]);
    arena.innerHTML = `<div class="q-kicker">NEW VISUAL GAME · GUESS THE ICONIC LIVERY · #${{draw.num}} / ${{draw.total}}</div>
      <h2 class="q-prompt">🎨 Which legendary Formula 1 car wore this livery in ${{esc(q.era)}}?</h2>
      <div style="display:flex;height:96px;border-radius:12px;overflow:hidden;border:2px solid #323452;margin:12px 0 16px;box-shadow:0 10px 28px rgba(0,0,0,.45)">
        <div style="flex:2;background:${{q.colors[0]}}"></div>
        <div style="flex:1;background:${{q.colors[1]}}"></div>
        <div style="flex:1;background:${{q.colors[2]}}"></div>
      </div>
      <div class="opts two">${{opts.map(o => `<button class="opt-btn" data-v="${{esc(o)}}">🏎️ ${{esc(o)}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;
    arena.querySelectorAll('.opt-btn').forEach(b => b.onclick = () => {{
      const ok = b.dataset.v === q.ans;
      arena.querySelectorAll('.opt-btn').forEach(x => {{
        x.disabled = true;
        if (x.dataset.v === q.ans) x.classList.add('correct');
        else if (x === b && !ok) x.classList.add('wrong');
      }});
      showFeedback(ok, `That iconic ${{esc(q.era)}} color scheme belongs to <b>${{esc(q.ans)}}</b>!`);
    }});
  }}

  /* 36. F1 HANGMAN (4-TYRE SURVIVAL) */
  function renderHangmanGame() {{
    const pool = [
      ...DATA.drivers.filter(d => d.wins >= 2).map(d => ({{ word: d.name.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toUpperCase().replace(/[^A-Z ]/g, ''), clue: `F1 Race Winner · ${{d.wins}} Wins · Era ${{d.era[0]}}–${{d.era[1]}}` }})),
      ...DATA.cstats.map(c => ({{ word: c.name.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toUpperCase().replace(/[^A-Z ]/g, ''), clue: `F1 Circuit · ${{c.len}} km · ${{c.turns}} Turns` }})),
    ].filter(x => x.word.length >= 5 && x.word.length <= 22);
    const drawObj = drawFromDeck('hangman', pool);
    const target = drawObj.item;
    const guessed = new Set();
    let tyres = 4;

    function renderBoard() {{
      const letters = target.word.split('');
      const won = letters.every(ch => ch === ' ' || guessed.has(ch));
      const lost = tyres <= 0;
      const display = letters.map(ch => ch === ' ' ? '&nbsp;&nbsp;&nbsp;' : (guessed.has(ch) || lost ? `<span style="display:inline-block;min-width:24px;border-bottom:2px solid #00d2be;margin:0 3px;color:${{guessed.has(ch)?'#fff':'#ff5b57'}}">${{ch}}</span>` : `<span style="display:inline-block;min-width:24px;border-bottom:2px solid #444768;margin:0 3px">&nbsp;</span>`)).join('');
      const alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('');

      arena.innerHTML = `<div class="q-kicker">NEW WORD GAME · F1 HANGMAN · TYRES LEFT: ${{'🛞'.repeat(Math.max(0,tyres)) + '💥'.repeat(4 - Math.max(0,tyres))}}</div>
        <h2 class="q-prompt">🔤 Guess the hidden F1 Driver or Circuit before all 4 tyres puncture!</h2>
        <div class="path-chain" style="display:block;text-align:center;font-size:13.5px;color:#ffd600;margin-bottom:12px">💡 <b>Clue:</b> ${{esc(target.clue)}}</div>
        <div style="text-align:center;font-family:ui-monospace,monospace;font-size:26px;font-weight:900;letter-spacing:2px;margin:14px 0 18px;line-height:1.8">${{display}}</div>
        <div style="display:flex;flex-wrap:wrap;gap:6px;justify-content:center;max-width:640px;margin:0 auto 12px">
          ${{alpha.map(ch => {{
            const used = guessed.has(ch);
            const hit = used && target.word.includes(ch);
            const st = used ? (hit ? 'background:rgba(0,230,118,.22);border-color:#00e676;color:#fff' : 'background:rgba(225,6,0,.18);border-color:#e10600;opacity:.45') : '';
            return `<button type="button" class="opt-btn" data-ch="${{ch}}" style="width:40px;padding:8px 0;text-align:center;font-weight:900;${{st}}" ${{used || won || lost ? 'disabled' : ''}}>${{ch}}</button>`;
          }}).join('')}}
        </div>
        <div class="feedback" id="fb"></div>`;

      if (won) {{ showFeedback(true, `🏆 Solved! <b>${{esc(target.word)}}</b> with ${{tyres}} tyres still intact!`); return; }}
      if (lost) {{ showFeedback(false, `💥 All 4 tyres punctured! Answer: <b>${{esc(target.word)}}</b>`); return; }}

      const pickChar = (ch) => {{
        if (guessed.has(ch) || tyres <= 0) return;
        guessed.add(ch);
        if (!target.word.includes(ch)) tyres--;
        renderBoard();
      }};
      arena.querySelectorAll('[data-ch]').forEach(b => b.onclick = () => pickChar(b.dataset.ch));
      setKeyHandler(e => {{
        if (/^[a-zA-Z]$/.test(e.key) && e.target.tagName !== 'INPUT') pickChar(e.key.toUpperCase());
      }});
    }}
    renderBoard();
  }}

  function nextQuestion() {{
    clearAllTimers();
    setKeyHandler(null);
    if (animFrameId) {{ cancelAnimationFrame(animFrameId); animFrameId = null; }}
    if (activeQuizAudio) {{ try {{ activeQuizAudio.pause(); }} catch (e) {{}} activeQuizAudio = null; }}
    if (!DATA) return;
    ({{
      grid: renderGridGame, wordle: renderWordleGame, grill: renderGrillGame,
      strategy: renderStrategyGame, connections: renderConnectionsGame,
      radio: renderRadioGame, soundquiz: renderSoundQuizGame, steward: renderStewardGame,
      qgap: renderQGapGame, brake: renderBrakeGame, drs: renderDrsGame,
      batons: renderBatonsGame, batak: renderBatakGame, tyre: renderTyreGame, corner: renderCornerGame,
      gearshift: renderGearShiftGame, radar: renderRadarGame, fuel: renderFuelGame,
      fantasy: renderFantasyGame, livery: renderLiveryGame, hangman: renderHangmanGame,
      pitstop: renderPitstopGame, blind10: renderBlind10Game, lights: renderLightsGame,
      number: renderNumberGame, timeline: renderTimelineGame, cduel: renderCircuitDuelGame,
      path: renderPathGame, track: renderTrackGame, winner: renderWinnerGame,
      duel: renderDuelGame, trophy: renderTrophyGame, mates: renderMatesGame,
      wdc: renderWdcGame, car: renderCarGame, pole: renderPoleGame,
    }})[game]();
  }}

  const allTabs = Array.from(document.querySelectorAll('.g-tab'));
  const sidebarEl = document.getElementById('arcade-sidebar');
  const gSearchEl = document.getElementById('g-search');
  const gVisCnt = document.getElementById('g-vis-cnt');
  let activeCat = 'all';

  function selectGame(gKey, updateUrl = true) {{
    const targetTab = allTabs.find(t => t.dataset.game === gKey);
    if (!targetTab) return;
    allTabs.forEach(x => x.classList.remove('on'));
    targetTab.classList.add('on');
    game = gKey;
    if (updateUrl && history.replaceState) {{
      const u = new URL(location.href);
      u.searchParams.set('game', gKey);
      history.replaceState(null, '', u.toString());
    }}
    if (sidebarEl) sidebarEl.classList.remove('open');
    nextQuestion();
  }}

  function filterCatalog() {{
    const q = (gSearchEl ? gSearchEl.value : '').trim().toLowerCase();
    let vis = 0;
    allTabs.forEach(t => {{
      const matchCat = activeCat === 'all' || t.dataset.cat === activeCat;
      const matchQ = !q || (t.textContent || '').toLowerCase().includes(q);
      const show = matchCat && matchQ;
      t.classList.toggle('hidden', !show);
      if (show) vis++;
    }});
    if (gVisCnt) gVisCnt.textContent = String(vis);
  }}

  allTabs.forEach(t => t.onclick = () => selectGame(t.dataset.game));
  document.querySelectorAll('.cat-pill').forEach(p => p.onclick = () => {{
    document.querySelectorAll('.cat-pill').forEach(x => x.classList.remove('on'));
    p.classList.add('on');
    activeCat = p.dataset.cat;
    filterCatalog();
  }});
  if (gSearchEl) gSearchEl.addEventListener('input', filterCatalog);
  const mobBtn = document.getElementById('btn-mob-games');
  if (mobBtn && sidebarEl) mobBtn.onclick = () => sidebarEl.classList.toggle('open');
  const randBtn = document.getElementById('btn-rand-game');
  if (randBtn) randBtn.onclick = () => {{
    const pool = allTabs.filter(t => !t.classList.contains('hidden') && t.dataset.game !== game);
    const chosen = pick(pool.length ? pool : allTabs);
    selectGame(chosen.dataset.game);
  }};

  // Support deep-link ?game=<key>
  const initQ = new URLSearchParams(location.search).get('game');
  if (initQ && allTabs.some(t => t.dataset.game === initQ)) {{
    game = initQ;
    allTabs.forEach(x => x.classList.toggle('on', x.dataset.game === initQ));
  }}
  document.getElementById('btn-reset-score').onclick = () => {{
    correctCnt = 0; totalCnt = 0; streak = 0; updateScore(); nextQuestion();
  }};
  document.getElementById('btn-share-score').onclick = () => {{
    const txt = `🎮 F1 Battle Radar Games: ${{correctCnt}}/${{totalCnt}} (Best Streak: 🔥${{best}}${{bestReact ? `, Start: ${{bestReact}}ms` : ''}}) — https://f1predict.vafa.one/games/`;
    navigator.clipboard.writeText(txt).then(() => {{
      const b = document.getElementById('btn-share-score');
      b.textContent = '✅ Copied!';
      setTimeout(() => b.textContent = '📋 Copy Score', 1800);
    }});
  }};

  updateScore();
  fetch('./games_data.json').then(r => r.json()).then(d => {{
    DATA = d;
    for (const drv of d.drivers) DRV_BY_ID[drv.id] = drv;
    nextQuestion();
  }});
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/games/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(
        f"Generated 10-game F1 Arcade ({len(data['drivers'])} drivers, {len(data['circuits'])} GPS circuits, "
        f"{len(data['races'])} races, {len(data['teammates'])} teammate pairs, {len(data['champions'])} WDC seasons, {len(data['cars'])} iconic cars)."
    )


if __name__ == "__main__":
    main()
