#!/usr/bin/env python3
"""Generate F1 Speed Evolution (1950-2026) under docs/evolution/:
- docs/evolution/evolution_data.json (Fastest race lap times by year across ALL F1 circuits)
- docs/evolution/index.html (Interactive SVG Speed Evolution chart across technical eras)
"""
import html
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, nav_bar as shared_nav_bar

F1DB = "data/f1db"

ICONIC = [
    ("monza", "🇮🇹 Monza"),
    ("monaco", "🇲🇨 Monaco"),
    ("silverstone", "🇬🇧 Silverstone"),
    ("spa-francorchamps", "🇧🇪 Spa"),
    ("suzuka", "🇯🇵 Suzuka"),
    ("interlagos", "🇧🇷 Interlagos"),
    ("hungaroring", "🇭🇺 Hungaroring"),
    ("montreal", "🇨🇦 Montreal"),
    ("barcelona", "🇪🇸 Barcelona"),
    ("spielberg", "🇦🇹 Austria"),
    ("bahrain", "🇧🇭 Bahrain"),
    ("yas-marina", "🇦🇪 Yas Marina"),
]


def alpha2_to_flag(code):
    if not code or len(code) != 2:
        return "🏁"
    return "".join(chr(127397 + ord(ch.upper())) for ch in code)


