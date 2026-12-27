#!/usr/bin/env python3
"""Generate the F1 Battle Radar Games Arcade under docs/games/:
- docs/games/games_data.json (Real 1950-2026 F1DB drivers, constructor paths, GP winners,
  and real GPS circuit outlines)
- docs/games/index.html (5 interactive F1 mini-games:
  1. Constructor Career Path -> Guess the Driver (3 options)
  2. Circuit Silhouette Radar -> Guess the Track (3 options)
  3. Who Won This Grand Prix? (3 options)
  4. Higher or Lower: F1 Career Stats Duel
  5. Trophy Cabinet & Birthplace -> Guess the Driver (3 options))
"""
import html
import json
import os
from collections import defaultdict

BASE_URL = "https://f1predict.vafa.one"
F1DB = "data/f1db"

CF_BEACON = (
    "<!-- Cloudflare Web Analytics -->"
    "<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
    "data-cf-beacon='{\"token\": \"8062e42f3ebc4730af98e3300bcddc65\"}'></script>"
    "<!-- End Cloudflare Web Analytics -->"
)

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

    # Group chronological stints by driver
    res_by_drv = defaultdict(list)
    res_by_race = defaultdict(list)
    for r in results:
        res_by_drv[r["driverId"]].append(r)
        res_by_race[r["raceId"]].append(r)

    # 1. Drivers dataset (notable drivers with >= 15 starts or >= 1 win/podium for fun, recognizable gameplay)
    game_drivers = []
    drv_name_map = {d["id"]: d["name"] for d in drivers}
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
        # Compress consecutive constructor stints: [(teamName, startYr, endYr), ...]
        path = []
        for r in d_res:
            tname = constructors.get(r["constructorId"], r["constructorId"])
            yr = r["year"]
            if path and path[-1][0] == tname:
                path[-1][2] = yr
            else:
                path.append([tname, yr, yr])
        nat_obj = countries.get(d.get("nationalityCountryId") or "", {})
        cob_obj = countries.get(d.get("countryOfBirthCountryId") or "", {})
        flag = alpha2_to_flag(nat_obj.get("alpha2Code") or "")
        pob = ", ".join(x for x in (d.get("placeOfBirth") or "", cob_obj.get("name") or "") if x) or nat_obj.get("name") or ""
        first_yr = d_res[0]["year"]
        last_yr = d_res[-1]["year"]
        game_drivers.append({
            "id": did,
            "name": d["name"],
            "flag": flag,
            "nat": nat_obj.get("name") or "",
            "dob": (d.get("dateOfBirth") or "")[:4],
            "pob": pob,
            "era": [first_yr, last_yr],
            "wdc": d.get("totalChampionshipWins") or 0,
            "wins": wins,
            "pods": pods,
            "poles": d.get("totalPolePositions") or 0,
            "fls": d.get("totalFastestLaps") or 0,
            "starts": starts,
            "path": path,
        })

    # 2. Circuits with real GPS track outlines (from docs/demos/track_*.json)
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
        sampled = [[round(p["x"], 3), round(p["y"], 3)] for p in pts[::step]]
        cinfo = raw_circs.get(cslug, {})
        game_circuits.append({
            "slug": cslug,
            "name": cinfo.get("circuitName") or s["circuit"],
            "country": (cinfo.get("Location") or {}).get("country") or s.get("country") or "",
            "city": (cinfo.get("Location") or {}).get("locality") or s["circuit"],
            "pts": sampled,
        })

    # 3. Races dataset (1980-2026 iconic + modern races with winner, pole, and real top-6 distractors)
    game_races = []
    for rid, race in races.items():
        yr = race["year"]
        if yr < 1980:
            continue
        rlist = sorted(res_by_race.get(rid, []), key=lambda x: x["positionDisplayOrder"])
        top = [r for r in rlist if r.get("positionNumber") is not None][:6]
        if len(top) < 3:
            continue
        winner_id = top[0]["driverId"]
        winner_name = drv_name_map.get(winner_id, winner_id)
        pole_r = next((r for r in rlist if r.get("polePosition")), None)
        pole_name = drv_name_map.get(pole_r["driverId"], "") if pole_r else ""
        distractors = []
        for r in top[1:]:
            dn = drv_name_map.get(r["driverId"], r["driverId"])
            if dn != winner_name and dn not in distractors:
                distractors.append(dn)
        if len(distractors) < 2:
            continue
        gp_title = race.get("grandPrixId", "").replace("-", " ").title() + " GP"
        cname = (circuits_f1db.get(race["circuitId"]) or {}).get("name") or race["circuitId"]
        game_races.append({
            "yr": yr,
            "rd": race["round"],
            "gp": gp_title,
            "circuit": cname,
            "winner": winner_name,
            "winner_id": winner_id,
            "team": constructors.get(top[0]["constructorId"], ""),
            "pole": pole_name,
            "alts": distractors[:4],
        })

    return {
        "drivers": game_drivers,
        "circuits": game_circuits,
        "races": game_races,
    }


