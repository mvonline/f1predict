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

    for ck in circuits_f1db:
        cid = ck.get("countryId")
        if not cid or cid not in countries:
            continue
        by_c[cid]["circs"].append([ck["id"], ck["name"]])

    atlas = []
    for cid, rec in by_c.items():
        if not rec["drvs"] and not rec["teams"] and not rec["circs"]:
            continue
        co = countries[cid]
        rec["drvs"].sort(key=lambda x: (-x[2], -x[3], -x[4], -x[5], x[1]))
        rec["teams"].sort(key=lambda x: (-x[2], -x[3], x[1]))
        atlas.append({
            "id": cid,
            "name": co["name"],
            "flag": alpha2_to_flag(co.get("alpha2Code") or ""),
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
  <p class="lead">Select any nation to explore its World Champions, Grand Prix winners, constructors, and Formula 1 circuits (1950–2026).</p>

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

  function show(c) {{
    curId = c.id;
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
  fetch('./atlas_data.json').then(r => r.json()).then(d => {{
    ALL = d;
    if (ALL.length) show(ALL[0]);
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
