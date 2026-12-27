#!/usr/bin/env python3
"""Generate the Complete Formula 1 Championship Standings Hub (1950-2026) under docs/standings/:
- docs/standings/standings_data.json (All 77 seasons WDC & WCC tables with points, wins, podiums)
- docs/standings/index.html (Interactive WDC & WCC Standings viewer for 1950-2026)
"""
import html
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, nav_bar as shared_nav_bar

F1DB = "data/f1db"


def main():
    os.makedirs("docs/standings", exist_ok=True)
    drivers = {d["id"]: d["name"] for d in json.load(open(f"{F1DB}/f1db-drivers.json", encoding="utf-8"))}
    constructors = {c["id"]: c["name"] for c in json.load(open(f"{F1DB}/f1db-constructors.json", encoding="utf-8"))}
    wdc_raw = json.load(open(f"{F1DB}/f1db-seasons-driver-standings.json", encoding="utf-8"))
    wcc_raw = json.load(open(f"{F1DB}/f1db-seasons-constructor-standings.json", encoding="utf-8"))
    results = json.load(open(f"{F1DB}/f1db-races-race-results.json", encoding="utf-8"))

    # Per (year, driver) wins/podiums/main team & per (year, constructor) wins/podiums
    drv_stats = defaultdict(lambda: [0, 0, ""])
    tm_stats = defaultdict(lambda: [0, 0])
    for r in results:
        yr, did, cid = r["year"], r["driverId"], r["constructorId"]
        drv_stats[(yr, did)][2] = cid
        pos = r.get("positionNumber")
        if pos == 1:
            drv_stats[(yr, did)][0] += 1
            tm_stats[(yr, cid)][0] += 1
        if pos in (1, 2, 3):
            drv_stats[(yr, did)][1] += 1
            tm_stats[(yr, cid)][1] += 1

    wdc_by_yr = defaultdict(list)
    for row in wdc_raw:
        yr = row["year"]
        did = row["driverId"]
        w, pod, cid = drv_stats[(yr, did)]
        wdc_by_yr[yr].append([
            row.get("positionDisplayOrder") or 999,
            row.get("positionText") or "—",
            did,
            drivers.get(did, did),
            cid,
            constructors.get(cid, cid) if cid else "—",
            round(float(row.get("points") or 0), 1),
            w,
            pod,
        ])

    wcc_by_yr = defaultdict(list)
    for row in wcc_raw:
        yr = row["year"]
        cid = row["constructorId"]
        w, pod = tm_stats[(yr, cid)]
        wcc_by_yr[yr].append([
            row.get("positionDisplayOrder") or 999,
            row.get("positionText") or "—",
            cid,
            constructors.get(cid, cid),
            round(float(row.get("points") or 0), 1),
            w,
            pod,
        ])

    years = sorted(set(wdc_by_yr.keys()) | set(wcc_by_yr.keys()), reverse=True)
    data = {}
    for yr in years:
        dl = sorted(wdc_by_yr.get(yr, []), key=lambda x: x[0])
        cl = sorted(wcc_by_yr.get(yr, []), key=lambda x: x[0])
        data[str(yr)] = {
            "wdc": [x[1:] for x in dl],
            "wcc": [x[1:] for x in cl],
        }

    with open("docs/standings/standings_data.json", "w", encoding="utf-8") as out:
        json.dump(data, out, separators=(",", ":"), ensure_ascii=False)

    yr_opts = "".join(f'<option value="{y}"{" selected" if y == years[0] else ""}>{y} Season</option>' for y in years)
    title = "Formula 1 Championship Standings (1950–2026) · WDC & WCC Tables · F1 Battle Radar"
    desc = (
        "Complete Formula 1 World Drivers' Championship (WDC) and Constructors' Championship (WCC) standings "
        "for every season from 1950 to 2026: points, gap to leader, wins, and podiums."
    )

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/standings/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/standings/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"CollectionPage","name":title,"url":f"{BASE_URL}/standings/","description":desc}, separators=(",", ":"))}</script>
  <style>
    h1{{margin:0 0 6px;font-size:28px}}
    .lead{{color:var(--muted);margin:0 0 16px;font-size:14px}}
    .st-bar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:12px 14px;margin-bottom:18px}}
    .st-bar select,.st-pill{{background:var(--input-bg);color:#fff;border:1px solid var(--border-hi);border-radius:6px;padding:7px 11px;font-size:12.5px;font-weight:700;cursor:pointer}}
    .st-pill.on,.st-pill:hover{{border-color:var(--f1-red);background:rgba(225,6,0,.18)}}
    .st-grid{{display:grid;grid-template-columns:1.25fr 1fr;gap:18px;align-items:start}}
    @media(max-width:960px){{.st-grid{{grid-template-columns:1fr}}}}
    .st-panel{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:16px}}
    .st-panel h2{{margin:0 0 12px;font-size:16px;border-left:3px solid var(--f1-red);padding-left:10px}}
    table{{width:100%;border-collapse:collapse;font-size:12.5px}}
    th,td{{padding:8px 9px;border-bottom:1px solid var(--border);text-align:left}}
    th{{font-size:10.5px;text-transform:uppercase;color:var(--muted)}}
    .mono,.num{{font-family:ui-monospace,monospace;font-size:12px;white-space:nowrap}}
    .num{{font-weight:800;color:var(--cyan)}}
    .gap{{color:var(--red-soft);font-family:ui-monospace,monospace;font-size:11.5px}}
    .p1{{color:var(--yellow);font-weight:900}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("standings")}

  <h1>📊 Formula 1 Championship Standings (1950–2026)</h1>
  <p class="lead">Complete World Drivers' Championship (WDC) and Constructors' Championship (WCC) tables across all {len(years)} Formula 1 seasons.</p>

  <section class="st-bar">
    <select id="st-yr" aria-label="Select F1 Season">{yr_opts}</select>
    <button class="st-pill on" data-y="2026">2026</button>
    <button class="st-pill" data-y="2025">2025</button>
    <button class="st-pill" data-y="2024">2024</button>
    <button class="st-pill" data-y="2021">2021</button>
    <button class="st-pill" data-y="2008">2008</button>
    <button class="st-pill" data-y="2007">2007</button>
    <button class="st-pill" data-y="1994">1994</button>
    <button class="st-pill" data-y="1988">1988</button>
    <a class="st-pill" id="st-season-link" href="{BASE_URL}/races/season/2026/" style="margin-left:auto;color:var(--cyan);text-decoration:none">🏁 View 2026 Races →</a>
  </section>

  <div class="st-grid">
    <section class="st-panel">
      <h2 id="wdc-h">🏆 World Drivers' Championship (WDC)</h2>
      <div class="table-wrap" id="wdc-wrap"><p style="padding:14px;color:var(--muted)">Loading standings...</p></div>
    </section>
    <section class="st-panel">
      <h2 id="wcc-h">🏭 World Constructors' Championship (WCC)</h2>
      <div class="table-wrap" id="wcc-wrap"><p style="padding:14px;color:var(--muted)">Loading standings...</p></div>
    </section>
  </div>

  <footer>
    <span>F1 Battle Radar · Championship Standings (1950–2026) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/records/">📈 Animated Chart Race</a> · <a href="{BASE_URL}/compare/">⚔️ Compare</a> · <a href="{BASE_URL}/races/">Races</a></span>
  </footer>
</div>
<script>
(function(){{
  const BASE = "{BASE_URL}";
  const esc = s => String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
  let ALL = null;
  const yrSel = document.getElementById('st-yr');

  function render(yr) {{
    const d = ALL[String(yr)];
    if (!d) return;
    yrSel.value = String(yr);
    document.querySelectorAll('.st-pill[data-y]').forEach(b => b.classList.toggle('on', b.dataset.y === String(yr)));
    const sl = document.getElementById('st-season-link');
    sl.href = `${{BASE}}/races/season/${{yr}}/`;
    sl.textContent = `🏁 View ${{yr}} Races →`;
    document.getElementById('wdc-h').textContent = `🏆 ${{yr}} World Drivers' Championship (${{d.wdc.length}} Drivers)`;
    document.getElementById('wcc-h').textContent = `🏭 ${{yr}} World Constructors' Championship (${{d.wcc.length}} Teams)`;

    const topD = d.wdc[0]?.[5] || 0;
    document.getElementById('wdc-wrap').innerHTML = `<table><thead><tr><th>Pos</th><th>Driver</th><th>Constructor</th><th>Pts</th><th>Gap</th><th>W</th><th>Pod</th></tr></thead><tbody>` +
      d.wdc.map((r, i) => {{
        const [ptxt, did, dname, cid, cname, pts, w, pod] = r;
        const g = i === 0 ? '👑' : (topD > pts ? `-${{(topD - pts).toFixed(topD % 1 || pts % 1 ? 1 : 0)}}` : '0');
        return `<tr><td class="mono ${{i === 0 ? 'p1' : ''}}">${{i === 0 ? 'P1 🥇' : 'P' + esc(ptxt)}}</td>
          <td><a href="${{BASE}}/drivers/${{did}}/"><b>${{esc(dname)}}</b></a></td>
          <td>${{cid ? `<a href="${{BASE}}/constructors/${{cid}}/">${{esc(cname)}}</a>` : esc(cname)}}</td>
          <td class="num">${{pts}}</td><td class="gap">${{g}}</td><td class="mono">${{w}}</td><td class="mono">${{pod}}</td></tr>`;
      }}).join('') + `</tbody></table>`;

    const topC = d.wcc[0]?.[3] || 0;
    document.getElementById('wcc-wrap').innerHTML = d.wcc.length ? `<table><thead><tr><th>Pos</th><th>Constructor</th><th>Pts</th><th>Gap</th><th>W</th><th>Pod</th></tr></thead><tbody>` +
      d.wcc.map((r, i) => {{
        const [ptxt, cid, cname, pts, w, pod] = r;
        const g = i === 0 ? '👑' : (topC > pts ? `-${{(topC - pts).toFixed(topC % 1 || pts % 1 ? 1 : 0)}}` : '0');
        return `<tr><td class="mono ${{i === 0 ? 'p1' : ''}}">${{i === 0 ? 'P1 🥇' : 'P' + esc(ptxt)}}</td>
          <td><a href="${{BASE}}/constructors/${{cid}}/"><b>${{esc(cname)}}</b></a></td>
          <td class="num">${{pts}}</td><td class="gap">${{g}}</td><td class="mono">${{w}}</td><td class="mono">${{pod}}</td></tr>`;
      }}).join('') + `</tbody></table>` : `<p style="padding:14px;color:var(--muted)">The Constructors' Championship began in 1958.</p>`;
  }}

  yrSel.onchange = () => render(yrSel.value);
  document.querySelectorAll('.st-pill[data-y]').forEach(b => b.onclick = () => render(b.dataset.y));

  fetch('./standings_data.json').then(r => r.json()).then(d => {{
    ALL = d;
    const qy = new URLSearchParams(location.search).get('year');
    render((qy && ALL[qy]) ? qy : yrSel.value);
  }});
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/standings/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/standings/index.html ({len(years)} seasons WDC & WCC).")


if __name__ == "__main__":
    main()
