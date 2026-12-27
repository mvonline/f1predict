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
    .lead{{color:var(--muted);margin:0 0 16px;font-size:14px}}
    .globe-card{{background:radial-gradient(circle at 50% 45%,var(--input-bg) 0%,var(--input-bg) 75%);border:1px solid var(--border);border-radius:14px;padding:14px 18px;margin-bottom:18px;position:relative;overflow:hidden}}
    .globe-head{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;margin-bottom:8px;position:relative;z-index:3}}
    .globe-legend{{display:flex;flex-wrap:wrap;gap:12px;font-size:11.5px;color:var(--text-soft);font-family:ui-monospace,monospace}}
    .globe-btns{{display:flex;gap:6px;flex-wrap:wrap}}
    .globe-btn{{background:var(--surface);border:1px solid var(--border-hi);color:var(--text);padding:5px 11px;border-radius:6px;font-size:12px;font-weight:700;cursor:pointer;transition:all .15s}}
    .globe-btn:hover,.globe-btn.on{{border-color:var(--cyan);background:rgba(0,210,190,.16);color:#fff}}
    #f1-globe{{width:100%;height:460px;display:block;cursor:grab;touch-action:none;border-radius:10px;overflow:hidden;position:relative}}
    @media(max-width:680px){{#f1-globe{{height:340px}}}}
    #f1-globe:active{{cursor:grabbing}}
    #f1-globe canvas{{display:block;width:100%!important;height:100%!important}}
    .globe-tip{{position:absolute;pointer-events:none;background:rgba(10,12,22,.94);border:1px solid var(--cyan);color:#fff;padding:6px 11px;border-radius:7px;font-size:12.5px;font-weight:700;display:none;z-index:6;white-space:nowrap;box-shadow:0 8px 20px rgba(0,0,0,.55)}}
    .at-shell{{display:grid;grid-template-columns:340px minmax(0,1fr);gap:18px;align-items:start}}
    @media(max-width:900px){{.at-shell{{grid-template-columns:1fr}}}}
    .at-side{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:12px}}
    .at-side input{{width:100%;background:var(--input-bg);color:#fff;border:1px solid var(--border-hi);border-radius:6px;padding:8px 10px;font-size:13px;margin-bottom:10px;outline:none}}
    .at-list{{max-height:560px;overflow-y:auto;display:flex;flex-direction:column;gap:5px}}
    .at-btn{{display:flex;align-items:center;justify-content:space-between;background:var(--surface-hi);border:1px solid var(--border);border-left:3px solid transparent;border-radius:6px;padding:8px 10px;color:var(--text);cursor:pointer;text-align:left;width:100%}}
    .at-btn:hover{{border-color:var(--border-hi);background:var(--surface-hi)}}
    .at-btn.on{{border-left-color:var(--f1-red);background:rgba(225,6,0,.15);color:#fff}}
    .at-detail{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:20px}}
    .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(125px,1fr));gap:10px;margin:14px 0 18px}}
    .kpi{{background:var(--surface-hi);border:1px solid var(--border);border-radius:8px;padding:11px 13px}}
    .kpi .k{{font-size:10.5px;color:var(--muted);text-transform:uppercase}} .kpi .v{{font-size:22px;font-weight:900;margin-top:2px}}
    .at-detail h2{{margin:0 0 4px;font-size:24px}}
    .at-detail h3{{margin:20px 0 10px;font-size:15px;border-left:3px solid var(--f1-red);padding-left:9px}}
    .chip-wrap{{display:flex;flex-wrap:wrap;gap:7px}}
    .chip{{background:var(--surface-hi);border:1px solid var(--border);padding:5px 10px;border-radius:6px;font-size:12.5px;color:var(--text);text-decoration:none}}
    .chip:hover{{border-color:var(--cyan);color:#fff;text-decoration:none}}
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
        <span>🟡 <b style="color:var(--yellow)">WDC Champion Nation</b></span>
        <span>🔴 <b style="color:var(--red-soft)">GP Winner Nation</b></span>
        <span>🔵 <b style="color:var(--cyan)">F1 Nation</b></span>
        <span style="color:var(--muted)">· Drag to rotate · Scroll to zoom · Click any glowing pin</span>
      </div>
      <div class="globe-btns">
        <button type="button" class="globe-btn on" id="gl-theme">🌙 Night Lights</button>
        <button type="button" class="globe-btn on" id="gl-spin">⏸ Pause Spin</button>
      </div>
    </div>
    <div id="f1-globe"></div>
    <div class="globe-tip" id="gl-tip"></div>
  </section>

  <div class="at-shell">
    <aside class="at-side">
      <input type="search" id="at-q" placeholder="🔍 Search country (e.g. United Kingdom, Italy, Brazil)..." autocomplete="off">
      <div class="at-list" id="at-list"></div>
    </aside>
    <main class="at-detail" id="at-detail"><p style="color:var(--muted)">Loading F1 Nations Atlas...</p></main>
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
  const globeWrap = document.getElementById('f1-globe');
  const tip = document.getElementById('gl-tip');

  let globeApi = null;

  function show(c, shouldFly = true) {{
    if (!c) return;
    curId = c.id;
    if (shouldFly && globeApi) globeApi.flyTo(c);
    if (globeApi) globeApi.highlight(curId);
    listEl.querySelectorAll('.at-btn').forEach(b => b.classList.toggle('on', b.dataset.id === curId));
    detEl.innerHTML = `<h2>${{c.flag}} ${{esc(c.name)}}</h2>
      <div class="kpis">
        <div class="kpi"><div class="k">🏆 WDC Titles</div><div class="v" style="color:var(--yellow)">${{c.wdc}}</div></div>
        <div class="kpi"><div class="k">🥇 GP Wins</div><div class="v" style="color:var(--f1-red)">${{c.wins}}</div></div>
        <div class="kpi"><div class="k">🏅 Podiums</div><div class="v" style="color:var(--cyan)">${{c.pods}}</div></div>
        <div class="kpi"><div class="k">🏎️ Drivers</div><div class="v">${{c.dcnt}}</div></div>
        <div class="kpi"><div class="k">🏭 Teams</div><div class="v">${{c.tcnt}}</div></div>
        <div class="kpi"><div class="k">🗺️ Circuits</div><div class="v">${{c.ccnt}}</div></div>
      </div>
      <h3>🏎️ Top Formula 1 Drivers (${{c.dcnt}} total)</h3>
      <div class="chip-wrap">${{c.drvs.length ? c.drvs.map(([id, n, wdc, w]) => `<a class="chip" href="${{BASE}}/drivers/${{id}}/"><b>${{esc(n)}}</b>${{wdc ? ` · 🏆${{wdc}}` : ''}}${{w ? ` · 🥇${{w}}W` : ''}}</a>`).join('') : '<span style="color:var(--muted)">None recorded</span>'}}</div>
      <h3>🏭 Formula 1 Constructors (${{c.tcnt}} total)</h3>
      <div class="chip-wrap">${{c.teams.length ? c.teams.map(([id, n, wcc, w]) => `<a class="chip" href="${{BASE}}/constructors/${{id}}/"><b>${{esc(n)}}</b>${{wcc ? ` · 🏆${{wcc}}` : ''}}${{w ? ` · ${{w}}W` : ''}}</a>`).join('') : '<span style="color:var(--muted)">None recorded</span>'}}</div>
      <h3>🗺️ Formula 1 Circuits (${{c.ccnt}} total)</h3>
      <div class="chip-wrap">${{c.circs.length ? c.circs.map(([id, n]) => `<a class="chip" href="${{BASE}}/circuits/${{id}}/">${{esc(n)}}</a>`).join('') : '<span style="color:var(--muted)">No GP circuit hosted</span>'}}</div>`;
  }}

  function renderList() {{
    const q = qEl.value.trim().toLowerCase();
    const filt = ALL.filter(c => !q || c.name.toLowerCase().includes(q));
    listEl.innerHTML = filt.map(c => `<button class="at-btn ${{c.id === curId ? 'on' : ''}}" data-id="${{c.id}}"><span>${{c.flag}} <b>${{esc(c.name)}}</b></span><span style="font-family:ui-monospace,monospace;font-size:11px;color:var(--cyan)">${{c.wins}}W · ${{c.dcnt}}D</span></button>`).join('');
    listEl.querySelectorAll('.at-btn').forEach(b => b.onclick = () => show(ALL.find(x => x.id === b.dataset.id)));
  }}

  // ── Real Photorealistic 3D WebGL Earth Globe (Three.js + NASA Blue Marble) ──
  async function initRealEarth(nations) {{
    const CDN = "https://esm.sh/three@0.170.0";
    const [THREE, {{ OrbitControls }}] = await Promise.all([
      import(CDN),
      import(`${{CDN}}/examples/jsm/controls/OrbitControls.js`)
    ]);

    const w = globeWrap.clientWidth || 860;
    const h = globeWrap.clientHeight || 460;

    const renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true, powerPreference: "high-performance" }});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(w, h);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;
    globeWrap.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(40, w / h, 0.1, 100);
    camera.position.set(0.4, 1.15, 2.75);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.06;
    controls.enablePan = false;
    controls.minDistance = 1.45;
    controls.maxDistance = 5.2;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 0.55;

    // Deep space starfield
    const starPos = new Float32Array(1200 * 3);
    for (let i = 0; i < 1200; i++) {{
      const r = 18 + Math.random() * 22;
      const th = Math.random() * Math.PI * 2;
      const ph = Math.acos(2 * Math.random() - 1);
      starPos[i*3] = r * Math.sin(ph) * Math.cos(th);
      starPos[i*3+1] = r * Math.cos(ph);
      starPos[i*3+2] = r * Math.sin(ph) * Math.sin(th);
    }}
    const starGeo = new THREE.BufferGeometry();
    starGeo.setAttribute('position', new THREE.BufferAttribute(starPos, 3));
    scene.add(new THREE.Points(starGeo, new THREE.PointsMaterial({{ color: 0xdbe6ff, size: 0.08, transparent: true, opacity: 0.75 }})));

    // Lighting
    scene.add(new THREE.AmbientLight(0x88a8d8, 1.25));
    const sun = new THREE.DirectionalLight(0xffffff, 2.1);
    sun.position.set(5, 3, 4);
    scene.add(sun);
    const rim = new THREE.DirectionalLight(0x00d2be, 0.7);
    rim.position.set(-4, -2, -4);
    scene.add(rim);

    // Load NASA Blue Marble Day, Night & Topography Bump textures
    const tl = new THREE.TextureLoader();
    const texDay = tl.load('/assets/earth-day.jpg');
    texDay.colorSpace = THREE.SRGBColorSpace;
    const texNight = tl.load('/assets/earth-night.jpg');
    texNight.colorSpace = THREE.SRGBColorSpace;
    const texBump = tl.load('/assets/earth-bump.png');

    const earthMat = new THREE.MeshStandardMaterial({{
      map: texDay,
      bumpMap: texBump,
      bumpScale: 0.028,
      roughness: 0.65,
      metalness: 0.08,
    }});
    const earth = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 64), earthMat);
    scene.add(earth);

    // Atmospheric Fresnel Glow Halo
    const atmoMat = new THREE.ShaderMaterial({{
      vertexShader: `varying vec3 vNorm; void main(){{ vNorm = normalize(normalMatrix * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }}`,
      fragmentShader: `varying vec3 vNorm; void main(){{ float i = pow(0.68 - dot(vNorm, vec3(0.0, 0.0, 1.0)), 3.2); gl_FragColor = vec4(0.18, 0.68, 1.0, 1.0) * i * 1.15; }}`,
      blending: THREE.AdditiveBlending,
      side: THREE.BackSide,
      transparent: true,
      depthWrite: false,
    }});
    scene.add(new THREE.Mesh(new THREE.SphereGeometry(1.13, 48, 48), atmoMat));

    function latLonToVec3(lat, lon, r) {{
      const phi = (90 - lat) * (Math.PI / 180);
      const theta = (lon + 180) * (Math.PI / 180);
      return new THREE.Vector3(
        -r * Math.sin(phi) * Math.cos(theta),
        r * Math.cos(phi),
        r * Math.sin(phi) * Math.sin(theta)
      );
    }}

    // 3D Glowing Nation Pins + Spikes
    const pinGroup = new THREE.Group();
    scene.add(pinGroup);
    const pickMeshes = [];
    const pinMap = new Map();

    // Pulsing selection halo ring
    const selRing = new THREE.Mesh(
      new THREE.RingGeometry(0.028, 0.046, 32),
      new THREE.MeshBasicMaterial({{ color: 0xffd600, side: THREE.DoubleSide, transparent: true, opacity: 0.9 }})
    );
    selRing.visible = false;
    scene.add(selRing);

    for (const c of nations) {{
      if (c.lat == null || c.lon == null) continue;
      const col = c.wdc > 0 ? 0xffd600 : (c.wins > 0 ? 0xff4742 : 0x00d2be);
      const hSpike = 0.025 + Math.min(0.16, Math.log10(1 + c.wins) * 0.055);
      const basePos = latLonToVec3(c.lat, c.lon, 1.002);
      const tipPos = latLonToVec3(c.lat, c.lon, 1.002 + hSpike);

      // Spike beam
      const spikeGeo = new THREE.CylinderGeometry(0.004, 0.007, hSpike, 8);
      const spikeMat = new THREE.MeshBasicMaterial({{ color: col, transparent: true, opacity: 0.85 }});
      const spike = new THREE.Mesh(spikeGeo, spikeMat);
      spike.position.copy(basePos).add(tipPos).multiplyScalar(0.5);
      spike.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), basePos.clone().normalize());
      pinGroup.add(spike);

      // Glowing head orb (clickable hit target)
      const headRad = c.wdc > 0 ? 0.022 : (c.wins > 0 ? 0.017 : 0.013);
      const head = new THREE.Mesh(
        new THREE.SphereGeometry(headRad, 14, 14),
        new THREE.MeshBasicMaterial({{ color: col }})
      );
      head.position.copy(tipPos);
      head.userData = {{ country: c }};
      pinGroup.add(head);
      pickMeshes.push(head);
      pinMap.set(c.id, {{ c, basePos, tipPos, head }});
    }}

    // Smooth camera fly-to target
    let flyTarget = null;
    controls.addEventListener('start', () => {{ flyTarget = null; }});

    function flyTo(c) {{
      if (!c || c.lat == null || c.lon == null) return;
      const dist = Math.max(1.85, Math.min(3.1, camera.position.length()));
      flyTarget = latLonToVec3(c.lat, c.lon, dist);
      controls.autoRotate = false;
      const spBtn = document.getElementById('gl-spin');
      spBtn.textContent = '▶ Auto-Spin';
      spBtn.classList.remove('on');
    }}

    function highlight(id) {{
      const entry = pinMap.get(id);
      if (!entry) {{ selRing.visible = false; return; }}
      selRing.visible = true;
      selRing.position.copy(entry.basePos).multiplyScalar(1.006);
      selRing.lookAt(entry.basePos.clone().multiplyScalar(2));
    }}

    // Hover & Click Raycasting
    const ray = new THREE.Raycaster();
    const mouse = new THREE.Vector2();
    let downX = 0, downY = 0;

    renderer.domElement.addEventListener('pointerdown', e => {{ downX = e.clientX; downY = e.clientY; }});
    renderer.domElement.addEventListener('pointermove', e => {{
      const rect = renderer.domElement.getBoundingClientRect();
      mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      ray.setFromCamera(mouse, camera);
      const hits = ray.intersectObjects(pickMeshes);
      if (hits.length) {{
        const c = hits[0].object.userData.country;
        tip.style.display = 'block';
        tip.style.left = (e.clientX - rect.left + 16) + 'px';
        tip.style.top = (e.clientY - rect.top + 48) + 'px';
        tip.textContent = `${{c.flag}} ${{c.name}} · ${{c.wdc}} WDC · ${{c.wins}}W · ${{c.dcnt}} Drivers`;
        globeWrap.style.cursor = 'pointer';
      }} else {{
        tip.style.display = 'none';
        globeWrap.style.cursor = 'grab';
      }}
    }});
    renderer.domElement.addEventListener('click', e => {{
      if (Math.hypot(e.clientX - downX, e.clientY - downY) > 6) return;
      const rect = renderer.domElement.getBoundingClientRect();
      mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      ray.setFromCamera(mouse, camera);
      const hits = ray.intersectObjects(pickMeshes);
      if (hits.length) show(hits[0].object.userData.country, true);
    }});

    // Day / Night toggle
    let isNight = false;
    const themeBtn = document.getElementById('gl-theme');
    themeBtn.classList.remove('on');
    themeBtn.onclick = () => {{
      isNight = !isNight;
      earthMat.map = isNight ? texNight : texDay;
      earthMat.emissive = new THREE.Color(isNight ? 0xffcc77 : 0x000000);
      earthMat.emissiveMap = isNight ? texNight : null;
      earthMat.emissiveIntensity = isNight ? 0.65 : 0;
      earthMat.needsUpdate = true;
      themeBtn.textContent = isNight ? '☀️ Blue Marble Day' : '🌙 Night Lights';
      themeBtn.classList.toggle('on', isNight);
    }};

    // Auto-Spin toggle
    const spinBtn = document.getElementById('gl-spin');
    spinBtn.onclick = () => {{
      controls.autoRotate = !controls.autoRotate;
      flyTarget = null;
      spinBtn.textContent = controls.autoRotate ? '⏸ Pause Spin' : '▶ Auto-Spin';
      spinBtn.classList.toggle('on', controls.autoRotate);
    }};

    new ResizeObserver(() => {{
      const nw = globeWrap.clientWidth, nh = globeWrap.clientHeight;
      if (!nw || !nh) return;
      camera.aspect = nw / nh;
      camera.updateProjectionMatrix();
      renderer.setSize(nw, nh);
    }}).observe(globeWrap);

    const clock = new THREE.Clock();
    function tick() {{
      requestAnimationFrame(tick);
      const dt = Math.min(clock.getDelta(), 0.05);
      if (flyTarget) {{
        camera.position.lerp(flyTarget, Math.min(1, dt * 4.5));
        if (camera.position.distanceTo(flyTarget) < 0.03) flyTarget = null;
      }}
      if (selRing.visible) {{
        const s = 1 + Math.sin(clock.elapsedTime * 4.5) * 0.25;
        selRing.scale.set(s, s, 1);
      }}
      controls.update();
      renderer.render(scene, camera);
    }}
    tick();

    return {{ flyTo, highlight }};
  }}

  qEl.addEventListener('input', renderList);
  fetch('./atlas_data.json').then(r => r.json()).then(async d => {{
    ALL = d;
    renderList();
    if (ALL.length) show(ALL[0], false);
    try {{
      globeApi = await initRealEarth(ALL);
      if (curId) globeApi.highlight(curId);
    }} catch (err) {{
      console.warn('3D Earth init failed:', err);
      globeWrap.innerHTML = '<p style="color:var(--muted);padding:40px;text-align:center">3D WebGL Globe unavailable on this device.</p>';
    }}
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
