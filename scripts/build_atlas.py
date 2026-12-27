#!/usr/bin/env python3
"""Generate the Interactive F1 Nations Atlas under docs/atlas/:
- docs/atlas/atlas_data.json (All F1 countries with WDCs, wins, podiums, drivers, constructors, circuits)
- docs/atlas/index.html (Interactive country-by-country Formula 1 Atlas)
"""
import html
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, nav_bar as shared_nav_bar

F1DB = "data/f1db"

# Fallback coordinates (lat, lon) for F1 driver nations that never hosted a GP
COUNTRY_COORDS = {
    "united-kingdom": (52.1, -1.0), "italy": (44.6, 10.9), "germany": (50.3, 8.6),
    "france": (46.8, 2.5), "brazil": (-23.5, -46.6), "netherlands": (52.3, 4.9),
    "spain": (40.4, -3.7), "finland": (61.9, 25.7), "australia": (-35.3, 149.1),
    "austria": (47.2, 14.8), "canada": (45.5, -73.6), "united-states-of-america": (37.1, -95.7),
    "argentina": (-34.6, -58.4), "belgium": (50.5, 5.9), "switzerland": (46.8, 8.2),
    "sweden": (59.3, 18.1), "mexico": (19.4, -99.1), "japan": (35.7, 139.7),
    "new-zealand": (-41.3, 174.8), "south-africa": (-26.2, 28.0), "monaco": (43.7, 7.4),
    "colombia": (4.7, -74.1), "poland": (52.2, 21.0), "denmark": (55.7, 12.6),
    "thailand": (13.7, 100.5), "china": (31.2, 121.5), "russia": (55.7, 37.6),
    "venezuela": (10.5, -66.9), "portugal": (38.7, -9.1), "ireland": (53.3, -6.2),
    "india": (28.6, 77.2), "malaysia": (3.1, 101.7), "hungary": (47.5, 19.0),
    "singapore": (1.3, 103.8), "bahrain": (26.0, 50.5), "saudi-arabia": (21.5, 39.2),
    "united-arab-emirates": (24.5, 54.6), "qatar": (25.5, 51.4), "azerbaijan": (40.4, 49.8),
    "turkey": (41.0, 29.0), "south-korea": (35.0, 126.4), "chile": (-33.4, -70.6),
    "uruguay": (-34.9, -56.2), "czech-republic": (50.1, 14.4), "indonesia": (-6.2, 106.8),
    "israel": (32.1, 34.8), "morocco": (33.6, -7.6), "zimbabwe": (-17.8, 31.0),
    "liechtenstein": (47.1, 9.5), "east-germany": (52.5, 13.4), "rhodesia": (-17.8, 31.0),
}


def alpha2_to_flag(code: str) -> str:
    if not code or len(code) != 2 or not code.isalpha():
        return "🏁"
    return "".join(chr(0x1F1E6 + ord(ch.upper()) - ord("A")) for ch in code)


