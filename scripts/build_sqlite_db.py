#!/usr/bin/env python3
"""Build a compact 1950-2026 Formula 1 SQLite database (docs/data/f1.sqlite.gz)
and the 100% client-side WebAssembly SQLite + Natural Language Ask-F1 Studio
at docs/query/index.html (zero backend server required — runs natively on GitHub Pages).
"""
import gzip
import html as H
import json
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, THEME_HEAD, CF_BEACON, nav_bar

F1DB = "data/f1db"
OUT_SQLITE = "docs/data/f1.sqlite"
OUT_GZ = "docs/data/f1.sqlite.gz"
OUT_HTML = "docs/query/index.html"


def load_json(name):
    with open(os.path.join(F1DB, name), encoding="utf-8") as f:
        return json.load(f)


def build_database():
    os.makedirs("docs/data", exist_ok=True)
    if os.path.exists(OUT_SQLITE):
        os.remove(OUT_SQLITE)

    conn = sqlite3.connect(OUT_SQLITE)
    cur = conn.cursor()
    cur.executescript("""
    PRAGMA journal_mode = OFF;
    PRAGMA synchronous = OFF;
    PRAGMA page_size = 4096;

    CREATE TABLE drivers (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        abbr TEXT,
        nationality TEXT,
        dob TEXT,
        pob TEXT,
        wdc INTEGER DEFAULT 0,
        starts INTEGER DEFAULT 0,
        wins INTEGER DEFAULT 0,
        podiums INTEGER DEFAULT 0,
        poles INTEGER DEFAULT 0,
        fastest_laps INTEGER DEFAULT 0,
        points REAL DEFAULT 0,
        grand_slams INTEGER DEFAULT 0,
        dotd INTEGER DEFAULT 0
    );

    CREATE TABLE constructors (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        full_name TEXT,
        country TEXT,
        wcc INTEGER DEFAULT 0,
        starts INTEGER DEFAULT 0,
        wins INTEGER DEFAULT 0,
        podiums INTEGER DEFAULT 0,
        poles INTEGER DEFAULT 0,
        fastest_laps INTEGER DEFAULT 0,
        one_twos INTEGER DEFAULT 0,
        points REAL DEFAULT 0
    );

    CREATE TABLE circuits (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        full_name TEXT,
        place TEXT,
        country TEXT,
        type TEXT,
        direction TEXT,
        length_km REAL,
        turns INTEGER,
        lat REAL,
        lon REAL,
        races_held INTEGER DEFAULT 0
    );

    CREATE TABLE races (
        id INTEGER PRIMARY KEY,
        year INTEGER NOT NULL,
        round INTEGER NOT NULL,
        date TEXT,
        gp_id TEXT,
        name TEXT NOT NULL,
        circuit_id TEXT,
        laps INTEGER,
        distance_km REAL,
        wdc_decider INTEGER DEFAULT 0,
        wcc_decider INTEGER DEFAULT 0
    );

    CREATE TABLE results (
        race_id INTEGER NOT NULL,
        year INTEGER NOT NULL,
        round INTEGER NOT NULL,
        pos INTEGER,
        pos_text TEXT,
        driver_id TEXT NOT NULL,
        constructor_id TEXT NOT NULL,
        engine TEXT,
        tyre TEXT,
        grid INTEGER,
        pos_gained INTEGER,
        laps INTEGER,
        time TEXT,
        gap TEXT,
        reason_retired TEXT,
        points REAL DEFAULT 0,
        pole INTEGER DEFAULT 0,
        fastest_lap INTEGER DEFAULT 0,
        pit_stops INTEGER,
        dotd INTEGER DEFAULT 0,
        grand_slam INTEGER DEFAULT 0
    );

    CREATE TABLE qualifying (
        race_id INTEGER NOT NULL,
        year INTEGER NOT NULL,
        round INTEGER NOT NULL,
        pos INTEGER,
        driver_id TEXT NOT NULL,
        constructor_id TEXT NOT NULL,
        q1 TEXT,
        q2 TEXT,
        q3 TEXT,
        best_time TEXT,
        gap TEXT
    );

    CREATE TABLE driver_standings (
        year INTEGER NOT NULL,
        pos INTEGER,
        driver_id TEXT NOT NULL,
        points REAL DEFAULT 0,
        champion INTEGER DEFAULT 0
    );

    CREATE TABLE constructor_standings (
        year INTEGER NOT NULL,
        pos INTEGER,
        constructor_id TEXT NOT NULL,
        engine TEXT,
        points REAL DEFAULT 0,
        champion INTEGER DEFAULT 0
    );
    """)

    countries = {c["id"]: c.get("name", c["id"]) for c in load_json("f1db-countries.json")}
    gps = {g["id"]: g.get("name", g["id"]) for g in load_json("f1db-grands-prix.json")}

    # Drivers
    drivers = load_json("f1db-drivers.json")
    cur.executemany(
        "INSERT INTO drivers VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [
            (
                d["id"],
                d["name"],
                d.get("abbreviation"),
                countries.get(d.get("nationalityCountryId"), d.get("nationalityCountryId")),
                d.get("dateOfBirth"),
                d.get("placeOfBirth"),
                d.get("totalChampionshipWins") or 0,
                d.get("totalRaceStarts") or 0,
                d.get("totalRaceWins") or 0,
                d.get("totalPodiums") or 0,
                d.get("totalPolePositions") or 0,
                d.get("totalFastestLaps") or 0,
                d.get("totalChampionshipPoints") or d.get("totalPoints") or 0,
                d.get("totalGrandSlams") or 0,
                d.get("totalDriverOfTheDay") or 0,
            )
            for d in drivers
        ],
    )

    # Constructors
    constructors = load_json("f1db-constructors.json")
    cur.executemany(
        "INSERT INTO constructors VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        [
            (
                c["id"],
                c["name"],
                c.get("fullName"),
                countries.get(c.get("countryId"), c.get("countryId")),
                c.get("totalChampionshipWins") or 0,
                c.get("totalRaceStarts") or 0,
                c.get("totalRaceWins") or 0,
                c.get("totalPodiums") or 0,
                c.get("totalPolePositions") or 0,
                c.get("totalFastestLaps") or 0,
                c.get("total1And2Finishes") or 0,
                c.get("totalChampionshipPoints") or c.get("totalPoints") or 0,
            )
            for c in constructors
        ],
    )

    # Circuits
    circuits = load_json("f1db-circuits.json")
    cur.executemany(
        "INSERT INTO circuits VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        [
            (
                c["id"],
                c["name"],
                c.get("fullName"),
                c.get("placeName"),
                countries.get(c.get("countryId"), c.get("countryId")),
                c.get("type"),
                c.get("direction"),
                c.get("length"),
                c.get("turns"),
                c.get("latitude"),
                c.get("longitude"),
                c.get("totalRacesHeld") or 0,
            )
            for c in circuits
        ],
    )

    # Races
    races = load_json("f1db-races.json")
    cur.executemany(
        "INSERT INTO races VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [
            (
                r["id"],
                r["year"],
                r["round"],
                r.get("date"),
                r.get("grandPrixId"),
                gps.get(r.get("grandPrixId"), r.get("officialName") or r.get("grandPrixId")),
                r.get("circuitId"),
                r.get("laps"),
                r.get("distance"),
                1 if r.get("driversChampionshipDecider") else 0,
                1 if r.get("constructorsChampionshipDecider") else 0,
            )
            for r in races
        ],
    )

    # Race Results
    results = load_json("f1db-races-race-results.json")
    cur.executemany(
        "INSERT INTO results VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [
            (
                r["raceId"],
                r["year"],
                r["round"],
                r.get("positionNumber"),
                r.get("positionText"),
                r["driverId"],
                r["constructorId"],
                r.get("engineManufacturerId"),
                r.get("tyreManufacturerId"),
                r.get("gridPositionNumber"),
                r.get("positionsGained"),
                r.get("laps"),
                r.get("time"),
                r.get("gap"),
                r.get("reasonRetired"),
                r.get("points") or 0,
                1 if r.get("polePosition") else 0,
                1 if r.get("fastestLap") else 0,
                r.get("pitStops"),
                1 if r.get("driverOfTheDay") else 0,
                1 if r.get("grandSlam") else 0,
            )
            for r in results
        ],
    )

    # Qualifying
    quali = load_json("f1db-races-qualifying-results.json")
    cur.executemany(
        "INSERT INTO qualifying VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [
            (
                q["raceId"],
                q["year"],
                q["round"],
                q.get("positionNumber"),
                q["driverId"],
                q["constructorId"],
                q.get("q1"),
                q.get("q2"),
                q.get("q3"),
                q.get("time"),
                q.get("gap"),
            )
            for q in quali
        ],
    )

    # Driver Standings
    ds = load_json("f1db-seasons-driver-standings.json")
    cur.executemany(
        "INSERT INTO driver_standings VALUES (?,?,?,?,?)",
        [
            (
                s["year"],
                s.get("positionNumber"),
                s["driverId"],
                s.get("points") or 0,
                1 if s.get("championshipWon") else 0,
            )
            for s in ds
        ],
    )

    # Constructor Standings
    cs = load_json("f1db-seasons-constructor-standings.json")
    cur.executemany(
        "INSERT INTO constructor_standings VALUES (?,?,?,?,?,?)",
        [
            (
                s["year"],
                s.get("positionNumber"),
                s["constructorId"],
                s.get("engineManufacturerId"),
                s.get("points") or 0,
                1 if s.get("championshipWon") else 0,
            )
            for s in cs
        ],
    )

    # Indexes for instant browser query performance
    cur.executescript("""
    CREATE INDEX idx_races_yr ON races(year, round);
    CREATE INDEX idx_races_circuit ON races(circuit_id);
    CREATE INDEX idx_res_race ON results(race_id);
    CREATE INDEX idx_res_driver ON results(driver_id, year);
    CREATE INDEX idx_res_cons ON results(constructor_id, year);
    CREATE INDEX idx_res_pos ON results(pos, year);
    CREATE INDEX idx_quali_race ON qualifying(race_id);
    CREATE INDEX idx_quali_drv ON qualifying(driver_id, year);
    CREATE INDEX idx_ds_yr ON driver_standings(year, pos);
    CREATE INDEX idx_cs_yr ON constructor_standings(year, pos);
    VACUUM;
    """)
    conn.commit()
    conn.close()

    raw_bytes = open(OUT_SQLITE, "rb").read()
    with gzip.open(OUT_GZ, "wb", compresslevel=9) as gz:
        gz.write(raw_bytes)
    # Remove uncompressed .sqlite from docs/ so repo stays lean (browser loads .sqlite.gz)
    os.remove(OUT_SQLITE)

    raw_mb = len(raw_bytes) / (1024 * 1024)
    gz_mb = os.path.getsize(OUT_GZ) / (1024 * 1024)
    print(f"Built {OUT_GZ}: {raw_mb:.2f} MB raw -> {gz_mb:.2f} MB gzipped ({len(drivers)} drivers, {len(constructors)} teams, {len(races)} races, {len(results)} results, {len(quali)} quali)")
    return {
        "drivers": len(drivers),
        "constructors": len(constructors),
        "circuits": len(circuits),
        "races": len(races),
        "results": len(results),
        "qualifying": len(quali),
        "gz_mb": round(gz_mb, 2),
    }