def main():
    os.makedirs("docs/evolution", exist_ok=True)
    races = {r["id"]: r for r in json.load(open(f"{F1DB}/f1db-races.json", encoding="utf-8"))}
    drivers = {d["id"]: d["name"] for d in json.load(open(f"{F1DB}/f1db-drivers.json", encoding="utf-8"))}
    constructors = {c["id"]: c["name"] for c in json.load(open(f"{F1DB}/f1db-constructors.json", encoding="utf-8"))}
    countries = {c["id"]: c for c in json.load(open(f"{F1DB}/f1db-countries.json", encoding="utf-8"))}
    circuits = {c["id"]: c for c in json.load(open(f"{F1DB}/f1db-circuits.json", encoding="utf-8"))}
    fls = json.load(open(f"{F1DB}/f1db-races-fastest-laps.json", encoding="utf-8"))

    by_c = defaultdict(list)
    seen_cy = set()
    for f in fls:
        if f.get("positionNumber") != 1:
            continue
        rc = races.get(f["raceId"])
        if not rc or not rc.get("circuitId"):
            continue
        ms = f.get("timeMillis")
        if not ms or ms < 40000 or ms > 650000:
            continue
        key = (rc["circuitId"], rc["year"])
        if key in seen_cy:
            continue
        seen_cy.add(key)
        by_c[rc["circuitId"]].append([
            rc["year"],
            round(ms / 1000.0, 3),
            f.get("time") or "",
            f["driverId"],
            drivers.get(f["driverId"], f["driverId"]),
            constructors.get(f["constructorId"], f["constructorId"]),
        ])

    WIKI_SLUG_MAP = {
        "spa-francorchamps": "spa", "montreal": "villeneuve", "spielberg": "red-bull-ring",
        "melbourne": "albert-park", "mexico-city": "rodriguez", "buenos-aires": "galvez",
        "paul-ricard": "ricard", "austin": "americas", "sirius": "sochi", "lusail": "losail",
        "rouen": "essarts", "clermont-ferrand": "charade", "east-london": "george",
        "aida": "okayama", "porto": "boavista", "caesars-palace": "vegas",
        "mont-tremblant": "tremblant", "bugatti": "lemans", "barcelona": "catalunya",
    }

    # Include EVERY circuit with fastest lap data, sorted by GP count desc
    data = {}
    ordered_cids = sorted(by_c.keys(), key=lambda cid: (-len(by_c[cid]), circuits.get(cid, {}).get("name", cid)))
    for cid in ordered_cids:
        pts = sorted(by_c[cid], key=lambda x: x[0])
        if not pts:
            continue
        ci = circuits.get(cid, {})
        co = countries.get(ci.get("countryId", ""), {})
        flag = alpha2_to_flag(co.get("alpha2Code", ""))
        cname = ci.get("name") or cid.replace("-", " ").title()
        co_name = co.get("name") or ""
        label = f"{flag} {cname}" + (f" ({co_name})" if co_name else "")
        wslug = WIKI_SLUG_MAP.get(cid, cid)
        data[cid] = {"label": label, "wiki": wslug, "pts": pts}

    with open("docs/evolution/evolution_data.json", "w", encoding="utf-8") as out:
        json.dump(data, out, separators=(",", ":"), ensure_ascii=False)

    btns = "".join(
        f'<button class="ev-btn{" on" if i == 0 else ""}" data-c="{cid}">{html.escape(lbl)}</button>'
        for i, (cid, lbl) in enumerate(ICONIC) if cid in data
    )
    opts = "".join(
        f'<option value="{cid}">{html.escape(data[cid]["label"])} · {len(data[cid]["pts"])} GPs ({data[cid]["pts"][0][0]}–{data[cid]["pts"][-1][0]})</option>'
        for cid in ordered_cids if cid in data
    )
    title = f"F1 Speed Evolution (1950–2026) · All {len(data)} Circuits Fastest Lap Trends · F1 Battle Radar"
    desc = f"Explore how Formula 1 cars got faster from 1950 to 2026 across all {len(data)} F1 circuits — Monza, Monaco, Silverstone, Spa, Suzuka, Bahrain, Yas Marina & every historic track."

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/evolution/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/evolution/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"CollectionPage","name":title,"url":f"{BASE_URL}/evolution/","description":desc}, separators=(",", ":"))}</script>
  <style>
    h1{{margin:0 0 6px;font-size:28px}}
    .lead{{color:var(--muted);margin:0 0 16px;font-size:14px}}
    .ev-bar{{display:flex;flex-wrap:wrap;gap:7px;margin-bottom:16px}}
    .ev-btn{{background:var(--surface);border:1px solid var(--border-hi);color:var(--text-soft);padding:7px 12px;border-radius:99px;font-size:12px;font-weight:700;cursor:pointer}}
    .ev-btn.on,.ev-btn:hover{{background:var(--f1-red);border-color:var(--f1-red);color:#fff}}
    .panel{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:18px;margin-bottom:18px}}
    .panel h2{{margin:0 0 12px;font-size:16px;border-left:3px solid var(--f1-red);padding-left:10px}}
    .ev-svg svg{{width:100%;height:300px;display:block;background:var(--input-bg);border:1px solid var(--border);border-radius:8px}}
    .era-legend{{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px;font-size:11.5px;color:var(--text-soft);font-family:ui-monospace,monospace}}
    table{{width:100%;border-collapse:collapse;font-size:12.5px}}
    th,td{{padding:7px 10px;border-bottom:1px solid var(--border);text-align:left}}
    th{{font-size:10.5px;text-transform:uppercase;color:var(--muted)}}
    .mono{{font-family:ui-monospace,monospace}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("evolution")}

  <h1>📈 F1 Speed Evolution — All {len(data)} Circuits (1950–2026)</h1>
  <p class="lead">Track how Formula 1 race fastest laps evolved across 77 years of technical regulations at every F1 circuit in history — 1950s classics, 1980s Turbos, V10 screamers, V8s, Hybrid Era, Ground Effect &amp; 2026 Regs.</p>

  <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:12px">
    <label for="ev-sel" style="font-size:13px;font-weight:800;color:var(--text-soft)">🗺️ Select Any F1 Circuit ({len(data)} tracks):</label>
    <select id="ev-sel" style="flex:1;min-width:260px;max-width:460px;background:var(--surface);color:#fff;border:1.5px solid var(--border-hi);border-radius:8px;padding:9px 12px;font-size:13.5px;font-weight:700">{opts}</select>
    <a id="ev-wiki" href="{BASE_URL}/circuits/monza/" class="ev-btn" style="text-decoration:none">🗺️ Open 3D Circuit Wiki →</a>
  </div>
  <div class="ev-bar">{btns}</div>

  <section class="panel ev-svg">
    <h2 id="ev-h">Loading speed evolution...</h2>
    <div id="ev-chart"></div>
    <div class="era-legend">
      <span>● <b style="color:var(--yellow)">1989–2005</b> V10 Era</span>
      <span>● <b style="color:var(--orange)">2006–2013</b> V8 Era</span>
      <span>● <b style="color:var(--cyan)">2014–2021</b> Turbo Hybrid</span>
      <span>● <b style="color:var(--f1-red)">2022–2025</b> Ground Effect</span>
      <span>● <b style="color:var(--green)">2026</b> Active Aero Regs</span>
    </div>
  </section>

  <section class="panel">
    <h2>⏱️ Year-by-Year Fastest Race Laps</h2>
    <div class="table-wrap" id="ev-tbl"></div>
  </section>

  <footer>
    <span>F1 Battle Radar · F1 Speed Evolution (1950–2026) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/circuits/">🗺️ 3D Circuits Wiki</a> · <a href="{BASE_URL}/records/">🏆 All-Time Records</a> · <a href="{BASE_URL}/glossary/">🧠 F1 Knowledge</a></span>
  </footer>
</div>
<script>
(function(){{
  const BASE = "{BASE_URL}";
  const esc = s => String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
  let ALL = null;

  function eraCol(yr) {{
    if (yr >= 2026) return '#00ff88';
    if (yr >= 2022) return '#e10600';
    if (yr >= 2014) return '#00d2be';
    if (yr >= 2006) return '#ff8700';
    if (yr >= 1989) return '#ffd600';
    return '#9a9ab4';
  }}

  function render(cid) {{
    const obj = ALL[cid];
    if (!obj) return;
    document.querySelectorAll('.ev-btn').forEach(b => b.classList.toggle('on', b.dataset.c === cid));
    const sel = document.getElementById('ev-sel');
    if (sel) sel.value = cid;
    const wiki = document.getElementById('ev-wiki');
    if (wiki) wiki.href = `${{BASE}}/circuits/${{obj.wiki || cid}}/`;
    const pts = obj.pts;
    const fastest = pts.reduce((a, b) => b[1] < a[1] ? b : a, pts[0]);
    document.getElementById('ev-h').textContent = `${{obj.label}} (${{pts.length}} GPs) — Fastest Race Lap: ${{fastest[2]}} (${{fastest[4]}}, ${{fastest[0]}})`;

    const minY = pts[0][0], maxY = pts[pts.length - 1][0];
    const minS = Math.min(...pts.map(p => p[1])) - 2;
    const maxS = Math.max(...pts.map(p => p[1])) + 2;
    const W = 900, H = 280, pL = 52, pR = 20, pT = 22, pB = 30;
    const xOf = y => minY === maxY ? W / 2 : pL + ((y - minY) / (maxY - minY)) * (W - pL - pR);
    const yOf = s => pT + ((s - minS) / Math.max(maxS - minS, 1)) * (H - pT - pB);
    const poly = pts.map(p => `${{xOf(p[0]).toFixed(1)}},${{yOf(p[1]).toFixed(1)}}`).join(' ');
    const dots = pts.map(p => `<circle cx="${{xOf(p[0]).toFixed(1)}}" cy="${{yOf(p[1]).toFixed(1)}}" r="4" fill="${{eraCol(p[0])}}"><title>${{p[0]}}: ${{p[2]}} — ${{esc(p[4])}} (${{esc(p[5])}})</title></circle>`).join('');

    document.getElementById('ev-chart').innerHTML = `<svg viewBox="0 0 ${{W}} ${{H}}">
      ${{[0, 0.25, 0.5, 0.75, 1].map(f => {{
        const s = minS + f * (maxS - minS);
        const y = yOf(s);
        return `<line x1="${{pL}}" y1="${{y}}" x2="${{W - pR}}" y2="${{y}}" stroke="var(--border)" stroke-width="1"/>
                <text x="${{pL - 6}}" y="${{y + 4}}" text-anchor="end" fill="var(--muted)" font-size="10" font-family="ui-monospace,monospace">${{s.toFixed(0)}}s</text>`;
      }}).join('')}}
      ${{pts.length > 1 ? `<polyline fill="none" stroke="var(--text)" stroke-opacity="0.32" stroke-width="2" points="${{poly}}"/>` : ''}}
      ${{dots}}
      <text x="${{pL}}" y="${{H - 8}}" fill="var(--muted)" font-size="11" font-family="ui-monospace,monospace">${{minY}} → ${{maxY}} (Higher on chart = Faster Lap Time · Hover any dot)</text>
    </svg>`;

    document.getElementById('ev-tbl').innerHTML = `<table><thead><tr><th>Year</th><th>Fastest Lap</th><th>Driver</th><th>Constructor</th></tr></thead><tbody>` +
      [...pts].reverse().map(p => `<tr><td class="mono"><b>${{p[0]}}</b></td><td class="mono" style="color:${{eraCol(p[0])}}"><b>${{esc(p[2])}}</b></td><td><a href="${{BASE}}/drivers/${{p[3]}}/"><b>${{esc(p[4])}}</b></a></td><td>${{esc(p[5])}}</td></tr>`).join('') +
      `</tbody></table>`;
  }}

  document.querySelectorAll('.ev-btn').forEach(b => b.onclick = () => render(b.dataset.c));
  document.getElementById('ev-sel').addEventListener('change', e => render(e.target.value));
  fetch('./evolution_data.json?v=78').then(r => r.json()).then(d => {{
    ALL = d;
    const reqC = new URLSearchParams(location.search).get('circuit');
    render(reqC && ALL[reqC] ? reqC : 'monza');
  }});
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/evolution/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/evolution/index.html ({len(data)} iconic circuits).")


if __name__ == "__main__":
    main()
