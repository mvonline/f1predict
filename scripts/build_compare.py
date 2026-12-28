#!/usr/bin/env python3
"""Generate the F1 Head-to-Head Driver & Team Comparator under docs/compare/:
- docs/compare/compare_data.json (All 921 drivers stats + shared-race H2H + teammate H2H + career yearly points/wins)
- docs/compare/index.html (Interactive Head-to-Head Comparator with visual stat bars, SVG career chart & IG card export)
"""
import html
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_layout import BASE_URL, CF_BEACON, THEME_HEAD, GAME_COUNT, nav_bar as shared_nav_bar

F1DB = "data/f1db"


def alpha2_to_flag(code: str) -> str:
    if not code or len(code) != 2 or not code.isalpha():
        return "🏁"
    return "".join(chr(0x1F1E6 + ord(ch.upper()) - ord("A")) for ch in code)


def build_compare_data() -> dict:
    drivers = json.load(open(f"{F1DB}/f1db-drivers.json", encoding="utf-8"))
    countries = {c["id"]: c for c in json.load(open(f"{F1DB}/f1db-countries.json", encoding="utf-8"))}
    constructors = {c["id"]: c["name"] for c in json.load(open(f"{F1DB}/f1db-constructors.json", encoding="utf-8"))}
    results = json.load(open(f"{F1DB}/f1db-races-race-results.json", encoding="utf-8"))
    quals = json.load(open(f"{F1DB}/f1db-races-qualifying-results.json", encoding="utf-8"))

    # Per-driver season breakdown & DNF count
    by_drv_yr = defaultdict(lambda: [0, 0.0])  # (did, yr) -> [wins, pts]
    drv_dnfs = defaultdict(int)
    drv_era = {}
    drv_teams = defaultdict(list)

    # Race-level lookup for H2H (only for drivers with >= 15 starts or >= 1 win/podium to keep JSON compact)
    notable = set()
    for d in drivers:
        if (d.get("totalRaceStarts") or 0) >= 15 or (d.get("totalRaceWins") or 0) > 0 or (d.get("totalPodiums") or 0) > 0:
            notable.add(d["id"])

    race_pos = defaultdict(dict)  # raceId -> {driverId: (posOrder, constructorId)}
    for r in results:
        did = r["driverId"]
        yr = r["year"]
        if did not in drv_era:
            drv_era[did] = [yr, yr]
        else:
            drv_era[did][0] = min(drv_era[did][0], yr)
            drv_era[did][1] = max(drv_era[did][1], yr)
        tname = constructors.get(r["constructorId"], r["constructorId"])
        if tname not in drv_teams[did]:
            drv_teams[did].append(tname)
        if r.get("positionNumber") == 1:
            by_drv_yr[(did, yr)][0] += 1
        by_drv_yr[(did, yr)][1] += float(r.get("points") or 0)
        pt = (r.get("positionText") or "").upper()
        if pt in ("DNF", "RET"):
            drv_dnfs[did] += 1
        if did in notable:
            race_pos[r["raceId"]][did] = (r["positionDisplayOrder"], r["constructorId"])

    qual_pos = defaultdict(dict)  # raceId -> {driverId: posOrder}
    for q in quals:
        did = q["driverId"]
        if did in notable:
            qual_pos[q["raceId"]][did] = q["positionDisplayOrder"]

    # Compute pairwise teammate H2H (race & qual) + shared-grid H2H for top 120 notable drivers
    top_ids = set(
        d["id"] for d in sorted(
            drivers,
            key=lambda x: (-(x.get("totalChampionshipWins") or 0), -(x.get("totalRaceWins") or 0), -(x.get("totalPodiums") or 0), -(x.get("totalRaceStarts") or 0)),
        )[:130]
    )
    h2h = {}  # "a|b" (a < b) -> [raceA, raceB, qualA, qualB, tmRaceA, tmRaceB, tmQualA, tmQualB]
    for rid, dmap in race_pos.items():
        qmap = qual_pos.get(rid, {})
        dlist = sorted(dmap.keys())
        for i in range(len(dlist)):
            a = dlist[i]
            pa, ca = dmap[a]
            for j in range(i + 1, len(dlist)):
                b = dlist[j]
                pb, cb = dmap[b]
                same_team = (ca == cb)
                if not same_team and not (a in top_ids and b in top_ids):
                    continue
                key = f"{a}|{b}"
                rec = h2h.get(key)
                if rec is None:
                    rec = [0, 0, 0, 0, 0, 0, 0, 0]
                    h2h[key] = rec
                if pa < pb:
                    rec[0] += 1
                    if same_team:
                        rec[4] += 1
                elif pb < pa:
                    rec[1] += 1
                    if same_team:
                        rec[5] += 1
                qa, qb = qmap.get(a), qmap.get(b)
                if qa is not None and qb is not None:
                    if qa < qb:
                        rec[2] += 1
                        if same_team:
                            rec[6] += 1
                    elif qb < qa:
                        rec[3] += 1
                        if same_team:
                            rec[7] += 1

    drv_list = []
    for d in drivers:
        did = d["id"]
        starts = d.get("totalRaceStarts") or 0
        if starts == 0:
            continue
        nat = countries.get(d.get("nationalityCountryId") or "", {})
        era = drv_era.get(did, [0, 0])
        yr_series = []
        if did in notable and era[0] > 0:
            for yr in range(era[0], era[1] + 1):
                if (did, yr) in by_drv_yr:
                    w, p = by_drv_yr[(did, yr)]
                    yr_series.append([yr, w, round(p, 1)])
        drv_list.append({
            "id": did,
            "n": d["name"],
            "f": alpha2_to_flag(nat.get("alpha2Code") or ""),
            "nat": nat.get("name") or "",
            "era": era,
            "wdc": d.get("totalChampionshipWins") or 0,
            "w": d.get("totalRaceWins") or 0,
            "pod": d.get("totalPodiums") or 0,
            "pol": d.get("totalPolePositions") or 0,
            "fl": d.get("totalFastestLaps") or 0,
            "st": starts,
            "pts": round(float(d.get("totalPoints") or 0), 1),
            "dnf": drv_dnfs.get(did, 0),
            "tm": drv_teams.get(did, [])[:6],
            "ys": yr_series,
        })
    drv_list.sort(key=lambda x: (-x["wdc"], -x["w"], -x["pod"], -x["st"], x["n"]))

    # Constructors list for Constructor vs Constructor comparator
    cons_raw = json.load(open(f"{F1DB}/f1db-constructors.json", encoding="utf-8"))
    cons_list = []
    for c in cons_raw:
        st = c.get("totalRaceStarts") or 0
        if st == 0:
            continue
        nat = countries.get(c.get("countryId") or "", {})
        cons_list.append({
            "id": c["id"],
            "n": c["name"],
            "f": alpha2_to_flag(nat.get("alpha2Code") or ""),
            "nat": nat.get("name") or "",
            "wcc": c.get("totalChampionshipWins") or 0,
            "w": c.get("totalRaceWins") or 0,
            "ot": c.get("total1And2Finishes") or 0,
            "pod": c.get("totalPodiums") or 0,
            "pol": c.get("totalPolePositions") or 0,
            "fl": c.get("totalFastestLaps") or 0,
            "st": st,
            "pts": round(float(c.get("totalPoints") or 0), 1),
        })
    cons_list.sort(key=lambda x: (-x["wcc"], -x["w"], -x["pod"], -x["st"], x["n"]))
    return {"drivers": drv_list, "h2h": h2h, "constructors": cons_list}


