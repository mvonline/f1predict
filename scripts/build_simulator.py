#!/usr/bin/env python3
"""Generate the F1 'What-If' Points System Simulator (1950-2026) under docs/simulator/:
- docs/simulator/sim_data.json (All 77 seasons race results: pos, driverId, fastestLap + official WDC winner)
- docs/simulator/index.html (Interactive What-If Scoring System Simulator with automatic Historic Title Flips)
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
    os.makedirs("docs/simulator", exist_ok=True)
    drivers = {d["id"]: d["name"] for d in json.load(open(f"{F1DB}/f1db-drivers.json", encoding="utf-8"))}
    results = json.load(open(f"{F1DB}/f1db-races-race-results.json", encoding="utf-8"))
    wdc_raw = json.load(open(f"{F1DB}/f1db-seasons-driver-standings.json", encoding="utf-8"))

    official_champ = {}
    for w in wdc_raw:
        if w.get("championshipWon"):
            official_champ[w["year"]] = w["driverId"]

    # Group finishes by year -> driver -> [posList, flTop10Count, flTotalCount]
    by_yr = defaultdict(lambda: defaultdict(lambda: [[], 0, 0]))
    for r in results:
        yr = r["year"]
        did = r["driverId"]
        pos = r.get("positionNumber")
        if pos is not None and pos <= 10:
            by_yr[yr][did][0].append(pos)
            if r.get("fastestLap"):
                by_yr[yr][did][1] += 1
        if r.get("fastestLap"):
            by_yr[yr][did][2] += 1

    seasons = {}
    flips_2025 = []
    PTS_2025 = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]

    for yr in sorted(by_yr.keys(), reverse=True):
        dmap = by_yr[yr]
        rows = []
        best_sim = (-1, -1, "")
        for did, (positions, fl10, flall) in dmap.items():
            pts_mod = sum(PTS_2025[p - 1] for p in positions)
            wins = sum(1 for p in positions if p == 1)
            if (pts_mod, wins, did) > best_sim:
                best_sim = (pts_mod, wins, did)
            rows.append([did, drivers.get(did, did), positions, fl10, flall])
        off_id = official_champ.get(yr, "")
        seasons[str(yr)] = {
            "off": off_id,
            "offName": drivers.get(off_id, off_id),
            "rows": rows,
        }
        if off_id and best_sim[2] and best_sim[2] != off_id:
            flips_2025.append((yr, drivers.get(off_id, off_id), drivers.get(best_sim[2], best_sim[2])))

    with open("docs/simulator/sim_data.json", "w", encoding="utf-8") as out:
        json.dump(seasons, out, separators=(",", ":"), ensure_ascii=False)

    yr_opts = "".join(f'<option value="{y}"{" selected" if y == 2008 else ""}>{y} Season</option>' for y in sorted(by_yr.keys(), reverse=True))
    flip_btns = "".join(
        f'<button class="fl-btn" data-yr="{yr}">🔥 {yr}: {html.escape(off_n.split()[-1])} → {html.escape(new_n.split()[-1])}</button>'
        for yr, off_n, new_n in flips_2025[:12]
    )

    title = "F1 'What-If' Points System Simulator (1950–2026) · Who Would Have Won? · F1 Battle Radar"
    desc = (
        "Simulate every Formula 1 season (1950–2026) under modern 25-18-15, classic 10-6-4, 1950s vintage, "
        "or Bernie's Medals system — discover which World Championships flip!"
    )

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/simulator/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/simulator/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"WebApplication","name":title,"url":f"{BASE_URL}/simulator/","applicationCategory":"SportsApplication","operatingSystem":"Web","description":desc}, separators=(",", ":"))}</script>
  <style>
    h1{{margin:0 0 6px;font-size:28px}}
    .lead{{color:var(--muted);margin:0 0 16px;font-size:14px}}
    .sim-bar{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:14px;margin-bottom:14px}}
    .sim-bar select{{background:var(--input-bg);color:#fff;border:1px solid var(--border-hi);border-radius:6px;padding:8px 12px;font-size:13px;font-weight:700}}
    .flips-row{{display:flex;flex-wrap:wrap;gap:7px;margin-bottom:16px;align-items:center}}
    .fl-lbl{{font-size:11.5px;font-weight:800;color:var(--yellow);font-family:ui-monospace,monospace}}
    .fl-btn{{background:var(--surface);border:1px solid var(--border-hi);color:var(--text);padding:5px 10px;border-radius:99px;font-size:11.5px;font-weight:700;cursor:pointer}}
    .fl-btn:hover{{border-color:var(--f1-red);color:#fff}}
    .verdict{{border-radius:10px;padding:15px 18px;margin-bottom:16px;font-size:15px;font-weight:800}}
    .verdict.same{{background:rgba(0,210,190,.12);border:1px solid rgba(0,210,190,.4);color:var(--text)}}
    .verdict.flip{{background:rgba(225,6,0,.18);border:1px solid rgba(225,6,0,.55);color:var(--yellow)}}
    table{{width:100%;border-collapse:collapse;font-size:13px}}
    th,td{{padding:8px 10px;border-bottom:1px solid var(--border);text-align:left}}
    th{{font-size:10.5px;text-transform:uppercase;color:var(--muted)}}
    .mono,.num{{font-family:ui-monospace,monospace;font-size:12.5px;white-space:nowrap}}
    .num{{font-weight:900;color:var(--cyan)}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("simulator")}

  <h1>🔄 F1 'What-If' Points System Simulator (1950–2026)</h1>
  <p class="lead">What if today's <strong>25–18–15</strong> scoring system — or Bernie Ecclestone's <strong>Medals (Most Wins)</strong> system — had been used in classic F1 seasons? Test any season since 1950!</p>

  <section class="sim-bar">
    <select id="sim-yr" aria-label="Select Season">{yr_opts}</select>
    <select id="sim-sys" aria-label="Select Scoring System">
      <option value="mod25" selected>2025/2026 Modern (25-18-15-12-10-8-6-4-2-1)</option>
      <option value="mod25fl">2019–2024 Modern + Fastest Lap (+1 in Top 10)</option>
      <option value="era03">2003–2009 Era (10-8-6-5-4-3-2-1)</option>
      <option value="era91">1991–2002 Classic (10-6-4-3-2-1)</option>
      <option value="era50">1950–1959 Vintage (8-6-4-3-2 + 1 FL)</option>
      <option value="medals">🥇 Bernie's Medals System (Most Wins = Champion)</option>
    </select>
  </section>

  <div class="flips-row">
    <span class="fl-lbl">⚡ TITLE FLIPS UNDER 2025 POINTS ({len(flips_2025)}):</span>
    {flip_btns}
  </div>

  <div id="sim-verdict" class="verdict same">Loading 77 F1 seasons...</div>
  <div class="table-wrap" id="sim-tbl"></div>

  <footer>
    <span>F1 Battle Radar · What-If Points Simulator (1950–2026) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/standings/">📊 Official Standings</a> · <a href="{BASE_URL}/records/">🏆 Records &amp; Chart Race</a> · <a href="{BASE_URL}/compare/">⚔️ Compare</a></span>
  </footer>
</div>
<script>
(function(){{
  const BASE = "{BASE_URL}";
  const SYSTEMS = {{
    mod25:   {{ pts: [25,18,15,12,10,8,6,4,2,1], fl10: 0, flAll: 0, medals: false }},
    mod25fl: {{ pts: [25,18,15,12,10,8,6,4,2,1], fl10: 1, flAll: 0, medals: false }},
    era03:   {{ pts: [10,8,6,5,4,3,2,1],         fl10: 0, flAll: 0, medals: false }},
    era91:   {{ pts: [10,6,4,3,2,1],             fl10: 0, flAll: 0, medals: false }},
    era50:   {{ pts: [8,6,4,3,2],                fl10: 0, flAll: 1, medals: false }},
    medals:  {{ pts: [25,18,15,12,10,8,6,4,2,1], fl10: 0, flAll: 0, medals: true }},
  }};
  const esc = s => String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
  let ALL = null;
  const yrSel = document.getElementById('sim-yr');
  const sysSel = document.getElementById('sim-sys');

  function run() {{
    const s = ALL[yrSel.value];
    if (!s) return;
    const cfg = SYSTEMS[sysSel.value];
    const ranked = s.rows.map(([did, name, positions, fl10, flAll]) => {{
      let pts = 0, w = 0, p2 = 0, p3 = 0;
      for (const p of positions) {{
        if (p <= cfg.pts.length) pts += cfg.pts[p - 1];
        if (p === 1) w++; else if (p === 2) p2++; else if (p === 3) p3++;
      }}
      pts += fl10 * cfg.fl10 + flAll * cfg.flAll;
      return {{ did, name, pts, w, p2, p3, fl: flAll }};
    }});
    ranked.sort((a, b) => cfg.medals
      ? (b.w - a.w) || (b.p2 - a.p2) || (b.p3 - a.p3) || (b.pts - a.pts)
      : (b.pts - a.pts) || (b.w - a.w) || (b.p2 - a.p2));

    const simChamp = ranked[0];
    const flipped = s.off && simChamp && simChamp.did !== s.off;
    const vEl = document.getElementById('sim-verdict');
    vEl.className = 'verdict ' + (flipped ? 'flip' : 'same');
    vEl.innerHTML = flipped
      ? `🚨 HISTORY CHANGED in ${{yrSel.value}}! Official Champion: <b>${{esc(s.offName)}}</b> → Simulated Champion: <b>👑 ${{esc(simChamp.name)}}</b> (${{simChamp.pts}} pts, ${{simChamp.w}} wins)!`
      : `✅ Same Champion in ${{yrSel.value}}: <b>👑 ${{esc(simChamp?.name || s.offName)}}</b> keeps the World Title (${{simChamp?.pts || 0}} pts, ${{simChamp?.w || 0}} wins).`;

    const lead = simChamp ? simChamp.pts : 0;
    document.getElementById('sim-tbl').innerHTML = `<table><thead><tr><th>Sim Pos</th><th>Driver</th><th>Sim Pts</th><th>Gap</th><th>🥇 Wins</th><th>🥈 P2</th><th>🥉 P3</th><th>🟣 FL</th></tr></thead><tbody>` +
      ranked.slice(0, 22).map((r, i) => `<tr>
        <td class="mono">${{i === 0 ? 'P1 👑' : 'P' + (i + 1)}}</td>
        <td><a href="${{BASE}}/drivers/${{r.did}}/"><b>${{esc(r.name)}}</b></a>${{r.did === s.off ? ' <span style="color:var(--yellow);font-size:11px">(Official WDC)</span>' : ''}}</td>
        <td class="num">${{r.pts}}</td>
        <td class="mono" style="color:var(--red-soft)">${{i === 0 ? '—' : '-' + (lead - r.pts)}}</td>
        <td class="mono">${{r.w}}</td><td class="mono">${{r.p2}}</td><td class="mono">${{r.p3}}</td><td class="mono">${{r.fl}}</td>
      </tr>`).join('') + `</tbody></table>`;
  }}

  yrSel.onchange = run;
  sysSel.onchange = run;
  document.querySelectorAll('.fl-btn').forEach(b => b.onclick = () => {{ yrSel.value = b.dataset.yr; sysSel.value = 'mod25'; run(); }});

  fetch('./sim_data.json').then(r => r.json()).then(d => {{ ALL = d; run(); }});
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/simulator/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/simulator/index.html ({len(seasons)} seasons, {len(flips_2025)} historic title flips under 2025 points).")


if __name__ == "__main__":
    main()