def main():
    os.makedirs("docs/atlas", exist_ok=True)
    countries = {c["id"]: c for c in json.load(open(f"{F1DB}/f1db-countries.json", encoding="utf-8"))}
    drivers = json.load(open(f"{F1DB}/f1db-drivers.json", encoding="utf-8"))
    constructors = json.load(open(f"{F1DB}/f1db-constructors.json", encoding="utf-8"))
    circuits_f1db = json.load(open(f"{F1DB}/f1db-circuits.json", encoding="utf-8"))

    by_c = defaultdict(lambda: {"wdc": 0, "wins": 0, "pods": 0, "drvs": [], "teams": [], "circs": []})
    for d in drivers:
        cid = d.get("nationalityCountryId")
        if not cid or cid not in countries:
            continue
        rec = by_c[cid]
        w = d.get("totalRaceWins") or 0
        c = d.get("totalChampionshipWins") or 0
        p = d.get("totalPodiums") or 0
        rec["wdc"] += c
        rec["wins"] += w
        rec["pods"] += p
        rec["drvs"].append([d["id"], d["name"], c, w, p, d.get("totalRaceStarts") or 0])

    for t in constructors:
        cid = t.get("countryId")
        if not cid or cid not in countries:
            continue
        by_c[cid]["teams"].append([t["id"], t["name"], t.get("totalChampionshipWins") or 0, t.get("totalRaceWins") or 0])

    circ_coords = defaultdict(list)
    for ck in circuits_f1db:
        cid = ck.get("countryId")
        if not cid or cid not in countries:
            continue
        by_c[cid]["circs"].append([ck["id"], ck["name"]])
        if ck.get("latitude") is not None and ck.get("longitude") is not None:
            circ_coords[cid].append((float(ck["latitude"]), float(ck["longitude"])))

    atlas = []
    for cid, rec in by_c.items():
        if not rec["drvs"] and not rec["teams"] and not rec["circs"]:
            continue
        co = countries[cid]
        rec["drvs"].sort(key=lambda x: (-x[2], -x[3], -x[4], -x[5], x[1]))
        rec["teams"].sort(key=lambda x: (-x[2], -x[3], x[1]))
        if cid in COUNTRY_COORDS:
            lat, lon = COUNTRY_COORDS[cid]
        elif circ_coords.get(cid):
            lat = round(sum(x[0] for x in circ_coords[cid]) / len(circ_coords[cid]), 2)
            lon = round(sum(x[1] for x in circ_coords[cid]) / len(circ_coords[cid]), 2)
        else:
            lat, lon = None, None
        atlas.append({
            "id": cid,
            "name": co["name"],
            "flag": alpha2_to_flag(co.get("alpha2Code") or ""),
            "lat": lat,
            "lon": lon,
            "wdc": rec["wdc"],
            "wins": rec["wins"],
            "pods": rec["pods"],
            "dcnt": len(rec["drvs"]),
            "tcnt": len(rec["teams"]),
            "ccnt": len(rec["circs"]),
            "drvs": rec["drvs"][:25],
            "teams": rec["teams"][:20],
            "circs": rec["circs"][:15],
        })
    atlas.sort(key=lambda x: (-x["wdc"], -x["wins"], -x["pods"], -x["dcnt"], x["name"]))

    with open("docs/atlas/atlas_data.json", "w", encoding="utf-8") as out:
        json.dump(atlas, out, separators=(",", ":"), ensure_ascii=False)

    title = "F1 Nations Atlas (1950–2026) · Drivers, Champions, Teams & Circuits by Country · F1 Battle Radar"
    desc = f"Explore Formula 1 history across all {len(atlas)} nations: World Champions, GP winners, constructors, and circuits by country."

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/atlas/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/atlas/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"CollectionPage","name":title,"url":f"{BASE_URL}/atlas/","description":desc}, separators=(",", ":"))}</script>
  <style>
    h1{{margin:0 0 6px;font-size:28px}}
    .lead{{color:#9a9ab4;margin:0 0 16px;font-size:14px}}
    .globe-card{{background:radial-gradient(circle at 50% 45%,#161c2e 0%,#0f101a 70%);border:1px solid #2b2b40;border-radius:12px;padding:14px 18px;margin-bottom:18px;position:relative;overflow:hidden}}
    .globe-head{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;margin-bottom:8px}}
    .globe-legend{{display:flex;flex-wrap:wrap;gap:12px;font-size:11.5px;color:#b8b8d0;font-family:ui-monospace,monospace}}
    .globe-btn{{background:#12121d;border:1px solid #32324c;color:#e6e6f6;padding:5px 11px;border-radius:6px;font-size:12px;font-weight:700;cursor:pointer}}
    .globe-btn:hover{{border-color:#00d2be;color:#fff}}
    #f1-globe{{width:100%;height:390px;display:block;cursor:grab;touch-action:none}}
    #f1-globe:active{{cursor:grabbing}}
    .globe-tip{{position:absolute;pointer-events:none;background:rgba(12,12,20,.92);border:1px solid #00d2be;color:#fff;padding:5px 10px;border-radius:6px;font-size:12px;font-weight:700;display:none;z-index:5;white-space:nowrap}}
    .at-shell{{display:grid;grid-template-columns:340px minmax(0,1fr);gap:18px;align-items:start}}
    @media(max-width:900px){{.at-shell{{grid-template-columns:1fr}}}}
    .at-side{{background:#181824;border:1px solid #2b2b40;border-radius:10px;padding:12px}}
    .at-side input{{width:100%;background:#0e0e16;color:#fff;border:1px solid #32324c;border-radius:6px;padding:8px 10px;font-size:13px;margin-bottom:10px;outline:none}}
    .at-list{{max-height:560px;overflow-y:auto;display:flex;flex-direction:column;gap:5px}}
    .at-btn{{display:flex;align-items:center;justify-content:space-between;background:#11111a;border:1px solid #26263a;border-left:3px solid transparent;border-radius:6px;padding:8px 10px;color:#e0e0f2;cursor:pointer;text-align:left;width:100%}}
    .at-btn:hover{{border-color:#3a3a58;background:#1a1a2a}}
    .at-btn.on{{border-left-color:#e10600;background:rgba(225,6,0,.15);color:#fff}}
    .at-detail{{background:#181824;border:1px solid #2b2b40;border-radius:10px;padding:20px}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(125px,1fr));gap:10px;margin:14px 0 18px}}
    .kpi{{background:#11111a;border:1px solid #28283e;border-radius:8px;padding:11px 13px}}
    .kpi .k{{font-size:10.5px;color:#8e8ea8;text-transform:uppercase}} .kpi .v{{font-size:22px;font-weight:900;margin-top:2px}}
    .at-detail h2{{margin:0 0 4px;font-size:24px}}
    .at-detail h3{{margin:20px 0 10px;font-size:15px;border-left:3px solid #e10600;padding-left:9px}}
    .chip-wrap{{display:flex;flex-wrap:wrap;gap:7px}}
    .chip{{background:#11111a;border:1px solid #2a2a42;padding:5px 10px;border-radius:6px;font-size:12.5px;color:#e6e6f6;text-decoration:none}}
    .chip:hover{{border-color:#00d2be;color:#fff;text-decoration:none}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("atlas")}

  <h1>🌍 Formula 1 Nations Atlas ({len(atlas)} Countries)</h1>
  <p class="lead">Rotate the interactive 3D Earth Globe or select any nation to explore its World Champions, Grand Prix winners, constructors, and circuits (1950–2026).</p>

  <section class="globe-card">
    <div class="globe-head">
      <div class="globe-legend">
        <span>🟡 <b style="color:#ffd600">WDC Champion Nation</b></span>
        <span>🔴 <b style="color:#ff5b57">GP Winner Nation</b></span>
        <span>🔵 <b style="color:#00d2be">F1 Nation</b></span>
        <span style="color:#8e8ea8">· Drag to rotate · Click any glowing pin</span>
      </div>
      <button type="button" class="globe-btn" id="gl-spin">⏸ Pause Spin</button>
    </div>
    <canvas id="f1-globe"></canvas>
    <div class="globe-tip" id="gl-tip"></div>
  </section>

  <div class="at-shell">
    <aside class="at-side">
      <input type="search" id="at-q" placeholder="🔍 Search country (e.g. United Kingdom, Italy, Brazil)..." autocomplete="off">
      <div class="at-list" id="at-list"></div>
    </aside>
    <main class="at-detail" id="at-detail"><p style="color:#9a9ab4">Loading F1 Nations Atlas...</p></main>
  </div>

  <footer>
    <span>F1 Battle Radar · F1 Nations Atlas (1950–2026) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/drivers/">Drivers Wiki</a> · <a href="{BASE_URL}/constructors/">Constructors</a> · <a href="{BASE_URL}/circuits/">3D Circuits</a></span>
  </footer>
</div>
<script>
(function(){{
  const BASE = "{BASE_URL}";
  const esc = s => String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
  let ALL = [], curId = '';
  const listEl = document.getElementById('at-list');
  const detEl = document.getElementById('at-detail');
  const qEl = document.getElementById('at-q');

  // ── 3D Interactive Orthographic Earth Globe ──
  const cv = document.getElementById('f1-globe');
  const ctx = cv.getContext('2d');
  const tip = document.getElementById('gl-tip');
  let rotLon = -12, rotLat = 26, targetLon = null, targetLat = null;
  let autoSpin = true, dragging = false, lastX = 0, lastY = 0;
  let screenPins = [];

  // Simplified world continent polygons [lat, lon]
  const LAND = [
    [[70,-165],[70,-60],[50,-55],[40,-72],[25,-80],[15,-85],[10,-78],[18,-105],[32,-117],[58,-138],[65,-165]],
    [[11,-74],[5,-52],[-5,-35],[-23,-43],[-38,-57],[-54,-68],[-42,-74],[-18,-71],[0,-80]],
    [[36,-9],[43,-9],[48,-4],[58,-5],[60,5],[70,25],[65,42],[50,40],[42,29],[38,23],[44,12],[43,3]],
    [[36,-6],[31,32],[12,44],[11,51],[-12,40],[-34,25],[-34,18],[-15,12],[5,2],[15,-17]],
    [[68,42],[72,105],[66,170],[52,140],[35,130],[22,114],[10,105],[2,103],[22,88],[8,77],[25,66],[30,48],[42,42]],
    [[-12,131],[-18,146],[-37,150],[-38,141],[-34,115],[-21,114]],
    [[-64,-60],[-72,0],[-70,90],[-74,170],[-78,-120]],
  ];

  function resizeGlobe() {{
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const rect = cv.getBoundingClientRect();
    cv.width = Math.max(300, Math.round(rect.width * dpr));
    cv.height = Math.max(260, Math.round(rect.height * dpr));
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }}

  function project(lat, lon, cx, cy, R) {{
    const d2r = Math.PI / 180;
    const phi = lat * d2r, lam = lon * d2r;
    const phi0 = rotLat * d2r, lam0 = rotLon * d2r;
    const cosc = Math.sin(phi0) * Math.sin(phi) + Math.cos(phi0) * Math.cos(phi) * Math.cos(lam - lam0);
    const x = cx + R * Math.cos(phi) * Math.sin(lam - lam0);
    const y = cy - R * (Math.cos(phi0) * Math.sin(phi) - Math.sin(phi0) * Math.cos(phi) * Math.cos(lam - lam0));
    return {{ x, y, vis: cosc > 0, z: cosc }};
  }}

  function drawGlobe() {{
    const W = cv.getBoundingClientRect().width || 600;
    const H = cv.getBoundingClientRect().height || 390;
    const cx = W / 2, cy = H / 2, R = Math.min(W, H) * 0.43;

    ctx.clearRect(0, 0, W, H);

    // Outer Atmospheric Glow
    const halo = ctx.createRadialGradient(cx, cy, R * 0.88, cx, cy, R * 1.18);
    halo.addColorStop(0, 'rgba(0, 210, 190, 0.22)');
    halo.addColorStop(0.55, 'rgba(225, 6, 0, 0.08)');
    halo.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath(); ctx.arc(cx, cy, R * 1.18, 0, Math.PI * 2); ctx.fill();

    // Ocean Sphere
    const ocean = ctx.createRadialGradient(cx - R * 0.3, cy - R * 0.3, R * 0.1, cx, cy, R);
    ocean.addColorStop(0, '#182742');
    ocean.addColorStop(0.7, '#0e1628');
    ocean.addColorStop(1, '#080c16');
    ctx.fillStyle = ocean;
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(0, 210, 190, 0.35)';
    ctx.lineWidth = 1.4;
    ctx.stroke();

    // Clip interior of sphere
    ctx.save();
    ctx.beginPath(); ctx.arc(cx, cy, R - 0.5, 0, Math.PI * 2); ctx.clip();

    // Graticule grid
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.07)';
    ctx.lineWidth = 0.8;
    for (let lat = -60; lat <= 60; lat += 30) {{
      ctx.beginPath(); let first = true;
      for (let lon = -180; lon <= 180; lon += 6) {{
        const p = project(lat, lon, cx, cy, R);
        if (p.vis) {{ if (first) {{ ctx.moveTo(p.x, p.y); first = false; }} else ctx.lineTo(p.x, p.y); }}
        else first = true;
      }}
      ctx.stroke();
    }}
    for (let lon = -180; lon < 180; lon += 30) {{
      ctx.beginPath(); let first = true;
      for (let lat = -84; lat <= 84; lat += 6) {{
        const p = project(lat, lon, cx, cy, R);
        if (p.vis) {{ if (first) {{ ctx.moveTo(p.x, p.y); first = false; }} else ctx.lineTo(p.x, p.y); }}
        else first = true;
      }}
      ctx.stroke();
    }}

    // Continents
    ctx.fillStyle = 'rgba(42, 62, 92, 0.72)';
    ctx.strokeStyle = 'rgba(0, 210, 190, 0.28)';
    ctx.lineWidth = 1;
    for (const poly of LAND) {{
      ctx.beginPath(); let started = false;
      for (const [la, lo] of poly) {{
        const p = project(la, lo, cx, cy, R);
        if (p.vis) {{ if (!started) {{ ctx.moveTo(p.x, p.y); started = true; }} else ctx.lineTo(p.x, p.y); }}
      }}
      if (started) {{ ctx.closePath(); ctx.fill(); ctx.stroke(); }}
    }}

    // F1 Nation Pins
    screenPins = [];
    for (const c of ALL) {{
      if (c.lat == null || c.lon == null) continue;
      const p = project(c.lat, c.lon, cx, cy, R);
      if (!p.vis) continue;
      const isSel = c.id === curId;
      const col = c.wdc > 0 ? '#ffd600' : (c.wins > 0 ? '#ff4742' : '#00d2be');
      const rad = isSel ? 7 : (c.wdc > 0 ? 5.2 : (c.wins > 0 ? 4.2 : 3.4));
      if (isSel) {{
        ctx.beginPath(); ctx.arc(p.x, p.y, 13, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(255, 214, 0, 0.25)'; ctx.fill();
      }}
      ctx.beginPath(); ctx.arc(p.x, p.y, rad, 0, Math.PI * 2);
      ctx.fillStyle = col; ctx.fill();
      ctx.strokeStyle = '#0d0d14'; ctx.lineWidth = 1.2; ctx.stroke();
      screenPins.push({{ c, x: p.x, y: p.y, r: rad + 6 }});
    }}
    ctx.restore();
  }}

  function flyTo(c) {{
    if (c && c.lat != null && c.lon != null) {{
      targetLon = c.lon;
      targetLat = Math.max(-55, Math.min(60, c.lat));
      autoSpin = false;
      document.getElementById('gl-spin').textContent = '▶ Auto-Spin';
    }}
  }}

  function animateGlobe() {{
    if (targetLon !== null && !dragging) {{
      let dLon = ((targetLon - rotLon + 540) % 360) - 180;
      let dLat = targetLat - rotLat;
      rotLon += dLon * 0.12;
      rotLat += dLat * 0.12;
      if (Math.abs(dLon) < 0.2 && Math.abs(dLat) < 0.2) {{ targetLon = null; targetLat = null; }}
    }} else if (autoSpin && !dragging) {{
      rotLon = (rotLon + 0.22) % 360;
    }}
    drawGlobe();
    requestAnimationFrame(animateGlobe);
  }}

  cv.addEventListener('pointerdown', e => {{ dragging = true; lastX = e.clientX; lastY = e.clientY; targetLon = null; }});
  window.addEventListener('pointerup', () => {{ dragging = false; }});
  cv.addEventListener('pointermove', e => {{
    const rect = cv.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    if (dragging) {{
      rotLon -= (e.clientX - lastX) * 0.35;
      rotLat = Math.max(-70, Math.min(70, rotLat + (e.clientY - lastY) * 0.35));
      lastX = e.clientX; lastY = e.clientY;
      tip.style.display = 'none';
      return;
    }}
    const hit = screenPins.find(p => Math.hypot(p.x - mx, p.y - my) <= p.r);
    if (hit) {{
      tip.style.display = 'block';
      tip.style.left = (mx + 14) + 'px';
      tip.style.top = (my + 26) + 'px';
      tip.textContent = `${{hit.c.flag}} ${{hit.c.name}} · ${{hit.c.wdc}} WDC · ${{hit.c.wins}}W`;
      cv.style.cursor = 'pointer';
    }} else {{
      tip.style.display = 'none';
      cv.style.cursor = 'grab';
    }}
  }});
  cv.addEventListener('click', e => {{
    const rect = cv.getBoundingClientRect();
    const mx = e.clientX - rect.left, my = e.clientY - rect.top;
    const hit = screenPins.find(p => Math.hypot(p.x - mx, p.y - my) <= p.r);
    if (hit) show(hit.c, false);
  }});
  document.getElementById('gl-spin').onclick = () => {{
    autoSpin = !autoSpin;
    targetLon = null;
    document.getElementById('gl-spin').textContent = autoSpin ? '⏸ Pause Spin' : '▶ Auto-Spin';
  }};
  window.addEventListener('resize', resizeGlobe);

  function show(c, shouldFly = true) {{
    curId = c.id;
    if (shouldFly) flyTo(c);
    listEl.querySelectorAll('.at-btn').forEach(b => b.classList.toggle('on', b.dataset.id === curId));
    detEl.innerHTML = `<h2>${{c.flag}} ${{esc(c.name)}}</h2>
      <div class="kpis">
        <div class="kpi"><div class="k">🏆 WDC Titles</div><div class="v" style="color:#ffd600">${{c.wdc}}</div></div>
        <div class="kpi"><div class="k">🥇 GP Wins</div><div class="v" style="color:#e10600">${{c.wins}}</div></div>
        <div class="kpi"><div class="k">🏅 Podiums</div><div class="v" style="color:#00d2be">${{c.pods}}</div></div>
        <div class="kpi"><div class="k">🏎️ Drivers</div><div class="v">${{c.dcnt}}</div></div>
        <div class="kpi"><div class="k">🏭 Teams</div><div class="v">${{c.tcnt}}</div></div>
        <div class="kpi"><div class="k">🗺️ Circuits</div><div class="v">${{c.ccnt}}</div></div>
      </div>
      <h3>🏎️ Top Formula 1 Drivers (${{c.dcnt}} total)</h3>
      <div class="chip-wrap">${{c.drvs.length ? c.drvs.map(([id, n, wdc, w]) => `<a class="chip" href="${{BASE}}/drivers/${{id}}/"><b>${{esc(n)}}</b>${{wdc ? ` · 🏆${{wdc}}` : ''}}${{w ? ` · 🥇${{w}}W` : ''}}</a>`).join('') : '<span style="color:#8e8ea8">None recorded</span>'}}</div>
      <h3>🏭 Formula 1 Constructors (${{c.tcnt}} total)</h3>
      <div class="chip-wrap">${{c.teams.length ? c.teams.map(([id, n, wcc, w]) => `<a class="chip" href="${{BASE}}/constructors/${{id}}/"><b>${{esc(n)}}</b>${{wcc ? ` · 🏆${{wcc}}` : ''}}${{w ? ` · ${{w}}W` : ''}}</a>`).join('') : '<span style="color:#8e8ea8">None recorded</span>'}}</div>
      <h3>🗺️ Formula 1 Circuits (${{c.ccnt}} total)</h3>
      <div class="chip-wrap">${{c.circs.length ? c.circs.map(([id, n]) => `<a class="chip" href="${{BASE}}/circuits/">${{esc(n)}}</a>`).join('') : '<span style="color:#8e8ea8">No GP circuit hosted</span>'}}</div>`;
  }}

  function renderList() {{
    const q = qEl.value.trim().toLowerCase();
    const filt = ALL.filter(c => !q || c.name.toLowerCase().includes(q));
    listEl.innerHTML = filt.map(c => `<button class="at-btn ${{c.id === curId ? 'on' : ''}}" data-id="${{c.id}}"><span>${{c.flag}} <b>${{esc(c.name)}}</b></span><span style="font-family:ui-monospace,monospace;font-size:11px;color:#00d2be">${{c.wins}}W · ${{c.dcnt}}D</span></button>`).join('');
    listEl.querySelectorAll('.at-btn').forEach(b => b.onclick = () => show(ALL.find(x => x.id === b.dataset.id)));
  }}

  qEl.addEventListener('input', renderList);
  resizeGlobe();
  requestAnimationFrame(animateGlobe);
  fetch('./atlas_data.json').then(r => r.json()).then(d => {{
    ALL = d;
    if (ALL.length) show(ALL[0], false);
    renderList();
  }});
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/atlas/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/atlas/index.html ({len(atlas)} F1 nations).")


if __name__ == "__main__":
    main()