def main():
    os.makedirs("docs/compare", exist_ok=True)
    data = build_compare_data()
    with open("docs/compare/compare_data.json", "w", encoding="utf-8") as out:
        json.dump(data, out, separators=(",", ":"), ensure_ascii=False)

    title = "F1 Head-to-Head Driver Comparator (1950–2026) · Qualifying & Race H2H · F1 Battle Radar"
    desc = (
        "Compare any two Formula 1 drivers in history (1950–2026): World Championships, GP wins, podiums, "
        "pole positions, DNF rate, Qualifying H2H, Race H2H, Teammate H2H, and cumulative career charts."
    )

    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <link rel="canonical" href="{BASE_URL}/compare/">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{BASE_URL}/compare/">
  <meta property="og:image" content="{BASE_URL}/og-card.png">
  <script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"WebApplication","name":title,"url":f"{BASE_URL}/compare/","applicationCategory":"SportsApplication","operatingSystem":"Web","description":desc}, separators=(",", ":"))}</script>
  <style>
    h1{{margin:0 0 6px;font-size:28px}}
    .lead{{color:var(--muted);margin:0 0 16px;font-size:14px}}
    .mode-tabs{{display:flex;gap:8px;margin-bottom:14px}}
    .m-tab{{background:var(--surface);border:1px solid var(--border-hi);color:var(--text-soft);padding:9px 16px;border-radius:7px;font-size:13.5px;font-weight:800;cursor:pointer}}
    .m-tab.on{{background:var(--f1-red);border-color:var(--f1-red);color:#fff}}
    .presets{{display:flex;flex-wrap:wrap;gap:7px;margin-bottom:16px}}
    .pre-btn{{background:var(--surface);border:1px solid var(--border-hi);color:var(--text-soft);padding:6px 11px;border-radius:99px;font-size:12px;font-weight:700;cursor:pointer}}
    .pre-btn:hover{{border-color:var(--f1-red);color:#fff}}
    .pick-grid{{display:grid;grid-template-columns:1fr auto 1fr;gap:14px;align-items:center;background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:16px;margin-bottom:18px}}
    @media(max-width:720px){{.pick-grid{{grid-template-columns:1fr}}}}
    .pick-box{{position:relative}}
    .pick-lbl{{font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.7px;margin-bottom:5px;font-family:ui-monospace,monospace}}
    .pick-lbl.a{{color:var(--f1-red)}} .pick-lbl.b{{color:var(--cyan)}}
    .pick-in{{width:100%;background:var(--input-bg);color:#fff;border:2px solid var(--border-hi);border-radius:7px;padding:10px 12px;font-size:14px;font-weight:700;outline:none}}
    .pick-in.a:focus{{border-color:var(--f1-red)}} .pick-in.b:focus{{border-color:var(--cyan)}}
    .pick-ac{{position:absolute;left:0;right:0;top:100%;margin-top:4px;background:var(--surface);border:1px solid var(--border-hi);border-radius:7px;max-height:240px;overflow-y:auto;z-index:30;display:none}}
    .pick-it{{padding:8px 12px;cursor:pointer;display:flex;justify-content:space-between;font-size:13px;border-bottom:1px solid var(--border)}}
    .pick-it:hover{{background:var(--surface-hi);color:var(--cyan)}}
    .vs-badge{{font-weight:900;font-size:18px;color:var(--yellow);text-align:center;font-family:ui-monospace,monospace}}
    .cards-2{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:18px}}
    @media(max-width:720px){{.cards-2{{grid-template-columns:1fr}}}}
    .d-card{{background:var(--surface);border:1px solid var(--border);border-top:4px solid var(--f1-red);border-radius:10px;padding:16px}}
    .d-card.b{{border-top-color:var(--cyan)}}
    .d-name{{font-size:22px;font-weight:900;margin:0 0 4px}}
    .d-meta{{font-size:12.5px;color:var(--muted);margin-bottom:8px}}
    .d-teams{{display:flex;flex-wrap:wrap;gap:5px}}
    .tm-chip{{background:var(--input-bg);border:1px solid var(--border);padding:3px 8px;border-radius:4px;font-size:11px;color:var(--text-soft)}}
    .panel{{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:18px;margin-bottom:18px}}
    .panel h2{{margin:0 0 14px;font-size:16px;border-left:3px solid var(--f1-red);padding-left:10px}}
    .bar-row{{display:grid;grid-template-columns:90px 1fr 130px 1fr 90px;gap:10px;align-items:center;margin-bottom:10px;font-family:ui-monospace,monospace;font-size:13px}}
    @media(max-width:680px){{.bar-row{{grid-template-columns:64px 1fr 96px 1fr 64px;font-size:11.5px;gap:6px}}}}
    .bv-a{{text-align:right;font-weight:900;color:var(--red-soft)}} .bv-b{{text-align:left;font-weight:900;color:var(--cyan)}}
    .bv-win{{color:var(--yellow)!important}}
    .b-lbl{{text-align:center;font-size:11px;color:var(--text-soft);text-transform:uppercase;font-weight:700}}
    .track-l{{height:12px;background:var(--input-bg);border-radius:6px;overflow:hidden;display:flex;justify-content:flex-end}}
    .track-r{{height:12px;background:var(--input-bg);border-radius:6px;overflow:hidden;display:flex;justify-content:flex-start}}
    .fill-a{{height:100%;background:linear-gradient(90deg,var(--red-soft),var(--f1-red));border-radius:6px}}
    .fill-b{{height:100%;background:linear-gradient(90deg,var(--cyan),#0099a8);border-radius:6px}}
    .h2h-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}}
    .h2h-box{{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:14px;text-align:center}}
    .h2h-k{{font-size:11px;text-transform:uppercase;color:var(--muted);letter-spacing:.6px;margin-bottom:6px}}
    .h2h-score{{font-family:ui-monospace,monospace;font-size:28px;font-weight:900}}
    .h2h-score .ca{{color:var(--red-soft)}} .h2h-score .cb{{color:var(--cyan)}}
    .h2h-sub{{font-size:11.5px;color:var(--muted);margin-top:4px}}
    .chart-box svg{{width:100%;height:260px;display:block;background:var(--input-bg);border-radius:8px;border:1px solid var(--border)}}
  </style>
  {THEME_HEAD}
</head>
<body>
<div class="wrap">
  {shared_nav_bar("compare")}

  <h1>⚔️ F1 Head-to-Head Comparator · Drivers &amp; Constructors (1950–2026)</h1>
  <p class="lead">Compare any two Formula 1 drivers or constructors across career trophies, win rate, Qualifying &amp; Race H2H, Teammate H2H, and cumulative career charts.</p>

  <div class="mode-tabs">
    <button class="m-tab on" data-mode="drivers">🏎️ Driver vs Driver</button>
    <button class="m-tab" data-mode="teams">🏭 Constructor vs Constructor</button>
  </div>

  <div class="presets" id="presets-drv">
    <button class="pre-btn" data-pair="max-verstappen,lewis-hamilton">🔥 Verstappen vs Hamilton</button>
    <button class="pre-btn" data-pair="ayrton-senna,alain-prost">🏆 Senna vs Prost</button>
    <button class="pre-btn" data-pair="michael-schumacher,lewis-hamilton">👑 Schumacher vs Hamilton</button>
    <button class="pre-btn" data-pair="charles-leclerc,carlos-sainz-jr">🔴 Leclerc vs Sainz</button>
    <button class="pre-btn" data-pair="lando-norris,oscar-piastri">🟠 Norris vs Piastri</button>
    <button class="pre-btn" data-pair="fernando-alonso,sebastian-vettel">⚡ Alonso vs Vettel</button>
    <button class="pre-btn" data-pair="niki-lauda,james-hunt">🎬 Lauda vs Hunt</button>
  </div>
  <div class="presets" id="presets-tm" style="display:none">
    <button class="pre-btn" data-tpair="ferrari,mclaren">🔴 Ferrari vs McLaren</button>
    <button class="pre-btn" data-tpair="red-bull,mercedes">🔷 Red Bull vs Mercedes</button>
    <button class="pre-btn" data-tpair="williams,lotus">🔵 Williams vs Lotus</button>
    <button class="pre-btn" data-tpair="ferrari,red-bull">🔥 Ferrari vs Red Bull</button>
    <button class="pre-btn" data-tpair="mclaren,mercedes">🟠 McLaren vs Mercedes</button>
  </div>

  <section class="pick-grid">
    <div class="pick-box">
      <div class="pick-lbl a">DRIVER A (RED)</div>
      <input type="search" class="pick-in a" id="in-a" placeholder="Search Driver A..." autocomplete="off">
      <div class="pick-ac" id="ac-a"></div>
    </div>
    <div class="vs-badge">VS</div>
    <div class="pick-box">
      <div class="pick-lbl b">DRIVER B (CYAN)</div>
      <input type="search" class="pick-in b" id="in-b" placeholder="Search Driver B..." autocomplete="off">
      <div class="pick-ac" id="ac-b"></div>
    </div>
  </section>

  <div id="cmp-out"><p style="color:var(--muted)">Loading 921 Formula 1 drivers...</p></div>

  <footer>
    <span>F1 Battle Radar · Head-to-Head Comparator (1950–2026) · <a href="https://www.instagram.com/f1zerotoengineer/" target="_blank" rel="noopener me">📸 @f1zerotoengineer</a></span>
    <span><a href="{BASE_URL}/records/">F1 Records &amp; Chart Race</a> · <a href="{BASE_URL}/drivers/">Drivers Wiki</a> · <a href="{BASE_URL}/games/">{GAME_COUNT} F1 Games</a></span>
  </footer>
</div>
<script>
(function(){{
  const BASE = "{BASE_URL}";
  let DATA = null, BY_ID = {{}}, T_BY_ID = {{}}, mode = 'drivers', idA = 'max-verstappen', idB = 'lewis-hamilton', tidA = 'ferrari', tidB = 'mclaren';
  const esc = s => String(s||'').replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));

  function wirePicker(inId, acId, side) {{
    const inp = document.getElementById(inId);
    const ac = document.getElementById(acId);
    inp.oninput = () => {{
      const q = inp.value.trim().toLowerCase();
      if (q.length < 2) {{ ac.style.display = 'none'; return; }}
      const list = mode === 'teams' ? DATA.constructors : DATA.drivers;
      const hits = list.filter(d => d.n.toLowerCase().includes(q)).slice(0, 10);
      if (!hits.length) {{ ac.style.display = 'none'; return; }}
      ac.innerHTML = hits.map(d => `<div class="pick-it" data-id="${{d.id}}"><span>${{d.f}} <b>${{esc(d.n)}}</b></span><span style="color:var(--muted)">${{d.w}}W · ${{d.st}} starts</span></div>`).join('');
      ac.style.display = 'block';
      ac.querySelectorAll('.pick-it').forEach(it => it.onclick = () => {{
        if (mode === 'teams') {{ if (side === 'a') tidA = it.dataset.id; else tidB = it.dataset.id; }}
        else {{ if (side === 'a') idA = it.dataset.id; else idB = it.dataset.id; }}
        ac.style.display = 'none';
        render();
      }});
    }};
    document.addEventListener('click', e => {{ if (!inp.contains(e.target) && !ac.contains(e.target)) ac.style.display = 'none'; }});
  }}

  function buildCareerChart(a, b) {{
    const mapA = new Map((a.ys || []).map(x => [x[0], x[1]]));
    const mapB = new Map((b.ys || []).map(x => [x[0], x[1]]));
    const maxLen = Math.max((a.ys || []).length, (b.ys || []).length, 1);
    let cumA = 0, cumB = 0;
    const ptsA = (a.ys || []).map((x, i) => {{ cumA += x[1]; return [i + 1, cumA, x[0]]; }});
    const ptsB = (b.ys || []).map((x, i) => {{ cumB += x[1]; return [i + 1, cumB, x[0]]; }});
    const maxY = Math.max(cumA, cumB, 1);
    const W = 800, H = 240, padL = 44, padR = 20, padT = 20, padB = 30;
    const xOf = idx => padL + ((idx - 1) / Math.max(maxLen - 1, 1)) * (W - padL - padR);
    const yOf = val => padT + (1 - val / maxY) * (H - padT - padB);
    const poly = pts => pts.map(p => `${{xOf(p[0]).toFixed(1)}},${{yOf(p[1]).toFixed(1)}}`).join(' ');
    return `<svg viewBox="0 0 ${{W}} ${{H}}" role="img" aria-label="Cumulative GP Wins by Career Season">
      ${{[0, 0.25, 0.5, 0.75, 1].map(f => {{
        const y = padT + (1 - f) * (H - padT - padB);
        return `<line x1="${{padL}}" y1="${{y}}" x2="${{W - padR}}" y2="${{y}}" stroke="var(--border)" stroke-width="1"/>
                <text x="${{padL - 6}}" y="${{y + 4}}" text-anchor="end" fill="var(--muted)" font-size="10" font-family="ui-monospace,monospace">${{Math.round(maxY * f)}}</text>`;
      }}).join('')}}
      ${{ptsA.length > 1 ? `<polyline fill="none" stroke="var(--f1-red)" stroke-width="3" points="${{poly(ptsA)}}"/>` : ''}}
      ${{ptsB.length > 1 ? `<polyline fill="none" stroke="var(--cyan)" stroke-width="3" points="${{poly(ptsB)}}"/>` : ''}}
      <text x="${{padL}}" y="${{H - 8}}" fill="var(--muted)" font-size="11" font-family="ui-monospace,monospace">Season 1 → Season ${{maxLen}} (Cumulative GP Wins)</text>
      <text x="${{W - padR}}" y="16" text-anchor="end" fill="var(--red-soft)" font-size="11" font-weight="800">● ${{esc(a.n)}} (${{cumA}}W)</text>
      <text x="${{W - padR}}" y="31" text-anchor="end" fill="var(--cyan)" font-size="11" font-weight="800">● ${{esc(b.n)}} (${{cumB}}W)</text>
    </svg>`;
  }}

  function renderTeams() {{
    const a = T_BY_ID[tidA] || DATA.constructors[0];
    const b = T_BY_ID[tidB] || DATA.constructors[1];
    document.getElementById('in-a').value = `${{a.f}} ${{a.n}}`;
    document.getElementById('in-b').value = `${{b.f}} ${{b.n}}`;
    const winPctA = a.st ? ((a.w / a.st) * 100).toFixed(1) : '0.0';
    const winPctB = b.st ? ((b.w / b.st) * 100).toFixed(1) : '0.0';
    const metrics = [
      ['🏆 WCC Titles', a.wcc, b.wcc, false],
      ['🥇 GP Wins', a.w, b.w, false],
      ['🎯 1–2 Finishes', a.ot, b.ot, false],
      ['🏅 Podiums', a.pod, b.pod, false],
      ['⚡ Poles', a.pol, b.pol, false],
      ['🟣 Fastest Laps', a.fl, b.fl, false],
      ['🏁 Race Starts', a.st, b.st, false],
      ['📈 Win Rate %', parseFloat(winPctA), parseFloat(winPctB), true],
      ['⭐ Total Points', a.pts, b.pts, false],
    ];
    const barsHtml = metrics.map(([lbl, va, vb, isPct]) => {{
      const mx = Math.max(va, vb, 1);
      const pa = (va / mx) * 100, pb = (vb / mx) * 100;
      return `<div class="bar-row">
        <div class="bv-a ${{va > vb ? 'bv-win' : ''}}">${{isPct ? va + '%' : va}}</div>
        <div class="track-l"><div class="fill-a" style="width:${{pa}}%"></div></div>
        <div class="b-lbl">${{lbl}}</div>
        <div class="track-r"><div class="fill-b" style="width:${{pb}}%"></div></div>
        <div class="bv-b ${{vb > va ? 'bv-win' : ''}}">${{isPct ? vb + '%' : vb}}</div>
      </div>`;
    }}).join('');
    document.getElementById('cmp-out').innerHTML = `
      <div class="cards-2">
        <div class="d-card"><div class="d-name"><a href="${{BASE}}/constructors/${{a.id}}/" style="color:#fff">${{a.f}} ${{esc(a.n)}}</a></div><div class="d-meta">${{esc(a.nat)}} · ${{a.wcc}}× WCC · ${{a.w}} GP Wins</div></div>
        <div class="d-card b"><div class="d-name"><a href="${{BASE}}/constructors/${{b.id}}/" style="color:#fff">${{b.f}} ${{esc(b.n)}}</a></div><div class="d-meta">${{esc(b.nat)}} · ${{b.wcc}}× WCC · ${{b.w}} GP Wins</div></div>
      </div>
      <section class="panel"><h2>🏭 Constructor Statistics Head-to-Head</h2>${{barsHtml}}</section>`;
  }}

  function render() {{
    if (mode === 'teams') {{ renderTeams(); return; }}
    const a = BY_ID[idA] || DATA.drivers[0];
    const b = BY_ID[idB] || DATA.drivers[1];
    document.getElementById('in-a').value = `${{a.f}} ${{a.n}}`;
    document.getElementById('in-b').value = `${{b.f}} ${{b.n}}`;
    if (history.replaceState) {{
      const u = new URL(location.href);
      u.searchParams.set('a', a.id);
      u.searchParams.set('b', b.id);
      history.replaceState(null, '', u.toString());
    }}

    const winPctA = a.st ? ((a.w / a.st) * 100).toFixed(1) : '0.0';
    const winPctB = b.st ? ((b.w / b.st) * 100).toFixed(1) : '0.0';
    const podPctA = a.st ? ((a.pod / a.st) * 100).toFixed(1) : '0.0';
    const podPctB = b.st ? ((b.pod / b.st) * 100).toFixed(1) : '0.0';

    const metrics = [
      ['🏆 WDC Titles', a.wdc, b.wdc, false],
      ['🥇 GP Wins', a.w, b.w, false],
      ['🏅 Podiums', a.pod, b.pod, false],
      ['⚡ Poles', a.pol, b.pol, false],
      ['🟣 Fastest Laps', a.fl, b.fl, false],
      ['🏁 Race Starts', a.st, b.st, false],
      ['📈 Win Rate %', parseFloat(winPctA), parseFloat(winPctB), true],
      ['🎯 Podium Rate %', parseFloat(podPctA), parseFloat(podPctB), true],
      ['⭐ Career Points', a.pts, b.pts, false],
      ['⚠️ DNFs', a.dnf, b.dnf, false],
    ];

    const barsHtml = metrics.map(([lbl, va, vb, isPct]) => {{
      const mx = Math.max(va, vb, 1);
      const pa = (va / mx) * 100, pb = (vb / mx) * 100;
      const fa = isPct ? `${{va}}%` : va;
      const fb = isPct ? `${{vb}}%` : vb;
      const aWin = lbl.includes('DNF') ? va < vb : va > vb;
      const bWin = lbl.includes('DNF') ? vb < va : vb > va;
      return `<div class="bar-row">
        <div class="bv-a ${{aWin ? 'bv-win' : ''}}">${{fa}}</div>
        <div class="track-l"><div class="fill-a" style="width:${{pa}}%"></div></div>
        <div class="b-lbl">${{lbl}}</div>
        <div class="track-r"><div class="fill-b" style="width:${{pb}}%"></div></div>
        <div class="bv-b ${{bWin ? 'bv-win' : ''}}">${{fb}}</div>
      </div>`;
    }}).join('');

    // H2H lookup
    let key = a.id < b.id ? `${{a.id}}|${{b.id}}` : `${{b.id}}|${{a.id}}`;
    let rec = DATA.h2h[key];
    let h2hHtml = '<p style="color:var(--muted);margin:0">These two drivers did not share the Formula 1 grid in the same Grands Prix.</p>';
    if (rec) {{
      const flip = a.id > b.id;
      const rA = flip ? rec[1] : rec[0], rB = flip ? rec[0] : rec[1];
      const qA = flip ? rec[3] : rec[2], qB = flip ? rec[2] : rec[3];
      const trA = flip ? rec[5] : rec[4], trB = flip ? rec[4] : rec[5];
      const tqA = flip ? rec[7] : rec[6], tqB = flip ? rec[6] : rec[7];
      h2hHtml = `<div class="h2h-grid">
        <div class="h2h-box"><div class="h2h-k">🏁 Shared-Grid Race H2H</div><div class="h2h-score"><span class="ca">${{rA}}</span> – <span class="cb">${{rB}}</span></div><div class="h2h-sub">${{rA + rB}} Grands Prix together</div></div>
        <div class="h2h-box"><div class="h2h-k">⏱️ Shared-Grid Qualifying H2H</div><div class="h2h-score"><span class="ca">${{qA}}</span> – <span class="cb">${{qB}}</span></div><div class="h2h-sub">${{qA + qB}} Qualifying sessions together</div></div>
        ${{(trA + trB) > 0 ? `<div class="h2h-box" style="border-color:var(--yellow)"><div class="h2h-k">🤝 Teammate Race H2H</div><div class="h2h-score"><span class="ca">${{trA}}</span> – <span class="cb">${{trB}}</span></div><div class="h2h-sub">Same car · ${{trA + trB}} races</div></div>` : ''}}
        ${{(tqA + tqB) > 0 ? `<div class="h2h-box" style="border-color:var(--yellow)"><div class="h2h-k">⚡ Teammate Qualifying H2H</div><div class="h2h-score"><span class="ca">${{tqA}}</span> – <span class="cb">${{tqB}}</span></div><div class="h2h-sub">Same car · ${{tqA + tqB}} sessions</div></div>` : ''}}
      </div>`;
    }}

    document.getElementById('cmp-out').innerHTML = `
      <div class="cards-2">
        <div class="d-card"><div class="d-name"><a href="${{BASE}}/drivers/${{a.id}}/" style="color:#fff">${{a.f}} ${{esc(a.n)}}</a></div>
          <div class="d-meta">${{esc(a.nat)}} · F1 Era: ${{a.era[0]}}–${{a.era[1]}}</div>
          <div class="d-teams">${{a.tm.map(t => `<span class="tm-chip">${{esc(t)}}</span>`).join('')}}</div>
        </div>
        <div class="d-card b"><div class="d-name"><a href="${{BASE}}/drivers/${{b.id}}/" style="color:#fff">${{b.f}} ${{esc(b.n)}}</a></div>
          <div class="d-meta">${{esc(b.nat)}} · F1 Era: ${{b.era[0]}}–${{b.era[1]}}</div>
          <div class="d-teams">${{b.tm.map(t => `<span class="tm-chip">${{esc(t)}}</span>`).join('')}}</div>
        </div>
      </div>
      <section class="panel"><h2>📊 Career Statistics Head-to-Head</h2>${{barsHtml}}</section>
      <section class="panel"><h2>⚔️ Direct On-Track &amp; Teammate Head-to-Head</h2>${{h2hHtml}}</section>
      <section class="panel chart-box"><h2>📈 Cumulative GP Wins by Career Season</h2>${{buildCareerChart(a, b)}}</section>`;
  }}

  document.querySelectorAll('.m-tab').forEach(tb => tb.onclick = () => {{
    document.querySelectorAll('.m-tab').forEach(x => x.classList.remove('on'));
    tb.classList.add('on');
    mode = tb.dataset.mode;
    document.getElementById('presets-drv').style.display = mode === 'drivers' ? 'flex' : 'none';
    document.getElementById('presets-tm').style.display = mode === 'teams' ? 'flex' : 'none';
    document.querySelector('.pick-lbl.a').textContent = mode === 'teams' ? 'CONSTRUCTOR A (RED)' : 'DRIVER A (RED)';
    document.querySelector('.pick-lbl.b').textContent = mode === 'teams' ? 'CONSTRUCTOR B (CYAN)' : 'DRIVER B (CYAN)';
    render();
  }});
  document.querySelectorAll('[data-pair]').forEach(btn => btn.onclick = () => {{
    const [a, b] = btn.dataset.pair.split(',');
    idA = a; idB = b; render();
  }});
  document.querySelectorAll('[data-tpair]').forEach(btn => btn.onclick = () => {{
    const [a, b] = btn.dataset.tpair.split(',');
    tidA = a; tidB = b; render();
  }});

  fetch('./compare_data.json').then(r => r.json()).then(d => {{
    DATA = d;
    for (const dr of d.drivers) BY_ID[dr.id] = dr;
    for (const cm of (d.constructors || [])) T_BY_ID[cm.id] = cm;
    const p = new URLSearchParams(location.search);
    if (p.get('mode') === 'teams') {{
      document.querySelector('.m-tab[data-mode="teams"]').click();
    }}
    if (p.get('a') && BY_ID[p.get('a')]) idA = p.get('a');
    if (p.get('b') && BY_ID[p.get('b')]) idB = p.get('b');
    wirePicker('in-a', 'ac-a', 'a');
    wirePicker('in-b', 'ac-b', 'b');
    render();
  }});
}})();
</script>
{CF_BEACON}
</body>
</html>
"""
    with open("docs/compare/index.html", "w", encoding="utf-8") as out:
        out.write(page)
    print(f"Generated docs/compare/index.html ({len(data['drivers'])} drivers, {len(data['h2h'])} H2H pairs).")


if __name__ == "__main__":
    main()