def main():
    os.makedirs("docs/games", exist_ok=True)
    data = build_games_dataset()
    with open("docs/games/games_data.json", "w", encoding="utf-8") as out:
        json.dump(data, out, separators=(",", ":"), ensure_ascii=False)

    title = "F1 Games & Quiz Arcade · Guess the Driver Path, Circuit Radar & More · F1 Battle Radar"
    desc = (
        "Play 5 interactive Formula 1 trivia & guessing games powered by real 1950–2026 F1 data: "
        "Constructor Career Path Quiz, Track Silhouette Radar, Who Won This GP, Higher or Lower Career Stats, and Trophy Cabinet Quiz."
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
  <style>
    *{{box-sizing:border-box}}
    body{{margin:0;background:#0e0e14;color:#f1f1f5;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.55}}
    .wrap{{max-width:1040px;margin:0 auto;padding:12px 18px 48px}}
    a{{color:#00d2be;text-decoration:none}} a:hover{{text-decoration:underline}}
    .top-nav{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;padding:12px 0 14px;border-bottom:2px solid #e10600;margin-bottom:20px}}
    .brand{{display:flex;align-items:center;gap:9px;color:#fff;font-weight:900;letter-spacing:1px;font-size:15px;text-decoration:none}}
    .brand-dot{{width:9px;height:22px;background:#e10600;transform:skewX(-16deg);display:inline-block}}
    .nav-links{{display:flex;flex-wrap:wrap;gap:6px}}
    .nav-link{{background:#181824;border:1px solid #2b2b3f;color:#d2d2e4;padding:6px 11px;border-radius:5px;font-size:12.5px;font-weight:600;text-decoration:none}}
    .nav-link:hover,.nav-link.active{{border-color:#e10600;color:#fff;text-decoration:none}}
    .nav-link.active{{background:rgba(225,6,0,.16)}}
    h1{{margin:0 0 6px;font-size:30px}}
    .lead{{color:#b8b8cc;margin:0 0 18px}}
    /* 5-Game Selector Tabs */
    .game-tabs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(175px,1fr));gap:9px;margin-bottom:18px}}
    .g-tab{{background:#161622;border:1px solid #28283c;border-radius:8px;padding:11px 12px;color:#d2d2e4;cursor:pointer;text-align:left;transition:border-color .15s,background .15s}}
    .g-tab:hover{{border-color:#e10600;color:#fff}}
    .g-tab.on{{border-color:#e10600;background:rgba(225,6,0,.14);color:#fff}}
    .g-tab .gt-title{{font-weight:800;font-size:13.5px;display:block}}
    .g-tab .gt-sub{{font-size:11.5px;color:#9a9ab4;display:block;margin-top:2px}}
    /* Scoreboard */
    .score-bar{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;background:#161622;border:1px solid #28283c;border-radius:8px;padding:11px 15px;margin-bottom:16px;font-family:ui-monospace,monospace;font-size:12.5px}}
    .sb-pills{{display:flex;flex-wrap:wrap;gap:10px;align-items:center}}
    .sb-pill{{background:#0e0e14;border:1px solid #2a2a40;padding:4px 10px;border-radius:5px}}
    .sb-pill b{{color:#00d2be}}
    .sb-pill.fire b{{color:#ff8700}}
    .sb-btn{{background:#1e1e30;color:#e0e0f0;border:1px solid #32324c;padding:6px 11px;border-radius:5px;cursor:pointer;font-size:12px;font-weight:700}}
    .sb-btn:hover{{border-color:#e10600;color:#fff}}
    /* Main Arena Card */
    .arena{{background:#161622;border:1px solid #28283c;border-radius:10px;padding:22px;min-height:360px}}
    .q-kicker{{font-size:11px;font-weight:800;letter-spacing:1px;text-transform:uppercase;color:#ff6b66;font-family:ui-monospace,monospace;margin-bottom:6px}}
    .q-prompt{{font-size:21px;font-weight:900;margin:0 0 16px}}
    /* Constructor Path Chain */
    .path-chain{{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:14px 0 22px;padding:16px;background:#101018;border:1px solid #252538;border-radius:8px}}
    .team-node{{background:#1b1b2b;border:1px solid #343450;border-left:4px solid #e10600;border-radius:6px;padding:8px 12px}}
    .team-node .tn{{font-weight:800;font-size:14px;color:#fff}}
    .team-node .ty{{font-size:11px;color:#9a9ab4;font-family:ui-monospace,monospace;margin-top:2px}}
    .path-arrow{{color:#e10600;font-weight:900;font-size:16px}}
    /* 3 Options Grid */
    .opts{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:14px}}
    @media(max-width:680px){{.opts{{grid-template-columns:1fr}}}}
    .opt-btn{{background:#1c1c2c;border:2px solid #2f2f46;border-radius:8px;padding:14px 14px;color:#fff;font-size:15px;font-weight:800;cursor:pointer;text-align:center;transition:border-color .14s,transform .1s,background .14s}}
    .opt-btn:hover:not(:disabled){{border-color:#00d2be;transform:translateY(-1px)}}
    .opt-btn:disabled{{cursor:default;opacity:.88}}
    .opt-btn.correct{{background:rgba(0,210,106,.18);border-color:#00e075;color:#00ff88}}
    .opt-btn.wrong{{background:rgba(225,6,0,.22);border-color:#e10600;color:#ff807c}}
    /* Track Silhouette SVG */
    .track-stage{{background:#101018;border:1px solid #252538;border-radius:8px;padding:16px;text-align:center;margin:12px 0 18px}}
    .track-stage svg{{width:320px;max-width:100%;height:190px}}
    .clue-row{{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-top:10px;font-family:ui-monospace,monospace;font-size:12px;color:#b8b8cc}}
    .clue-chip{{background:#181826;border:1px solid #2b2b42;padding:4px 10px;border-radius:5px}}
    /* Higher or Lower Duel */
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
    /* Trophy Cabinet */
    .trophy-box{{display:grid;grid-template-columns:repeat(auto-fit,minmax(125px,1fr));gap:9px;background:#101018;border:1px solid #252538;border-radius:8px;padding:14px;margin:12px 0 18px}}
    .tb-item{{background:#171724;border:1px solid #26263a;border-radius:6px;padding:10px;text-align:center}}
    .tb-item .tk{{font-size:10.5px;color:#8e8ea8;text-transform:uppercase}}
    .tb-item .tv{{font-size:20px;font-weight:900;margin-top:2px}}
    /* Feedback Banner */
    .feedback{{margin-top:18px;padding:14px 16px;border-radius:8px;display:none;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px}}
    .feedback.show{{display:flex}}
    .feedback.ok{{background:rgba(0,210,106,.12);border:1px solid rgba(0,210,106,.45)}}
    .feedback.no{{background:rgba(225,6,0,.14);border:1px solid rgba(225,6,0,.45)}}
    .next-btn{{background:#e10600;color:#fff;border:none;padding:10px 18px;border-radius:6px;font-weight:800;font-size:13.5px;cursor:pointer}}
    .next-btn:hover{{filter:brightness(1.1)}}
    footer{{margin-top:36px;padding-top:16px;border-top:1px solid #242436;font-size:12px;color:#8e8ea8;display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}}
  </style>
</head>
<body>
<div class="wrap">
  <header class="top-nav">
    <a class="brand" href="{BASE_URL}/"><span class="brand-dot"></span><span>F1 BATTLE RADAR</span></a>
    <nav class="nav-links">
      <a class="nav-link" href="{BASE_URL}/">⚡ Live Telemetry</a>
      <a class="nav-link active" href="{BASE_URL}/games/">🎮 F1 Games</a>
      <a class="nav-link" href="{BASE_URL}/calendar/">📅 2027 Calendar</a>
      <a class="nav-link" href="{BASE_URL}/races/">🏁 Races (1950–2026)</a>
      <a class="nav-link" href="{BASE_URL}/drivers/">🏎️ Drivers Wiki</a>
      <a class="nav-link" href="{BASE_URL}/constructors/">🏭 Constructors</a>
      <a class="nav-link" href="{BASE_URL}/circuits/">🗺️ Circuits Wiki</a>
    </nav>
  </header>

  <h1>🎮 F1 Battle Radar · Games &amp; Quiz Arcade</h1>
  <p class="lead">Test your Formula 1 knowledge across <strong>5 interactive games</strong> powered by real 1950–2026 telemetry, GPS circuits, and official career statistics.</p>

  <section class="game-tabs" id="game-tabs">
    <button class="g-tab on" data-game="path"><span class="gt-title">1. 🏎️ Constructor Path</span><span class="gt-sub">Guess the driver from their teams (3 options)</span></button>
    <button class="g-tab" data-game="track"><span class="gt-title">2. 🗺️ Track Silhouette</span><span class="gt-sub">Guess the circuit from its GPS radar shape</span></button>
    <button class="g-tab" data-game="winner"><span class="gt-title">3. 🏆 Who Won This GP?</span><span class="gt-sub">Pick the race winner from 1980–2026 GPs</span></button>
    <button class="g-tab" data-game="duel"><span class="gt-title">4. 📊 Higher or Lower</span><span class="gt-sub">Head-to-head F1 career stats showdown</span></button>
    <button class="g-tab" data-game="trophy"><span class="gt-title">5. 🥇 Trophy Cabinet</span><span class="gt-sub">Guess the driver from DOB, POB &amp; honours</span></button>
  </section>

  <section class="score-bar">
    <div class="sb-pills">
      <span class="sb-pill">SCORE: <b id="sc-val">0 / 0</b></span>
      <span class="sb-pill fire">STREAK: <b id="st-val">🔥 0</b></span>
      <span class="sb-pill">BEST STREAK: <b id="best-val">0</b></span>
    </div>
    <div>
      <button class="sb-btn" id="btn-share-score">📋 Copy Score</button>
      <button class="sb-btn" id="btn-reset-score">↺ Reset</button>
    </div>
  </section>

  <main class="arena" id="arena">
    <p style="color:#9a9ab4">Loading F1 database...</p>
  </main>

  <footer>
    <span>F1 Battle Radar · F1 Games Arcade · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/drivers/">Drivers Wiki (921)</a> · <a href="{BASE_URL}/circuits/">3D Circuits Wiki (78)</a> · <a href="{BASE_URL}/races/">Races (1950–2026)</a></span>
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

  let DATA = null, game = 'path', correctCnt = 0, totalCnt = 0, streak = 0;
  let best = Number(localStorage.getItem('f1games_best') || 0);
  const arena = document.getElementById('arena');

  function updateScore() {{
    document.getElementById('sc-val').textContent = `${{correctCnt}} / ${{totalCnt}}`;
    document.getElementById('st-val').textContent = `🔥 ${{streak}}`;
    if (streak > best) {{ best = streak; localStorage.setItem('f1games_best', String(best)); }}
    document.getElementById('best-val').textContent = String(best);
  }}

  function showFeedback(ok, msg, wikiHref, wikiLbl) {{
    totalCnt++;
    if (ok) {{ correctCnt++; streak++; }} else {{ streak = 0; }}
    updateScore();
    const fb = document.getElementById('fb');
    fb.className = 'feedback show ' + (ok ? 'ok' : 'no');
    fb.innerHTML = `<div><strong>${{ok ? '✅ Correct!' : '❌ Not quite!'}}</strong> ${{msg}} ` +
      (wikiHref ? `<a href="${{wikiHref}}" target="_blank" style="margin-left:8px;font-weight:700">${{wikiLbl}} ↗</a>` : '') +
      `</div><button class="next-btn" id="btn-next">Next Question →</button>`;
    document.getElementById('btn-next').onclick = nextQuestion;
  }}

  // GAME 1: Constructor Career Path -> 3 Options
  function renderPathGame() {{
    const pool = DATA.drivers.filter(d => d.path.length >= 2 && (d.wins > 0 || d.pods > 0 || d.starts >= 50));
    const target = pick(pool);
    // Pick 2 smart distractors from overlapping era
    const sameEra = pool.filter(d => d.id !== target.id && Math.abs(d.era[1] - target.era[1]) <= 12);
    const dPool = sameEra.length >= 2 ? sameEra : pool.filter(d => d.id !== target.id);
    const distractors = shuffle(dPool).slice(0, 2);
    const options = shuffle([target, ...distractors]);

    const chainHtml = target.path.map((st, idx) => {{
      const [tm, y0, y1] = st;
      const yrs = y0 === y1 ? String(y0) : `${{y0}}–${{y1}}`;
      return `<div class="team-node" style="border-left-color:${{teamCol(tm)}}"><div class="tn">${{esc(tm)}}</div><div class="ty">${{yrs}}</div></div>` +
        (idx < target.path.length - 1 ? '<span class="path-arrow">→</span>' : '');
    }}).join('');

    arena.innerHTML = `
      <div class="q-kicker">GAME 1 · CONSTRUCTOR CAREER PATH</div>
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
      showFeedback(ok, `It was <b>${{esc(target.name)}}</b> (${{target.wins}} wins, ${{target.starts}} starts).`, `${{BASE}}/drivers/${{target.id}}/`, 'View Driver Wiki');
    }});
  }}

  // GAME 2: Track Silhouette Radar -> 3 Options
  function renderTrackGame() {{
    const target = pick(DATA.circuits);
    const distractors = shuffle(DATA.circuits.filter(c => c.slug !== target.slug)).slice(0, 2);
    const options = shuffle([target, ...distractors]);

    const w = 320, h = 190, pad = 18;
    const xs = target.pts.map(p => p[0]), ys = target.pts.map(p => p[1]);
    const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys);
    const sc = Math.min((w - 2*pad)/Math.max(maxX-minX, 1e-6), (h - 2*pad)/Math.max(maxY-minY, 1e-6));
    const ox = (w - (maxX-minX)*sc)/2, oy = (h - (maxY-minY)*sc)/2;
    const poly = target.pts.map(p => `${{(ox+(p[0]-minX)*sc).toFixed(1)}},${{(oy+(p[1]-minY)*sc).toFixed(1)}}`).join(' ');
    const sx = (ox+(target.pts[0][0]-minX)*sc).toFixed(1), sy = (oy+(target.pts[0][1]-minY)*sc).toFixed(1);

    arena.innerHTML = `
      <div class="q-kicker">GAME 2 · GPS TRACK RADAR SILHOUETTE</div>
      <h2 class="q-prompt">Which Formula 1 circuit is shown on the radar?</h2>
      <div class="track-stage">
        <svg viewBox="0 0 ${{w}} ${{h}}">
          <polygon points="${{poly}}" fill="none" stroke="#2c2c44" stroke-width="11" stroke-linejoin="round" stroke-linecap="round"/>
          <polygon points="${{poly}}" fill="none" stroke="#E10600" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>
          <circle cx="${{sx}}" cy="${{sy}}" r="5" fill="#00D2BE" stroke="#0e0e14" stroke-width="2"/>
        </svg>
        <div class="clue-row"><span class="clue-chip">Cyan dot = Start/Finish</span></div>
      </div>
      <div class="opts">${{options.map(o => `<button class="opt-btn" data-id="${{o.slug}}">${{esc(o.name)}}<div style="font-size:11.5px;color:#9a9ab4;font-weight:500;margin-top:3px">${{esc(o.country)}}</div></button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;

    arena.querySelectorAll('.opt-btn').forEach(btn => btn.onclick = () => {{
      const ok = btn.dataset.id === target.slug;
      arena.querySelectorAll('.opt-btn').forEach(b => {{
        b.disabled = true;
        if (b.dataset.id === target.slug) b.classList.add('correct');
        else if (b === btn && !ok) b.classList.add('wrong');
      }});
      showFeedback(ok, `That's <b>${{esc(target.name)}}</b> (${{esc(target.city)}}, ${{esc(target.country)}}).`, `${{BASE}}/circuits/${{target.slug}}/`, 'Explore 3D Circuit Wiki');
    }});
  }}

  // GAME 3: Who Won This Grand Prix? -> 3 Options
  function renderWinnerGame() {{
    const target = pick(DATA.races);
    const alts = shuffle(target.alts).slice(0, 2);
    const options = shuffle([target.winner, ...alts]);

    arena.innerHTML = `
      <div class="q-kicker">GAME 3 · WHO WON THIS GRAND PRIX?</div>
      <h2 class="q-prompt">Who took the chequered flag at the ${{target.yr}} ${{esc(target.gp)}}?</h2>
      <div class="track-stage">
        <div style="font-size:24px;font-weight:900;color:#fff">🏁 ${{target.yr}} ${{esc(target.gp)}}</div>
        <div style="color:#00d2be;font-size:14px;margin-top:5px">${{esc(target.circuit)}} · Round ${{target.rd}}</div>
        <div class="clue-row">
          ${{target.pole ? `<span class="clue-chip">⚡ Pole Position: ${{esc(target.pole)}}</span>` : ''}}
          <span class="clue-chip">🏎️ Winning Constructor: ${{esc(target.team)}}</span>
        </div>
      </div>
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
      showFeedback(ok, `<b>${{esc(target.winner)}}</b> won the ${{target.yr}} ${{esc(target.gp)}} for ${{esc(target.team)}}.`, gpUrl, 'Full Race Classification');
    }});
  }}

  // GAME 4: Higher or Lower — Career Stats Duel
  function renderDuelGame() {{
    const metrics = [
      {{ key: 'wins', label: 'Grand Prix Wins 🥇' }},
      {{ key: 'pods', label: 'Career Podiums 🏅' }},
      {{ key: 'poles', label: 'Pole Positions ⚡' }},
      {{ key: 'fls', label: 'Fastest Laps 🟣' }},
      {{ key: 'starts', label: 'Grand Prix Starts 🏁' }},
    ];
    const m = pick(metrics);
    const pool = DATA.drivers.filter(d => d[m.key] >= (m.key === 'starts' ? 40 : 3));
    const a = pick(pool);
    const bPool = pool.filter(d => d.id !== a.id && d[m.key] !== a[m.key]);
    const b = pick(bPool);

    arena.innerHTML = `
      <div class="q-kicker">GAME 4 · HIGHER OR LOWER STATS DUEL</div>
      <h2 class="q-prompt">Does ${{esc(b.name)}} have HIGHER or LOWER ${{m.label}} than ${{esc(a.name)}}?</h2>
      <div class="duel-grid">
        <div class="duel-card">
          <div class="duel-name">${{a.flag}} ${{esc(a.name)}}</div>
          <div class="duel-meta">${{a.era[0]}}–${{a.era[1]}} · ${{esc(a.nat)}}</div>
          <div class="duel-val">${{a[m.key]}}</div>
          <div style="font-size:11.5px;color:#8e8ea8;margin-top:4px">${{m.label}}</div>
        </div>
        <div class="duel-vs">VS</div>
        <div class="duel-card">
          <div class="duel-name">${{b.flag}} ${{esc(b.name)}}</div>
          <div class="duel-meta">${{b.era[0]}}–${{b.era[1]}} · ${{esc(b.nat)}}</div>
          <div class="duel-val" id="b-val">?</div>
          <div class="hl-btns">
            <button class="hl-btn hi" data-ch="hi">▲ HIGHER</button>
            <button class="hl-btn lo" data-ch="lo">▼ LOWER</button>
          </div>
        </div>
      </div>
      <div class="feedback" id="fb"></div>`;

    arena.querySelectorAll('.hl-btn').forEach(btn => btn.onclick = () => {{
      const isHigher = b[m.key] > a[m.key];
      const ok = (btn.dataset.ch === 'hi' && isHigher) || (btn.dataset.ch === 'lo' && !isHigher);
      document.getElementById('b-val').textContent = String(b[m.key]);
      document.getElementById('b-val').style.color = ok ? '#00e075' : '#ff6b66';
      arena.querySelectorAll('.hl-btn').forEach(x => x.disabled = true);
      showFeedback(ok, `<b>${{esc(b.name)}}</b> has <b>${{b[m.key]}}</b> vs ${{esc(a.name)}}'s <b>${{a[m.key]}}</b>.`, `${{BASE}}/drivers/${{b.id}}/`, 'View Driver Wiki');
    }});
  }}

  // GAME 5: Trophy Cabinet & Birthplace -> 3 Options
  function renderTrophyGame() {{
    const pool = DATA.drivers.filter(d => d.wins >= 2 && d.pob);
    const target = pick(pool);
    const distractors = shuffle(pool.filter(d => d.id !== target.id)).slice(0, 2);
    const options = shuffle([target, ...distractors]);

    arena.innerHTML = `
      <div class="q-kicker">GAME 5 · TROPHY CABINET &amp; BIRTHPLACE</div>
      <h2 class="q-prompt">Which Formula 1 legend owns this career profile?</h2>
      <div class="trophy-box">
        <div class="tb-item"><div class="tk">Born / POB</div><div class="tv" style="font-size:14px">${{target.flag}} ${{esc(target.pob)}}</div><div style="font-size:11px;color:#9a9ab4">Born ${{esc(target.dob || '—')}}</div></div>
        <div class="tb-item"><div class="tk">🏆 World Titles</div><div class="tv" style="color:#ffd600">${{target.wdc}}</div></div>
        <div class="tb-item"><div class="tk">🥇 GP Wins</div><div class="tv" style="color:#e10600">${{target.wins}}</div></div>
        <div class="tb-item"><div class="tk">🏅 Podiums</div><div class="tv" style="color:#00d2be">${{target.pods}}</div></div>
        <div class="tb-item"><div class="tk">⚡ Poles</div><div class="tv">${{target.poles}}</div></div>
        <div class="tb-item"><div class="tk">🟣 Fastest Laps</div><div class="tv" style="color:#d29aff">${{target.fls}}</div></div>
      </div>
      <div class="opts">${{options.map(o => `<button class="opt-btn" data-id="${{o.id}}">${{o.flag}} ${{esc(o.name)}}</button>`).join('')}}</div>
      <div class="feedback" id="fb"></div>`;

    arena.querySelectorAll('.opt-btn').forEach(btn => btn.onclick = () => {{
      const ok = btn.dataset.id === target.id;
      arena.querySelectorAll('.opt-btn').forEach(b => {{
        b.disabled = true;
        if (b.dataset.id === target.id) b.classList.add('correct');
        else if (b === btn && !ok) b.classList.add('wrong');
      }});
      showFeedback(ok, `That's <b>${{esc(target.name)}}</b> (${{target.era[0]}}–${{target.era[1]}}).`, `${{BASE}}/drivers/${{target.id}}/`, 'View Driver Wiki');
    }});
  }}

  function nextQuestion() {{
    if (!DATA) return;
    if (game === 'path') renderPathGame();
    else if (game === 'track') renderTrackGame();
    else if (game === 'winner') renderWinnerGame();
    else if (game === 'duel') renderDuelGame();
    else renderTrophyGame();
  }}

  document.querySelectorAll('.g-tab').forEach(t => t.onclick = () => {{
    document.querySelectorAll('.g-tab').forEach(x => x.classList.remove('on'));
    t.classList.add('on');
    game = t.dataset.game;
    nextQuestion();
  }});

  document.getElementById('btn-reset-score').onclick = () => {{
    correctCnt = 0; totalCnt = 0; streak = 0; updateScore(); nextQuestion();
  }};
  document.getElementById('btn-share-score').onclick = () => {{
    const txt = `🏎️ F1 Battle Radar Games: ${{correctCnt}}/${{totalCnt}} (Best Streak: 🔥${{best}}) — Play at https://f1predict.vafa.one/games/`;
    navigator.clipboard.writeText(txt).then(() => {{
      const b = document.getElementById('btn-share-score');
      b.textContent = '✅ Copied!';
      setTimeout(() => b.textContent = '📋 Copy Score', 1800);
    }});
  }};

  updateScore();
  fetch('./games_data.json').then(r => r.json()).then(d => {{
    DATA = d;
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
        f"Generated docs/games/index.html + docs/games/games_data.json "
        f"({len(data['drivers'])} drivers, {len(data['circuits'])} GPS circuits, {len(data['races'])} races)."
    )


if __name__ == "__main__":
    main()