def build_page(stats):
    os.makedirs("docs/query", exist_ok=True)
    title = "Ask F1 & SQLite Data Lab (1950–2026) · Zero-Server F1 Query Engine"
    desc = (
        f"Ask complex Formula 1 questions or run instant SQL queries against {stats['races']:,} Grands Prix, "
        f"{stats['results']:,} race results, {stats['qualifying']:,} qualifying sessions, {stats['drivers']:,} drivers "
        f"and {stats['constructors']:,} constructors (1950–2026) directly in your browser via WebAssembly SQLite."
    )
    canonical = f"{BASE_URL}/query/"
    jsonld = json.dumps({
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": "F1 Battle Radar SQLite Data Lab & Ask-F1 Engine",
        "url": canonical,
        "applicationCategory": "SportsApplication",
        "operatingSystem": "Any (WebAssembly SQLite in Browser)",
        "description": desc,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    })

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{H.escape(title)}</title>
  <meta name="description" content="{H.escape(desc)}">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{H.escape(title)}">
  <meta property="og:description" content="{H.escape(desc)}">
  <meta property="og:url" content="{canonical}">
  <script type="application/ld+json">{jsonld}</script>
  {THEME_HEAD}
  <style>
    .ql-hero{{background:radial-gradient(circle at 88% 15%,rgba(0,210,190,.16),transparent 46%),radial-gradient(circle at 12% 85%,rgba(225,6,0,.18),transparent 46%),#141522;border:1px solid #2b2d44;border-radius:14px;padding:24px 24px 20px;margin-bottom:18px}}
    .ql-hero h1{{margin:0 0 8px;font-size:30px;letter-spacing:-.4px}}
    .ql-hero p{{margin:0 0 14px;color:#b2b4ce;font-size:14.5px;max-width:860px}}
    .ql-badges{{display:flex;flex-wrap:wrap;gap:8px;align-items:center}}
    .ql-badge{{font-family:ui-monospace,monospace;font-size:11.5px;font-weight:800;padding:4px 10px;border-radius:99px;background:#0e0f18;border:1px solid #2c2e48;color:#d0d2ea}}
    .ql-badge.live{{border-color:rgba(0,210,190,.55);color:#00e5cf;background:rgba(0,210,190,.1)}}
    .ql-ask-wrap{{display:flex;gap:8px;margin-top:16px;flex-wrap:wrap}}
    .ql-ask-input{{flex:1;min-width:260px;background:#0c0d15;border:1.5px solid #323452;border-radius:10px;padding:12px 15px;color:#fff;font-size:15px;outline:none;transition:border-color .18s}}
    .ql-ask-input:focus{{border-color:#00d2be}}
    .ql-btn{{background:linear-gradient(135deg,#e10600,#b80000);border:1px solid #ff3b30;color:#fff;font-weight:800;font-size:13.5px;padding:11px 18px;border-radius:10px;cursor:pointer;white-space:nowrap}}
    .ql-btn:hover{{filter:brightness(1.12)}}
    .ql-btn.sec{{background:#181928;border:1px solid #323452;color:#d6d8f0}}
    .ql-btn.sec:hover{{border-color:#00d2be;color:#fff}}
    .ql-btn.cyan{{background:rgba(0,210,190,.16);border:1px solid rgba(0,210,190,.55);color:#00f0d8}}
    .ql-grid{{display:grid;grid-template-columns:280px 1fr;gap:16px;align-items:start}}
    @media(max-width:960px){{.ql-grid{{grid-template-columns:1fr}}}}
    .ql-panel{{background:#141522;border:1px solid #292b40;border-radius:12px;padding:15px}}
    .ql-panel h2{{margin:0 0 10px;font-size:14px;text-transform:uppercase;letter-spacing:.7px;color:#9fa1be;display:flex;align-items:center;justify-content:space-between}}
    .ql-presets{{display:flex;flex-direction:column;gap:6px;max-height:420px;overflow:auto;padding-right:2px}}
    .ql-preset{{text-align:left;background:#0f101a;border:1px solid #26283e;color:#d8daf0;padding:8px 10px;border-radius:8px;font-size:12.5px;cursor:pointer;line-height:1.35;transition:all .15s}}
    .ql-preset:hover{{border-color:#e10600;background:rgba(225,6,0,.1);color:#fff}}
    .ql-preset small{{display:block;color:#8688a8;font-size:11px;margin-top:2px}}
    .ql-schema{{margin-top:14px;border-top:1px solid #26283e;padding-top:12px}}
    .ql-tbl{{margin-bottom:8px}}
    .ql-tbl-name{{font-family:ui-monospace,monospace;font-size:12px;font-weight:900;color:#00d2be;cursor:pointer;display:flex;justify-content:space-between}}
    .ql-tbl-cols{{font-family:ui-monospace,monospace;font-size:10.5px;color:#8a8ca8;line-height:1.5;margin-top:2px}}
    .ql-sql{{width:100%;min-height:118px;background:#0b0c14;border:1px solid #2d2f48;border-radius:9px;padding:11px 13px;color:#8be9fd;font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:13px;line-height:1.5;resize:vertical;outline:none;box-sizing:border-box}}
    .ql-sql:focus{{border-color:#00d2be}}
    .ql-bar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;margin:10px 0 12px}}
    .ql-meta{{font-family:ui-monospace,monospace;font-size:12px;color:#9a9cb8}}
    .ql-err{{background:rgba(225,6,0,.14);border:1px solid rgba(225,6,0,.5);color:#ff9490;padding:10px 13px;border-radius:8px;font-family:ui-monospace,monospace;font-size:12.5px;margin-bottom:12px;display:none}}
    .ql-ans{{background:rgba(0,210,190,.09);border:1px solid rgba(0,210,190,.35);color:#e2fffb;padding:10px 14px;border-radius:9px;font-size:13.5px;margin-bottom:12px;display:none}}
    .ql-table-wrap{{overflow:auto;max-height:540px;border:1px solid #282a40;border-radius:10px;background:#0f1019}}
    .ql-table{{width:100%;border-collapse:collapse;font-size:13px}}
    .ql-table th{{position:sticky;top:0;background:#1a1c2e;color:#cfd2ee;text-align:left;padding:9px 11px;font-family:ui-monospace,monospace;font-size:11.5px;border-bottom:1px solid #2f314a;white-space:nowrap}}
    .ql-table td{{padding:8px 11px;border-bottom:1px solid #1e2032;color:#e6e8f8;white-space:nowrap}}
    .ql-table tr:nth-child(even) td{{background:rgba(255,255,255,.018)}}
    .ql-table a{{color:#4de8d8;text-decoration:none;font-weight:700}}
    .ql-table a:hover{{text-decoration:underline}}
    .ql-byok{{margin-top:12px;padding:11px 13px;background:#0f101a;border:1px solid #26283e;border-radius:9px;font-size:12.5px;color:#a5a7c2}}
    .ql-byok summary{{cursor:pointer;font-weight:800;color:#d8daf2}}
    .ql-byok-row{{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px;align-items:center}}
    .ql-byok select,.ql-byok input{{background:#0a0b12;border:1px solid #30324e;color:#fff;padding:7px 10px;border-radius:7px;font-size:12.5px}}
    .ql-byok input{{flex:1;min-width:220px}}
    .ql-chips{{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}}
    .ql-chip{{background:#0e0f18;border:1px solid #2a2c44;color:#b8bad6;padding:4px 10px;border-radius:99px;font-size:12px;cursor:pointer}}
    .ql-chip:hover{{border-color:#00d2be;color:#fff}}
  </style>
</head>
<body>
{nav_bar("query")}
<main class="wrap">
  <section class="ql-hero">
    <h1>🧠 Ask F1 &amp; SQLite Data Lab (1950–2026)</h1>
    <p>100% browser-based WebAssembly SQLite engine running directly on GitHub Pages — <strong>zero server, instant answers, zero hallucinations</strong>. Ask complex F1 questions in English or Persian/Finglish, or write any custom SQL query across 77 seasons of Formula 1 history.</p>
    <div class="ql-badges">
      <span class="ql-badge live" id="db-status">⏳ Loading SQLite DB ({stats['gz_mb']} MB)…</span>
      <span class="ql-badge">🏁 {stats['races']:,} Races</span>
      <span class="ql-badge">📊 {stats['results']:,} Race Results</span>
      <span class="ql-badge">⏱️ {stats['qualifying']:,} Qualifying</span>
      <span class="ql-badge">🏎️ {stats['drivers']:,} Drivers</span>
      <span class="ql-badge">🏭 {stats['constructors']:,} Constructors</span>
      <span class="ql-badge">🗺️ {stats['circuits']:,} Circuits</span>
    </div>

    <div class="ql-ask-wrap">
      <input id="ask-input" class="ql-ask-input" type="text" placeholder="Ask anything: e.g. 'Who won the most races at Monza?' · 'Hamilton vs Verstappen' · 'قهرمان 2026 کی شد؟' · 'best comebacks from P15+'" autocomplete="off">
      <button type="button" id="ask-btn" class="ql-btn">⚡ Ask F1</button>
      <button type="button" id="ai-btn" class="ql-btn cyan" title="Uses your own browser-stored Gemini/OpenAI API key for open-ended Text-to-SQL">✨ AI Text→SQL</button>
    </div>

    <div class="ql-chips" id="quick-chips">
      <button type="button" class="ql-chip" data-q="2026 standings">🏆 2026 Standings</button>
      <button type="button" class="ql-chip" data-q="most wins at monza">🇮🇹 Most wins at Monza</button>
      <button type="button" class="ql-chip" data-q="wins without championship">💔 Most wins without a title</button>
      <button type="button" class="ql-chip" data-q="best comebacks">🚀 Wins from lowest grid</button>
      <button type="button" class="ql-chip" data-q="hamilton vs verstappen">⚔️ Hamilton vs Verstappen</button>
      <button type="button" class="ql-chip" data-q="youngest winners">👶 Youngest F1 winners</button>
      <button type="button" class="ql-chip" data-q="most dnf at monaco">💥 Most DNFs at Monaco</button>
      <button type="button" class="ql-chip" data-q="ferrari wins by decade">🔴 Ferrari wins by decade</button>
    </div>

    <details class="ql-byok">
      <summary>🔑 Optional AI Mode (Bring Your Own Key — 100% Client-Side, Never Leaves Your Browser)</summary>
      <p style="margin:6px 0 0">Built-in <b>⚡ Ask F1</b> works completely offline with zero API key. For any arbitrary ultra-complex question, optionally paste a free <b>Google Gemini</b> or <b>OpenAI</b> API key (saved only in your browser's <code>localStorage</code>) — it converts your question into pure SQL and runs it locally on the verified SQLite DB.</p>
      <div class="ql-byok-row">
        <select id="ai-provider">
          <option value="gemini">Google Gemini (gemini-2.5-flash)</option>
          <option value="openai">OpenAI (gpt-4o-mini)</option>
        </select>
        <input id="ai-key" type="password" placeholder="Paste your Gemini or OpenAI API key (stored locally in browser)">
        <button type="button" id="ai-save" class="ql-btn sec">Save Key</button>
        <button type="button" id="ai-clear" class="ql-btn sec">Clear</button>
      </div>
    </details>
  </section>

  <div class="ql-grid">
    <aside class="ql-panel">
      <h2>📚 Pro Analyst Queries <span style="font-size:11px;color:#00d2be">1-Click</span></h2>
      <div class="ql-presets" id="preset-list"></div>

      <div class="ql-schema">
        <h2>🗄️ SQLite Schema <span style="font-size:10px;color:#888">Click table</span></h2>
        <div id="schema-list"></div>
      </div>
    </aside>

    <section class="ql-panel">
      <h2>💻 Live SQLite Query Editor <span style="font-size:11px;color:#8a8ca8">Ctrl + Enter to Run</span></h2>
      <textarea id="sql-editor" class="ql-sql" spellcheck="false">SELECT ds.pos AS Pos, d.name AS Driver, d.id AS driver_id, ds.points AS Points,
       CASE WHEN ds.champion = 1 THEN '🏆 Champion' ELSE '' END AS Title
FROM driver_standings ds
JOIN drivers d ON d.id = ds.driver_id
WHERE ds.year = 2026
ORDER BY ds.pos
LIMIT 25;</textarea>

      <div class="ql-bar">
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          <button type="button" id="run-btn" class="ql-btn">▶ Run SQL</button>
          <button type="button" id="csv-btn" class="ql-btn sec">⬇ Export CSV</button>
          <button type="button" id="copy-btn" class="ql-btn sec">📋 Copy SQL</button>
        </div>
        <div class="ql-meta" id="query-meta">Ready</div>
      </div>

      <div id="ans-box" class="ql-ans"></div>
      <div id="err-box" class="ql-err"></div>

      <div class="ql-table-wrap">
        <table class="ql-table" id="res-table">
          <thead><tr><th>Loading F1 SQLite Database…</th></tr></thead>
          <tbody></tbody>
        </table>
      </div>
    </section>
  </div>
</main>
<footer style="margin:32px auto 0;max-width:1280px;padding:16px 20px 28px;border-top:1px solid #242436;font-size:12px;color:#8e8ea8;display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px">
  <span>F1 Battle Radar · 100% Client-Side SQLite (WebAssembly) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me" style="color:#4de8d8">📸 @f1zerotoengineer</a></span>
  <span><a href="{BASE_URL}/" style="color:#4de8d8">Home</a> · <a href="{BASE_URL}/standings/" style="color:#4de8d8">Standings</a> · <a href="{BASE_URL}/records/" style="color:#4de8d8">Records</a> · <a href="{BASE_URL}/races/" style="color:#4de8d8">Races</a></span>
</footer>
{CF_BEACON}

<script src="https://cdnjs.cloudflare.com/ajax/libs/sql.js/1.10.3/sql-wasm.js"></script>
<script>
(function(){{
  let db = null;
  let lastCols = [];
  let lastRows = [];

  const SCHEMA_SUMMARY = `Tables in SQLite F1 DB (1950-2026):
- drivers(id, name, abbr, nationality, dob, pob, wdc, starts, wins, podiums, poles, fastest_laps, points, grand_slams, dotd)
- constructors(id, name, full_name, country, wcc, starts, wins, podiums, poles, fastest_laps, one_twos, points)
- circuits(id, name, full_name, place, country, type, direction, length_km, turns, lat, lon, races_held)
- races(id, year, round, date, gp_id, name, circuit_id, laps, distance_km, wdc_decider, wcc_decider)
- results(race_id, year, round, pos, pos_text, driver_id, constructor_id, engine, tyre, grid, pos_gained, laps, time, gap, reason_retired, points, pole, fastest_lap, pit_stops, dotd, grand_slam)
- qualifying(race_id, year, round, pos, driver_id, constructor_id, q1, q2, q3, best_time, gap)
- driver_standings(year, pos, driver_id, points, champion)
- constructor_standings(year, pos, constructor_id, engine, points, champion)`;

  const PRESETS = [
    {{
      title: "🏆 2026 Championship Standings",
      sub: "Full 2026 WDC table (Mercedes & Antonelli)",
      sql: `SELECT ds.pos AS Pos, d.name AS Driver, d.id AS driver_id, ds.points AS Points,
       CASE WHEN ds.champion=1 THEN '🏆 Champion' ELSE '' END AS Title
FROM driver_standings ds JOIN drivers d ON d.id = ds.driver_id
WHERE ds.year = 2026 ORDER BY ds.pos;`
    }},
    {{
      title: "🚀 Greatest Comebacks (Wins from Lowest Grid)",
      sub: "Won a Grand Prix starting P14 or lower",
      sql: `SELECT r.year AS Year, ra.name AS GrandPrix, r.round, d.name AS Driver, d.id AS driver_id,
       c.name AS Team, c.id AS constructor_id, r.grid AS Started, r.pos_gained AS Gained
FROM results r
JOIN races ra ON ra.id = r.race_id
JOIN drivers d ON d.id = r.driver_id
JOIN constructors c ON c.id = r.constructor_id
WHERE r.pos = 1 AND r.grid >= 14
ORDER BY r.grid DESC, r.year DESC LIMIT 30;`
    }},
    {{
      title: "💔 Most GP Wins Without a World Title",
      sub: "Uncrowned legends of Formula 1",
      sql: `SELECT name AS Driver, id AS driver_id, nationality AS Nation, wins AS Wins,
       podiums AS Podiums, poles AS Poles, starts AS Starts
FROM drivers WHERE wdc = 0 AND wins > 0
ORDER BY wins DESC, podiums DESC LIMIT 25;`
    }},
    {{
      title: "😢 Most Podiums Without a Single Win",
      sub: "So close, yet never P1",
      sql: `SELECT name AS Driver, id AS driver_id, nationality AS Nation, podiums AS Podiums,
       starts AS Starts, points AS Points
FROM drivers WHERE wins = 0 AND podiums > 0
ORDER BY podiums DESC LIMIT 25;`
    }},
    {{
      title: "🏟️ Circuit Kings (Most Wins at One Track)",
      sub: "Drivers who own a specific circuit",
      sql: `SELECT d.name AS Driver, d.id AS driver_id, ci.name AS Circuit, ci.id AS circuit_id,
       COUNT(*) AS Wins, MIN(r.year) || '–' || MAX(r.year) AS Span
FROM results r
JOIN races ra ON ra.id = r.race_id
JOIN circuits ci ON ci.id = ra.circuit_id
JOIN drivers d ON d.id = r.driver_id
WHERE r.pos = 1
GROUP BY r.driver_id, ra.circuit_id
ORDER BY Wins DESC LIMIT 25;`
    }},
    {{
      title: "👶 Youngest F1 Race Winners Ever",
      sub: "Exact age in years at first victory",
      sql: `SELECT d.name AS Driver, d.id AS driver_id, ra.year AS Year, ra.name AS GrandPrix,
       ROUND((julianday(ra.date) - julianday(d.dob)) / 365.2425, 2) AS AgeYears,
       c.name AS Team
FROM results r
JOIN races ra ON ra.id = r.race_id
JOIN drivers d ON d.id = r.driver_id
JOIN constructors c ON c.id = r.constructor_id
WHERE r.pos = 1 AND d.dob IS NOT NULL AND ra.date IS NOT NULL
GROUP BY r.driver_id
HAVING ra.date = MIN(ra.date)
ORDER BY AgeYears ASC LIMIT 25;`
    }},
    {{
      title: "⚡ Highest Win Percentage (Min 30 Starts)",
      sub: "Pure dominance rate across career",
      sql: `SELECT name AS Driver, id AS driver_id, wins AS Wins, starts AS Starts,
       ROUND(100.0 * wins / starts, 2) AS WinPct, wdc AS Titles
FROM drivers WHERE starts >= 30 AND wins > 0
ORDER BY WinPct DESC LIMIT 25;`
    }},
    {{
      title: "🔥 Most Dominant Constructor Seasons",
      sub: "Highest win share in a single season",
      sql: `SELECT r.year AS Year, c.name AS Constructor, c.id AS constructor_id,
       SUM(CASE WHEN r.pos = 1 THEN 1 ELSE 0 END) AS Wins,
       COUNT(DISTINCT r.race_id) AS Races,
       ROUND(100.0 * SUM(CASE WHEN r.pos = 1 THEN 1 ELSE 0 END) / COUNT(DISTINCT r.race_id), 1) AS WinPct
FROM results r JOIN constructors c ON c.id = r.constructor_id
GROUP BY r.year, r.constructor_id
HAVING Wins >= 8
ORDER BY WinPct DESC, Wins DESC LIMIT 25;`
    }},
    {{
      title: "🎯 Closest Title Fights in F1 History",
      sub: "P1 vs P2 points gap <= 5 points",
      sql: `SELECT a.year AS Year, d1.name AS Champion, a.points AS P1_Pts,
       d2.name AS RunnerUp, b.points AS P2_Pts,
       ROUND(a.points - b.points, 1) AS Gap
FROM driver_standings a
JOIN driver_standings b ON a.year = b.year AND a.pos = 1 AND b.pos = 2
JOIN drivers d1 ON d1.id = a.driver_id
JOIN drivers d2 ON d2.id = b.driver_id
WHERE (a.points - b.points) <= 5
ORDER BY Gap ASC, a.year DESC;`
    }},
    {{
      title: "💥 Most DNFs in Career",
      sub: "Retirements across all seasons",
      sql: `SELECT d.name AS Driver, d.id AS driver_id, COUNT(*) AS DNFs,
       d.starts AS Starts, ROUND(100.0 * COUNT(*) / NULLIF(d.starts,0), 1) AS DNF_Pct
FROM results r JOIN drivers d ON d.id = r.driver_id
WHERE r.pos IS NULL AND r.pos_text IN ('DNF','RET','DSQ')
GROUP BY r.driver_id
ORDER BY DNFs DESC LIMIT 25;`
    }},
    {{
      title: "👑 All Grand Slams (Pole + Win + FL + Led All)",
      sub: "Formula 1's rarest feat",
      sql: `SELECT name AS Driver, id AS driver_id, grand_slams AS GrandSlams,
       wins AS Wins, poles AS Poles, wdc AS Titles
FROM drivers WHERE grand_slams > 0
ORDER BY grand_slams DESC, wins DESC;`
    }},
    {{
      title: "🏭 Constructors Championship Roll of Honour",
      sub: "All WCC winners from 1958–2026",
      sql: `SELECT cs.year AS Year, c.name AS Constructor, c.id AS constructor_id,
       cs.engine AS Engine, cs.points AS Points
FROM constructor_standings cs
JOIN constructors c ON c.id = cs.constructor_id
WHERE cs.champion = 1
ORDER BY cs.year DESC;`
    }},
    {{
      title: "🔧 Most Winning Engine Manufacturers",
      sub: "Total GP wins by power unit",
      sql: `SELECT engine AS Engine, COUNT(*) AS Wins,
       COUNT(DISTINCT driver_id) AS Winners,
       MIN(year) || '–' || MAX(year) AS Era
FROM results WHERE pos = 1 AND engine IS NOT NULL
GROUP BY engine ORDER BY Wins DESC LIMIT 25;`
    }},
    {{
      title: "🇲🇨 Most DNFs at Monaco Grand Prix",
      sub: "The barriers of Monte Carlo",
      sql: `SELECT d.name AS Driver, d.id AS driver_id, COUNT(*) AS Monaco_DNFs
FROM results r
JOIN races ra ON ra.id = r.race_id
JOIN drivers d ON d.id = r.driver_id
WHERE ra.circuit_id = 'monaco' AND r.pos IS NULL
GROUP BY r.driver_id ORDER BY Monaco_DNFs DESC LIMIT 20;`
    }},
  ];

  const SCHEMAS = [
    ["drivers", "id, name, abbr, nationality, dob, pob, wdc, starts, wins, podiums, poles, fastest_laps, points, grand_slams, dotd"],
    ["constructors", "id, name, full_name, country, wcc, starts, wins, podiums, poles, fastest_laps, one_twos, points"],
    ["circuits", "id, name, full_name, place, country, type, direction, length_km, turns, lat, lon, races_held"],
    ["races", "id, year, round, date, gp_id, name, circuit_id, laps, distance_km, wdc_decider, wcc_decider"],
    ["results", "race_id, year, round, pos, pos_text, driver_id, constructor_id, engine, tyre, grid, pos_gained, laps, time, gap, reason_retired, points, pole, fastest_lap, pit_stops, dotd, grand_slam"],
    ["qualifying", "race_id, year, round, pos, driver_id, constructor_id, q1, q2, q3, best_time, gap"],
    ["driver_standings", "year, pos, driver_id, points, champion"],
    ["constructor_standings", "year, pos, constructor_id, engine, points, champion"],
  ];

  // Render presets & schema
  const presetEl = document.getElementById("preset-list");
  PRESETS.forEach((p, idx) => {{
    const b = document.createElement("button");
    b.type = "button";
    b.className = "ql-preset";
    b.innerHTML = `${{p.title}}<small>${{p.sub}}</small>`;
    b.onclick = () => {{
      document.getElementById("sql-editor").value = p.sql;
      showAnswer(p.title + " — " + p.sub);
      runSql(p.sql);
    }};
    presetEl.appendChild(b);
  }});

  const schemaEl = document.getElementById("schema-list");
  SCHEMAS.forEach(([tbl, cols]) => {{
    const d = document.createElement("div");
    d.className = "ql-tbl";
    d.innerHTML = `<div class="ql-tbl-name"><span>${{tbl}}</span><span>SELECT →</span></div><div class="ql-tbl-cols">${{cols}}</div>`;
    d.querySelector(".ql-tbl-name").onclick = () => {{
      const sql = `SELECT * FROM ${{tbl}} LIMIT 30;`;
      document.getElementById("sql-editor").value = sql;
      showAnswer(`Previewing table: ${{tbl}}`);
      runSql(sql);
    }};
    schemaEl.appendChild(d);
  }});

  function showAnswer(msg) {{
    const el = document.getElementById("ans-box");
    if (!msg) {{ el.style.display = "none"; return; }}
    el.textContent = msg;
    el.style.display = "block";
  }}
  function showError(msg) {{
    const el = document.getElementById("err-box");
    if (!msg) {{ el.style.display = "none"; return; }}
    el.textContent = "SQL Error: " + msg;
    el.style.display = "block";
  }}

  function escHtml(s) {{
    return String(s == null ? "" : s).replace(/[&<>"]/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c]));
  }}

  function runSql(sql) {{
    showError("");
    if (!db) {{ showError("Database is still loading — please wait 1 second."); return; }}
    const clean = (sql || "").trim();
    if (!clean) return;
    if (/\\b(DROP|DELETE|UPDATE|INSERT|ALTER|ATTACH|PRAGMA)\\b/i.test(clean)) {{
      showError("Read-only lab: only SELECT / WITH queries are allowed.");
      return;
    }}
    const t0 = performance.now();
    try {{
      const res = db.exec(clean);
      const ms = (performance.now() - t0).toFixed(1);
      const tbl = document.getElementById("res-table");
      if (!res.length) {{
        lastCols = []; lastRows = [];
        tbl.innerHTML = "<thead><tr><th>Result</th></tr></thead><tbody><tr><td>0 rows returned.</td></tr></tbody>";
        document.getElementById("query-meta").textContent = `0 rows · ${{ms}} ms`;
        return;
      }}
      const cols = res[0].columns;
      const rows = res[0].values;
      lastCols = cols;
      lastRows = rows;

      // Detect helper ID columns to turn names into clickable wiki links
      const drvIdIdx = cols.indexOf("driver_id");
      const conIdIdx = cols.indexOf("constructor_id");
      const cirIdIdx = cols.indexOf("circuit_id");
      const yrIdx = cols.findIndex(c => c.toLowerCase() === "year");
      const rdIdx = cols.findIndex(c => c.toLowerCase() === "round");

      const visibleIdx = cols.map((c, i) => i).filter(i => !["driver_id","constructor_id","circuit_id"].includes(cols[i]));
      const thead = "<thead><tr>" + visibleIdx.map(i => `<th>${{escHtml(cols[i])}}</th>`).join("") + "</tr></thead>";
      const maxRender = Math.min(rows.length, 500);
      let tbody = "<tbody>";
      for (let r = 0; r < maxRender; r++) {{
        const row = rows[r];
        tbody += "<tr>";
        for (const i of visibleIdx) {{
          const cname = cols[i].toLowerCase();
          const val = row[i];
          let cell = escHtml(val);
          if ((cname === "driver" || cname === "name") && drvIdIdx !== -1 && row[drvIdIdx]) {{
            cell = `<a href="/drivers/${{encodeURIComponent(row[drvIdIdx])}}/">${{cell}}</a>`;
          }} else if ((cname === "team" || cname === "constructor") && conIdIdx !== -1 && row[conIdIdx]) {{
            cell = `<a href="/constructors/${{encodeURIComponent(row[conIdIdx])}}/">${{cell}}</a>`;
          }} else if (cname === "circuit" && cirIdIdx !== -1 && row[cirIdIdx]) {{
            cell = `<a href="/circuits/${{encodeURIComponent(row[cirIdIdx])}}/">${{cell}}</a>`;
          }} else if ((cname === "grandprix" || cname === "race") && yrIdx !== -1 && rdIdx !== -1 && row[yrIdx] && row[rdIdx]) {{
            const slug = `${{row[yrIdx]}}-r${{String(row[rdIdx]).padStart(2,"0")}}`;
            cell = `<a href="/races/gp/${{slug}}/">${{cell}}</a>`;
          }}
          tbody += `<td>${{cell}}</td>`;
        }}
        tbody += "</tr>";
      }}
      tbody += "</tbody>";
      tbl.innerHTML = thead + tbody;
      document.getElementById("query-meta").textContent = `${{rows.length.toLocaleString()}} rows${{rows.length > maxRender ? " (showing 500)" : ""}} · ${{ms}} ms`;
    }} catch (e) {{
      showError(e.message || String(e));
    }}
  }}

  // Smart Offline Natural Language -> SQL Parser (English + Persian/Finglish!)
  function nlToSql(raw) {{
    const q = (raw || "").trim();
    const low = q.toLowerCase();

    // Normalize Persian numerals & common terms
    const norm = low
      .replace(/[۰-۹]/g, d => "0123456789"["۰۱۲۳۴۵۶۷۸۹".indexOf(d)])
      .replace(/فراری/g, "ferrari").replace(/مرسدس/g, "mercedes").replace(/ردبول|رد بول/g, "red bull")
      .replace(/مکلارن/g, "mclaren").replace(/ویلیامز/g, "williams").replace(/همیلتون/g, "hamilton")
      .replace(/ورشتپن|فرستپن/g, "verstappen").replace(/شوماخر/g, "schumacher").replace(/سنا/g, "senna")
      .replace(/آلونسو/g, "alonso").replace(/لکلرک/g, "leclerc").replace(/نوریس/g, "norris")
      .replace(/آنتونلی/g, "antonelli").replace(/پیاستری/g, "piastri").replace(/فتل/g, "vettel")
      .replace(/مونزا/g, "monza").replace(/موناکو/g, "monaco").replace(/سیلورستون/g, "silverstone")
      .replace(/اسپا/g, "spa").replace(/سوزوکا/g, "suzuka").replace(/یاس مارینا|ابوظبی/g, "yas marina")
      .replace(/قهرمان/g, "champion").replace(/جدول/g, "standings").replace(/برد/g, "wins")
      .replace(/سکو|پودیوم/g, "podiums").replace(/پل پوزیشن/g, "poles").replace(/تصادف|خروج/g, "dnf");

    const yearM = norm.match(/\\b(19[5-9]\\d|20[0-2]\\d)\\b/);
    const year = yearM ? Number(yearM[1]) : null;

    // 1. Head-to-head: "X vs Y"
    const vsM = norm.match(/([a-z\\-]+)\\s+(?:vs\\.?|versus|مقابل|برابر)\\s+([a-z\\-]+)/);
    if (vsM) {{
      const a = vsM[1].replace(/'/g, ""), b = vsM[2].replace(/'/g, "");
      return {{
        label: `⚔️ Head-to-Head: ${{a.toUpperCase()}} vs ${{b.toUpperCase()}} (Career & Shared Races)`,
        sql: `SELECT d.name AS Driver, d.id AS driver_id, d.wdc AS Titles, d.wins AS Wins,
       d.podiums AS Podiums, d.poles AS Poles, d.fastest_laps AS FastestLaps, d.starts AS Starts,
       (SELECT COUNT(*) FROM results r1 JOIN results r2 ON r1.race_id = r2.race_id
        WHERE r1.driver_id = d.id AND r2.driver_id IN (SELECT id FROM drivers WHERE LOWER(name) LIKE '%${{a}}%' OR LOWER(name) LIKE '%${{b}}%')
          AND r2.driver_id != d.id AND r1.pos IS NOT NULL AND r2.pos IS NOT NULL AND r1.pos < r2.pos) AS SharedRacesAhead
FROM drivers d
WHERE LOWER(d.name) LIKE '%${{a}}%' OR LOWER(d.name) LIKE '%${{b}}%'
ORDER BY d.wins DESC LIMIT 6;`
      }};
    }}

    // 2. Comebacks / lowest grid
    if (/comeback|lowest grid|p15|p14|from back|از عقب/.test(norm)) {{
      return {{ label: PRESETS[1].title, sql: PRESETS[1].sql }};
    }}

    // 3. Wins without title
    if (/without.*(title|championship|wdc)|بدون قهرمانی/.test(norm)) {{
      return {{ label: PRESETS[2].title, sql: PRESETS[2].sql }};
    }}

    // 4. Podiums without win
    if (/podium.*without.*win|بدون برد/.test(norm)) {{
      return {{ label: PRESETS[3].title, sql: PRESETS[3].sql }};
    }}

    // 5. Youngest winners
    if (/youngest|جوان/.test(norm)) {{
      return {{ label: PRESETS[5].title, sql: PRESETS[5].sql }};
    }}

    // 6. Ferrari / team wins by decade
    const decTeamM = norm.match(/(ferrari|mercedes|mclaren|red bull|williams|lotus|renault|alpine).*decade/);
    if (decTeamM) {{
      const tm = decTeamM[1];
      return {{
        label: `📊 ${{tm.toUpperCase()}} Wins by Decade`,
        sql: `SELECT (r.year / 10) * 10 || 's' AS Decade, COUNT(*) AS Wins,
       COUNT(DISTINCT r.driver_id) AS Drivers
FROM results r JOIN constructors c ON c.id = r.constructor_id
WHERE r.pos = 1 AND LOWER(c.name) LIKE '%${{tm}}%'
GROUP BY Decade ORDER BY Decade;`
      }};
    }}

    // 7. Most DNFs at a circuit
    const dnfCirM = norm.match(/dnf.*(?:at|in|در)\\s+([a-z\\s]+)/);
    if (dnfCirM) {{
      const cir = dnfCirM[1].trim().split(/\\s+/)[0].replace(/'/g, "");
      return {{
        label: `💥 Most DNFs at ${{cir.toUpperCase()}}`,
        sql: `SELECT d.name AS Driver, d.id AS driver_id, ci.name AS Circuit, COUNT(*) AS DNFs
FROM results r
JOIN races ra ON ra.id = r.race_id
JOIN circuits ci ON ci.id = ra.circuit_id
JOIN drivers d ON d.id = r.driver_id
WHERE (LOWER(ci.name) LIKE '%${{cir}}%' OR LOWER(ci.id) LIKE '%${{cir}}%' OR LOWER(ra.name) LIKE '%${{cir}}%')
  AND r.pos IS NULL
GROUP BY r.driver_id, ci.id ORDER BY DNFs DESC LIMIT 25;`
      }};
    }}

    // 8. Most wins at a specific circuit
    const cirWinM = norm.match(/(?:wins|won|برد).*(?:at|in|در)\\s+([a-z\\s]+)/);
    if (cirWinM) {{
      const cir = cirWinM[1].trim().replace(/[?؟]/g, "").split(/\\s+/).slice(0, 2).join(" ").replace(/'/g, "");
      return {{
        label: `🏟️ Most Wins at ${{cir.toUpperCase()}}`,
        sql: `SELECT d.name AS Driver, d.id AS driver_id, ci.name AS Circuit, ci.id AS circuit_id,
       COUNT(*) AS Wins, MIN(r.year) || '–' || MAX(r.year) AS Span
FROM results r
JOIN races ra ON ra.id = r.race_id
JOIN circuits ci ON ci.id = ra.circuit_id
JOIN drivers d ON d.id = r.driver_id
WHERE r.pos = 1 AND (LOWER(ci.name) LIKE '%${{cir}}%' OR LOWER(ci.id) LIKE '%${{cir}}%' OR LOWER(ra.name) LIKE '%${{cir}}%')
GROUP BY r.driver_id, ci.id ORDER BY Wins DESC LIMIT 25;`
      }};
    }}

    // 9. Specific year standings / champion / races
    if (year) {{
      if (/constructor|team|تیم/.test(norm)) {{
        return {{
          label: `🏭 ${{year}} Constructors' Championship Standings`,
          sql: `SELECT cs.pos AS Pos, c.name AS Constructor, c.id AS constructor_id, cs.engine AS Engine,
       cs.points AS Points, CASE WHEN cs.champion=1 THEN '🏆 Champion' ELSE '' END AS Title
FROM constructor_standings cs JOIN constructors c ON c.id = cs.constructor_id
WHERE cs.year = ${{year}} ORDER BY cs.pos;`
        }};
      }}
      if (/race|calendar|winner|مسابقه/.test(norm) && !/standings|champion/.test(norm)) {{
        return {{
          label: `🏁 All ${{year}} Grand Prix Winners`,
          sql: `SELECT ra.round AS Round, ra.date AS Date, ra.name AS GrandPrix, ra.year,
       d.name AS Driver, d.id AS driver_id, c.name AS Team, c.id AS constructor_id
FROM results r
JOIN races ra ON ra.id = r.race_id
JOIN drivers d ON d.id = r.driver_id
JOIN constructors c ON c.id = r.constructor_id
WHERE ra.year = ${{year}} AND r.pos = 1 ORDER BY ra.round;`
        }};
      }}
      return {{
        label: `🏆 ${{year}} World Drivers' Championship Standings`,
        sql: `SELECT ds.pos AS Pos, d.name AS Driver, d.id AS driver_id, ds.points AS Points,
       CASE WHEN ds.champion=1 THEN '🏆 Champion' ELSE '' END AS Title
FROM driver_standings ds JOIN drivers d ON d.id = ds.driver_id
WHERE ds.year = ${{year}} ORDER BY ds.pos;`
      }};
    }}

    // 10. All champions list
    if (/champion/.test(norm)) {{
      return {{
        label: "🏆 All F1 World Drivers' Champions (1950–2026)",
        sql: `SELECT ds.year AS Year, d.name AS Driver, d.id AS driver_id, ds.points AS Points
FROM driver_standings ds JOIN drivers d ON d.id = ds.driver_id
WHERE ds.champion = 1 ORDER BY ds.year DESC;`
      }};
    }}

    // 11. Constructor search
    const teamM = norm.match(/\\b(ferrari|mercedes|mclaren|red bull|williams|aston martin|alpine|renault|lotus|brawn|haas|sauber|alfa romeo|benetton|tyrrell|brabham|jordan|honda|cadillac|audi)\\b/);
    if (teamM) {{
      const tm = teamM[1];
      return {{
        label: `🏭 ${{tm.toUpperCase()}} Top Drivers by Wins`,
        sql: `SELECT d.name AS Driver, d.id AS driver_id, c.name AS Constructor, c.id AS constructor_id,
       SUM(CASE WHEN r.pos=1 THEN 1 ELSE 0 END) AS Wins,
       SUM(CASE WHEN r.pos<=3 THEN 1 ELSE 0 END) AS Podiums,
       COUNT(*) AS Starts, MIN(r.year) || '–' || MAX(r.year) AS Years
FROM results r
JOIN drivers d ON d.id = r.driver_id
JOIN constructors c ON c.id = r.constructor_id
WHERE LOWER(c.name) LIKE '%${{tm}}%'
GROUP BY r.driver_id, r.constructor_id
ORDER BY Wins DESC, Podiums DESC LIMIT 25;`
      }};
    }}

    // 12. Driver search fallback (matches any driver name)
    const cleanWord = norm.replace(/\\b(who|what|most|show|list|f1|stats|wins|podiums|poles|races|of|for|the|in|by|all|top)\\b/g, "").trim().replace(/[?؟]/g, "").replace(/'/g, "");
    if (cleanWord.length >= 3) {{
      return {{
        label: `🔎 Searching Drivers & Stats matching "${{cleanWord}}"`,
        sql: `SELECT name AS Driver, id AS driver_id, nationality AS Nation, wdc AS Titles,
       wins AS Wins, podiums AS Podiums, poles AS Poles, fastest_laps AS FLs, starts AS Starts, points AS Points
FROM drivers
WHERE LOWER(name) LIKE '%${{cleanWord}}%' OR LOWER(nationality) LIKE '%${{cleanWord}}%'
ORDER BY wins DESC, starts DESC LIMIT 25;`
      }};
    }}

    // Default top winners
    return {{
      label: "🏆 All-Time Most F1 Grand Prix Wins",
      sql: `SELECT name AS Driver, id AS driver_id, nationality AS Nation, wdc AS Titles,
       wins AS Wins, podiums AS Podiums, poles AS Poles, starts AS Starts
FROM drivers ORDER BY wins DESC LIMIT 30;`
    }};
  }}

  // Optional Client-Side BYOK AI Text-to-SQL
  async function askWithAI(question) {{
    const provider = localStorage.getItem("f1_ai_provider") || "gemini";
    const key = (localStorage.getItem("f1_ai_key") || "").trim();
    if (!key) {{
      showError("No API key saved yet. Open '🔑 Optional AI Mode' above to paste a Gemini or OpenAI key, or use ⚡ Ask F1 (offline, free).");
      return;
    }}
    showError("");
    showAnswer("✨ Asking AI to write SQLite query…");
    const sysPrompt = `You are a Formula 1 SQLite expert. Convert the user's question (English or Persian/Finglish) into ONE valid read-only SQLite SELECT query using ONLY this schema:\\n${{SCHEMA_SUMMARY}}\\nRules: Return ONLY raw SQL (no markdown fences, no explanation). Include driver_id/constructor_id/circuit_id when selecting names so links work. Limit to 50 rows unless user asks for all.`;

    try {{
      let sql = "";
      if (provider === "gemini") {{
        const url = `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=${{encodeURIComponent(key)}}`;
        const resp = await fetch(url, {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{
            contents: [{{ parts: [{{ text: sysPrompt + "\\n\\nUser Question: " + question }}] }}],
            generationConfig: {{ temperature: 0.1 }}
          }})
        }});
        const j = await resp.json();
        if (!resp.ok) throw new Error(j.error?.message || "Gemini API error");
        sql = j.candidates?.[0]?.content?.parts?.[0]?.text || "";
      }} else {{
        const resp = await fetch("https://api.openai.com/v1/chat/completions", {{
          method: "POST",
          headers: {{ "Content-Type": "application/json", "Authorization": "Bearer " + key }},
          body: JSON.stringify({{
            model: "gpt-4o-mini",
            temperature: 0.1,
            messages: [
              {{ role: "system", content: sysPrompt }},
              {{ role: "user", content: question }}
            ]
          }})
        }});
        const j = await resp.json();
        if (!resp.ok) throw new Error(j.error?.message || "OpenAI API error");
        sql = j.choices?.[0]?.message?.content || "";
      }}
      sql = sql.replace(/^```(?:sql)?\\s*/i, "").replace(/```\\s*$/, "").trim();
      document.getElementById("sql-editor").value = sql;
      showAnswer(`✨ AI generated verified SQLite query for: "${{question}}"`);
      runSql(sql);
    }} catch (e) {{
      showError("AI Error: " + (e.message || String(e)));
    }}
  }}

  // Wire UI events
  const askInput = document.getElementById("ask-input");
  function doAsk() {{
    const q = askInput.value.trim();
    if (!q) return;
    const plan = nlToSql(q);
    document.getElementById("sql-editor").value = plan.sql;
    showAnswer(plan.label);
    runSql(plan.sql);
  }}
  document.getElementById("ask-btn").onclick = doAsk;
  askInput.addEventListener("keydown", e => {{ if (e.key === "Enter") doAsk(); }});
  document.getElementById("ai-btn").onclick = () => {{
    const q = askInput.value.trim();
    if (q) askWithAI(q);
  }};

  document.querySelectorAll(".ql-chip").forEach(ch => {{
    ch.onclick = () => {{
      askInput.value = ch.dataset.q;
      doAsk();
    }};
  }});

  document.getElementById("run-btn").onclick = () => {{
    showAnswer("");
    runSql(document.getElementById("sql-editor").value);
  }};
  document.getElementById("sql-editor").addEventListener("keydown", e => {{
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {{
      e.preventDefault();
      showAnswer("");
      runSql(e.target.value);
    }}
  }});

  document.getElementById("copy-btn").onclick = () => {{
    navigator.clipboard?.writeText(document.getElementById("sql-editor").value);
    document.getElementById("copy-btn").textContent = "✅ Copied!";
    setTimeout(() => document.getElementById("copy-btn").textContent = "📋 Copy SQL", 1400);
  }};

  document.getElementById("csv-btn").onclick = () => {{
    if (!lastCols.length) return;
    const esc = v => `"${{String(v == null ? "" : v).replace(/"/g, '""')}}"`;
    const csv = [lastCols.map(esc).join(","), ...lastRows.map(r => r.map(esc).join(","))].join("\\n");
    const blob = new Blob([csv], {{ type: "text/csv;charset=utf-8;" }});
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "f1_query_results.csv";
    a.click();
  }};

  // BYOK storage
  const provSel = document.getElementById("ai-provider");
  const keyInp = document.getElementById("ai-key");
  provSel.value = localStorage.getItem("f1_ai_provider") || "gemini";
  if (localStorage.getItem("f1_ai_key")) keyInp.value = "••••••••••••••••";
  document.getElementById("ai-save").onclick = () => {{
    localStorage.setItem("f1_ai_provider", provSel.value);
    if (keyInp.value && !keyInp.value.startsWith("••")) localStorage.setItem("f1_ai_key", keyInp.value.trim());
    showAnswer("🔑 API key saved locally in your browser.");
  }};
  document.getElementById("ai-clear").onclick = () => {{
    localStorage.removeItem("f1_ai_key");
    keyInp.value = "";
    showAnswer("API key removed from browser storage.");
  }};

  // Boot sql.js + fetch & decompress /data/f1.sqlite.gz
  async function boot() {{
    const statusEl = document.getElementById("db-status");
    try {{
      const [SQL, resp] = await Promise.all([
        initSqlJs({{ locateFile: f => `https://cdnjs.cloudflare.com/ajax/libs/sql.js/1.10.3/${{f}}` }}),
        fetch("/data/f1.sqlite.gz")
      ]);
      if (!resp.ok) throw new Error("Failed to fetch /data/f1.sqlite.gz (" + resp.status + ")");
      let bytes;
      if (typeof DecompressionStream !== "undefined") {{
        const ds = new DecompressionStream("gzip");
        const decompressed = resp.body.pipeThrough(ds);
        bytes = new Uint8Array(await new Response(decompressed).arrayBuffer());
      }} else {{
        throw new Error("Your browser does not support native gzip DecompressionStream.");
      }}
      db = new SQL.Database(bytes);
      statusEl.textContent = `✅ SQLite Ready (${{(bytes.length/1048576).toFixed(1)}} MB in RAM)`;
      runSql(document.getElementById("sql-editor").value);
    }} catch (e) {{
      statusEl.textContent = "❌ Failed to load SQLite";
      showError(e.message || String(e));
    }}
  }}
  boot();
}})();
</script>
</body>
</html>
"""
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"Generated {OUT_HTML}!")


def main():
    stats = build_database()
    build_page(stats)


if __name__ == "__main__":
    main()
